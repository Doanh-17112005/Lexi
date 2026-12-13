"""Integration tests for Phase 3 Six-Skill Learning System & publication gating."""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.course import Course, Lesson, Unit
from app.models.user import User
from scripts.seed_six_skill_courses import upsert_six_skill_courses


async def _create_learner_headers(db_session: AsyncSession) -> dict[str, str]:
    suffix = uuid.uuid4().hex[:8]
    user = User(
        id=uuid.uuid4(),
        email=f"sixskill_{suffix}@example.com",
        username=f"sixskill_{suffix}",
        hashed_password="hashed_pw_dummy_value",
        display_name="Six Skill Tester",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    token = create_access_token(data={"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_six_skill_draft_lessons_stay_hidden_until_approved(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    headers = await _create_learner_headers(db_session)

    # Seed strictly as NEEDS_REVIEW / DRAFT (approve_test_fixtures=False)
    stats = await upsert_six_skill_courses(db_session, approve_test_fixtures=False)
    await db_session.commit()
    assert stats["total_six_skill_lessons"] == 42  # 6 CEFR levels x (6 skills + 1 checkpoint quiz)

    a1_unit = await db_session.scalar(
        select(Unit).where(Unit.title == "Unit 3: A1 Six-Skill Practice")
    )
    assert a1_unit is not None

    draft_lessons = (
        await db_session.execute(
            select(Lesson)
            .where(Lesson.unit_id == a1_unit.id)
            .order_by(Lesson.order_index.asc())
        )
    ).scalars().all()
    assert len(draft_lessons) == 7

    # Draft/unapproved content must return explicit 403 unavailable rather than leaking fake production content
    for lesson in draft_lessons:
        resp = await async_client.get(f"/api/v1/learning/lessons/{lesson.id}/content", headers=headers)
        assert resp.status_code == 403


@pytest.mark.asyncio
async def test_six_skill_a1_and_a2_full_learning_flow_with_rich_explanations(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    headers = await _create_learner_headers(db_session)

    # Approve inside isolated *_test DB session to test all 6 skills + checkpoint quiz
    await upsert_six_skill_courses(db_session, approve_test_fixtures=True)
    await db_session.commit()

    # Check A1 & A2 courses and all 6 skills
    for level in ("A1", "A2"):
        unit = await db_session.scalar(
            select(Unit).where(Unit.title == f"Unit 3: {level} Six-Skill Practice")
        )
        assert unit is not None
        lessons = (
            await db_session.execute(
                select(Lesson).where(Lesson.unit_id == unit.id).order_by(Lesson.order_index.asc())
            )
        ).scalars().all()
        assert len(lessons) == 7
        skills_seen = [lesson.skill for lesson in lessons[:6]]
        assert skills_seen == ["vocabulary", "grammar", "listening", "reading", "writing", "speaking"]
        assert lessons[6].lesson_type == "quiz"

        if level == "A1":
            # Verify Unit 3 six-skill roadmap progression: complete earlier units' lessons first so real unlock policy admits Unit 3
            course = await db_session.scalar(select(Course).where(Course.id == unit.course_id))
            assert course is not None
            roadmap_resp = await async_client.get(
                f"/api/v1/learning/courses/{course.id}/roadmap",
                headers=headers,
            )
            assert roadmap_resp.status_code == 200
            for rm_unit in roadmap_resp.json()["data"]["units"]:
                if rm_unit["unit_id"] == str(unit.id):
                    break
                for prev_lesson in rm_unit["lessons"]:
                    if prev_lesson.get("is_completed"):
                        continue
                    prev_db = await db_session.scalar(
                        select(Lesson).where(Lesson.id == uuid.UUID(prev_lesson["lesson_id"]))
                    )
                    assert prev_db is not None
                    s_resp = await async_client.post(
                        f"/api/v1/learning/lessons/{prev_db.id}/start",
                        headers=headers,
                    )
                    assert s_resp.status_code == 200
                    a_id = s_resp.json()["data"]["attempt_id"]
                    for raw_ex in (prev_db.content or {}).get("exercises", []):
                        await async_client.post(
                            f"/api/v1/learning/attempts/{a_id}/answer",
                            json={
                                "question_id": raw_ex["id"],
                                "question_type": raw_ex.get("type", "multiple_choice"),
                                "user_answer": raw_ex.get("correct_answer", ""),
                                "time_spent_ms": 800,
                            },
                            headers=headers,
                        )
                    c_resp = await async_client.post(
                        f"/api/v1/learning/attempts/{a_id}/complete",
                        headers=headers,
                    )
                    assert c_resp.status_code == 200

            # Now play through all 6 skills + checkpoint quiz without answer leaks
            for lesson in lessons:
                content_resp = await async_client.get(
                    f"/api/v1/learning/lessons/{lesson.id}/content",
                    headers=headers,
                )
                assert content_resp.status_code == 200
                data = content_resp.json()["data"]
                assert data["outcome"]
                assert len(data["exercises"]) >= 2
                for ex in data["exercises"]:
                    assert ex["correct_answer"] is None
                    assert ex["explanation"] is None
                    if ex["options"]:
                        assert all(opt.get("is_correct") is None for opt in ex["options"])

                start_resp = await async_client.post(
                    f"/api/v1/learning/lessons/{lesson.id}/start",
                    headers=headers,
                )
                assert start_resp.status_code == 200
                attempt_id = start_resp.json()["data"]["attempt_id"]

                # Look up raw exercise answer in DB for verification of submit flow
                raw_exercises = lesson.content["exercises"]
                for raw_ex in raw_exercises:
                    ans_resp = await async_client.post(
                        f"/api/v1/learning/attempts/{attempt_id}/answer",
                        json={
                            "question_id": raw_ex["id"],
                            "question_type": raw_ex["type"],
                            "user_answer": raw_ex["correct_answer"],
                            "time_spent_ms": 1200,
                        },
                        headers=headers,
                    )
                    assert ans_resp.status_code == 200
                    ans_data = ans_resp.json()["data"]
                    assert ans_data["is_correct"] is True
                    detail = ans_data["explanation_detail"]
                    assert detail is not None
                    assert detail["memory_tip"]
                    assert detail["summary"]

                complete_resp = await async_client.post(
                    f"/api/v1/learning/attempts/{attempt_id}/complete",
                    headers=headers,
                )
                assert complete_resp.status_code == 200
                assert complete_resp.json()["data"]["passed"] is True
