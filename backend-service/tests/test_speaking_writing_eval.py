"""Isolated tests for honest Speaking & Writing Evaluation services + endpoints."""

from __future__ import annotations

import uuid

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core.dependencies import get_current_user
from app.models.user import User
from app.routes import content_bank
from app.services.speaking_evaluation_service import evaluate_speaking_attempt
from app.services.writing_evaluation_service import evaluate_writing_submission


@pytest.fixture
async def eval_client():
    user = User(
        id=uuid.uuid4(),
        email="eval@example.com",
        username="eval_user",
        hashed_password="hashed-test-password",
        level="B1",
        is_active=True,
    )
    app = FastAPI()
    app.include_router(content_bank.router, prefix="/api/v1")

    async def _override_user():
        return user

    app.dependency_overrides[get_current_user] = _override_user
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


def test_speaking_honesty_invariant_without_acoustic_alignment():
    result = evaluate_speaking_attempt(
        prompt_en="I wake up at six thirty and make a warm cup of coffee before work.",
        transcript="I wake up at six thirty and make a warm cup of coffee before work.",
        sub_mode="read_aloud",
        cefr_level="A1",
        has_acoustic_alignment=False,
        acoustic_scores=None,
    )
    assert result["acoustic_pronunciation_available"] is False
    assert result["pronunciation_score"] is None
    assert result["assessment_mode"] == "transcript_only"
    assert result["lexical_coverage"] == 1.0
    assert result["grammar_score"] >= 85.0
    assert any("acoustic alignment" in note.lower() for note in result["evaluation_notes"])

    # Even if has_acoustic_alignment=True is sent without numeric acoustic_scores,
    # NEVER fabricate a pronunciation_score!
    guarded = evaluate_speaking_attempt(
        prompt_en="Hello world",
        transcript="Hello world",
        sub_mode="read_aloud",
        cefr_level="A1",
        has_acoustic_alignment=True,
        acoustic_scores={},
    )
    assert guarded["acoustic_pronunciation_available"] is False
    assert guarded["pronunciation_score"] is None


def test_speaking_with_real_acoustic_scores_and_grammar_detection():
    res = evaluate_speaking_attempt(
        prompt_en="Tell me about your morning routine.",
        transcript="Yesterday he go to an university and I goes to a apple shop.",
        sub_mode="answer_questions",
        cefr_level="A2",
        has_acoustic_alignment=True,
        acoustic_scores={"overall_score": 81.5},
    )
    assert res["acoustic_pronunciation_available"] is True
    assert res["pronunciation_score"] == 81.5
    assert res["assessment_mode"] == "acoustic_and_text"
    issues = {s["issue"] for s in res["grammar_suggestions"]}
    assert "subject_verb_agreement" in issues or "tense_consistency" in issues
    assert "article_usage" in issues
    assert len(res["alternative_expressions"]) >= 2

    # Valid articles ("a university", "an apple") must NOT emit false article errors
    clean = evaluate_speaking_attempt(
        prompt_en="Describe a campus visit.",
        transcript="She studies at a university and carries an apple in her bag.",
        sub_mode="answer_questions",
        cefr_level="A2",
    )
    assert not any(s["issue"] == "article_usage" for s in clean["grammar_suggestions"])


def test_speaking_empty_transcript_returns_zero_content_and_null_pronunciation():
    res = evaluate_speaking_attempt(
        prompt_en="Good morning everyone.",
        transcript="   ",
        sub_mode="repeat_after_audio",
        cefr_level="A1",
    )
    assert res["word_count"] == 0
    assert res["content_score"] == 0.0
    assert res["pronunciation_score"] is None
    assert res["acoustic_pronunciation_available"] is False
    assert res["passed"] is False


def test_writing_evaluation_word_count_checklist_and_mechanics():
    draft = (
        "Hi Minh, yesterday i go to a apple market and recieved a email for our meeting "
        "We should move it to tomorrow at 7:30 PM because my family has dinner tonight. "
        "Best, Lan"
    )
    res = evaluate_writing_submission(
        prompt_en="Write an email rescheduling your study call to tomorrow at 7:30 PM.",
        response_text=draft,
        writing_type="email",
        cefr_level="A2",
        min_words=25,
        max_words=90,
        checklist=[
            "Friendly greeting",
            "Reason why you cannot join tonight",
            "New time proposal (tomorrow at 7:30 PM)",
            "Polite closing",
        ],
    )
    assert res["word_count_status"] == "within_range"
    assert res["checklist_coverage"] == 1.0
    categories = {c["category"] for c in res["corrections"]}
    assert "capitalization" in categories
    assert "spelling" in categories
    assert "article_usage" in categories
    assert "I" in res["upgraded_sample"]
    assert "received" in res["upgraded_sample"]


@pytest.mark.asyncio
async def test_speaking_and_writing_http_endpoints(eval_client: AsyncClient):
    spk_res = await eval_client.post(
        "/api/v1/content-bank/speaking/evaluate",
        json={
            "prompt_en": "Debate whether AI tutors should assist daily homework.",
            "transcript": "While AI tutors expand daily speaking practice, human teachers remain irreplaceable for empathy.",
            "sub_mode": "debate",
            "cefr_level": "C1",
            "has_acoustic_alignment": False,
        },
    )
    assert spk_res.status_code == 200
    spk = spk_res.json()
    assert spk["acoustic_pronunciation_available"] is False
    assert spk["pronunciation_score"] is None
    assert spk["content_score"] >= 70.0
    assert spk["naturalness_score"] >= 70.0

    wrt_res = await eval_client.post(
        "/api/v1/content-bank/writing/evaluate",
        json={
            "prompt_en": "Write a short message.",
            "response_text": "Too short.",
            "writing_type": "email",
            "cefr_level": "B1",
            "min_words": 35,
            "max_words": 120,
        },
    )
    assert wrt_res.status_code == 200
    wrt = wrt_res.json()
    assert wrt["word_count_status"] == "too_short"
    assert wrt["upgraded_sample"]
