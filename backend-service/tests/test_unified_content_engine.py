"""Isolated SQLite tests for Unified Content Bank router & adaptive engine."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.core.dependencies import get_current_user
from app.models.content_bank import (
    ContentBankAuditLog,
    ContentBankItem,
    UserContentEncounter,
)
from app.models.mistake import MistakeNotebookEntry
from app.models.rbac import Role
from app.models.user import User
from app.routes import content_bank
from app.services.unified_content_service import compute_near_dup_hash

_TOPICS = ("daily", "travel", "business", "technology", "science")


def _make_item(
    *,
    slug: str,
    skill: str = "speaking",
    content_type: str = "speaking",
    sub_mode: str = "read_aloud",
    cefr_level: str = "B1",
    topic: str = "daily",
    qa_status: str = "VERIFIED",
    publication_status: str = "PUBLISHED",
    prompt_en: str = "",
) -> ContentBankItem:
    prompt = prompt_en or f"Practice prompt {slug} covering {topic} at {cefr_level}."
    return ContentBankItem(
        id=uuid.uuid4(),
        slug=slug,
        content_type=content_type,
        skill=skill,
        sub_mode=sub_mode,
        cefr_level=cefr_level,
        topic=topic,
        difficulty=2,
        title=f"Title {slug}",
        prompt_en=prompt,
        prompt_vi=f"Gợi ý {slug}",
        ipa="/ˈpræktɪs/",
        payload={
            "mode": sub_mode,
            "sample_response": prompt,
            "alternative_expressions": [f"Alternative for {slug}"],
            "focus_criteria": ["clarity"],
        },
        source_attribution={"primary_source": "LexiLingo Test Editorial"},
        license_provenance={"license": "LexiLingo Original", "redistribution_safe": True},
        qa_status=qa_status,
        publication_status=publication_status,
        near_dup_hash=compute_near_dup_hash(prompt, content_type=content_type, sub_mode=sub_mode),
    )


async def _build_app_and_session(include_content_bank: bool = True):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    tables = [Role.__table__, User.__table__, MistakeNotebookEntry.__table__]
    if include_content_bank:
        tables.extend(
            [
                ContentBankItem.__table__,
                UserContentEncounter.__table__,
                ContentBankAuditLog.__table__,
            ]
        )
    async with engine.begin() as conn:
        await conn.run_sync(lambda sc: Base.metadata.create_all(sc, tables=tables))

    factory = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    session = factory()

    user = User(
        id=uuid.uuid4(),
        email="learner_c@example.com",
        username="learner_c",
        hashed_password="hashed-test-password",
        level="B1",
        is_active=True,
    )
    session.add(user)
    await session.commit()

    app = FastAPI()
    app.include_router(content_bank.router, prefix="/api/v1")

    async def _override_db():
        yield session

    async def _override_user():
        return user

    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_current_user] = _override_user

    return engine, session, user, app


@pytest.fixture
async def cb_env():
    engine, session, user, app = await _build_app_and_session(include_content_bank=True)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, session, user
    await session.close()
    await engine.dispose()


@pytest.fixture
async def unmigrated_env():
    engine, session, user, app = await _build_app_and_session(include_content_bank=False)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, session, user
    await session.close()
    await engine.dispose()


@pytest.mark.asyncio
async def test_items_strict_cefr_and_published_gate(cb_env):
    client, session, _ = cb_env
    session.add_all(
        [
            _make_item(slug="b1-pub-1", cefr_level="B1", topic="travel", qa_status="VERIFIED", publication_status="PUBLISHED"),
            _make_item(slug="b1-draft-1", cefr_level="B1", topic="travel", qa_status="NEEDS_REVIEW", publication_status="DRAFT"),
            _make_item(slug="b1-unver-pub", cefr_level="B1", topic="travel", qa_status="NEEDS_REVIEW", publication_status="PUBLISHED"),
            _make_item(slug="a1-pub-1", cefr_level="A1", topic="travel", qa_status="VERIFIED", publication_status="PUBLISHED"),
        ]
    )
    await session.commit()

    res = await client.get("/api/v1/content-bank/items", params={"cefr": "B1", "topic": "travel"})
    assert res.status_code == 200
    data = res.json()
    assert data["source_tier"] == "db_published"
    slugs = [it["slug"] for it in data["items"]]
    assert slugs == ["b1-pub-1"]


@pytest.mark.asyncio
async def test_five_consecutive_adaptive_sessions_diversity_and_exhaustion(cb_env):
    client, session, _ = cb_env
    # Seed 25 verified+published B1 speaking items across 5 distinct topics, plus A1 distractor items
    seeded_b1 = [
        _make_item(
            slug=f"b1-spk-{i}",
            skill="speaking",
            content_type="speaking",
            sub_mode="read_aloud" if i % 2 == 0 else "answer_questions",
            cefr_level="B1",
            topic=_TOPICS[i % len(_TOPICS)],
            prompt_en=f"Unique speaking sentence number {i} about {_TOPICS[i % len(_TOPICS)]} workflow.",
        )
        for i in range(25)
    ]
    seeded_a1 = [
        _make_item(slug=f"a1-spk-{i}", cefr_level="A1", topic="daily")
        for i in range(6)
    ]
    session.add_all(seeded_b1 + seeded_a1)
    await session.commit()

    seen_ids: list[str] = []
    seen_topics: set[str] = set()
    round_diversities: list[int] = []
    # 5 consecutive calls of count=5 (5 x 5 = 25 items -> zero intra- or cross-round repetition!)
    for round_idx in range(5):
        res = await client.get(
            "/api/v1/content-bank/adaptive-session",
            params={
                "count": 5,
                "skill": "speaking",
                "content_type": "speaking",
                "cefr": "B1",
                "exclude_ids": ",".join(seen_ids),
            },
        )
        assert res.status_code == 200
        payload = res.json()
        assert payload["source_tier"] == "db_published"
        assert payload["eligible_pool_count"] == 25
        items = payload["items"]
        assert len(items) == 5
        assert all(it["cefr_level"] == "B1" for it in items)
        round_ids = [it["id"] for it in items]
        assert len(set(round_ids)) == 5, f"Round {round_idx} had duplicate IDs"
        assert not (set(round_ids) & set(seen_ids)), f"Round {round_idx} repeated prior items"
        assert payload["topic_diversity"] >= (2 if round_idx < 4 else 1)
        assert payload["repetition_rate"] == 0.0
        round_diversities.append(payload["topic_diversity"])
        seen_topics.update(it["topic"] for it in items)
        seen_ids.extend(round_ids)

    assert len(seen_ids) == 25
    assert seen_topics == set(_TOPICS)
    assert sum(round_diversities) / len(round_diversities) >= 2.8

    # 6th call with all 25 excluded -> pool_exhausted=True, pool_notice present, STILL strictly B1!
    exhausted_res = await client.get(
        "/api/v1/content-bank/adaptive-session",
        params={
            "count": 5,
            "skill": "speaking",
            "content_type": "speaking",
            "cefr": "B1",
            "exclude_ids": ",".join(seen_ids),
        },
    )
    assert exhausted_res.status_code == 200
    exhausted = exhausted_res.json()
    assert exhausted["pool_exhausted"] is True
    assert exhausted["pool_notice"]
    assert all(it["cefr_level"] == "B1" for it in exhausted["items"])


@pytest.mark.asyncio
async def test_adaptive_session_60_30_10_mix_and_encounter_recording(cb_env):
    client, session, user = cb_env
    items = [
        _make_item(
            slug=f"mix-b1-{i}",
            skill="vocabulary",
            content_type="vocabulary",
            sub_mode="flashcard",
            cefr_level="B1",
            topic=_TOPICS[i % len(_TOPICS)],
            prompt_en=f"Vocabulary item {i} in {_TOPICS[i % len(_TOPICS)]}",
        )
        for i in range(20)
    ]
    session.add_all(items)
    await session.commit()

    # 4 items review_due (wrong_count > 0), 3 items mastered, 13 unseen new
    now_utc = datetime.now(UTC)
    for idx in range(4):
        session.add(
            UserContentEncounter(
                user_id=user.id,
                content_item_id=items[idx].id,
                skill="vocabulary",
                cefr_level="B1",
                seen_count=1,
                correct_count=0,
                wrong_count=1,
                mastery_state="review_due",
                last_seen_at=now_utc - timedelta(hours=12),
                next_review_at=now_utc - timedelta(hours=1),
            )
        )
    for idx in range(4, 7):
        session.add(
            UserContentEncounter(
                user_id=user.id,
                content_item_id=items[idx].id,
                skill="vocabulary",
                cefr_level="B1",
                seen_count=4,
                correct_count=4,
                wrong_count=0,
                mastery_state="mastered",
                last_seen_at=now_utc - timedelta(days=3),
                next_review_at=now_utc + timedelta(days=4),
            )
        )
    await session.commit()

    res = await client.get(
        "/api/v1/content-bank/adaptive-session",
        params={"count": 10, "skill": "vocabulary", "content_type": "vocabulary", "cefr": "B1"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mix_breakdown"] == {"new": 6, "review": 3, "mastered": 1}
    assert len(body["items"]) == 10
    assert body["unseen_pool_count"] == 13
    assert body["eligible_pool_count"] == 20

    # Record an incorrect encounter -> creates UserContentEncounter + MistakeNotebookEntry
    target_id = str(items[10].id)
    enc_res = await client.post(
        "/api/v1/content-bank/encounters",
        json={
            "content_item_id": target_id,
            "is_correct": False,
            "score": 40.0,
            "session_id": "sess-1",
            "user_answer": "wrong answer",
            "correct_answer": "right answer",
            "explanation": "Explanation note",
        },
    )
    assert enc_res.status_code == 200
    enc_data = enc_res.json()
    assert enc_data["recorded"] is True
    assert enc_data["mastery_state"] == "review_due"

    mistakes = (await session.execute(select(MistakeNotebookEntry))).scalars().all()
    assert len(mistakes) == 1
    assert mistakes[0].source_id == target_id

    # Record 3 correct encounters -> promotes to mastered
    for _ in range(3):
        ok_res = await client.post(
            "/api/v1/content-bank/encounters",
            json={"content_item_id": target_id, "is_correct": True, "score": 95.0},
        )
        assert ok_res.status_code == 200
    assert ok_res.json()["mastery_state"] == "mastered"


@pytest.mark.asyncio
async def test_word_of_day_and_daily_mix_endpoints(cb_env):
    client, session, _ = cb_env
    session.add_all(
        [
            _make_item(slug="wotd-voc-1", skill="vocabulary", content_type="vocabulary", sub_mode="flashcard", cefr_level="A2", topic="daily"),
            _make_item(slug="mix-gram-1", skill="grammar", content_type="grammar", sub_mode="mcq", cefr_level="A2", topic="business"),
            _make_item(slug="mix-read-1", skill="reading", content_type="reading", sub_mode="email", cefr_level="A2", topic="technology"),
        ]
    )
    await session.commit()

    wotd_res = await client.get("/api/v1/content-bank/word-of-the-day", params={"cefr": "A2"})
    assert wotd_res.status_code == 200
    wotd = wotd_res.json()
    assert wotd["item"]["slug"] == "wotd-voc-1"
    assert wotd["source_tier"] == "db_published"

    mix_res = await client.get("/api/v1/content-bank/daily-mix", params={"count": 5, "cefr": "A2"})
    assert mix_res.status_code == 200
    mix = mix_res.json()
    assert len(mix["items"]) == 3
    assert set(mix["skills_represented"]) == {"vocabulary", "grammar", "reading"}


@pytest.mark.asyncio
async def test_unmigrated_db_falls_back_cleanly_to_curated_starter(unmigrated_env):
    client, _, _ = unmigrated_env

    items_res = await client.get("/api/v1/content-bank/items", params={"skill": "speaking"})
    assert items_res.status_code == 200
    assert items_res.json()["source_tier"] == "curated_starter"
    assert len(items_res.json()["items"]) >= 12

    sess_res = await client.get(
        "/api/v1/content-bank/adaptive-session",
        params={"skill": "speaking", "content_type": "speaking", "sub_mode": "debate", "cefr": "C1"},
    )
    assert sess_res.status_code == 200
    assert sess_res.json()["source_tier"] == "curated_starter"
    assert sess_res.json()["items"][0]["sub_mode"] == "debate"

    enc_res = await client.post(
        "/api/v1/content-bank/encounters",
        json={"content_item_id": "spk-debate-c1-tech-1", "is_correct": True},
    )
    assert enc_res.status_code == 200
    assert enc_res.json()["recorded"] is False
    assert enc_res.json()["reason"] == "curated_starter_id"

    wotd_res = await client.get("/api/v1/content-bank/word-of-the-day")
    assert wotd_res.status_code == 200
    assert wotd_res.json()["source_tier"] == "curated_starter"
    assert wotd_res.json()["item"] is not None
