"""Tests normalizing legacy (0/50/100) and canonical (0/1/2) RBAC role tiers in /admin/users."""

from __future__ import annotations

from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.core.token_blacklist import TokenBlacklist
from app.models.rbac import Role
from app.models.user import User


@pytest.fixture(autouse=True)
def _mock_revocation_store(monkeypatch):
    monkeypatch.setattr(TokenBlacklist, "is_blacklisted", AsyncMock(return_value=False))
    monkeypatch.setattr(TokenBlacklist, "is_user_access_token_revoked", AsyncMock(return_value=False))


@pytest.mark.asyncio
async def test_admin_users_normalizes_legacy_role_levels_and_null_role(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    legacy_super = Role(
        name="Super Administrator",
        slug="super_admin",
        level=100,
        description="Legacy level 100 super admin",
        is_system=True,
        is_active=True,
    )
    legacy_admin = Role(
        name="Legacy Admin",
        slug="admin",
        level=50,
        description="Legacy level 50 admin",
        is_system=True,
        is_active=True,
    )
    db_session.add_all([legacy_super, legacy_admin])
    await db_session.flush()

    super_user = User(
        id=uuid4(),
        email="legacy-super@test.com",
        username="legacy_super",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS6NzE3Fu",
        display_name="Legacy Super",
        is_active=True,
        is_verified=True,
        role_id=legacy_super.id,
    )
    mid_admin = User(
        id=uuid4(),
        email="legacy-admin@test.com",
        username="legacy_admin",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS6NzE3Fu",
        display_name="Legacy Admin",
        is_active=True,
        is_verified=True,
        role_id=legacy_admin.id,
    )
    null_role_learner = User(
        id=uuid4(),
        email="null-role@test.com",
        username="null_role_learner",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS6NzE3Fu",
        display_name="Null Role Learner",
        is_active=True,
        is_verified=True,
        role_id=None,
    )
    db_session.add_all([super_user, mid_admin, null_role_learner])
    await db_session.commit()

    headers = {"Authorization": f"Bearer {create_access_token(data={'sub': str(super_user.id)})}"}

    # role=2 must return legacy level-100 super_admin normalized to canonical role_level=2
    res2 = await async_client.get("/api/v1/admin/users?role=2&page_size=100", headers=headers)
    assert res2.status_code == 200
    users2 = {u["email"]: u for u in res2.json()["data"]["users"]}
    assert "legacy-super@test.com" in users2
    assert users2["legacy-super@test.com"]["role_slug"] == "super_admin"
    assert users2["legacy-super@test.com"]["role_level"] == 2

    # role=1 must return legacy level-50 admin normalized to canonical role_level=1
    res1 = await async_client.get("/api/v1/admin/users?role=1&page_size=100", headers=headers)
    assert res1.status_code == 200
    users1 = {u["email"]: u for u in res1.json()["data"]["users"]}
    assert "legacy-admin@test.com" in users1
    assert users1["legacy-admin@test.com"]["role_slug"] == "admin"
    assert users1["legacy-admin@test.com"]["role_level"] == 1

    # role=0 must include users with role_id=NULL normalized to canonical role_level=0
    res0 = await async_client.get("/api/v1/admin/users?role=0&page_size=100", headers=headers)
    assert res0.status_code == 200
    users0 = {u["email"]: u for u in res0.json()["data"]["users"]}
    assert "null-role@test.com" in users0
    assert users0["null-role@test.com"]["role_level"] == 0

    # Detail endpoint normalizes role_level to 2
    detail = await async_client.get(f"/api/v1/admin/users/{super_user.id}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["data"]["role_level"] == 2

    # Super admin (level=100) can promote NULL-role user to canonical tier 1 even when DB Role uses level=50
    promote = await async_client.put(
        f"/api/v1/admin/users/{null_role_learner.id}/role",
        headers=headers,
        json={"level": 1},
    )
    assert promote.status_code == 200
    assert promote.json()["data"]["new_role"] == "admin"
