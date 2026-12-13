"""Entitlement API routes.

Server-authoritative premium state. The Flutter client's local RevenueCat
SDK state is a UX hint only — this is the boundary any future premium-gated
route should enforce through `EntitlementService.is_active`.
"""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.entitlement import UserEntitlement
from app.models.user import User
from app.schemas.entitlements import EntitlementStatus
from app.services.entitlement_service import EntitlementService

router = APIRouter(prefix="/entitlements", tags=["Entitlements"])

_SERVER_PLAN_CATALOG: dict[str, tuple[str, int]] = {
    "monthly": ("lexilingo_premium_monthly_sandbox", 7),
    "annual": ("lexilingo_premium_annual_sandbox", 7),
}


class ActivatePlanRequest(BaseModel):
    plan_id: str = Field(default="annual", max_length=32)
    entitlement_id: str = Field(default="premium", max_length=64)
    sandbox_mode: bool = False


def _to_status(row, entitlement_id: str, degraded: bool) -> EntitlementStatus:
    if row is None:
        return EntitlementStatus(
            entitlement_id=entitlement_id,
            active=False,
            source="revenuecat",
            degraded=degraded,
        )
    is_not_expired = row.expires_at is None or row.expires_at > datetime.now(UTC)
    return EntitlementStatus(
        entitlement_id=row.entitlement_id,
        active=(row.status == "active" and is_not_expired),
        product_id=row.product_id,
        expires_at=row.expires_at,
        source=row.source,
        synced_at=row.synced_at,
        degraded=degraded,
    )


@router.post("/sync", response_model=EntitlementStatus)
async def sync_entitlement(
    entitlement_id: str = "premium",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EntitlementStatus:
    """Re-fetch this user's entitlement state from RevenueCat.

    Call right after a purchase/restore completes, and once per app-start
    session. Ignores any client-submitted purchase payload — verification
    is entirely server-to-RevenueCat.
    """
    row, degraded = await EntitlementService.sync(db, current_user.id, entitlement_id)
    return _to_status(row, entitlement_id, degraded)


@router.get("/me", response_model=EntitlementStatus)
async def get_my_entitlement(
    entitlement_id: str = "premium",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EntitlementStatus:
    """Read the cached entitlement state. Does not call RevenueCat."""
    row = await EntitlementService.get(db, current_user.id, entitlement_id)
    return _to_status(row, entitlement_id, degraded=False)


@router.post("/activate", response_model=EntitlementStatus)
async def activate_premium_plan(
    payload: ActivatePlanRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EntitlementStatus:
    """Controlled entitlement activation.

    Regular users cannot self-grant Premium from the client without a
    server-verified RevenueCat receipt. Only admins, or explicit sandbox
    test requests in non-production environments, may activate a time-boxed
    sandbox trial.
    """
    # 1. Server-side RevenueCat verification first (never trust client price/status)
    synced_row, _ = await EntitlementService.sync(
        db, current_user.id, payload.entitlement_id
    )
    now = datetime.now(UTC)
    if synced_row is not None and synced_row.status == "active":
        if synced_row.expires_at is None or synced_row.expires_at > now:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tài khoản đã có gói Premium đang hoạt động.",
            )

    # 2. Check existing local entitlement for duplicate active grant
    existing = await EntitlementService.get(db, current_user.id, payload.entitlement_id)
    if existing is not None and existing.status == "active":
        if existing.expires_at is None or existing.expires_at > now:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tài khoản đã có gói Premium đang hoạt động.",
            )

    # 3. Deny regular users self-granting Premium without verified payment
    is_admin = bool(getattr(current_user, "is_superuser", False))
    is_non_prod = getattr(settings, "APP_ENV", "production").lower() in {
        "development",
        "dev",
        "test",
    }
    if not is_admin and not (is_non_prod and payload.sandbox_mode):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không thể tự kích hoạt Premium khi chưa xác minh thanh toán từ cổng thanh toán.",
        )

    plan_key = payload.plan_id.strip().lower()
    if plan_key not in _SERVER_PLAN_CATALOG:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Gói Premium không hợp lệ.",
        )

    product_id, duration_days = _SERVER_PLAN_CATALOG[plan_key]
    expires_at = now + timedelta(days=duration_days)
    source = "admin_grant" if is_admin else "sandbox_trial"

    if existing is None:
        row = UserEntitlement(
            user_id=current_user.id,
            entitlement_id=payload.entitlement_id,
            product_id=product_id,
            status="active",
            expires_at=expires_at,
            source=source,
            synced_at=now,
        )
        db.add(row)
    else:
        existing.product_id = product_id
        existing.status = "active"
        existing.expires_at = expires_at
        existing.source = source
        existing.synced_at = now
        row = existing

    await db.commit()
    await db.refresh(row)
    return _to_status(row, payload.entitlement_id, degraded=False)
