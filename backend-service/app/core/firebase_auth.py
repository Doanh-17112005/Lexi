"""Firebase ID token verification helpers."""

from __future__ import annotations

import json
import logging
import uuid
from functools import lru_cache
from typing import Any

import firebase_admin
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials
from google.auth.transport import requests as google_auth_requests
from google.oauth2 import id_token as google_id_token
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import get_password_hash_async
from app.models.rbac import Role
from app.models.user import User, UserIdentity
from app.services.starter_reward_service import StarterRewardService


class AccountLinkConflictError(ValueError):
    """Raised when an OAuth sign-in matches an email owned by another auth method or UID."""


class AdminAllowlistRequiredError(PermissionError):
    """Raised when an admin-source OAuth login belongs to a non-allowlisted email."""

logger = logging.getLogger(__name__)

FIREBASE_CERTS_URL = (
    "https://www.googleapis.com/robot/v1/metadata/x509/"
    "securetoken@system.gserviceaccount.com"
)


def _has_explicit_firebase_credentials() -> bool:
    return bool(
        settings.firebase_credentials_file
        or settings.FIREBASE_CREDENTIALS_JSON
    )


@lru_cache(maxsize=1)
def _init_firebase_app() -> None:
    """Initialize Firebase Admin SDK once per process."""
    if firebase_admin._apps:  # type: ignore[attr-defined]
        return

    cred: credentials.Base | None = None

    if settings.firebase_credentials_file:
        # Option 1: Load from file path (recommended)
        cred = credentials.Certificate(settings.firebase_credentials_file)
    elif settings.FIREBASE_CREDENTIALS_JSON:
        # Option 2: Load from JSON string
        try:
            cred = credentials.Certificate(json.loads(settings.FIREBASE_CREDENTIALS_JSON))
        except Exception as exc:  # pragma: no cover - defensive
            logger.error("Invalid FIREBASE_CREDENTIALS_JSON: %s", exc)
            raise
    options = {"projectId": settings.FIREBASE_PROJECT_ID}
    if cred is not None:
        firebase_admin.initialize_app(cred, options)
        return

    raise RuntimeError("Missing Firebase Admin credentials")


def _verify_firebase_token_with_public_certs(id_token: str) -> dict[str, Any]:
    """Verify a Firebase ID token without service-account credentials."""
    project_id = (settings.FIREBASE_PROJECT_ID or "").strip()
    if not project_id:
        raise RuntimeError("Missing FIREBASE_PROJECT_ID")

    decoded = google_id_token.verify_token(
        id_token,
        google_auth_requests.Request(),
        audience=project_id,
        certs_url=FIREBASE_CERTS_URL,
    )

    expected_issuer = f"https://securetoken.google.com/{project_id}"
    if decoded.get("iss") != expected_issuer:
        raise ValueError("Invalid Firebase token issuer")
    if not decoded.get("sub"):
        raise ValueError("Firebase token is missing subject")

    return decoded


def verify_firebase_token(id_token: str) -> dict[str, Any] | None:
    """Verify Firebase ID token and return claims, or None if invalid."""
    try:
        if _has_explicit_firebase_credentials():
            _init_firebase_app()
            return firebase_auth.verify_id_token(id_token)

        # ID-token verification only needs the Firebase project id and the
        # public Secure Token signing certificates. This keeps local OAuth
        # usable without distributing a service-account private key.
        return _verify_firebase_token_with_public_certs(id_token)
    except Exception as exc:  # pragma: no cover - firebase SDK errors
        logger.warning("Firebase token verification failed: %s", exc)
        return None


async def _get_role_id(db: AsyncSession, role_slug: str) -> uuid.UUID | None:
    """Load a role id by slug."""
    result = await db.execute(select(Role).where(Role.slug == role_slug))
    role = result.scalar_one_or_none()
    return role.id if role else None


async def _generate_unique_username(db: AsyncSession, base_username: str) -> str:
    """Generate a unique username for first-time Google/Firebase logins."""
    username = base_username
    counter = 1

    while True:
        result = await db.execute(select(User).where(User.username == username))
        if not result.scalar_one_or_none():
            return username
        username = f"{base_username}{counter}"
        counter += 1


