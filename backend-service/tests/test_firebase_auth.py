"""Tests for Firebase ID-token verification modes."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core import firebase_auth
from app.models.user import User, UserIdentity


def _mock_scalar_sequence(values):
    results = []
    for val in values:
        res = MagicMock()
        res.scalar_one_or_none.return_value = val
        results.append(res)
    return AsyncMock(side_effect=results)


def test_public_cert_verification_without_service_account(monkeypatch):
    project_id = "lexilingo-test"
    claims = {
        "sub": "firebase-user",
        "iss": f"https://securetoken.google.com/{project_id}",
        "aud": project_id,
        "email": "user@example.com",
    }
    verify_token = MagicMock(return_value=claims)

    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_PROJECT_ID", project_id)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_FILE", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_PATH", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_JSON", None)
    monkeypatch.setattr(firebase_auth.google_id_token, "verify_token", verify_token)

    assert firebase_auth.verify_firebase_token("firebase-token") == claims
    assert verify_token.call_args.kwargs["audience"] == project_id
    assert (
        verify_token.call_args.kwargs["certs_url"]
        == firebase_auth.FIREBASE_CERTS_URL
    )


def test_public_cert_verification_rejects_wrong_issuer(monkeypatch):
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_PROJECT_ID", "expected")
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_FILE", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_PATH", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_JSON", None)
    monkeypatch.setattr(
        firebase_auth.google_id_token,
        "verify_token",
        lambda *_args, **_kwargs: {"sub": "user", "iss": "wrong-issuer"},
    )

    assert firebase_auth.verify_firebase_token("firebase-token") is None


def test_admin_sdk_is_used_when_credentials_are_configured(monkeypatch):
    claims = {"sub": "firebase-user"}
    initialize = MagicMock()
    verify_id_token = MagicMock(return_value=claims)

    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_FILE", "key.json")
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_PATH", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_JSON", None)
    monkeypatch.setattr(firebase_auth, "_init_firebase_app", initialize)
    monkeypatch.setattr(firebase_auth.firebase_auth, "verify_id_token", verify_id_token)

    assert firebase_auth.verify_firebase_token("firebase-token") == claims
    initialize.assert_called_once_with()
    verify_id_token.assert_called_once_with("firebase-token")


def test_admin_sdk_is_used_with_credentials_path_alias(monkeypatch):
    claims = {"sub": "firebase-user"}
    initialize = MagicMock()

    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_FILE", None)
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_PATH", "key.json")
    monkeypatch.setattr(firebase_auth.settings, "FIREBASE_CREDENTIALS_JSON", None)
    monkeypatch.setattr(firebase_auth, "_init_firebase_app", initialize)
    monkeypatch.setattr(
        firebase_auth.firebase_auth,
        "verify_id_token",
        MagicMock(return_value=claims),
    )

    assert firebase_auth.verify_firebase_token("firebase-token") == claims
    initialize.assert_called_once_with()


@pytest.mark.asyncio
async def test_firebase_claim_does_not_auto_merge_local_user_by_email(monkeypatch):
    """Existing local password users must never be merged purely by matching email."""
    user = User(
        email="facebook@example.com",
        username="facebook-user",
        hashed_password="not-used",
        provider=["local"],
        is_verified=True,
    )
    db = AsyncMock()
    db.execute = _mock_scalar_sequence([None, user])
    monkeypatch.setattr(
        type(firebase_auth.settings),
        "get_admin_role_for_email",
        lambda _settings, _email: None,
    )

    with pytest.raises(firebase_auth.AccountLinkConflictError, match="password login"):
        await firebase_auth.get_or_create_user_from_claims(
            db,
            {
                "sub": "fb-uid-123",
                "email": user.email,
                "email_verified": True,
                "firebase": {"sign_in_provider": "facebook.com"},
            },
        )

    assert user.provider == ["local"]


@pytest.mark.asyncio
async def test_firebase_claim_resolves_bound_uid_without_email_merge(monkeypatch):
    """Bound (provider, provider_uid) resolves exact user even if email changed."""
    user = User(
        email="updated@example.com",
        username="oauth-user",
        hashed_password="not-used",
        provider=["facebook"],
        is_verified=True,
    )
    identity = UserIdentity(
        user_id=user.id,
        provider="facebook",
        provider_uid="fb-uid-bound",
        email_at_link="old@example.com",
    )
    db = AsyncMock()
    db.execute = _mock_scalar_sequence([identity, user])
    monkeypatch.setattr(
        type(firebase_auth.settings),
        "get_admin_role_for_email",
        lambda _settings, _email: None,
    )

    resolved = await firebase_auth.get_or_create_user_from_claims(
        db,
        {
            "sub": "fb-uid-bound",
            "email": "new@example.com",
            "email_verified": True,
            "firebase": {"sign_in_provider": "facebook.com"},
        },
    )

    assert resolved is user
    assert identity.email_at_link == "new@example.com"


@pytest.mark.asyncio
async def test_firebase_claim_migrates_legacy_same_provider_user_missing_identity(monkeypatch):
    """Verified legacy OAuth-only user of the same provider binds UID safely."""
    user = User(
        email="legacy-fb@example.com",
        username="legacy-fb",
        hashed_password="not-used",
        provider=["facebook"],
        is_verified=True,
    )
    db = AsyncMock()
    db.execute = _mock_scalar_sequence([None, user, None])
    db.add = MagicMock()
    monkeypatch.setattr(
        type(firebase_auth.settings),
        "get_admin_role_for_email",
        lambda _settings, _email: None,
    )

    resolved = await firebase_auth.get_or_create_user_from_claims(
        db,
        {
            "sub": "fb-uid-legacy",
            "email": user.email,
            "email_verified": True,
            "firebase": {"sign_in_provider": "facebook.com"},
        },
    )

    assert resolved is user
    db.add.assert_called_once()
    added_identity = db.add.call_args.args[0]
    assert isinstance(added_identity, UserIdentity)
    assert added_identity.provider == "facebook"
    assert added_identity.provider_uid == "fb-uid-legacy"


@pytest.mark.asyncio
async def test_preexisting_verified_local_plus_google_user_binds_uid_on_first_login(monkeypatch):
    """Pre-migration verified ['local', 'google'] user binds UID cleanly without duplicate conflict."""
    user = User(
        email="legacy-both@example.com",
        username="legacy-both",
        hashed_password="not-used",
        provider=["local", "google"],
        is_verified=True,
    )
    db = AsyncMock()
    db.execute = _mock_scalar_sequence([None, user, None])
    db.add = MagicMock()
    monkeypatch.setattr(
        type(firebase_auth.settings),
        "get_admin_role_for_email",
        lambda _settings, _email: None,
    )

    resolved = await firebase_auth.resolve_or_create_oauth_user(
        db,
        auth_provider="google",
        external_uid="google-uid-existing",
        email=user.email,
        email_verified=True,
        display_name="Legacy Both",
    )

    assert resolved is user
    added_identity = db.add.call_args.args[0]
    assert added_identity.provider == "google"
    assert added_identity.provider_uid == "google-uid-existing"


@pytest.mark.asyncio
@pytest.mark.parametrize("email_verified", [False, None])
async def test_firebase_claim_rejects_unverified_email(email_verified):
    db = AsyncMock()

    with pytest.raises(ValueError, match="not verified"):
        await firebase_auth.get_or_create_user_from_claims(
            db,
            {
                "email": "unverified@example.com",
                "email_verified": email_verified,
                "firebase": {"sign_in_provider": "facebook.com"},
            },
        )

    db.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_firebase_claim_rejects_unsupported_provider():
    db = AsyncMock()

    with pytest.raises(ValueError, match="Unsupported"):
        await firebase_auth.get_or_create_user_from_claims(
            db,
            {
                "email": "password@example.com",
                "email_verified": True,
                "firebase": {"sign_in_provider": "password"},
            },
        )

    db.execute.assert_not_awaited()
