"""
Tests for Health Check API Routes

Covers:
- GET /health  — returns 200 with status, message, version
- GET /ping    — returns 200 with pong message

Neither endpoint requires authentication or database access.
Note: health_router is mounted at root (no /api/v1 prefix).
"""

import pytest
from httpx import AsyncClient, ASGITransport


# ---------------------------------------------------------------------------
# Fixture: plain async client — no auth, no DB override needed
# ---------------------------------------------------------------------------

@pytest.fixture
async def client():
    """Async HTTP client wired directly to the FastAPI app."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ===========================================================================
# GET /health
# ===========================================================================

class TestHealthEndpoint:

    async def test_health_returns_200(self, client):
        """Health endpoint is reachable and returns 200 OK."""
        response = await client.get("/health")
        assert response.status_code == 200

    async def test_health_response_is_json(self, client):
        """Health endpoint returns valid JSON."""
        response = await client.get("/health")
        data = response.json()
        assert isinstance(data, dict)

    async def test_health_has_status_field(self, client):
        """Response includes a 'status' key."""
        response = await client.get("/health")
        assert "status" in response.json()

    async def test_health_status_is_healthy(self, client):
        """Status value is 'healthy'."""
        response = await client.get("/health")
        assert response.json()["status"] == "healthy"

    async def test_health_has_version_field(self, client):
        """Response includes a 'version' key."""
        response = await client.get("/health")
        assert "version" in response.json()

    async def test_health_has_message_field(self, client):
        """Response includes a human-readable 'message' key."""
        response = await client.get("/health")
        assert "message" in response.json()


# ===========================================================================
# GET /ping
# ===========================================================================

class TestPingEndpoint:

    async def test_ping_returns_200(self, client):
        """Ping endpoint is reachable and returns 200 OK."""
        response = await client.get("/ping")
        assert response.status_code == 200

    async def test_ping_response_is_json(self, client):
        """Ping endpoint returns valid JSON."""
        response = await client.get("/ping")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)

    async def test_ping_has_message_field(self, client):
        """Ping response contains a 'message' key."""
        response = await client.get("/ping")
        assert "message" in response.json()

    async def test_ping_message_is_pong(self, client):
        """Ping 'message' value is 'pong'."""
        response = await client.get("/ping")
        assert response.json()["message"] == "pong"

    async def test_ping_content_type_is_json(self, client):
        """Content-Type header is application/json."""
        response = await client.get("/ping")
        assert "application/json" in response.headers.get("content-type", "")


class TestAdminServicesHealth:
    """Tests for admin monitoring AI health URL normalization and /admin/monitoring/services."""

    def test_build_ai_health_url_strips_api_v1_suffix(self):
        from app.routes.monitoring import _build_ai_health_url

        assert _build_ai_health_url("http://127.0.0.1:8001/api/v1") == "http://127.0.0.1:8001/health"
        assert _build_ai_health_url("http://127.0.0.1:8001/api/v1/") == "http://127.0.0.1:8001/health"
        assert _build_ai_health_url("http://ai-service:8001") == "http://ai-service:8001/health"

    async def test_services_health_checks_normalized_ai_root_health(self):
        from unittest.mock import AsyncMock, MagicMock, patch
        from app.main import app
        from app.core.database import get_db
        from app.core.dependencies import get_current_admin

        mock_db = MagicMock()
        mock_db.execute = AsyncMock(return_value=MagicMock())
        mock_admin = MagicMock()
        mock_admin.id = "00000000-0000-0000-0000-000000000001"
        mock_admin.is_admin = True

        async def override_db():
            yield mock_db

        async def override_admin():
            return mock_admin

        mock_redis = MagicMock()
        mock_redis.ping = AsyncMock(return_value=True)

        called_urls: list[str] = []

        class _FakeClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, url: str):
                called_urls.append(url)
                resp = MagicMock()
                resp.status_code = 200
                return resp

        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[get_current_admin] = override_admin
        try:
            with patch("app.core.redis.RedisClient.get_instance", new=AsyncMock(return_value=mock_redis)), patch(
                "app.core.config.settings.AI_SERVICE_URL", "http://127.0.0.1:8001/api/v1"
            ), patch("httpx.AsyncClient", _FakeClient):
                transport = ASGITransport(app=app)
                async with AsyncClient(transport=transport, base_url="http://test") as c:
                    response = await c.get("/api/v1/admin/monitoring/services")
        finally:
            app.dependency_overrides.clear()

        assert response.status_code == 200
        data = response.json()
        assert data["postgres"] == "healthy"
        assert data["redis"] == "healthy"
        assert data["ai_service"] == "healthy"
        assert called_urls == ["http://127.0.0.1:8001/health"]
