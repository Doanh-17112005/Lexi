"""Comprehensive Phase 9 QA integration tests for:
1. 12-field Vietnamese deep explanations + multi-valid answer handling + zero pre-submit leak.
2. Continuous rounds across all 6 games (`mode=new|replay|review`, `topic`, `difficulty`, `word_ids`).
3. Smart persistent word/question rotation priority across reloads & concurrent requests +
   strict CEFR/published QA gate blocking DRAFT/QUARANTINED/CONFLICT/BLOCKED/malformed words.
4. Persistent `user_vocabulary_encounters` + separate `user_question_attempts` + cross-account
   isolation + Known/Unknown state + non-destructive SM-2 add-to-review.
5. XP/Gems idempotency + atomic concurrent submit + `replay` zero-duplicate-reward integrity +
   Admin vocabulary QA publish gate tests.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.database import get_db
from app.core.security import create_access_token
from app.main import app
from app.models.gamification import UserWallet
from app.models.games import (
    GameSession,
    GameWord,
    UserQuestionAttempt,
    UserVocabularyEncounter,
    XPTransaction,
)
from app.models.user import User
from app.models.vocabulary import (
    DifficultyLevel,
    PartOfSpeech,
    UserVocabulary,
    VocabularyItem,
    VocabularyStatus,
)
from app.services.vocabulary_staging_service import (
    build_tags_payload,
    build_translation_payload,
)

GAMES_BASE = "/api/v1/games"
VOCAB_BASE = "/api/v1/vocabulary"

REQUIRED_DEEP_EXPLANATION_KEYS = {
    "summary",
    "rule",
    "example",
    "option_explanations",
    "correct_answer",
    "complete_sentence",
    "vietnamese_translation",
    "grammar_rule",
    "step_by_step",
    "why_correct",
    "option_analysis",
    "additional_examples",
    "common_mistakes",
    "related_patterns",
    "cefr_note",
    "review_recommendation",
    "accepted_answers",
    "source_type",
}


async def _make_user(
    db: AsyncSession,
    *,
    email: str,
    username: str,
) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        username=username,
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS6NzE3Fu",
        display_name=username,
        is_active=True,
        is_verified=True,
        native_language="vi",
        target_language="en",
        level="beginner",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(data={"sub": str(user.id)})
    return user, {"Authorization": f"Bearer {token}"}


async def _backdate_session(db: AsyncSession, session_id: str, seconds: int = 25) -> None:
    sess = (
        await db.execute(select(GameSession).where(GameSession.id == uuid.UUID(session_id)))
    ).scalar_one()
    sess.started_at = datetime.now(timezone.utc) - timedelta(seconds=seconds)
    await db.commit()


async def _seed_clean_game_words(
    db: AsyncSession,
    *,
    level: str = "A1",
    category: str = "daily",
    count: int = 8,
    prefix: str = "alpha",
) -> list[GameWord]:
    words: list[GameWord] = []
    for idx in range(count):
        word_text = f"{prefix}{chr(97 + idx)}word"
        gw = GameWord(
            id=uuid.uuid4(),
            word=word_text,
            definition=f"A verified clean definition for {word_text} in context.",
            hint=f"Starts with {word_text[0].upper()}",
            example_sentence=f"We practice {word_text} every morning together.",
            ipa_pronunciation=f"/{word_text}/",
            cefr_level=level,
            category=category,
            synonyms=[f"syn{word_text}"],
            vietnamese_translation=f"nghĩa của {word_text}",
            letter_count=len(word_text),
            xp_value=10,
        )
        db.add(gw)
        words.append(gw)
    await db.commit()
    return words


def _complete_payload_for_session(
    session_data: dict,
    *,
    wrong_indices: set[int] | None = None,
    round_completion_key: str | None = None,
) -> dict:
    wrong_indices = wrong_indices or set()
    answers: list[dict[str, str]] = []
    for idx, item in enumerate(session_data.get("expected_items") or []):
        iid = str(item["id"])
        ans = "__wrong_answer__" if idx in wrong_indices else str(item["answer"])
        answers.append({"id": iid, "answer": ans})
    payload: dict = {
        "answers": answers,
        "client_duration_seconds": 30,
        "hints_used": 0,
    }
    if round_completion_key is not None:
        payload["round_completion_key"] = round_completion_key
    return payload


# ============================================================================
# 1. Deep 12-Field Vietnamese Explanations + Multi-Valid + Zero Pre-Submit Leak
# ============================================================================


@pytest.mark.asyncio
async def test_zero_pre_submit_leak_and_deep_12_field_explanation(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    """Fill-blank & grammar-quiz never leak answers/explanations pre-submit, and return 12+ Vietnamese fields post-submit."""
    fb_resp = await async_client.post(f"{GAMES_BASE}/fill-blank?level=B1&count=3",
        headers=auth_headers,
    )
    assert fb_resp.status_code == 200
    fb_data = fb_resp.json()
    assert fb_data["total"] == 3
    for q in fb_data["questions"]:
        assert "correct_answer" not in q
        assert "explanation" not in q
        assert "explanation_detail" not in q
        assert "grammar_tip" not in q

    gq_resp = await async_client.post(f"{GAMES_BASE}/grammar-quiz?level=B1&difficulty=medium&count=3",
        headers=auth_headers,
    )
    assert gq_resp.status_code == 200
    gq_data = gq_resp.json()
    assert gq_data["total"] == 3
    for q in gq_data["questions"]:
        assert "correct_answer" not in q
        assert "explanation" not in q
        assert "explanation_detail" not in q

    session_id = gq_data["session_id"]
    in_prog_resp = await async_client.get(
        f"{GAMES_BASE}/sessions/{session_id}",
        headers=auth_headers,
    )
    assert in_prog_resp.status_code == 200
    in_prog = in_prog_resp.json()
    assert in_prog["status"] == "in_progress"
    for q in in_prog["content"]["questions"]:
        assert "correct_answer" not in q
        assert "explanation" not in q

    # Read expected item from DB only to get the valid answer for submission verification
    sess = (
        await db_session.execute(
            select(GameSession).where(GameSession.id == uuid.UUID(session_id))
        )
    ).scalar_one()
    first_item = sess.session_data["expected_items"][0]
    submitted_ans = first_item["options"][0] if "options" in first_item else first_item["answer"]

    ans_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{session_id}/answers/{first_item['id']}",
        json={"answer": submitted_ans},
        headers=auth_headers,
    )
    assert ans_resp.status_code == 200
    ans_data = ans_resp.json()
    explanation = ans_data["explanation"]

    missing = REQUIRED_DEEP_EXPLANATION_KEYS - set(explanation.keys())
    assert not missing, f"Missing deep explanation keys: {missing}"
    assert isinstance(explanation["step_by_step"], list) and len(explanation["step_by_step"]) >= 2
    assert isinstance(explanation["additional_examples"], list) and len(explanation["additional_examples"]) >= 2
    assert all("en" in ex and "vi" in ex for ex in explanation["additional_examples"])
    assert isinstance(explanation["common_mistakes"], list) and len(explanation["common_mistakes"]) >= 1
    assert isinstance(explanation["related_patterns"], list) and len(explanation["related_patterns"]) >= 1
    assert isinstance(explanation["option_analysis"], dict) and len(explanation["option_analysis"]) >= 2
    assert explanation["source_type"] in {"verified_authored", "ai_generated"}
    assert explanation["correct_answer"] == first_item["answer"]


@pytest.mark.asyncio
async def test_multi_valid_accepted_answers_scoring_and_progress(
    async_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Equivalent accepted answers (contraction/expanded alias) score as correct on both per-item and session complete."""
    sess_id = uuid.uuid4()
    expected_items = [
        {
            "id": "q1",
            "prompt": "She ___ to school yet.",
            "answer": "hasn't gone",
            "accepted_answers": ["has not gone"],
            "xp_value": 15,
            "topic": "present_perfect",
            "cefr_level": "B1",
            "explanation": {
                "summary": "Hiện tại hoàn thành phủ định.",
                "rule": "hasn't / has not + V3",
                "example": "She has not gone yet.",
                "option_explanations": {},
                "accepted_answers": ["has not gone"],
                "source_type": "verified_authored",
            },
        }
    ]
    session = GameSession(
        id=sess_id,
        user_id=test_user.id,
        game_type="fill_blank",
        cefr_level="B1",
        started_at=datetime.now(timezone.utc) - timedelta(seconds=30),
        session_data={
            "expected_items": expected_items,
            "submitted_answers": {},
            "content_snapshot": {"game": "fill_blank", "questions": [{"id": 1, "sentence": "She ___ to school yet."}]},
        },
    )
    db_session.add(session)
    await db_session.commit()

    # Submit accepted variant with extra whitespace and different casing
    ans_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{sess_id}/answers/q1",
        json={"answer": "  HAS NOT GONE  "},
        headers=auth_headers,
    )
    assert ans_resp.status_code == 200
    assert ans_resp.json()["is_correct"] is True

    complete_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{sess_id}/complete",
        json={"answers": [{"id": "q1", "answer": "has not gone"}], "client_duration_seconds": 30},
        headers=auth_headers,
    )
    assert complete_resp.status_code == 200
    cdata = complete_resp.json()
    assert cdata["correct_count"] == 1
    assert cdata["xp_awarded"] >= 15


