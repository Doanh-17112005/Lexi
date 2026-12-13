"""Tests for the admin AI proxy routes.

Guards against regressing the fix for the leaked client-side AI admin key:
these routes must stay behind JWT+role auth, and must inject the
X-Admin-Key server-side rather than accept one from the caller.
"""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
import uuid

from fastapi.routing import APIRoute
from httpx import ASGITransport, AsyncClient
import pytest

from app.core.dependencies import get_current_admin, get_current_super_admin, get_current_user
from app.main import app
from app.routes import admin_ai_proxy

router = admin_ai_proxy.router


def _dependency_calls(route: APIRoute) -> set:
    calls = set()
    pending = list(route.dependant.dependencies)
    while pending:
        dep = pending.pop()
        if dep.call is not None:
            calls.add(dep.call)
        pending.extend(dep.dependencies)
    return calls


def test_topics_routes_require_admin():
    topics_routes = [r for r in router.routes if isinstance(r, APIRoute) and r.path.endswith("/topics")]
    assert topics_routes, "No /topics routes found — router might not be wired"
    for route in topics_routes:
        assert get_current_admin in _dependency_calls(route), (
            f"{route.path} is missing get_current_admin dependency"
        )


def test_config_routes_require_super_admin():
    config_routes = [r for r in router.routes if isinstance(r, APIRoute) and r.path.endswith("/config")]
    assert config_routes, "No /config routes found — router might not be wired"
    for route in config_routes:
        assert get_current_super_admin in _dependency_calls(route), (
            f"{route.path} is missing get_current_super_admin dependency"
        )


@pytest.mark.asyncio
async def test_forward_injects_admin_key_server_side(monkeypatch):
    monkeypatch.setenv("AI_ADMIN_API_KEY", "server-secret")

    response = MagicMock()
    response.status_code = 200
    response.json.return_value = {"success": True, "data": {"topics": [], "total": 0}}

    http = AsyncMock()
    http.request = AsyncMock(return_value=response)

    with patch("app.routes.admin_ai_proxy.httpx.AsyncClient") as client_cls:
        client_cls.return_value.__aenter__ = AsyncMock(return_value=http)
        client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        result = await admin_ai_proxy._forward("GET", "/topics", params={"limit": 200})

    assert result["data"]["total"] == 0
    http.request.assert_awaited_once()
    assert http.request.call_args.kwargs["headers"] == {"X-Admin-Key": "server-secret"}
    # The caller never gets to supply/override this header.
    assert "headers" not in http.request.call_args.args


def test_monitoring_dashboard_requires_super_admin():
    mon_routes = [
        r for r in router.routes if isinstance(r, APIRoute) and r.path.endswith("/monitoring/dashboard")
    ]
    assert mon_routes, "No /monitoring/dashboard route found"
    for route in mon_routes:
        deps = _dependency_calls(route)
        assert get_current_super_admin in deps, (
            f"{route.path} must require get_current_super_admin"
        )
        assert get_current_admin not in deps


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("role_level", "expected_status"),
    [
        (0, 403),  # ordinary learner
        (1, 403),  # regular admin
        (2, 200),  # super_admin
    ],
)
async def test_monitoring_dashboard_rbac_enforced(monkeypatch, role_level, expected_status):
    monkeypatch.setenv("AI_ADMIN_API_KEY", "server-secret")
    fake_user = SimpleNamespace(
        id=uuid.uuid4(),
        email="tester@example.com",
        username="tester",
        is_active=True,
        role_level=role_level,
    )

    async def _fake_user():
        return fake_user

    response = MagicMock()
    response.status_code = 200
    response.json.return_value = {"telemetry": {}, "system": {"cpu_percent": 12.5}}
    http = AsyncMock()
    http.request = AsyncMock(return_value=response)

    app.dependency_overrides[get_current_user] = _fake_user
    try:
        with patch("app.routes.admin_ai_proxy.httpx.AsyncClient") as client_cls:
            client_cls.return_value.__aenter__ = AsyncMock(return_value=http)
            client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                res = await client.get("/api/v1/admin/ai-proxy/monitoring/dashboard")
    finally:
        app.dependency_overrides.clear()

    assert res.status_code == expected_status
    if expected_status == 200:
        assert res.json()["system"]["cpu_percent"] == 12.5
        assert http.request.call_args.kwargs["headers"] == {"X-Admin-Key": "server-secret"}
    else:
        http.request.assert_not_awaited()


@pytest.mark.asyncio
async def test_monitoring_dashboard_unauthenticated_returns_401():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/v1/admin/ai-proxy/monitoring/dashboard")
    assert res.status_code in (401, 403)


@pytest.mark.asyncio
async def test_forward_fails_closed_when_key_not_configured(monkeypatch):
    monkeypatch.delenv("AI_ADMIN_API_KEY", raising=False)

    with pytest.raises(Exception) as exc_info:
        await admin_ai_proxy._forward("GET", "/config")

    assert getattr(exc_info.value, "status_code", None) == 503
