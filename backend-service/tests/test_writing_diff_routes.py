"""Tests for Backend Writing Diff proxy and Mistake Notebook persistence."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import select

from app.models.mistake import MistakeNotebookEntry


@pytest.mark.asyncio
async def test_writing_diff_requires_auth(async_client):
    resp = await async_client.post(
        "/api/v1/writing/diff-review",
        json={"text": "I very like reading books."},
    )
    assert resp.status_code in {401, 403}


@pytest.mark.asyncio
async def test_writing_diff_proxy_uses_ai_service_when_available(
    async_client,
    auth_headers,
    monkeypatch: pytest.MonkeyPatch,
):
    mock_ai = AsyncMock(
        return_value={
            "original_text": "I very like English.",
            "upgraded_text": "I thoroughly enjoy learning English.",
            "target_level": "C1",
            "diffs": [
                {
                    "original_segment": "very like",
                    "upgraded_segment": "thoroughly enjoy",
                    "category": "vietlish",
                    "explanation_vi": "Thay 'very like' bằng 'thoroughly enjoy' để chuẩn C1.",
                }
            ],
            "source": "gemini",
        }
    )
    monkeypatch.setattr("app.routes.writing_diff.review_writing_diff", mock_ai)

    resp = await async_client.post(
        "/api/v1/writing/diff-review",
        headers=auth_headers,
        json={"text": "I very like English.", "target_level": "C1"},
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["source"] == "gemini"
    assert body["target_level"] == "C1"
    assert body["diffs"][0]["category"] == "vietlish"
    mock_ai.assert_awaited_once()


@pytest.mark.asyncio
async def test_writing_diff_proxy_falls_back_when_ai_service_down(
    async_client,
    auth_headers,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        "app.routes.writing_diff.review_writing_diff",
        AsyncMock(return_value=None),
    )

    resp = await async_client.post(
        "/api/v1/writing/diff-review",
        headers=auth_headers,
        json={
            "text": "People is very important for us. We discuss about this.",
            "target_level": "B2",
        },
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["source"] == "backend_fallback"
    assert "People are" in body["upgraded_text"]
    assert "crucial" in body["upgraded_text"]
    assert "discuss this" in body["upgraded_text"]
    assert len(body["diffs"]) >= 3


@pytest.mark.asyncio
async def test_save_writing_diff_to_mistake_notebook_and_deduplicate(
    async_client,
    auth_headers,
    db_session,
    test_user,
):
    payload = {
        "original_segment": "very like",
        "upgraded_segment": "really enjoy",
        "category": "vietlish",
        "explanation_vi": "Không dùng 'very' trực tiếp trước 'like'.",
        "source_title": "Writing Studio • Daily Routine",
        "source_id": "item_writing_01",
        "target_level": "B2",
    }

    first = await async_client.post(
        "/api/v1/writing/diff-review/save-mistake",
        headers=auth_headers,
        json=payload,
    )
    assert first.status_code == 201
    data1 = first.json()["data"]
    assert data1["source_type"] == "writing_diff"
    assert data1["skill"] == "writing"
    assert data1["selected_answer"] == "very like"
    assert data1["correct_answer"] == "really enjoy"
    assert data1["attempt_count"] == 1
    assert data1["metadata"]["error_key"] == "vietlish_collocation"

    second = await async_client.post(
        "/api/v1/writing/diff-review/save-mistake",
        headers=auth_headers,
        json=payload,
    )
    assert second.status_code == 201
    data2 = second.json()["data"]
    assert data2["id"] == data1["id"]
    assert data2["attempt_count"] == 2

    rows = (
        await db_session.execute(
            select(MistakeNotebookEntry).where(
                MistakeNotebookEntry.user_id == test_user.id,
                MistakeNotebookEntry.source_type == "writing_diff",
            )
        )
    ).scalars().all()
    assert len(rows) == 1


@pytest.mark.asyncio
async def test_writing_diff_fallback_preserves_paragraphs_and_save_single_attempt(
    async_client,
    auth_headers,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        "app.routes.writing_diff.review_writing_diff",
        AsyncMock(return_value=None),
    )

    essay = (
        "People is facing busy schedules nowadays.\n\n"
        "In my opinion, I very like reading books to relax."
    )
    resp = await async_client.post(
        "/api/v1/writing/diff-review",
        headers=auth_headers,
        json={"text": essay, "target_level": "B2"},
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert "\n\n" in body["original_text"]
    assert "\n\n" in body["upgraded_text"]
    assert "People are" in body["upgraded_text"]
    assert "really enjoy" in body["upgraded_text"]

    save_resp = await async_client.post(
        "/api/v1/writing/diff-review/save-mistake",
        headers=auth_headers,
        json={
            "original_segment": "People is",
            "upgraded_segment": "People are",
            "category": "grammar",
            "explanation_vi": "Danh từ tập hợp 'People' luôn đi với động từ số nhiều 'are'.",
            "source_title": "Writing Studio • Paragraph Test",
            "source_id": "item_para_1",
            "target_level": "B2",
        },
    )
    assert save_resp.status_code == 201
    saved = save_resp.json()["data"]
    assert saved["attempt_count"] == 1
    assert saved["metadata"]["error_key"] == "subject_verb_agreement"