async def resolve_or_create_oauth_user(
    db: AsyncSession,
    *,
    auth_provider: str,
    external_uid: str | None,
    email: str | None,
    email_verified: bool,
    display_name: str | None = None,
    avatar_url: str | None = None,
    allowlisted_role: str | None = None,
    require_allowlist_on_create: bool = False,
    apply_allowlist_role: bool = False,
) -> User:
    """Resolve an OAuth user strictly by `(provider, external_uid)` first.

    Never auto-merges into an existing local password account or cross-provider
    account based purely on matching email.
    """
    if not email:
        raise ValueError("OAuth token missing email")
    if not email_verified:
        raise ValueError("Provider email is not verified")
    if not external_uid or not str(external_uid).strip():
        raise ValueError("OAuth token missing external subject/UID")

    normalized_uid = str(external_uid).strip()
    clean_email = str(email).strip()

    # 1. Lookup by immutable external identity binding first
    identity_res = await db.execute(
        select(UserIdentity).where(
            UserIdentity.provider == auth_provider,
            UserIdentity.provider_uid == normalized_uid,
        )
    )
    identity = identity_res.scalar_one_or_none()
    if identity is not None:
        user_res = await db.execute(select(User).where(User.id == identity.user_id))
        user = user_res.scalar_one_or_none()
        if user is not None:
            updated = False
            if not isinstance(user.provider, list) or auth_provider not in user.provider:
                user.add_provider(auth_provider)
                updated = True
            if not user.is_verified:
                user.is_verified = True
                updated = True
            if avatar_url and user.avatar_url != avatar_url:
                user.avatar_url = avatar_url
                updated = True
            if identity.email_at_link != clean_email:
                identity.email_at_link = clean_email
                updated = True
            if apply_allowlist_role and allowlisted_role:
                role_id = await _get_role_id(db, allowlisted_role)
                if role_id and user.role_id != role_id:
                    user.role_id = role_id
                    updated = True
            if updated:
                await db.commit()
                await db.refresh(user)
            return user

    # 2. Check whether an account with this email already exists
    result = await db.execute(select(User).where(User.email == clean_email))
    user = result.scalar_one_or_none()

    if user is not None:
        # Never auto-merge into an unlinked password ("local") or different-provider account purely by email.
        providers = user.provider if isinstance(user.provider, list) else []
        if auth_provider not in providers:
            if "local" in providers:
                raise AccountLinkConflictError(
                    "An account with this email already exists using password login. "
                    "Please sign in with your password and link your external account explicitly."
                )
            raise AccountLinkConflictError(
                "An account with this email already exists with a different sign-in provider."
            )

        existing_provider_identity_res = await db.execute(
            select(UserIdentity).where(
                UserIdentity.user_id == user.id,
                UserIdentity.provider == auth_provider,
            )
        )
        existing_provider_identity = existing_provider_identity_res.scalar_one_or_none()
        if existing_provider_identity is not None and existing_provider_identity.provider_uid != normalized_uid:
            raise AccountLinkConflictError(
                "This account email is already linked to a different external identity."
            )
        if not user.is_verified:
            raise AccountLinkConflictError(
                "Existing account must be verified before attaching an external identity."
            )

        # Safe legacy migration for pre-UserIdentity accounts that already linked this provider
        if existing_provider_identity is None:
            db.add(
                UserIdentity(
                    user_id=user.id,
                    provider=auth_provider,
                    provider_uid=normalized_uid,
                    email_at_link=clean_email,
                )
            )
        if avatar_url and user.avatar_url != avatar_url:
            user.avatar_url = avatar_url
        if apply_allowlist_role and allowlisted_role:
            role_id = await _get_role_id(db, allowlisted_role)
            if role_id and user.role_id != role_id:
                user.role_id = role_id
        await db.commit()
        await db.refresh(user)
        return user

    # 3. Create new verified OAuth-only account + bind external UID
    if require_allowlist_on_create and not allowlisted_role:
        raise AdminAllowlistRequiredError("Email is not allowlisted for admin access.")

    username_base = (clean_email.split("@", 1)[0]) if "@" in clean_email else normalized_uid
    generated_username = await _generate_unique_username(db, username_base)
    role_slug = allowlisted_role or "user"
    role_id = await _get_role_id(db, role_slug)

    user = User(
        email=clean_email,
        username=generated_username,
        hashed_password=await get_password_hash_async(uuid.uuid4().hex),
        display_name=display_name or generated_username,
        avatar_url=avatar_url,
        provider=[auth_provider],
        is_verified=True,
        is_active=True,
        role_id=role_id,
        is_onboarding_completed=False,
    )

    db.add(user)
    await db.flush()
    db.add(
        UserIdentity(
            user_id=user.id,
            provider=auth_provider,
            provider_uid=normalized_uid,
            email_at_link=clean_email,
        )
    )
    if role_slug == "user":
        await StarterRewardService.grant_new_user_reward(db, user.id)
    await db.commit()
    await db.refresh(user)
    return user


