"""Reliability, security, circuit breaker, Groq fallback & privacy-cache tests for lexi_fallback."""

from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from app.routes import lexi_fallback


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict:
        return self._payload


@pytest.fixture(autouse=True)
def _clean_fallback_state():
    lexi_fallback.reset_lexi_fallback_state()
    yield
    lexi_fallback.reset_lexi_fallback_state()


_ORIG_ASYNC_POST = httpx.AsyncClient.post


@pytest.mark.asyncio
async def test_lexi_fallback_sends_gemini_key_in_header_not_url_and_scrubs_secrets(
    async_client,
    auth_headers,
    monkeypatch,
):
    captured_requests: list[tuple[str, dict]] = []

    async def fake_post(self, url, *, headers=None, json=None, **kwargs):
        url_str = str(url)
        if not url_str.startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        captured_requests.append((url_str, dict(headers or {})))
        return _FakeResponse(
            200,
            {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {"text": "Hello! Avoid leaking AIzaSyD1234567890123456789012345 in chat."}
                            ]
                        }
                    }
                ]
            },
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-secret-gemini-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with patch.object(httpx.AsyncClient, "post", new=fake_post):
        resp = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Explain 'hello'", "learner_level": "A1"},
            headers=auth_headers,
        )

    assert resp.status_code == 200
    body = resp.json()
    assert "[redacted]" in body["content"]
    assert "AIzaSyD" not in body["content"]
    assert len(captured_requests) == 1
    req_url, req_headers = captured_requests[0]
    assert "?key=" not in req_url
    assert "test-secret-gemini-key" not in req_url
    assert req_headers.get("x-goog-api-key") == "test-secret-gemini-key"


@pytest.mark.asyncio
async def test_lexi_fallback_circuit_breaker_and_groq_fallback(
    async_client,
    auth_headers,
    monkeypatch,
):
    call_urls: list[str] = []

    async def failing_gemini_succeeding_groq(self, url, *, headers=None, json=None, **kwargs):
        url_str = str(url)
        if not url_str.startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        call_urls.append(url_str)
        if "generativelanguage.googleapis.com" in url_str:
            return _FakeResponse(429, {"error": "quota exceeded"})
        assert headers and headers.get("Authorization") == "Bearer test-groq-key"
        return _FakeResponse(
            200,
            {"choices": [{"message": {"content": "Groq backup explanation ready."}}]},
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")

    with patch.object(httpx.AsyncClient, "post", new=failing_gemini_succeeding_groq):
        resp = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Why use past simple?", "learner_level": "A2"},
            headers=auth_headers,
        )

    assert resp.status_code == 200
    assert resp.json()["provider"] == "groq"
    assert resp.json()["content"] == "Groq backup explanation ready."
    assert lexi_fallback._gemini_breaker.consecutive_failures >= 1

    # Trip breaker without Groq -> fast-open 503 with zero further Gemini HTTP calls
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    lexi_fallback._gemini_breaker.consecutive_failures = lexi_fallback._CIRCUIT_FAILURE_THRESHOLD
    lexi_fallback._gemini_breaker.opened_until = 9e15
    pre_count = len(call_urls)
    with patch.object(httpx.AsyncClient, "post", new=failing_gemini_succeeding_groq):
        blocked = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Breaker check", "learner_level": "B1", "history": [{"role": "user", "content": "hi"}]},
            headers=auth_headers,
        )
    assert blocked.status_code == 503
    assert len(call_urls) == pre_count


@pytest.mark.asyncio
async def test_lexi_fallback_cache_only_applies_to_stateless_queries_and_rate_limits(
    async_client,
    auth_headers,
    monkeypatch,
):
    hits = 0

    async def fake_post(self, url, *, headers=None, json=None, **kwargs):
        nonlocal hits
        if not str(url).startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        hits += 1
        return _FakeResponse(
            200,
            {"candidates": [{"content": {"parts": [{"text": f"Reply #{hits}"}]}}]},
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with patch.object(httpx.AsyncClient, "post", new=fake_post):
        r1 = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Define apple", "learner_level": "A1"},
            headers=auth_headers,
        )
        r2 = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Define apple", "learner_level": "A1"},
            headers=auth_headers,
        )
        # Personal history turns must never hit shared stateless cache
        r3 = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={
                "message": "Define apple",
                "learner_level": "A1",
                "history": [{"role": "user", "content": "My name is Minh"}],
            },
            headers=auth_headers,
        )

    assert r1.status_code == 200 and r1.json()["provider"] == "gemini"
    assert r2.status_code == 200 and r2.json()["provider"] == "cache"
    assert r3.status_code == 200 and r3.json()["provider"] == "gemini"
    assert hits == 2

    # Rate limit enforcement
    monkeypatch.setattr(lexi_fallback, "_RATE_LIMIT_MAX_REQUESTS", 3)
    with patch.object(httpx.AsyncClient, "post", new=fake_post):
        r4 = await async_client.post(
            "/api/v1/lexi-fallback/chat",
            json={"message": "Limit test", "learner_level": "A1"},
            headers=auth_headers,
        )
    assert r4.status_code == 429
