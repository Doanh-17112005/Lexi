"""Tests for Weekly AI Recap aggregation and 5-question Quick Quiz endpoints."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.models.games import XPTransaction
from app.models.mistake import MistakeNotebookEntry
from app.models.proficiency import (
    SkillType,
    UserProficiencyProfile,
    UserSkillScore,
)
from app.models.progress import DailyActivity, Streak
from app.services.weekly_recap_service import ERROR_TAXONOMY


@pytest.mark.asyncio
async def test_weekly_recap_requires_auth(async_client):
    assert (await async_client.get("/api/v1/progress/weekly-recap")).status_code in {401, 403}
    assert (
        await async_client.post(
            "/api/v1/progress/weekly-recap/quick-quiz",
            json={"error_keys": ["verb_tense"]},
        )
    ).status_code in {401, 403}
    assert (
        await async_client.post(
            "/api/v1/progress/weekly-recap/quick-quiz/submit",
            json={"quiz_session_id": "missing", "answers": []},
        )
    ).status_code in {401, 403}


@pytest.mark.asyncio
async def test_weekly_recap_new_user_zero_data_returns_honest_empty_state(
    async_client,
    auth_headers,
):
    resp = await async_client.get("/api/v1/progress/weekly-recap", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["has_enough_data"] is False
    assert len(data["skills"]) == 6
    assert all(s["delta"] == 0.0 for s in data["skills"])
    assert data["top_errors"] == []
    assert data["empty_errors_message_vi"] != ""
    assert data["weekly_stats"]["weekly_xp"] == 0


@pytest.mark.asyncio
async def test_weekly_recap_aggregates_radar_deltas_top3_errors_and_stats(
    async_client,
    auth_headers,
    db_session,
    test_user,
):
    now = datetime.now(UTC)
    profile = UserProficiencyProfile(user_id=test_user.id, assessed_level="B1", overall_score=64.0)
    db_session.add(profile)
    await db_session.flush()

    db_session.add_all(
        [
            UserSkillScore(profile_id=profile.id, skill=SkillType.GRAMMAR, score=78.0, score_7d_ago=62.0),
            UserSkillScore(profile_id=profile.id, skill=SkillType.WRITING, score=71.0, score_7d_ago=66.0),
            UserSkillScore(profile_id=profile.id, skill=SkillType.VOCABULARY, score=68.0, score_7d_ago=68.0),
        ]
    )

    db_session.add_all(
        [
            MistakeNotebookEntry(
                user_id=test_user.id,
                client_id="m_tense_1",
                source_type="game_grammar_quiz",
                source_id="g1",
                question="She ___ yesterday.",
                question_hash="h_tense_1",
                selected_answer="go",
                correct_answer="went",
                explanation="Quá khứ đơn với yesterday.",
                skill="grammar",
                status="open",
                attempt_count=4,
                extra_data={"error_key": "verb_tense"},
                created_at=now - timedelta(days=1),
                last_seen_at=now - timedelta(days=1),
            ),
            MistakeNotebookEntry(
                user_id=test_user.id,
                client_id="m_vietlish_1",
                source_type="writing_diff",
                source_id="w1",
                question="Nâng cấp câu (Vietlish): 'very like'",
                question_hash="h_vietlish_1",
                selected_answer="very like",
                correct_answer="really enjoy",
                explanation="Tránh dùng 'very like'.",
                skill="writing",
                status="open",
                attempt_count=3,
                extra_data={"diff_category": "vietlish"},
                created_at=now - timedelta(days=2),
                last_seen_at=now - timedelta(days=2),
            ),
            MistakeNotebookEntry(
                user_id=test_user.id,
                client_id="m_prep_1",
                source_type="lesson",
                source_id="l1",
                question="Meetup is ___ Monday.",
                question_hash="h_prep_1",
                selected_answer="in",
                correct_answer="on",
                explanation="Giới từ đi với ngày trong tuần là on.",
                skill="grammar",
                status="open",
                attempt_count=2,
                extra_data={"error_key": "prepositions"},
                created_at=now - timedelta(days=2),
                last_seen_at=now - timedelta(days=2),
            ),
            MistakeNotebookEntry(
                user_id=test_user.id,
                client_id="m_sva_old",
                source_type="lesson",
                source_id="l0",
                question="People ___ ready.",
                question_hash="h_sva_old",
                selected_answer="is",
                correct_answer="are",
                explanation="People số nhiều.",
                skill="grammar",
                status="open",
                attempt_count=1,
                extra_data={"error_key": "subject_verb_agreement"},
                created_at=now - timedelta(days=20),
                last_seen_at=now - timedelta(days=20),
            ),
        ]
    )

    db_session.add(
        XPTransaction(
            user_id=test_user.id,
            amount=145,
            base_amount=120,
            multiplier=1.2,
            source="game",
            source_id="weekly_test_xp_1",
            created_at=now - timedelta(days=1),
        )
    )
    db_session.add(
        DailyActivity(
            user_id=test_user.id,
            activity_date=now.date(),
            xp_earned=50,
            lessons_completed=1,
            study_time_minutes=15,
        )
    )
    db_session.add(
        Streak(
            user_id=test_user.id,
            current_streak=5,
            longest_streak=5,
            last_activity_date=now.date(),
            total_days_active=5,
        )
    )
    await db_session.commit()

    resp = await async_client.get("/api/v1/progress/weekly-recap", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]

    assert data["has_enough_data"] is True
    best = data["most_improved_skill"]
    assert best["skill"] == "grammar"
    assert best["delta"] == 16.0
    assert best["previous_score"] == 62.0
    assert best["current_score"] == 78.0

    top = data["top_errors"]
    assert len(top) == 3
    assert [e["error_key"] for e in top] == [
        "verb_tense",
        "vietlish_collocation",
        "prepositions",
    ]
    assert top[0]["count"] == 4
    assert data["weekly_stats"]["weekly_xp"] == 145
    assert data["weekly_stats"]["streak_days"] == 5
    assert data["weekly_stats"]["active_days"] == 1


@pytest.mark.asyncio
async def test_weekly_recap_quick_quiz_5_questions_no_leak_and_idempotent_submit(
    async_client,
    auth_headers,
    db_session,
    test_user,
):
    now = datetime.now(UTC)
    mistake = MistakeNotebookEntry(
        user_id=test_user.id,
        client_id="m_quick_quiz_1",
        source_type="game",
        source_id="g1",
        question="She ___ yesterday.",
        question_hash="h_qq_1",
        selected_answer="go",
        correct_answer="went",
        explanation="Dùng quá khứ đơn với yesterday.",
        skill="grammar",
        status="open",
        attempt_count=2,
        extra_data={"error_key": "verb_tense"},
        created_at=now,
        last_seen_at=now,
    )
    db_session.add(mistake)
    await db_session.commit()

    start_resp = await async_client.post(
        "/api/v1/progress/weekly-recap/quick-quiz",
        headers=auth_headers,
        json={
            "error_keys": ["verb_tense", "prepositions", "vietlish_collocation"],
            "mistake_ids": ["m_quick_quiz_1"],
        },
    )
    assert start_resp.status_code == 200
    quiz = start_resp.json()["data"]
    assert quiz["total_questions"] == 5
    assert len(quiz["questions"]) == 5

    # Verify no pre-submit answer key leak
    for q in quiz["questions"]:
        assert "correct_answer" not in q
        assert "explanation_vi" not in q

    # Lookup exact correct answers from ERROR_TAXONOMY by matching prompt
    prompt_to_answer: dict[str, str] = {}
    for tax in ERROR_TAXONOMY.values():
        for q in tax["questions"]:
            prompt_to_answer[q["prompt"]] = q["correct_answer"]

    answers = [
        {
            "question_id": q["question_id"],
            "answer": prompt_to_answer[q["prompt"]],
        }
        for q in quiz["questions"]
    ]

    submit_1 = await async_client.post(
        "/api/v1/progress/weekly-recap/quick-quiz/submit",
        headers=auth_headers,
        json={
            "quiz_session_id": quiz["quiz_session_id"],
            "answers": answers,
            "duration_seconds": 45,
        },
    )
    assert submit_1.status_code == 200
    res_1 = submit_1.json()["data"]
    assert res_1["correct_count"] == 5
    assert res_1["score_percent"] == 100.0
    assert res_1["xp_awarded"] > 0
    assert res_1["already_completed"] is False
    assert res_1["resolved_mistake_count"] >= 1
    assert all(item["explanation_vi"] for item in res_1["results"])

    # Verify mistake entry priority lowered & status marked reviewed
    refreshed = (
        await db_session.execute(
            select(MistakeNotebookEntry).where(
                MistakeNotebookEntry.client_id == "m_quick_quiz_1"
            )
        )
    ).scalar_one()
    assert refreshed.status == "reviewed"
    assert refreshed.extra_data["priority"] == "low"

    # Re-submit same quiz_session_id -> must NOT double-award XP
    submit_2 = await async_client.post(
        "/api/v1/progress/weekly-recap/quick-quiz/submit",
        headers=auth_headers,
        json={
            "quiz_session_id": quiz["quiz_session_id"],
            "answers": answers,
            "duration_seconds": 45,
        },
    )
    assert submit_2.status_code == 200
    res_2 = submit_2.json()["data"]
    assert res_2["xp_awarded"] == 0
    assert res_2["already_completed"] is True

    # Start a second distinct quiz session after mistake is already "reviewed"
    # -> already-reviewed mistake must NOT be double-counted in lowered_priority_count.
    start_resp_2 = await async_client.post(
        "/api/v1/progress/weekly-recap/quick-quiz",
        headers=auth_headers,
        json={
            "error_keys": ["verb_tense", "prepositions", "vietlish_collocation"],
            "mistake_ids": ["m_quick_quiz_1"],
        },
    )
    assert start_resp_2.status_code == 200
    quiz_2 = start_resp_2.json()["data"]
    answers_2 = [
        {
            "question_id": q["question_id"],
            "answer": prompt_to_answer[q["prompt"]],
        }
        for q in quiz_2["questions"]
    ]
    submit_3 = await async_client.post(
        "/api/v1/progress/weekly-recap/quick-quiz/submit",
        headers=auth_headers,
        json={
            "quiz_session_id": quiz_2["quiz_session_id"],
            "answers": answers_2,
            "duration_seconds": 35,
        },
    )
    assert submit_3.status_code == 200
    res_3 = submit_3.json()["data"]
    assert res_3["lowered_priority_count"] == 0
    assert res_3["resolved_mistake_count"] == 0