# ============================================================================
# 2. All 6 Games Support mode=new|replay|review, topic, difficulty, word_ids
# ============================================================================


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "endpoint,game_type,extra_params",
    [
        ("word-scramble", "word_scramble", "level=A1&count=3&topic=daily"),
        ("matching", "matching", "level=A1&count=4&topic=daily&variant=definition"),
        ("spelling-bee", "spelling_bee", "level=A1&count=3&topic=daily"),
        ("hangman", "hangman", "level=A1&topic=daily"),
        ("fill-blank", "fill_blank", "level=B1&count=3"),
        ("grammar-quiz", "grammar_quiz", "level=B1&count=3&difficulty=medium"),
    ],
)
async def test_all_six_games_support_new_replay_and_review_modes(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
    endpoint: str,
    game_type: str,
    extra_params: str,
):
    await _seed_clean_game_words(db_session, level="A1", category="daily", count=6, prefix="sixg")

    new_resp = await async_client.post(f"{GAMES_BASE}/{endpoint}?{extra_params}&mode=new",
        headers=auth_headers,
    )
    assert new_resp.status_code == 200
    new_data = new_resp.json()
    assert new_data["round_mode"] == "new"
    assert "eligible_pool_count" in new_data
    assert "unseen_pool_count" in new_data
    assert isinstance(new_data["pool_exhausted"], bool)

    source_id = new_data["session_id"]
    sess = (
        await db_session.execute(select(GameSession).where(GameSession.id == uuid.UUID(source_id)))
    ).scalar_one()
    await _backdate_session(db_session, source_id)

    # Complete with first item wrong so review mode has a missed item
    complete_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{source_id}/complete",
        json=_complete_payload_for_session(sess.session_data, wrong_indices={0}),
        headers=auth_headers,
    )
    assert complete_resp.status_code == 200

    # Replay mode clones exact source round into a new session
    replay_resp = await async_client.post(f"{GAMES_BASE}/{endpoint}?{extra_params}&mode=replay&source_session_id={source_id}",
        headers=auth_headers,
    )
    assert replay_resp.status_code == 200
    replay_data = replay_resp.json()
    assert replay_data["round_mode"] == "replay"
    assert replay_data["source_session_id"] == source_id
    assert replay_data["session_id"] != source_id
    if game_type in {"fill_blank", "grammar_quiz"}:
        for q in replay_data["questions"]:
            assert "correct_answer" not in q

    # Review mode targets missed items
    review_resp = await async_client.post(f"{GAMES_BASE}/{endpoint}?{extra_params}&mode=review&source_session_id={source_id}",
        headers=auth_headers,
    )
    assert review_resp.status_code == 200
    review_data = review_resp.json()
    assert review_data["round_mode"] == "review"
    assert review_data["session_id"] != source_id