async def link_oauth_identity_to_user(
    db: AsyncSession,
    *,
    current_user: User,
    auth_provider: str,
    external_uid: str | None,
    email: str | None,
    email_verified: bool,
    avatar_url: str | None = None,
) -> User:
    """Explicitly link an external OAuth UID to an already-authenticated user."""
    if not email:
        raise ValueError("OAuth token missing email")
    if not email_verified:
        raise ValueError("Provider email is not verified")
    if not external_uid or not str(external_uid).strip():
        raise ValueError("OAuth token missing external subject/UID")

    clean_email = str(email).strip()
    if clean_email.casefold() != (current_user.email or "").strip().casefold():
        raise ValueError("External account email must match your signed-in account email")

    normalized_uid = str(external_uid).strip()

    owner_res = await db.execute(
        select(UserIdentity).where(
            UserIdentity.provider == auth_provider,
            UserIdentity.provider_uid == normalized_uid,
        )
    )
    owner_identity = owner_res.scalar_one_or_none()
    if owner_identity is not None and owner_identity.user_id != current_user.id:
        raise AccountLinkConflictError("External identity is already linked to another user.")

    existing_res = await db.execute(
        select(UserIdentity).where(
            UserIdentity.user_id == current_user.id,
            UserIdentity.provider == auth_provider,
        )
    )
    existing_identity = existing_res.scalar_one_or_none()
    if existing_identity is not None and existing_identity.provider_uid != normalized_uid:
        raise AccountLinkConflictError("This account already has a different external identity linked.")

    if existing_identity is None:
        db.add(
            UserIdentity(
                user_id=current_user.id,
                provider=auth_provider,
                provider_uid=normalized_uid,
                email_at_link=clean_email,
            )
        )

    if not isinstance(current_user.provider, list) or auth_provider not in current_user.provider:
        current_user.add_provider(auth_provider)
    if avatar_url and not current_user.avatar_url:
        current_user.avatar_url = avatar_url

    await db.commit()
    await db.refresh(current_user)
    return current_user


async def get_or_create_user_from_claims(db: AsyncSession, claims: dict[str, Any]) -> User:
    """Map Firebase claims to local User via explicit UID binding (no email auto-merge)."""
    email = claims.get("email")
    uid = claims.get("uid") or claims.get("sub")
    display_name = claims.get("name") or (email or "user")
    avatar_url = claims.get("picture")
    is_verified = bool(claims.get("email_verified", False))
    allowlisted_role = settings.get_admin_role_for_email(email)
    sign_in_provider = (claims.get("firebase") or {}).get("sign_in_provider")
    auth_provider = "facebook" if sign_in_provider == "facebook.com" else "google"

    if not email:
        raise ValueError("Firebase token missing email")
    if sign_in_provider not in {"google.com", "facebook.com"}:
        raise ValueError("Unsupported Firebase sign-in provider")
    if not is_verified:
        raise ValueError("Firebase email is not verified")

    return await resolve_or_create_oauth_user(
        db,
        auth_provider=auth_provider,
        external_uid=uid,
        email=email,
        email_verified=is_verified,
        display_name=display_name,
        avatar_url=avatar_url,
        allowlisted_role=allowlisted_role,
        require_allowlist_on_create=False,
        apply_allowlist_role=True,
    )
