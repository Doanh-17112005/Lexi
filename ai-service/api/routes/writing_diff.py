"""Writing diff review routes (AI upgrade & Vietlish/grammar diff comparison)."""

from __future__ import annotations

import hmac
import logging
import os
import time
import uuid

from fastapi import APIRouter, Depends, Header, HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

from api.core.audit_emitter import emit_ai_audit_event
from api.core.auth import AuthenticatedUser, _decode_backend_jwt
from api.core.quota_guard import default_token_cost_for_endpoint, enforce_user_quota
from api.services.writing_diff_service import (
    WritingDiffReviewRequest,
    WritingDiffReviewResponse,
    generate_writing_diff_review,
)

logger = logging.getLogger(__name__)
router = APIRouter()

_bearer = HTTPBearer(auto_error=False)
_admin_key_header = APIKeyHeader(name="X-Admin-Api-Key", auto_error=False)


async def _resolve_writing_caller(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    admin_key: str | None = Security(_admin_key_header),
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> AuthenticatedUser:
    """Authenticate caller via either backend JWT or internal service key."""
    expected_admin = os.getenv("AI_ADMIN_API_KEY", "").strip()
    if expected_admin and admin_key and hmac.compare_digest(admin_key.strip(), expected_admin):
        caller_uid = (x_user_id or "internal").strip() or "internal"
        return AuthenticatedUser(
            user_id=caller_uid,
            token_type="service",
            claims={"sub": caller_uid},
        )

    if credentials and credentials.credentials:
        payload = _decode_backend_jwt(credentials.credentials.strip())
        if payload:
            return AuthenticatedUser(
                user_id=str(payload["sub"]),
                token_type=str(payload.get("type") or "access"),
                claims=payload,
            )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication credentials",
    )


@router.post("/diff-review", response_model=WritingDiffReviewResponse)
async def writing_diff_review(
    body: WritingDiffReviewRequest,
    current_user: AuthenticatedUser = Depends(_resolve_writing_caller),
) -> WritingDiffReviewResponse:
    """Generate a two-layer B2/C1 writing upgrade diff with Vietnamese explanations."""
    start = time.perf_counter()
    token_cost = default_token_cost_for_endpoint("writing.diff_review", body.text)
    await enforce_user_quota(
        user_id=current_user.user_id,
        endpoint_key="writing.diff_review",
        token_cost=token_cost,
    )

    try:
        result = await generate_writing_diff_review(body)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    latency_ms = int((time.perf_counter() - start) * 1000)
    try:
        await emit_ai_audit_event(
            {
                "request_id": str(uuid.uuid4()),
                "user_id": current_user.user_id,
                "endpoint": "writing.diff_review",
                "status": "success",
                "provider": result.source,
                "target_level": result.target_level,
                "diff_count": len(result.diffs),
                "latency_ms": latency_ms,
            }
        )
    except Exception:
        logger.debug("Ignoring non-fatal audit emit failure for writing.diff_review")

    return result