# ============================================================================
# 3. Smart Word Rotation Priority, No Duplicates, Exhaustion & Strict QA Gate
# ============================================================================


@pytest.mark.asyncio
async def test_smart_rotation_unseen_then_oldest_and_exhaustion_notice(
    async_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Across consecutive reloads: unseen words first, zero duplicates, then oldest-seen with honest pool_notice."""
    seeded = await _seed_clean_game_words(db_session, level="C2", category="science", count=6, prefix="rot")

    # Round 1: 3 unseen words
    r1 = await async_client.post(f"{GAMES_BASE}/word-scramble?level=C2&topic=science&count=3&mode=new",
        headers=auth_headers,
    )
    assert r1.status_code == 200
    d1 = r1.json()
    w1 = [w["word"] for w in d1["words"]]
    assert len(w1) == 3 and len(set(w1)) == 3
    assert d1["eligible_pool_count"] == 6
    assert d1["unseen_pool_count"] == 6
    assert d1["pool_exhausted"] is False

    s1 = (await db_session.execute(select(GameSession).where(GameSession.id == uuid.UUID(d1["session_id"])))).scalar_one()
    await _backdate_session(db_session, d1["session_id"])
    c1 = await async_client.post(
        f"{GAMES_BASE}/sessions/{d1['session_id']}/complete",
        json=_complete_payload_for_session(s1.session_data),
        headers=auth_headers,
    )
    assert c1.status_code == 200

    # Round 2: must serve the remaining 3 unseen words (no overlap with Round 1!)
    r2 = await async_client.post(f"{GAMES_BASE}/word-scramble?level=C2&topic=science&count=3&mode=new",
        headers=auth_headers,
    )
    assert r2.status_code == 200
    d2 = r2.json()
    w2 = [w["word"] for w in d2["words"]]
    assert len(w2) == 3 and len(set(w2)) == 3
    assert set(w1).isdisjoint(set(w2)), f"Expected unseen words first; got overlap {set(w1) & set(w2)}"
    assert d2["unseen_pool_count"] == 3

    # Make Round 1 encounters explicitly older than Round 2 encounters
    s2 = (await db_session.execute(select(GameSession).where(GameSession.id == uuid.UUID(d2["session_id"])))).scalar_one()
    await _backdate_session(db_session, d2["session_id"])
    c2 = await async_client.post(
        f"{GAMES_BASE}/sessions/{d2['session_id']}/complete",
        json=_complete_payload_for_session(s2.session_data),
        headers=auth_headers,
    )
    assert c2.status_code == 200

    old_time = datetime.now(timezone.utc) - timedelta(days=5)
    enc_rows = (
        await db_session.execute(
            select(UserVocabularyEncounter).where(UserVocabularyEncounter.user_id == test_user.id)
        )
    ).scalars().all()
    for row in enc_rows:
        if row.word in w1:
            row.last_encountered_at = old_time
    await db_session.commit()

    # Round 3: pool exhausted (0 unseen) -> must prioritize oldest seen (w1) and emit pool_notice
    r3 = await async_client.post(f"{GAMES_BASE}/word-scramble?level=C2&topic=science&count=3&mode=new",
        headers=auth_headers,
    )
    assert r3.status_code == 200
    d3 = r3.json()
    w3 = [w["word"] for w in d3["words"]]
    assert d3["unseen_pool_count"] == 0
    assert d3["pool_exhausted"] is True
    assert d3["pool_notice"]
    assert set(w3) == set(w1), f"Expected oldest seen {w1}, got {w3}"
    assert len(seeded) == 6


@pytest.mark.asyncio
async def test_strict_qa_gate_blocks_draft_quarantined_and_malformed_words(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    """DRAFT, QUARANTINED/CONFLICT/BLOCKED, and malformed words never leak into game pools."""
    # Seed 3 valid words for C1 + business
    await _seed_clean_game_words(db_session, level="C1", category="business", count=3, prefix="clean")

    # Add bad VocabularyItems that MUST be excluded
    bad_vocabs = [
        VocabularyItem(
            id=uuid.uuid4(),
            word="draftword",
            definition="Valid looking definition that is still draft.",
            part_of_speech=PartOfSpeech.NOUN,
            difficulty_level=DifficultyLevel.C1,
            tags=build_tags_payload(topics=["business"], qa_status="NEEDS_REVIEW", publication_status="DRAFT"),
        ),
        VocabularyItem(
            id=uuid.uuid4(),
            word="conflictw",
            definition="Entry flagged conflict across reference dictionaries.",
            part_of_speech=PartOfSpeech.NOUN,
            difficulty_level=DifficultyLevel.C1,
            tags=build_tags_payload(topics=["business"], qa_status="NEEDS_REVIEW", publication_status="QUARANTINED", audit_status="CONFLICT"),
        ),
        VocabularyItem(
            id=uuid.uuid4(),
            word="ephemeralcefe",
            definition="Seeded from crawled data placeholder",
            part_of_speech=PartOfSpeech.NOUN,
            difficulty_level=DifficultyLevel.C1,
            tags=build_tags_payload(topics=["business"], qa_status="NEEDS_REVIEW", publication_status="QUARANTINED", audit_status="BLOCKED"),
        ),
        VocabularyItem(
            id=uuid.uuid4(),
            word="publishedok",
            definition="A verified published vocabulary word for business.",
            translation=build_translation_payload(vietnamese_meaning="từ đã duyệt"),
            part_of_speech=PartOfSpeech.NOUN,
            difficulty_level=DifficultyLevel.C1,
            tags=build_tags_payload(topics=["business"], qa_status="VERIFIED", publication_status="PUBLISHED", audit_status="CONFIRMED_SOURCE"),
        ),
    ]
    for item in bad_vocabs:
        db_session.add(item)

    # Also add a malformed GameWord with placeholder definition & digit word
    db_session.add(
        GameWord(
            id=uuid.uuid4(),
            word="bad123",
            definition="A numeric malformed word.",
            cefr_level="C1",
            category="business",
            letter_count=6,
            xp_value=10,
        )
    )
    db_session.add(
        GameWord(
            id=uuid.uuid4(),
            word="placeholderw",
            definition="Seeded from crawled data",
            cefr_level="C1",
            category="business",
            letter_count=12,
            xp_value=10,
        )
    )
    await db_session.commit()

    resp = await async_client.post(f"{GAMES_BASE}/word-scramble?level=C1&topic=business&count=10&mode=new",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    returned_words = {w["word"] for w in data["words"]}
    assert "draftword" not in returned_words
    assert "conflictw" not in returned_words
    assert "ephemeralcefe" not in returned_words
    assert "bad123" not in returned_words
    assert "placeholderw" not in returned_words
    assert "publishedok" in returned_words
    assert data["eligible_pool_count"] == 4  # 3 clean GameWords + 1 published VocabularyItem


# ============================================================================
# 4. Persistent Encounters, Grammar Attempts, Cross-Account Isolation & SM-2
# ============================================================================


@pytest.mark.asyncio
async def test_encounters_grammar_attempts_isolation_and_non_destructive_sm2(
    async_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Verify persistent encounters, separate grammar attempts, cross-user isolation, state toggle, and SM-2 preservation."""
    other_user, other_headers = await _make_user(
        db_session, email="other_qa@example.com", username="other_qa_user"
    )
    await _seed_clean_game_words(db_session, level="B2", category="travel", count=4, prefix="hist")

    # Add a PUBLISHED VocabularyItem matching one word so we can pre-create an SM-2 record
    sm2_vocab = VocabularyItem(
        id=uuid.uuid4(),
        word="histaword",
        definition="A verified travel vocabulary term.",
        translation=build_translation_payload(
            vietnamese_meaning="từ du lịch",
            examples_en=["We booked the trip early."],
            examples_vi=["Chúng tôi đã đặt chuyến đi sớm."],
        ),
        pronunciation="/hɪst/",
        part_of_speech=PartOfSpeech.NOUN,
        difficulty_level=DifficultyLevel.B2,
        tags=build_tags_payload(topics=["travel"], qa_status="VERIFIED", publication_status="PUBLISHED"),
    )
    db_session.add(sm2_vocab)
    await db_session.flush()

    custom_next_review = datetime.now(timezone.utc) + timedelta(days=14)
    existing_sm2 = UserVocabulary(
        id=uuid.uuid4(),
        user_id=test_user.id,
        vocabulary_id=sm2_vocab.id,
        status=VocabularyStatus.REVIEWING,
        ease_factor=2.9,
        interval=14,
        repetitions=4,
        next_review_date=custom_next_review,
        total_reviews=6,
        correct_reviews=5,
        streak=3,
        longest_streak=4,
        total_xp_earned=50,
    )
    db_session.add(existing_sm2)
    await db_session.commit()

    # Complete a vocabulary game with item 0 wrong
    ws_resp = await async_client.post(f"{GAMES_BASE}/word-scramble?level=B2&topic=travel&count=4&mode=new",
        headers=auth_headers,
    )
    assert ws_resp.status_code == 200
    ws_id = ws_resp.json()["session_id"]
    ws_sess = (await db_session.execute(select(GameSession).where(GameSession.id == uuid.UUID(ws_id)))).scalar_one()
    await _backdate_session(db_session, ws_id)

    # Mark a non-'histaword' item wrong so game lapse hooks do not reset histaword's SM-2 status
    non_hist_wrong_idx = next(
        idx for idx, it in enumerate(ws_sess.session_data.get("expected_items") or [])
        if it.get("word") != "histaword"
    )
    ws_complete = await async_client.post(
        f"{GAMES_BASE}/sessions/{ws_id}/complete",
        json=_complete_payload_for_session(ws_sess.session_data, wrong_indices={non_hist_wrong_idx}),
        headers=auth_headers,
    )
    assert ws_complete.status_code == 200

    # Complete a grammar quiz -> recorded in user_question_attempts, NOT user_vocabulary_encounters
    gq_resp = await async_client.post(f"{GAMES_BASE}/grammar-quiz?level=B1&count=3&mode=new",
        headers=auth_headers,
    )
    assert gq_resp.status_code == 200
    gq_id = gq_resp.json()["session_id"]
    gq_sess = (await db_session.execute(select(GameSession).where(GameSession.id == uuid.UUID(gq_id)))).scalar_one()
    await _backdate_session(db_session, gq_id)
    gq_complete = await async_client.post(
        f"{GAMES_BASE}/sessions/{gq_id}/complete",
        json=_complete_payload_for_session(gq_sess.session_data),
        headers=auth_headers,
    )
    assert gq_complete.status_code == 200

    grammar_attempts = (
        await db_session.execute(
            select(UserQuestionAttempt).where(
                UserQuestionAttempt.user_id == test_user.id,
                UserQuestionAttempt.game_type == "grammar_quiz",
            )
        )
    ).scalars().all()
    assert len(grammar_attempts) == 3

    # Grammar quiz items must NEVER pollute user_vocabulary_encounters
    vocab_encounters = (
        await db_session.execute(
            select(UserVocabularyEncounter).where(
                UserVocabularyEncounter.user_id == test_user.id,
            )
        )
    ).scalars().all()
    assert len(vocab_encounters) == 4
    assert all(e.last_game_type == "word_scramble" for e in vocab_encounters)

    # Query vocabulary-history as test_user
    hist_resp = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history?category=all",
        headers=auth_headers,
    )
    assert hist_resp.status_code == 200
    hist = hist_resp.json()
    assert hist["total"] == 4
    assert hist["counts_by_category"]["all"] == 4
    assert hist["counts_by_category"]["wrong"] == 1
    assert hist["counts_by_category"]["needs_review"] >= 1

    # Cross-account isolation: other_user sees 0 entries and gets 404 on test_user's entry
    other_hist = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history?category=all",
        headers=other_headers,
    )
    assert other_hist.status_code == 200
    assert other_hist.json()["total"] == 0

    first_entry = hist["items"][0]
    forbidden_detail = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history/{first_entry['entry_id']}",
        headers=other_headers,
    )
    assert forbidden_detail.status_code == 404

    # Known / Unknown toggle
    patch_resp = await async_client.patch(
        f"{GAMES_BASE}/vocabulary-history/{first_entry['entry_id']}/state",
        json={"knowledge_state": "known"},
        headers=auth_headers,
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["knowledge_state"] == "known"

    # Non-destructive add-to-review for existing SM-2 entry (`histaword`)
    sm2_entry = next(item for item in hist["items"] if item["word"] == "histaword")
    add_review_resp = await async_client.post(
        f"{GAMES_BASE}/vocabulary-history/{sm2_entry['entry_id']}/add-to-review",
        headers=auth_headers,
    )
    assert add_review_resp.status_code == 200
    add_data = add_review_resp.json()
    assert add_data["already_in_review"] is True
    assert add_data["sm2_preserved"] is True
    assert add_data["added"] is False

    await db_session.refresh(existing_sm2)
    assert existing_sm2.ease_factor == 2.9
    assert existing_sm2.interval == 14
    assert existing_sm2.repetitions == 4
    assert existing_sm2.status == VocabularyStatus.REVIEWING

    # Add-to-review for a word NOT yet in UserVocabulary -> creates SM-2 entry cleanly
    new_entry = next(item for item in hist["items"] if item["word"] != "histaword")
    add_new_resp = await async_client.post(
        f"{GAMES_BASE}/vocabulary-history/{new_entry['entry_id']}/add-to-review",
        headers=auth_headers,
    )
    assert add_new_resp.status_code == 200
    assert add_new_resp.json()["added"] is True
    assert add_new_resp.json()["sm2_preserved"] is False


# ============================================================================
# 5. XP/Gems Idempotency, Atomic Concurrent Submit, Replay & Admin QA Gate
# ============================================================================


@pytest.mark.asyncio
async def test_concurrent_submit_idempotency_and_replay_zero_rewards(
    db_engine,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Concurrent completes award XP & Gems at most once; replay rounds always award 0 XP and 0 Gems."""
    await _seed_clean_game_words(db_session, level="A2", category="general", count=4, prefix="conc")

    session_maker = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_fresh_db():
        async with session_maker() as s:
            yield s

    app.dependency_overrides[get_db] = override_fresh_db
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            start_resp = await client.post(f"{GAMES_BASE}/word-scramble?level=A2&topic=general&count=3&mode=new",
                headers=auth_headers,
            )
            assert start_resp.status_code == 200
            session_id = start_resp.json()["session_id"]

            async with session_maker() as s:
                sess = (
                    await s.execute(select(GameSession).where(GameSession.id == uuid.UUID(session_id)))
                ).scalar_one()
                sess.started_at = datetime.now(timezone.utc) - timedelta(seconds=30)
                await s.commit()
                payload = _complete_payload_for_session(
                    sess.session_data,
                    round_completion_key=f"idem-{session_id}",
                )

            # Fire two concurrent complete calls against real PostgreSQL FOR UPDATE lock
            resp_a, resp_b = await asyncio.gather(
                client.post(f"{GAMES_BASE}/sessions/{session_id}/complete", json=payload, headers=auth_headers),
                client.post(f"{GAMES_BASE}/sessions/{session_id}/complete", json=payload, headers=auth_headers),
            )
            assert resp_a.status_code == 200
            assert resp_b.status_code == 200
            statuses = {resp_a.json()["award_status"], resp_b.json()["award_status"]}
            assert statuses == {"awarded", "already_awarded"}

            # Confirm exactly one XPTransaction and expected Gems in UserWallet
            async with session_maker() as s:
                xp_txs = (
                    await s.execute(
                        select(XPTransaction).where(
                            XPTransaction.user_id == test_user.id,
                            XPTransaction.source == "game",
                            XPTransaction.source_id == session_id,
                        )
                    )
                ).scalars().all()
                assert len(xp_txs) == 1
                wallet = (
                    await s.execute(select(UserWallet).where(UserWallet.user_id == test_user.id))
                ).scalar_one()
                gems_after_new = wallet.gems

            # Now launch replay of that session and complete it -> MUST award 0 XP and 0 Gems
            replay_start = await client.post(f"{GAMES_BASE}/word-scramble?level=A2&source_session_id={session_id}&mode=replay",
                headers=auth_headers,
            )
            assert replay_start.status_code == 200
            replay_id = replay_start.json()["session_id"]
            async with session_maker() as s:
                rsess = (
                    await s.execute(select(GameSession).where(GameSession.id == uuid.UUID(replay_id)))
                ).scalar_one()
                rsess.started_at = datetime.now(timezone.utc) - timedelta(seconds=30)
                await s.commit()
                r_payload = _complete_payload_for_session(rsess.session_data)

            r_complete = await client.post(
                f"{GAMES_BASE}/sessions/{replay_id}/complete",
                json=r_payload,
                headers=auth_headers,
            )
            assert r_complete.status_code == 200
            rdata = r_complete.json()
            assert rdata["round_mode"] == "replay"
            assert rdata["xp_awarded"] == 0
            assert rdata["gems_awarded"] == 0
            assert rdata["award_status"] == "replay_no_reward"

            async with session_maker() as s:
                wallet_after = (
                    await s.execute(select(UserWallet).where(UserWallet.user_id == test_user.id))
                ).scalar_one()
                assert wallet_after.gems == gems_after_new
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_admin_vocabulary_qa_publish_gate_and_staging_summary(
    async_client: AsyncClient,
    admin_headers: dict[str, str],
    auth_headers: dict[str, str],
):
    """Admin QA gate blocks unattributed/BLOCKED/unresolved-CONFLICT items (409) and allows resolved approval."""
    summary_resp = await async_client.get(
        f"{VOCAB_BASE}/admin/staging-summary",
        headers=admin_headers,
    )
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["target_verified_count"] == 7000
    assert summary["cefr_targets"] == {
        "A1": 500,
        "A2": 750,
        "B1": 1000,
        "B2": 1250,
        "C1": 1500,
        "C2": 2000,
    }
    assert summary["staging_catalog"]["valid_count"] >= 1500
    assert summary["staging_catalog"]["rejected_count"] == 0
    assert (
        summary["staging_catalog"]["by_audit_status"]["CONFIRMED_SOURCE"]
        == summary["staging_catalog"]["valid_count"]
    )
    assert summary["staging_catalog"]["by_audit_status"]["CONFLICT"] == 0
    assert summary["staging_catalog"]["by_audit_status"]["BLOCKED"] == 0
    assert summary["staging_catalog"]["quarantined_blocked_count"] == 26

    # Create item with CONFLICT audit flag -> defaults to NEEDS_REVIEW + QUARANTINED
    create_resp = await async_client.post(
        f"{VOCAB_BASE}/admin/items",
        json={
            "word": "qagateterm",
            "lemma": "qagateterm",
            "inflections": ["qagateterm", "qagaterms"],
            "part_of_speech": "noun",
            "cefr_level": "B1",
            "ipa": "/ˈkjuː.eɪ/",
            "definition": "A carefully checked editorial vocabulary item.",
            "vietnamese_meaning": "thuật ngữ kiểm định",
            "examples_en": ["Editors review every vocabulary entry before release."],
            "examples_vi": ["Biên tập viên kiểm tra từng mục từ trước khi phát hành."],
            "collocations": ["editorial review"],
            "topic_tags": ["general"],
            "audit_status": "CONFLICT",
        },
        headers=admin_headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["qa_status"] == "NEEDS_REVIEW"
    assert created["publication_status"] == "QUARANTINED"

    # Attempt approve without provenance or conflict resolution -> MUST return 409
    blocked_approve = await async_client.post(
        f"{VOCAB_BASE}/admin/{created['id']}/qa-review",
        json={"action": "approve"},
        headers=admin_headers,
    )
    assert blocked_approve.status_code == 409

    # Approve WITH source attribution, license provenance, and resolve_audit_conflict=True -> 200 PUBLISHED
    ok_approve = await async_client.post(
        f"{VOCAB_BASE}/admin/{created['id']}/qa-review",
        json={
            "action": "approve",
            "source_reference": "CEFR-J / Cambridge EVP cross-check",
            "source_attribution": {"primary_source": "LexiLingo Editorial Board"},
            "license_provenance": {"license": "Original LexiLingo authored", "redistribution_safe": True},
            "resolve_audit_conflict": True,
        },
        headers=admin_headers,
    )
    assert ok_approve.status_code == 200
    approved = ok_approve.json()["item"]
    assert approved["qa_status"] == "VERIFIED"
    assert approved["publication_status"] == "PUBLISHED"

    # Learner can fetch published item, then quarantine hides it (404)
    learner_get = await async_client.get(f"{VOCAB_BASE}/items/{created['id']}", headers=auth_headers)
    assert learner_get.status_code == 200

    quarantine_resp = await async_client.post(
        f"{VOCAB_BASE}/admin/{created['id']}/qa-review",
        json={"action": "quarantine", "review_notes": "Hold for re-audit"},
        headers=admin_headers,
    )
    assert quarantine_resp.status_code == 200
    assert quarantine_resp.json()["item"]["publication_status"] == "QUARANTINED"

    learner_hidden = await async_client.get(f"{VOCAB_BASE}/items/{created['id']}", headers=auth_headers)
    assert learner_hidden.status_code == 404


@pytest.mark.asyncio
async def test_adaptive_60_30_10_mix_and_backfill(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Adaptive selector picks ~60% new / 30% review / 10% mastered with zero duplicates & backfill."""
    user, headers = await _make_user(
        db_session,
        email="mix603010@example.com",
        username="mix603010",
    )
    sparse_user, sparse_headers = await _make_user(
        db_session,
        email="mixsparse@example.com",
        username="mixsparse",
    )
    words = await _seed_clean_game_words(
        db_session,
        level="B1",
        category="adaptive603010",
        count=22,
        prefix="mixw",
    )

    now = datetime.now(timezone.utc)
    # 0..11 unseen (12 new), 12..16 due review (5 review), 17..21 mastered (5 mastered)
    for idx, gw in enumerate(words[12:17]):
        db_session.add(
            UserVocabularyEncounter(
                user_id=user.id,
                item_id=str(gw.id),
                game_word_id=gw.id,
                word=gw.word,
                cefr_level=gw.cefr_level,
                topic=gw.category,
                last_game_type="word_scramble",
                first_encountered_at=now - timedelta(days=2),
                last_encountered_at=now - timedelta(hours=12 + idx),
                total_encounters=2,
                correct_attempts=1,
                incorrect_attempts=1,
                last_result="incorrect",
                knowledge_state="learning",
                needs_review=True,
            )
        )
    for idx, gw in enumerate(words[17:22]):
        db_session.add(
            UserVocabularyEncounter(
                user_id=user.id,
                item_id=str(gw.id),
                game_word_id=gw.id,
                word=gw.word,
                cefr_level=gw.cefr_level,
                topic=gw.category,
                last_game_type="word_scramble",
                first_encountered_at=now - timedelta(days=5),
                last_encountered_at=now - timedelta(hours=24 + idx),
                total_encounters=4,
                correct_attempts=4,
                incorrect_attempts=0,
                last_result="correct",
                knowledge_state="known",
                needs_review=False,
            )
        )

    # Sparse user: only 3 unseen words (19 seen: 1 due review + 18 mastered)
    for idx, gw in enumerate(words[3:]):
        is_rev = idx == 0
        db_session.add(
            UserVocabularyEncounter(
                user_id=sparse_user.id,
                item_id=str(gw.id),
                game_word_id=gw.id,
                word=gw.word,
                cefr_level=gw.cefr_level,
                topic=gw.category,
                last_game_type="word_scramble",
                first_encountered_at=now - timedelta(days=3),
                last_encountered_at=now - timedelta(hours=idx + 1),
                total_encounters=3,
                correct_attempts=1 if is_rev else 3,
                incorrect_attempts=1 if is_rev else 0,
                last_result="incorrect" if is_rev else "correct",
                knowledge_state="learning" if is_rev else "known",
                needs_review=is_rev,
            )
        )
    await db_session.commit()

    resp = await async_client.post(f"{GAMES_BASE}/word-scramble?level=B1&topic=adaptive603010&count=10&mode=new",
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    selected_ids = [w["word_id"] for w in body["words"]]
    assert len(selected_ids) == 10
    assert len(set(selected_ids)) == 10
    assert body["mix_breakdown"] == {
        "new": 6,
        "review": 3,
        "mastered": 1,
    }

    sparse_resp = await async_client.post(f"{GAMES_BASE}/word-scramble?level=B1&topic=adaptive603010&count=10&mode=new",
        headers=sparse_headers,
    )
    assert sparse_resp.status_code == 200
    sparse_body = sparse_resp.json()
    sparse_ids = [w["word_id"] for w in sparse_body["words"]]
    assert len(sparse_ids) == 10
    assert len(set(sparse_ids)) == 10
    sparse_mix = sparse_body["mix_breakdown"]
    assert sparse_mix["new"] == 3
    assert sparse_mix["review"] == 1
    assert sparse_mix["mastered"] == 6


def test_9_point_cefr_adaptive_explanations_and_memory_tip():
    """Verify all 9 explanation elements, genuine CEFR depth scaling, and zero boilerplate."""
    from app.services.game_explanation_service import (
        build_lesson_exercise_explanation,
        build_vocabulary_explanation,
    )

    exp_a1 = build_vocabulary_explanation(
        word="routine",
        definition="Things you do regularly every day.",
        translation="thói quen hằng ngày",
        cefr_level="A1",
        category="daily",
        ipa="/ruːˈtiːn/",
        part_of_speech="noun",
    )
    exp_c2 = build_vocabulary_explanation(
        word="equanimity",
        definition="Mental calmness and composure even in a difficult situation.",
        translation="sự điềm tĩnh, bình thản",
        cefr_level="C2",
        category="academic",
        ipa="/ˌek.wəˈnɪm.ə.ti/",
        part_of_speech="noun",
    )
    assert exp_a1["ipa"] == "/ruːˈtiːn/"
    assert exp_a1["part_of_speech"] == "noun"
    assert exp_a1["explanation_depth"] == "foundational"
    assert exp_c2["explanation_depth"] == "advanced"
    assert exp_a1["memory_tip"] and exp_c2["memory_tip"]
    assert exp_a1["cefr_note"] != exp_c2["cefr_note"]
    assert not any(
        "Try using" in (ex.get("en") or "")
        for ex in exp_a1["additional_examples"] + exp_c2["additional_examples"]
    )

    lesson_exp = build_lesson_exercise_explanation(
        question="She ___ in Hue since 2019.",
        correct_answer="has lived",
        options=["has lived", "lived", "is living", "lives"],
        cefr_level="B1",
        raw_explanation="Use present perfect with 'since'.",
        topic="present_perfect",
    )
    assert lesson_exp["correct_answer"] == "has lived"
    assert lesson_exp["explanation_depth"] == "intermediate"
    assert lesson_exp["memory_tip"]
    assert lesson_exp["why_correct"]
    assert lesson_exp["grammar_rule"]
    assert set(lesson_exp["option_analysis"].keys()) == {"has lived", "lived", "is living", "lives"}
    assert lesson_exp["additional_examples"]
    assert lesson_exp["common_mistakes"]


@pytest.mark.asyncio
async def test_ai_generated_vocabulary_blocked_until_verified(
    async_client: AsyncClient,
    db_session: AsyncSession,
    admin_headers: dict[str, str],
    auth_headers: dict[str, str],
):
    """AI_GENERATED entries stay hidden from learners and require confirm_ai_review on approve."""
    from app.services.vocabulary_staging_service import is_vocabulary_item_learner_eligible

    ai_item = VocabularyItem(
        id=uuid.uuid4(),
        word="aiworkflowterm",
        definition="An AI-drafted candidate awaiting human verification.",
        translation=build_translation_payload(
            vietnamese_meaning="thuật ngữ AI nháp",
            lemma="aiworkflowterm",
            inflections=["aiworkflowterm"],
            examples_en=["Reviewers inspect AI workflow terms before learners see them."],
            examples_vi=["Kiểm duyệt viên kiểm tra thuật ngữ AI trước khi học viên xem."],
            collocations=["editorial verification"],
            common_mistakes=[
                {
                    "mistake": "Publish raw AI text directly.",
                    "correction": "Verify accuracy first.",
                    "explanation_vi": "Cần kiểm chứng trước khi xuất bản.",
                }
            ],
            source_attribution={"primary_source": "AI Draft Pool"},
            license_provenance={"license": "Internal AI Draft", "redistribution_safe": True},
        ),
        pronunciation="/ˈeɪ.aɪ/",
        part_of_speech=PartOfSpeech.NOUN,
        difficulty_level=DifficultyLevel.B2,
        tags=build_tags_payload(
            topics=["technology"],
            qa_status="AI_GENERATED",
            publication_status="PUBLISHED",
            audit_status="CONFIRMED_SOURCE",
            source="AI_GENERATED",
            source_reference="Internal AI Generation Draft",
        ),
    )
    db_session.add(ai_item)
    await db_session.commit()

    assert is_vocabulary_item_learner_eligible(ai_item) is False

    learner_resp = await async_client.get(
        f"{VOCAB_BASE}/items/{ai_item.id}",
        headers=auth_headers,
    )
    assert learner_resp.status_code == 404

    blocked_resp = await async_client.post(
        f"{VOCAB_BASE}/admin/{ai_item.id}/qa-review",
        json={"action": "approve"},
        headers=admin_headers,
    )
    assert blocked_resp.status_code == 409
    assert "AI-generated vocabulary" in blocked_resp.text

    approved_resp = await async_client.post(
        f"{VOCAB_BASE}/admin/{ai_item.id}/qa-review",
        json={"action": "approve", "confirm_ai_review": True},
        headers=admin_headers,
    )
    assert approved_resp.status_code == 200
    assert approved_resp.json()["item"]["qa_status"] == "VERIFIED"
    assert approved_resp.json()["item"]["publication_status"] == "PUBLISHED"
