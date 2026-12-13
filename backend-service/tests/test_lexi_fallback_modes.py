"""Mode-routing, cache-isolation, and retry/fallback tests for lexi_fallback (no live PG)."""

from __future__ import annotations

import uuid
from unittest.mock import patch

import httpx
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core.dependencies import get_current_user
from app.models.user import User
from app.routes import lexi_fallback


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict:
        return self._payload


@pytest.fixture(autouse=True)
def _reset_state():
    lexi_fallback.reset_lexi_fallback_state()
    yield
    lexi_fallback.reset_lexi_fallback_state()


@pytest.fixture
def fallback_app():
    app = FastAPI()
    app.include_router(lexi_fallback.router, prefix="/api/v1")

    fake_user = User(
        id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
        email="lexi-test@example.com",
        username="lexitest",
        hashed_password="not-used",
        is_active=True,
    )

    async def _override_user():
        return fake_user

    app.dependency_overrides[get_current_user] = _override_user
    return app


_ORIG_ASYNC_POST = httpx.AsyncClient.post


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("message", "extra", "expected_mode", "expected_resolved"),
    [
        ("Hôm nay tui mệt quá", {}, "smart_auto", "free_chat"),
        ("Kể chuyện cười đi", {}, "smart_auto", "free_chat"),
        ("Tui đang làm đồ án", {}, "smart_auto", "free_chat"),
        (
            "Thôi giờ nói chuyện bình thường đi",
            {"previous_mode": "tutor"},
            "smart_auto",
            "free_chat",
        ),
        ("Dịch giúp mình câu này sang tiếng Anh", {}, "smart_auto", "translator"),
        ("Sửa ngữ pháp câu này giúp mình", {}, "smart_auto", "grammar_coach"),
        ("Viết giúp email xin nghỉ phép", {}, "smart_auto", "writing_assistant"),
        ("Luyện nói tiếng Anh cùng mình nhé", {}, "smart_auto", "speaking_partner"),
        ("Nhập vai nhân viên khách sạn nhé", {}, "smart_auto", "roleplay"),
        ("Phỏng vấn thử vị trí backend", {}, "smart_auto", "interview"),
        ("Giải thích thì hiện tại hoàn thành", {}, "smart_auto", "tutor"),
        ("Hôm nay tui mệt quá", {"mode": "tutor"}, "tutor", "tutor"),
        ("Yesterday I go to school", {"mode": "free_chat"}, "free_chat", "free_chat"),
    ],
)
async def test_lexi_fallback_resolves_all_9_modes_and_returns_contract_fields(
    fallback_app,
    monkeypatch,
    message: str,
    extra: dict,
    expected_mode: str,
    expected_resolved: str,
):
    captured_bodies: list[dict] = []

    async def fake_post(self, url, *, headers=None, json=None, **kwargs):
        url_str = str(url)
        if not url_str.startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        captured_bodies.append(json)
        return _FakeResponse(
            200,
            {"candidates": [{"content": {"parts": [{"text": "Natural Lexi reply."}]}}]},
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    async with AsyncClient(
        transport=ASGITransport(app=fallback_app), base_url="http://test"
    ) as client:
        with patch.object(httpx.AsyncClient, "post", new=fake_post):
            resp = await client.post(
                "/api/v1/lexi-fallback/chat",
                json={"message": message, "learner_level": "B1", **extra},
            )

    assert resp.status_code == 200
    data = resp.json()
    assert data["mode"] == expected_mode
    assert data["resolved_mode"] == expected_resolved
    assert isinstance(data["detected_intent"], str) and data["detected_intent"]

    sys_instruction = captured_bodies[0]["systemInstruction"]["parts"][0]["text"]
    if expected_resolved == "free_chat":
        assert "do not translate their message" in sys_instruction.lower()
        assert "do not correct grammar" in sys_instruction.lower()


@pytest.mark.asyncio
async def test_lexi_fallback_cache_isolates_free_chat_and_tutor(fallback_app, monkeypatch):
    calls = 0

    async def fake_post(self, url, *, headers=None, json=None, **kwargs):
        nonlocal calls
        if not str(url).startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        calls += 1
        return _FakeResponse(
            200,
            {"candidates": [{"content": {"parts": [{"text": f"Reply #{calls}"}]}}]},
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    async with AsyncClient(
        transport=ASGITransport(app=fallback_app), base_url="http://test"
    ) as client:
        with patch.object(httpx.AsyncClient, "post", new=fake_post):
            r_free = await client.post(
                "/api/v1/lexi-fallback/chat",
                json={"message": "Hello Lexi", "mode": "free_chat"},
            )
            r_tutor = await client.post(
                "/api/v1/lexi-fallback/chat",
                json={"message": "Hello Lexi", "mode": "tutor"},
            )
            r_free_cached = await client.post(
                "/api/v1/lexi-fallback/chat",
                json={"message": "Hello Lexi", "mode": "free_chat"},
            )

    assert r_free.json()["content"] == "Reply #1"
    assert r_tutor.json()["content"] == "Reply #2"
    assert r_free_cached.json()["provider"] == "cache"
    assert r_free_cached.json()["content"] == "Reply #1"
    assert r_free_cached.json()["resolved_mode"] == "free_chat"
    assert calls == 2


@pytest.mark.asyncio
async def test_lexi_fallback_retries_groq_and_scrubs_think_tags(fallback_app, monkeypatch):
    groq_attempts = 0

    async def fake_post(self, url, *, headers=None, json=None, **kwargs):
        nonlocal groq_attempts
        url_str = str(url)
        if not url_str.startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, headers=headers, json=json, **kwargs)
        if "generativelanguage.googleapis.com" in url_str:
            return _FakeResponse(429, {"error": "rate_limit"})
        groq_attempts += 1
        assert json.get("reasoning_effort") == "none"
        if groq_attempts == 1:
            return _FakeResponse(503, {"error": "transient"})
        return _FakeResponse(
            200,
            {
                "choices": [
                    {
                        "message": {
                            "content": "<think>hidden reasoning</think>Thôi nghỉ xíu đi bạn, uống nước rồi làm tiếp nè!"
                        }
                    }
                ]
            },
        )

    monkeypatch.setattr(lexi_fallback.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")

    async with AsyncClient(
        transport=ASGITransport(app=fallback_app), base_url="http://test"
    ) as client:
        with patch.object(httpx.AsyncClient, "post", new=fake_post):
            resp = await client.post(
                "/api/v1/lexi-fallback/chat",
                json={"message": "Hôm nay tui mệt quá"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert groq_attempts == 2
    assert body["provider"] == "groq"
    assert body["resolved_mode"] == "free_chat"
    assert "<think>" not in body["content"]
    assert "Thôi nghỉ xíu" in body["content"]
