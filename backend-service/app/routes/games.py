"""Game API routes.

The monolithic router remains the registered implementation. Game constants,
content endpoints, and scoring endpoints intentionally live here together.
"""

import logging
import random
import re
import uuid
from datetime import datetime, timezone
from typing import Literal, Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import Boolean, Column, Integer, String, select, func, table, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.db_types import GUID, PortableJSON, TZDateTime
from app.core.dependencies import get_current_user
from app.crud.games import create_game_session, get_game_session_for_update
from app.crud.gamification import WalletCRUD
from app.models.user import User
from app.models.games import GameSession, GameWord
from app.schemas.games import (
    GameAnswerProgressRequest,
    GameAnswerProgressResponse,
    GameSessionCompleteRequest,
    GameSessionCompleteResponse,
    GameSessionProgressResponse,
    VocabularyHistoryAddToReviewResponse,
    VocabularyHistoryItemResponse,
    VocabularyHistoryListResponse,
    VocabularyHistoryStateUpdateRequest,
)
from app.services.game_encounter_service import (
    add_vocabulary_history_to_review,
    detect_game_schema_capabilities,
    get_vocabulary_history_detail,
    is_real_async_db,
    list_vocabulary_history,
    record_session_encounters,
    stable_question_key,
    update_vocabulary_history_state,
)
from app.services.game_explanation_service import (
    build_choice_explanation,
    build_matching_explanation,
    build_vocabulary_explanation,
)
from app.services.game_rotation_service import (
    GameWordCandidate,
    filter_words_by_difficulty,
    load_eligible_question_pool,
    load_eligible_word_pool,
    normalize_difficulty_tier,
    normalize_topic_filter,
    parse_word_ids_param,
    select_questions_for_round,
    select_words_for_round,
)
from app.services.game_scoring_service import (
    GameScoringError,
    is_answer_correct,
    normalize_game_answer,
    score_game,
)
from app.services.learner_error_service import record_learner_error
from app.services.game_fsrs_service import (
    record_game_grammar_lapse,
    record_game_vocab_lapse,
)
from app.services.item_effects_service import ItemEffectsService
from app.services.xp_service import award_xp_transaction, get_existing_xp_award
from app.core.cache import build_cache_key, delete_cached, invalidate_cache
from app.services import check_achievements_for_user
from app.services.streak_service import update_user_streak
from app.services.proficiency_service import ProficiencyService
from app.schemas.proficiency import ExerciseResult, ProficiencyLevel
from app.routes.proficiency import record_exercise_results_for_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/games", tags=["Games"])

GAME_SESSION_TTL_SECONDS = 2 * 60 * 60


def _session_id(session) -> str:
    return str(session.id)


def _game_session_age_seconds(session: GameSession) -> int:
    started_at = session.started_at or session.created_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    return max(0, int((datetime.now(timezone.utc) - started_at).total_seconds()))


def _game_session_expired(session: GameSession) -> bool:
    return (
        session.completed_at is None
        and _game_session_age_seconds(session) > GAME_SESSION_TTL_SECONDS
    )


def _normalize_game_answer(value: object) -> str:
    return normalize_game_answer(value)


def _stored_answer_map(session_data: dict) -> dict[str, str]:
    raw = session_data.get("submitted_answers") or {}
    if isinstance(raw, dict):
        return {str(key): str(value or "") for key, value in raw.items()}
    if isinstance(raw, list):
        return {
            str(item.get("id") or ""): str(item.get("answer") or "")
            for item in raw
            if isinstance(item, dict) and item.get("id")
        }
    return {}


def _explanation_for_expected(expected: dict) -> dict:
    explanation = expected.get("explanation")
    if isinstance(explanation, dict):
        return explanation
    return {
        "summary": str(explanation or ""),
        "rule": "",
        "example": "",
        "option_explanations": {},
    }


def _choice_explanation(
    *,
    prompt: str,
    options: list[str],
    correct_answer: str,
    rule: str,
    topic: str | None = None,
    cefr_level: str = "B1",
    vietnamese_translation: str | None = None,
    accepted_answers: list[str] | None = None,
    source_type: str = "verified_authored",
    usage_context: str | None = None,
    alternatives: list[str] | None = None,
    common_mistakes: list[str] | None = None,
    memory_tip: str | None = None,
    bilingual_examples: list[dict[str, str]] | None = None,
    grammar_rule_override: str | None = None,
) -> dict:
    return build_choice_explanation(
        prompt=prompt,
        options=options,
        correct_answer=correct_answer,
        rule=rule,
        topic=topic,
        cefr_level=cefr_level,
        vietnamese_translation=vietnamese_translation,
        accepted_answers=accepted_answers,
        source_type=source_type,
        usage_context=usage_context,
        alternatives=alternatives,
        common_mistakes=common_mistakes,
        memory_tip=memory_tip,
        bilingual_examples=bilingual_examples,
        grammar_rule_override=grammar_rule_override,
    )


def _vocabulary_explanation(
    *,
    word: str,
    definition: str,
    example: str | None,
    translation: str | None = None,
    ipa: str | None = None,
    part_of_speech: str | None = None,
    cefr_level: str = "A1",
    category: str | None = None,
    synonyms: list[str] | None = None,
    antonyms: list[str] | None = None,
    extra_examples: list[dict[str, str]] | None = None,
    common_mistakes: list[str] | None = None,
    memory_tip: str | None = None,
    usage_context: str | None = None,
    game_type: str | None = None,
    source_type: str = "verified_authored",
) -> dict:
    return build_vocabulary_explanation(
        word=word,
        definition=definition,
        example=example,
        translation=translation,
        ipa=ipa,
        part_of_speech=part_of_speech,
        cefr_level=cefr_level,
        category=category,
        synonyms=synonyms,
        antonyms=antonyms,
        extra_examples=extra_examples,
        common_mistakes=common_mistakes,
        memory_tip=memory_tip,
        usage_context=usage_context,
        game_type=game_type,
        source_type=source_type,
    )


def _progress_answer_response(
    *,
    session: GameSession,
    expected: dict,
    answer: str,
    already_submitted: bool,
) -> GameAnswerProgressResponse:
    correct_answer = str(expected.get("answer") or "")
    return GameAnswerProgressResponse(
        session_id=str(session.id),
        item_id=str(expected.get("id") or ""),
        answer=answer,
        is_correct=is_answer_correct(answer, expected),
        correct_answer=correct_answer,
        explanation=_explanation_for_expected(expected),
        already_submitted=already_submitted,
    )


GameRoundMode = Literal["new", "replay", "review"]
_LEAKED_PRE_SUBMIT_KEYS = frozenset(
    {"correct_answer", "answer", "explanation", "explanation_detail", "grammar_tip"}
)


def _sanitize_content_for_in_progress(content: dict) -> dict:
    """Strip pre-submit answers and explanations from in-progress session snapshots."""
    if not isinstance(content, dict):
        return {}
    sanitized = {
        k: v
        for k, v in content.items()
        if k not in _LEAKED_PRE_SUBMIT_KEYS
    }
    for list_key in ("questions", "words", "pairs"):
        raw_items = content.get(list_key)
        if isinstance(raw_items, list):
            clean_items = []
            for entry in raw_items:
                if not isinstance(entry, dict):
                    continue
                clean_items.append(
                    {
                        k: v
                        for k, v in entry.items()
                        if k not in _LEAKED_PRE_SUBMIT_KEYS
                    }
                )
            sanitized[list_key] = clean_items
    return sanitized


def _resolve_session_round_mode(session: GameSession) -> str:
    sdata = session.session_data if isinstance(session.session_data, dict) else {}
    mode = sdata.get("round_mode")
    if isinstance(mode, str) and mode in {"new", "replay", "review"}:
        return mode
    return "new"


def _resolve_session_source_id(session: GameSession) -> str | None:
    sdata = session.session_data if isinstance(session.session_data, dict) else {}
    src = sdata.get("source_session_id")
    return str(src) if src else None


def _resolve_round_filters(
    *,
    level: Optional[str],
    topic: Optional[str],
    difficulty: Optional[str],
    mode: str,
    source_session: GameSession | None,
    default_level: str = "A1",
) -> tuple[str, Optional[str], Optional[str]]:
    """Inherit level/topic/difficulty from source_session during review when omitted."""
    sdata = (
        source_session.session_data
        if source_session is not None and isinstance(source_session.session_data, dict)
        else {}
    )
    if level and level.strip():
        resolved_level = level.strip().upper()
    elif mode in ("replay", "review") and source_session is not None and source_session.cefr_level:
        resolved_level = source_session.cefr_level.strip().upper()
    else:
        resolved_level = default_level

    resolved_topic = normalize_topic_filter(topic)
    if resolved_topic is None and topic is None and mode == "review" and source_session is not None:
        resolved_topic = normalize_topic_filter(
            sdata.get("topic") or source_session.category
        )

    resolved_diff = normalize_difficulty_tier(difficulty)
    if resolved_diff is None and difficulty is None and mode == "review" and source_session is not None:
        resolved_diff = normalize_difficulty_tier(sdata.get("difficulty_tier"))

    return resolved_level, resolved_topic, resolved_diff


async def _load_source_session(
    db: AsyncSession,
    *,
    source_session_id: uuid.UUID | None,
    user_id: uuid.UUID,
) -> GameSession | None:
    if source_session_id is None or not is_real_async_db(db):
        return None
    res = await db.execute(
        select(GameSession).where(GameSession.id == source_session_id)
    )
    src = res.scalar_one_or_none()
    if src is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source game session not found.",
        )
    if src.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Source game session belongs to another user.",
        )
    return src


async def _persist_round_columns(
    db: AsyncSession,
    *,
    session: GameSession,
    round_mode: str,
    source_session_id: uuid.UUID | None,
    caps,
) -> None:
    if not caps.has_session_integrity_cols or not is_real_async_db(db):
        return
    try:
        async with db.begin_nested():
            await db.execute(
                update(GameSession)
                .where(GameSession.id == session.id)
                .values(
                    round_mode=round_mode,
                    source_session_id=source_session_id,
                )
            )
        await db.commit()
    except Exception:
        logger.warning("Could not persist round metadata columns for session %s", session.id)


_LEGACY_GAME_SESSIONS_TABLE = table(
    "game_sessions",
    Column("id", GUID()),
    Column("user_id", GUID()),
    Column("game_type", String(50)),
    Column("score", Integer),
    Column("total_questions", Integer),
    Column("correct_answers", Integer),
    Column("xp_earned", Integer),
    Column("cefr_level", String(2)),
    Column("category", String(50)),
    Column("duration_seconds", Integer),
    Column("started_at", TZDateTime),
    Column("completed_at", TZDateTime),
    Column("xp_awarded", Boolean),
    Column("session_data", PortableJSON),
    Column("created_at", TZDateTime),
)


async def _create_game_session_safe(
    db: AsyncSession,
    *,
    caps,
    user_id: uuid.UUID,
    game_type: str,
    cefr_level: str,
    expected_items: list[dict],
    category: str | None = None,
    session_metadata: dict | None = None,
    content_snapshot: dict | None = None,
) -> GameSession:
    """Create a GameSession safely on both migrated and unmigrated databases."""
    if caps.has_session_integrity_cols or not is_real_async_db(db):
        return await create_game_session(
            db,
            user_id=user_id,
            game_type=game_type,
            cefr_level=cefr_level,
            expected_items=expected_items,
            category=category,
            session_metadata=session_metadata,
            content_snapshot=content_snapshot,
        )

    now = datetime.now(timezone.utc)
    session_id = uuid.uuid4()
    payload = {
        "expected_items": expected_items,
        "submitted_answers": {},
        "content_snapshot": content_snapshot or {},
        **(session_metadata or {}),
    }
    await db.execute(
        _LEGACY_GAME_SESSIONS_TABLE.insert().values(
            id=session_id,
            user_id=user_id,
            game_type=game_type,
            score=0,
            total_questions=len(expected_items),
            correct_answers=0,
            xp_earned=0,
            cefr_level=cefr_level,
            category=category,
            duration_seconds=None,
            started_at=now,
            completed_at=None,
            xp_awarded=False,
            session_data=payload,
            created_at=now,
        )
    )
    await db.commit()
    return GameSession(
        id=session_id,
        user_id=user_id,
        game_type=game_type,
        cefr_level=cefr_level,
        category=category,
        total_questions=len(expected_items),
        started_at=now,
        created_at=now,
        session_data=payload,
    )


def _compute_fair_game_gems(
    *,
    game_type: str,
    round_mode: str,
    correct_count: int,
    total_count: int,
    accuracy: float,
) -> int:
    if round_mode == "replay" or total_count <= 0 or correct_count <= 0:
        return 0
    if accuracy >= 100.0:
        return 2 if game_type == "hangman" else 3
    if accuracy >= 80.0:
        return 2
    if accuracy >= 60.0:
        return 1
    return 0

# ── CEFR Timer / XP Config ────────────────────────────────────────────────────

TIMER_BY_LEVEL = {
    "A1": 90, "A2": 90,
    "B1": 60, "B2": 60,
    "C1": 45, "C2": 45,
}

XP_BY_LEVEL = {
    "A1": 10, "A2": 10,
    "B1": 15, "B2": 20,
    "C1": 25, "C2": 30,
}

VALID_CEFR_LEVELS = {"A1", "A2", "B1", "B2", "C1", "C2"}

# ── Embedded Seed Words ───────────────────────────────────────────────────────
# Used to auto-seed DB if empty. Covers A1-C1 levels, multiple categories.

GAME_WORDS_SEED = [
    # ── A1 ───────────────────────────────────────────────────────────────────
    {"word": "cat",    "definition": "A small furry animal kept as a pet",            "hint": "Common house pet",                    "cefr_level": "A1", "category": "animals",    "letter_count": 3,  "xp_value": 5,  "ipa_pronunciation": "/kæt/",              "example_sentence": "The cat sat on the mat.",                "synonyms": ["kitten"],              "vietnamese_translation": "con mèo"},
    {"word": "dog",    "definition": "A domestic animal often kept as a pet",          "hint": "Man's best friend",                   "cefr_level": "A1", "category": "animals",    "letter_count": 3,  "xp_value": 5,  "ipa_pronunciation": "/dɒɡ/",              "example_sentence": "My dog likes to play fetch.",            "synonyms": ["puppy"],               "vietnamese_translation": "con chó"},
    {"word": "book",   "definition": "A set of printed pages bound together",          "hint": "You read it",                         "cefr_level": "A1", "category": "objects",    "letter_count": 4,  "xp_value": 5,  "ipa_pronunciation": "/bʊk/",              "example_sentence": "I read a book every night.",             "synonyms": ["volume"],              "vietnamese_translation": "quyển sách"},
    {"word": "house",  "definition": "A building where people live",                   "hint": "A place where you live",              "cefr_level": "A1", "category": "home",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/haʊs/",             "example_sentence": "We live in a big house.",                "synonyms": ["home", "dwelling"],    "vietnamese_translation": "ngôi nhà"},
    {"word": "apple",  "definition": "A round fruit with red or green skin",           "hint": "A common fruit",                      "cefr_level": "A1", "category": "food",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/ˈæpl/",             "example_sentence": "She eats an apple every day.",           "synonyms": [],                      "vietnamese_translation": "quả táo"},
    {"word": "water",  "definition": "A clear liquid that we drink",                   "hint": "You drink this every day",            "cefr_level": "A1", "category": "food",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/ˈwɔːtər/",          "example_sentence": "Drink eight glasses of water a day.",    "synonyms": ["liquid"],              "vietnamese_translation": "nước"},
    {"word": "school", "definition": "A place where children go to learn",             "hint": "Where students study",               "cefr_level": "A1", "category": "education",  "letter_count": 6,  "xp_value": 8,  "ipa_pronunciation": "/skuːl/",             "example_sentence": "The school opens at eight o'clock.",     "synonyms": ["academy"],             "vietnamese_translation": "trường học"},
    {"word": "happy",  "definition": "Feeling or showing pleasure",                    "hint": "Opposite of sad",                     "cefr_level": "A1", "category": "emotions",   "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/ˈhæpi/",            "example_sentence": "I am happy to meet you.",                "synonyms": ["glad", "joyful"],      "vietnamese_translation": "vui vẻ"},
    {"word": "chair",  "definition": "A piece of furniture to sit on",                 "hint": "You sit on this",                     "cefr_level": "A1", "category": "home",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/tʃeər/",            "example_sentence": "Please take a chair and sit down.",      "synonyms": ["seat"],                "vietnamese_translation": "cái ghế"},
    {"word": "bread",  "definition": "A food made from flour and baked",               "hint": "A staple food",                       "cefr_level": "A1", "category": "food",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/bred/",              "example_sentence": "I had bread and butter for breakfast.",  "synonyms": [],                      "vietnamese_translation": "bánh mì"},
    {"word": "table",  "definition": "A piece of furniture with a flat top and legs",  "hint": "You eat meals at this",               "cefr_level": "A1", "category": "home",       "letter_count": 5,  "xp_value": 8,  "ipa_pronunciation": "/ˈteɪbl/",           "example_sentence": "Put the books on the table.",            "synonyms": ["desk"],                "vietnamese_translation": "cái bàn"},
    {"word": "car",    "definition": "A motor vehicle with four wheels",               "hint": "A common means of transport",         "cefr_level": "A1", "category": "transport",  "letter_count": 3,  "xp_value": 5,  "ipa_pronunciation": "/kɑːr/",             "example_sentence": "He drives his car to work.",             "synonyms": ["automobile"],          "vietnamese_translation": "xe ô tô"},
    # ── A2 ───────────────────────────────────────────────────────────────────
    {"word": "travel",   "definition": "To go from one place to another",               "hint": "What tourists do",                    "cefr_level": "A2", "category": "travel",     "letter_count": 6,  "xp_value": 10, "ipa_pronunciation": "/ˈtrævl/",           "example_sentence": "She loves to travel around Asia.",       "synonyms": ["journey", "trip"],     "vietnamese_translation": "du lịch"},
    {"word": "garden",   "definition": "An area of land for growing plants",            "hint": "You grow flowers here",               "cefr_level": "A2", "category": "home",       "letter_count": 6,  "xp_value": 10, "ipa_pronunciation": "/ˈɡɑːdn/",          "example_sentence": "My grandmother has a beautiful garden.", "synonyms": ["yard"],                "vietnamese_translation": "khu vườn"},
    {"word": "family",   "definition": "A group of related people living together",     "hint": "Parents and children",               "cefr_level": "A2", "category": "people",     "letter_count": 6,  "xp_value": 10, "ipa_pronunciation": "/ˈfæmɪli/",         "example_sentence": "My family gathers every Sunday.",        "synonyms": ["relatives"],           "vietnamese_translation": "gia đình"},
    {"word": "kitchen",  "definition": "A room where food is prepared",                 "hint": "You cook here",                       "cefr_level": "A2", "category": "home",       "letter_count": 7,  "xp_value": 10, "ipa_pronunciation": "/ˈkɪtʃɪn/",         "example_sentence": "She is cooking in the kitchen.",         "synonyms": [],                      "vietnamese_translation": "nhà bếp"},
    {"word": "museum",   "definition": "A building displaying objects of history or art","hint": "A cultural place to visit",           "cefr_level": "A2", "category": "travel",     "letter_count": 6,  "xp_value": 10, "ipa_pronunciation": "/mjuːˈziːəm/",       "example_sentence": "We visited the natural history museum.", "synonyms": ["gallery"],             "vietnamese_translation": "bảo tàng"},
    {"word": "weather",  "definition": "The climate conditions at a given time",        "hint": "Rain, sun, or snow",                  "cefr_level": "A2", "category": "nature",     "letter_count": 7,  "xp_value": 10, "ipa_pronunciation": "/ˈweðər/",           "example_sentence": "The weather today is very cold.",        "synonyms": ["climate"],             "vietnamese_translation": "thời tiết"},
    {"word": "healthy",  "definition": "In good physical condition",                    "hint": "The opposite of sick",                "cefr_level": "A2", "category": "health",     "letter_count": 7,  "xp_value": 10, "ipa_pronunciation": "/ˈhelθi/",           "example_sentence": "Eating vegetables keeps you healthy.",   "synonyms": ["fit", "well"],         "vietnamese_translation": "khỏe mạnh"},
    {"word": "library",  "definition": "A building where books are kept for public use","hint": "Borrow books here",                    "cefr_level": "A2", "category": "education",  "letter_count": 7,  "xp_value": 10, "ipa_pronunciation": "/ˈlaɪbrəri/",        "example_sentence": "She goes to the library every week.",    "synonyms": [],                      "vietnamese_translation": "thư viện"},
    # ── B1 ───────────────────────────────────────────────────────────────────
    {"word": "adventure",    "definition": "An exciting experience or undertaking",          "hint": "Something exciting",               "cefr_level": "B1", "category": "travel",     "letter_count": 9,  "xp_value": 15, "ipa_pronunciation": "/ədˈventʃər/",       "example_sentence": "Life is a great adventure.",             "synonyms": ["expedition"],                    "vietnamese_translation": "cuộc phiêu lưu"},
    {"word": "knowledge",    "definition": "Information and skills acquired through experience","hint": "What you gain by learning",     "cefr_level": "B1", "category": "education",  "letter_count": 9,  "xp_value": 15, "ipa_pronunciation": "/ˈnɒlɪdʒ/",         "example_sentence": "Knowledge is power.",                    "synonyms": ["wisdom", "understanding"],       "vietnamese_translation": "kiến thức"},
    {"word": "necessary",    "definition": "Needed or required",                              "hint": "Cannot be done without",           "cefr_level": "B1", "category": "adjectives", "letter_count": 9,  "xp_value": 15, "ipa_pronunciation": "/ˈnesəseri/",        "example_sentence": "It is necessary to wear a helmet.",      "synonyms": ["essential", "required"],         "vietnamese_translation": "cần thiết"},
    {"word": "environment",  "definition": "The natural world around us",                    "hint": "Nature and surroundings",          "cefr_level": "B1", "category": "nature",     "letter_count": 11, "xp_value": 18, "ipa_pronunciation": "/ɪnˈvaɪrənmənt/",    "example_sentence": "We must protect the environment.",       "synonyms": ["surroundings", "nature"],        "vietnamese_translation": "môi trường"},
    {"word": "government",   "definition": "The group of people who control a country",      "hint": "Rules a country",                  "cefr_level": "B1", "category": "society",    "letter_count": 10, "xp_value": 18, "ipa_pronunciation": "/ˈɡʌvərnmənt/",      "example_sentence": "The government raised taxes.",           "synonyms": ["administration", "authority"],   "vietnamese_translation": "chính phủ"},
    {"word": "education",    "definition": "The process of teaching and learning",           "hint": "What schools provide",             "cefr_level": "B1", "category": "education",  "letter_count": 9,  "xp_value": 15, "ipa_pronunciation": "/ˌedʒʊˈkeɪʃn/",      "example_sentence": "Education is the key to success.",       "synonyms": ["schooling", "training"],         "vietnamese_translation": "giáo dục"},
    {"word": "beautiful",    "definition": "Pleasing the senses or mind aesthetically",      "hint": "Very attractive",                  "cefr_level": "B1", "category": "adjectives", "letter_count": 9,  "xp_value": 15, "ipa_pronunciation": "/ˈbjuːtɪfl/",        "example_sentence": "What a beautiful sunset!",               "synonyms": ["gorgeous", "lovely"],            "vietnamese_translation": "đẹp"},
    {"word": "successful",   "definition": "Achieving a desired goal or result",             "hint": "Having achieved your goals",       "cefr_level": "B1", "category": "adjectives", "letter_count": 10, "xp_value": 18, "ipa_pronunciation": "/səkˈsesfʊl/",       "example_sentence": "She became a successful author.",        "synonyms": ["accomplished", "prosperous"],    "vietnamese_translation": "thành công"},
    # ── B2 ───────────────────────────────────────────────────────────────────
    {"word": "enormous",      "definition": "Extremely large in size or amount",             "hint": "Very big",                         "cefr_level": "B2", "category": "adjectives", "letter_count": 8,  "xp_value": 20, "ipa_pronunciation": "/ɪˈnɔːməs/",        "example_sentence": "An enormous crowd gathered outside.",    "synonyms": ["huge", "gigantic", "vast"],       "vietnamese_translation": "khổng lồ"},
    {"word": "purchase",      "definition": "To buy something",                              "hint": "To acquire by paying",             "cefr_level": "B2", "category": "business",   "letter_count": 8,  "xp_value": 20, "ipa_pronunciation": "/ˈpɜːtʃəs/",        "example_sentence": "I need to purchase a new laptop.",       "synonyms": ["buy", "acquire"],                "vietnamese_translation": "mua"},
    {"word": "ancient",       "definition": "Very old, belonging to the distant past",       "hint": "From long ago",                    "cefr_level": "B2", "category": "history",    "letter_count": 7,  "xp_value": 20, "ipa_pronunciation": "/ˈeɪnʃənt/",        "example_sentence": "They explored the ancient ruins.",       "synonyms": ["old", "archaic"],                "vietnamese_translation": "cổ đại"},
    {"word": "journey",       "definition": "An act of traveling from one place to another", "hint": "A long trip",                      "cefr_level": "B2", "category": "travel",     "letter_count": 7,  "xp_value": 20, "ipa_pronunciation": "/ˈdʒɜːni/",         "example_sentence": "The journey took over ten hours.",       "synonyms": ["trip", "voyage"],                "vietnamese_translation": "hành trình"},
    {"word": "accomplish",    "definition": "To achieve or complete something successfully", "hint": "To reach a goal",                  "cefr_level": "B2", "category": "verbs",      "letter_count": 10, "xp_value": 20, "ipa_pronunciation": "/əˈkɒmplɪʃ/",       "example_sentence": "She accomplished her dream.",            "synonyms": ["achieve", "fulfill"],            "vietnamese_translation": "hoàn thành"},
    {"word": "accommodation", "definition": "A place to stay such as a room or house",      "hint": "Where you stay when travelling",   "cefr_level": "B2", "category": "travel",     "letter_count": 13, "xp_value": 25, "ipa_pronunciation": "/əˌkɒməˈdeɪʃn/",    "example_sentence": "The hotel accommodation was excellent.", "synonyms": ["lodging", "housing"],            "vietnamese_translation": "chỗ ở"},
    # ── C1 ───────────────────────────────────────────────────────────────────
    {"word": "sophisticated", "definition": "Having refined knowledge or tastes",            "hint": "Cultured and worldly",             "cefr_level": "C1", "category": "adjectives", "letter_count": 13, "xp_value": 30, "ipa_pronunciation": "/səˈfɪstɪkeɪtɪd/",  "example_sentence": "Her taste in art is very sophisticated.","synonyms": ["refined", "worldly"],            "vietnamese_translation": "tinh tế"},
    {"word": "unprecedented", "definition": "Never done or known before",                    "hint": "Totally new and unique",           "cefr_level": "C1", "category": "adjectives", "letter_count": 13, "xp_value": 30, "ipa_pronunciation": "/ʌnˈpresɪdentɪd/",  "example_sentence": "The storm caused unprecedented damage.", "synonyms": ["unheard-of", "novel"],           "vietnamese_translation": "chưa từng có"},
    {"word": "conscientious", "definition": "Wishing to do one's work or duty well",        "hint": "Careful and thorough",             "cefr_level": "C1", "category": "adjectives", "letter_count": 13, "xp_value": 30, "ipa_pronunciation": "/ˌkɒnʃiˈenʃəs/",    "example_sentence": "She is a conscientious worker.",         "synonyms": ["diligent", "thorough"],          "vietnamese_translation": "tận tâm"},
    {"word": "ambiguous",     "definition": "Open to more than one interpretation",         "hint": "Can mean more than one thing",     "cefr_level": "C1", "category": "adjectives", "letter_count": 9,  "xp_value": 25, "ipa_pronunciation": "/æmˈbɪɡjuəs/",      "example_sentence": "The contract clause was ambiguous.",     "synonyms": ["unclear", "vague"],              "vietnamese_translation": "mơ hồ"},
    # ── C2 ───────────────────────────────────────────────────────────────────
    {"word": "meticulous",      "definition": "Showing very careful attention to detail",              "hint": "Extremely careful and precise",       "cefr_level": "C2", "category": "adjectives", "letter_count": 10, "xp_value": 35, "ipa_pronunciation": "/məˈtɪkjələs/",      "example_sentence": "The editor kept meticulous records of every revision.", "synonyms": ["scrupulous", "thorough"],       "vietnamese_translation": "tỉ mỉ"},
    {"word": "ubiquitous",      "definition": "Present, appearing, or found everywhere",               "hint": "Seemingly everywhere",                 "cefr_level": "C2", "category": "adjectives", "letter_count": 10, "xp_value": 35, "ipa_pronunciation": "/juːˈbɪkwɪtəs/",     "example_sentence": "Smartphones have become ubiquitous in urban life.",     "synonyms": ["omnipresent", "pervasive"],     "vietnamese_translation": "có mặt khắp nơi"},
    {"word": "unequivocal",     "definition": "Leaving no doubt; clear and unambiguous",                "hint": "Completely clear and certain",         "cefr_level": "C2", "category": "adjectives", "letter_count": 11, "xp_value": 35, "ipa_pronunciation": "/ˌʌnɪˈkwɪvəkl/",    "example_sentence": "The committee gave its unequivocal support to the plan.","synonyms": ["unambiguous", "definite"],       "vietnamese_translation": "rõ ràng, dứt khoát"},
    {"word": "juxtapose",       "definition": "To place things together to emphasize their contrast",   "hint": "Place side by side for comparison",    "cefr_level": "C2", "category": "verbs",      "letter_count": 9,  "xp_value": 35, "ipa_pronunciation": "/ˌdʒʌkstəˈpəʊz/",   "example_sentence": "The exhibition juxtaposes modern photographs with ancient maps.", "synonyms": ["contrast", "compare"],     "vietnamese_translation": "đặt cạnh nhau để đối chiếu"},
    {"word": "ephemeral",       "definition": "Lasting for only a very short time",                      "hint": "Brief and short-lived",                "cefr_level": "C2", "category": "adjectives", "letter_count": 9,  "xp_value": 35, "ipa_pronunciation": "/ɪˈfemərəl/",       "example_sentence": "Online fame can be surprisingly ephemeral.",             "synonyms": ["transient", "fleeting"],        "vietnamese_translation": "ngắn ngủi"},
    {"word": "idiosyncratic",   "definition": "Distinctive or peculiar to an individual",               "hint": "Unique to one person or thing",        "cefr_level": "C2", "category": "adjectives", "letter_count": 13, "xp_value": 35, "ipa_pronunciation": "/ˌɪdiəsɪŋˈkrætɪk/", "example_sentence": "Her idiosyncratic writing style is instantly recognizable.", "synonyms": ["distinctive", "peculiar"], "vietnamese_translation": "đặc trưng riêng"},
]

# ── Hangman Fallback Words ─────────────────────────────────────────────────────
# Used when the game_words table is completely empty.

HANGMAN_FALLBACK_WORDS = [
    {"word": "cat",     "category": "animals",   "hint": "Common house pet",            "definition": "A small furry animal kept as a pet",             "letter_count": 3,  "xp_value": 5,  "cefr_level": "A1"},
    {"word": "book",    "category": "objects",   "hint": "You read it",                 "definition": "A set of printed pages bound together",           "letter_count": 4,  "xp_value": 5,  "cefr_level": "A1"},
    {"word": "apple",   "category": "food",      "hint": "A red or green fruit",        "definition": "A round fruit with red or green skin",            "letter_count": 5,  "xp_value": 8,  "cefr_level": "A1"},
    {"word": "school",  "category": "education", "hint": "Where students go to learn",  "definition": "A place where children go to learn",              "letter_count": 6,  "xp_value": 8,  "cefr_level": "A1"},
    {"word": "garden",  "category": "home",      "hint": "Outdoor area with plants",    "definition": "An area of land for growing plants",              "letter_count": 6,  "xp_value": 10, "cefr_level": "A2"},
    {"word": "travel",  "category": "travel",    "hint": "What tourists do",            "definition": "To go from one place to another",                 "letter_count": 6,  "xp_value": 10, "cefr_level": "A2"},
    {"word": "museum",  "category": "travel",    "hint": "Cultural place to visit",     "definition": "A building displaying objects of history or art", "letter_count": 6,  "xp_value": 10, "cefr_level": "A2"},
    {"word": "journey", "category": "travel",    "hint": "A long trip",                 "definition": "An act of traveling from one place to another",   "letter_count": 7,  "xp_value": 20, "cefr_level": "B2"},
    {"word": "ambiguous", "category": "adjectives", "hint": "Open to several meanings", "definition": "Open to more than one interpretation", "letter_count": 9, "xp_value": 25, "cefr_level": "C1", "example_sentence": "The contract clause was ambiguous."},
    {"word": "meticulous", "category": "adjectives", "hint": "Extremely careful", "definition": "Showing very careful attention to detail", "letter_count": 10, "xp_value": 35, "cefr_level": "C2", "example_sentence": "The editor kept meticulous records."},
]

# ── Fill in the Blank Question Bank ───────────────────────────────────────────
# Completely separate from the grammar quiz bank.
# Topics per level:
#   A1 → present simple, to be, possessives
#   A2 → past simple, going to
#   B1 → present perfect, modals
#   B2 → passive, conditionals
#
# Each entry: sentence (with '___'), options (4), correct_answer (str),
#             grammar_tip, cefr_level

FILL_BLANK_BANK: dict = {
    "A1": [
        {
            "sentence": "She ___ a teacher.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "grammar_tip": "To be: I am / You are / He/She/It is.",
            "cefr_level": "A1",
        },
        {
            "sentence": "I ___ from Vietnam.",
            "options": ["am", "is", "are", "be"],
            "correct_answer": "am",
            "grammar_tip": "To be: always use 'am' with 'I'.",
            "cefr_level": "A1",
        },
        {
            "sentence": "They ___ students.",
            "options": ["are", "is", "am", "be"],
            "correct_answer": "are",
            "grammar_tip": "To be: They/We/You are (plural subjects).",
            "cefr_level": "A1",
        },
        {
            "sentence": "He ___ to school every day.",
            "options": ["goes", "go", "going", "gone"],
            "correct_answer": "goes",
            "grammar_tip": "Present Simple: He/She/It + verb + -s/-es.",
            "cefr_level": "A1",
        },
        {
            "sentence": "We ___ tennis on weekends.",
            "options": ["play", "plays", "playing", "played"],
            "correct_answer": "play",
            "grammar_tip": "Present Simple: I/You/We/They + base verb (no -s).",
            "cefr_level": "A1",
        },
        {
            "sentence": "___ you like coffee?",
            "options": ["Do", "Does", "Did", "Are"],
            "correct_answer": "Do",
            "grammar_tip": "Yes/No questions: Do + I/you/we/they + base verb?",
            "cefr_level": "A1",
        },
        {
            "sentence": "This is ___ book.",
            "options": ["my", "me", "I", "mine"],
            "correct_answer": "my",
            "grammar_tip": "Possessive adjectives: my, your, his, her, its, our, their.",
            "cefr_level": "A1",
        },
        {
            "sentence": "That bag is ___.",
            "options": ["hers", "her", "she", "herself"],
            "correct_answer": "hers",
            "grammar_tip": "Possessive pronouns: mine, yours, his, hers, ours, theirs.",
            "cefr_level": "A1",
        },
        {
            "sentence": "I have ___ apple.",
            "options": ["an", "a", "the", "—"],
            "correct_answer": "an",
            "grammar_tip": "Use 'an' before vowel sounds (a, e, i, o, u).",
            "cefr_level": "A1",
        },
        {
            "sentence": "She doesn't ___ football.",
            "options": ["like", "likes", "liked", "liking"],
            "correct_answer": "like",
            "grammar_tip": "After doesn't/don't, always use the base form of the verb.",
            "cefr_level": "A1",
        },
        {
            "sentence": "There ___ a cat on the chair.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "grammar_tip": "There is (singular noun) / There are (plural noun).",
            "cefr_level": "A1",
        },
        {
            "sentence": "___ coat is this?",
            "options": ["Whose", "Who", "Which", "What"],
            "correct_answer": "Whose",
            "grammar_tip": "'Whose' asks about ownership of something.",
            "cefr_level": "A1",
        },
        {
            "sentence": "The cat drinks ___ milk.",
            "options": ["its", "it", "their", "his"],
            "correct_answer": "its",
            "grammar_tip": "Use 'its' (no apostrophe) for an animal or thing.",
            "cefr_level": "A1",
        },
        {
            "sentence": "He ___ a doctor.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "grammar_tip": "To be: He/She/It is (3rd person singular).",
            "cefr_level": "A1",
        },
    ],
    "A2": [
        {
            "sentence": "She ___ her homework yesterday.",
            "options": ["did", "do", "does", "done"],
            "correct_answer": "did",
            "grammar_tip": "Past Simple: use 'did' as auxiliary in questions/negatives.",
            "cefr_level": "A2",
        },
        {
            "sentence": "I ___ to Paris last year.",
            "options": ["went", "go", "gone", "going"],
            "correct_answer": "went",
            "grammar_tip": "Past Simple of 'go' is the irregular form 'went'.",
            "cefr_level": "A2",
        },
        {
            "sentence": "He ___ TV all evening.",
            "options": ["watched", "watch", "watching", "watches"],
            "correct_answer": "watched",
            "grammar_tip": "Past Simple regular verbs: base verb + -ed.",
            "cefr_level": "A2",
        },
        {
            "sentence": "We ___ not eat out last night.",
            "options": ["did", "do", "does", "were"],
            "correct_answer": "did",
            "grammar_tip": "Negative Past Simple: did not (didn't) + base verb.",
            "cefr_level": "A2",
        },
        {
            "sentence": "She ___ going to visit her parents next Sunday.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "grammar_tip": "Be going to: am/is/are + going to + base verb (future plan).",
            "cefr_level": "A2",
        },
        {
            "sentence": "They ___ going to study tonight.",
            "options": ["are", "is", "am", "be"],
            "correct_answer": "are",
            "grammar_tip": "Be going to with plural subject: They/We/You are going to.",
            "cefr_level": "A2",
        },
        {
            "sentence": "I ___ going to cook dinner later.",
            "options": ["am", "is", "are", "be"],
            "correct_answer": "am",
            "grammar_tip": "Be going to: I am going to.",
            "cefr_level": "A2",
        },
        {
            "sentence": "___ you at school yesterday?",
            "options": ["Were", "Was", "Are", "Did"],
            "correct_answer": "Were",
            "grammar_tip": "Past of 'to be': I/He/She/It was; You/We/They were.",
            "cefr_level": "A2",
        },
        {
            "sentence": "The film ___ very long.",
            "options": ["was", "were", "is", "are"],
            "correct_answer": "was",
            "grammar_tip": "Past of 'to be' for singular: was.",
            "cefr_level": "A2",
        },
        {
            "sentence": "She is the ___ student in class.",
            "options": ["best", "better", "good", "most good"],
            "correct_answer": "best",
            "grammar_tip": "Superlative of 'good' is 'best' (irregular form).",
            "cefr_level": "A2",
        },
        {
            "sentence": "He ran ___ than his brother.",
            "options": ["faster", "fast", "fastest", "more fast"],
            "correct_answer": "faster",
            "grammar_tip": "Comparative of short adjectives/adverbs: add -er.",
            "cefr_level": "A2",
        },
        {
            "sentence": "I will call you ___ I arrive.",
            "options": ["when", "while", "during", "since"],
            "correct_answer": "when",
            "grammar_tip": "Time clauses: use 'when' + present simple for future events.",
            "cefr_level": "A2",
        },
        {
            "sentence": "We ___ going to buy a new car next month.",
            "options": ["are", "is", "am", "were"],
            "correct_answer": "are",
            "grammar_tip": "Be going to: We are going to (future plan).",
            "cefr_level": "A2",
        },
        {
            "sentence": "___ did you go on holiday last summer?",
            "options": ["Where", "When", "What", "Who"],
            "correct_answer": "Where",
            "grammar_tip": "'Where' asks about a place.",
            "cefr_level": "A2",
        },
    ],
    "B1": [
        {
            "sentence": "I ___ never been to Japan.",
            "options": ["have", "has", "had", "did"],
            "correct_answer": "have",
            "grammar_tip": "Present Perfect: have/has + past participle. 'Never' is common with PP.",
            "cefr_level": "B1",
        },
        {
            "sentence": "She ___ just finished her project.",
            "options": ["has", "have", "had", "did"],
            "correct_answer": "has",
            "grammar_tip": "Present Perfect: He/She/It has + past participle.",
            "cefr_level": "B1",
        },
        {
            "sentence": "They ___ lived here since 2010.",
            "options": ["have", "has", "had", "did"],
            "correct_answer": "have",
            "grammar_tip": "Use Present Perfect with 'since' (a point in time).",
            "cefr_level": "B1",
        },
        {
            "sentence": "You ___ wear a seatbelt — it's the law.",
            "options": ["must", "might", "could", "would"],
            "correct_answer": "must",
            "grammar_tip": "'Must' expresses strong obligation or necessity.",
            "cefr_level": "B1",
        },
        {
            "sentence": "She ___ speak three languages fluently.",
            "options": ["can", "must", "should", "would"],
            "correct_answer": "can",
            "grammar_tip": "'Can' expresses ability.",
            "cefr_level": "B1",
        },
        {
            "sentence": "You ___ study harder if you want to pass.",
            "options": ["should", "would", "might", "can"],
            "correct_answer": "should",
            "grammar_tip": "'Should' gives advice or recommendation.",
            "cefr_level": "B1",
        },
        {
            "sentence": "He ___ have been working all day — he looks exhausted.",
            "options": ["must", "can", "should", "would"],
            "correct_answer": "must",
            "grammar_tip": "'Must have + PP' = strong deduction about the past.",
            "cefr_level": "B1",
        },
        {
            "sentence": "How long ___ you known her?",
            "options": ["have", "has", "had", "did"],
            "correct_answer": "have",
            "grammar_tip": "Present Perfect question: How long have you...?",
            "cefr_level": "B1",
        },
        {
            "sentence": "I ___ already eaten, thank you.",
            "options": ["have", "had", "has", "did"],
            "correct_answer": "have",
            "grammar_tip": "Present Perfect with 'already': have/has + already + PP.",
            "cefr_level": "B1",
        },
        {
            "sentence": "We ___ finish this project by Friday.",
            "options": ["need to", "needs to", "needed to", "need"],
            "correct_answer": "need to",
            "grammar_tip": "'Need to' expresses necessity (We = plural, no -s).",
            "cefr_level": "B1",
        },
        {
            "sentence": "Have you ___ seen such a beautiful sunset?",
            "options": ["ever", "never", "already", "yet"],
            "correct_answer": "ever",
            "grammar_tip": "'Ever' in PP questions = at any time in your life.",
            "cefr_level": "B1",
        },
        {
            "sentence": "She ___ not come tomorrow — she has a fever.",
            "options": ["might", "can", "shall", "must"],
            "correct_answer": "might",
            "grammar_tip": "'Might' expresses possibility (less certain than 'may').",
            "cefr_level": "B1",
        },
        {
            "sentence": "He has been learning English ___ five years.",
            "options": ["for", "since", "during", "from"],
            "correct_answer": "for",
            "grammar_tip": "Use 'for' with duration; 'since' with a starting point.",
            "cefr_level": "B1",
        },
    ],
    "B2": [
        {
            "sentence": "The letter ___ by the manager yesterday.",
            "options": ["was signed", "signed", "has signed", "is signed"],
            "correct_answer": "was signed",
            "grammar_tip": "Past Passive: was/were + past participle.",
            "cefr_level": "B2",
        },
        {
            "sentence": "This bridge ___ in the 19th century.",
            "options": ["was built", "built", "has built", "is built"],
            "correct_answer": "was built",
            "grammar_tip": "Past Passive singular subject: was + past participle.",
            "cefr_level": "B2",
        },
        {
            "sentence": "If I ___ more time, I would travel the world.",
            "options": ["had", "have", "will have", "having"],
            "correct_answer": "had",
            "grammar_tip": "2nd Conditional: If + past simple, would + base verb.",
            "cefr_level": "B2",
        },
        {
            "sentence": "If she ___ studied harder, she would have passed the exam.",
            "options": ["had", "has", "would", "did"],
            "correct_answer": "had",
            "grammar_tip": "3rd Conditional: If + had + PP, would have + PP.",
            "cefr_level": "B2",
        },
        {
            "sentence": "New policies ___ being introduced next month.",
            "options": ["are", "is", "were", "has been"],
            "correct_answer": "are",
            "grammar_tip": "Present Continuous Passive: am/is/are + being + PP.",
            "cefr_level": "B2",
        },
        {
            "sentence": "The results have ___ yet been announced.",
            "options": ["not", "never", "already", "just"],
            "correct_answer": "not",
            "grammar_tip": "Passive Present Perfect with 'yet': have not + been + PP.",
            "cefr_level": "B2",
        },
        {
            "sentence": "If I were you, I ___ take that job offer.",
            "options": ["would", "will", "could", "should"],
            "correct_answer": "would",
            "grammar_tip": "2nd Conditional advice: If I were you, I would...",
            "cefr_level": "B2",
        },
        {
            "sentence": "A new hospital ___ built in our city right now.",
            "options": ["is being", "is be", "was being", "has been"],
            "correct_answer": "is being",
            "grammar_tip": "Present Continuous Passive: is/are + being + PP.",
            "cefr_level": "B2",
        },
        {
            "sentence": "Unless you hurry, you ___ miss the train.",
            "options": ["will", "would", "might", "could"],
            "correct_answer": "will",
            "grammar_tip": "'Unless' = if not. Use present simple + will in main clause.",
            "cefr_level": "B2",
        },
        {
            "sentence": "The package ___ delivered by noon tomorrow.",
            "options": ["will be", "is", "was", "has been"],
            "correct_answer": "will be",
            "grammar_tip": "Future Passive: will be + past participle.",
            "cefr_level": "B2",
        },
        {
            "sentence": "She ___ have warned us if she had known.",
            "options": ["would", "will", "could", "can"],
            "correct_answer": "would",
            "grammar_tip": "3rd Conditional result clause: would have + PP.",
            "cefr_level": "B2",
        },
        {
            "sentence": "The experiment ___ conducted under strict conditions.",
            "options": ["was", "is", "has", "did"],
            "correct_answer": "was",
            "grammar_tip": "Past Passive: was + past participle.",
            "cefr_level": "B2",
        },
        {
            "sentence": "Provided that you ___ hard, you will succeed.",
            "options": ["work", "worked", "will work", "working"],
            "correct_answer": "work",
            "grammar_tip": "'Provided that' acts like 'if': use present simple for future.",
            "cefr_level": "B2",
        },
    ],
    "C1": [
        {
            "sentence": "Not until the meeting ended ___ the scale of the problem.",
            "options": ["did we understand", "we understood", "we did understand", "had we understood"],
            "correct_answer": "did we understand",
            "grammar_tip": "After a negative expression such as 'not until' is fronted, use auxiliary-subject inversion in the main clause.",
            "cefr_level": "C1",
        },
        {
            "sentence": "The committee recommended that she ___ appointed immediately.",
            "options": ["be", "is", "was", "being"],
            "correct_answer": "be",
            "grammar_tip": "In formal English, verbs such as recommend can take the mandative subjunctive: that + subject + base verb.",
            "cefr_level": "C1",
        },
        {
            "sentence": "Scarcely ___ the announcement when reporters began calling.",
            "options": ["had they made", "they had made", "did they make", "they made"],
            "correct_answer": "had they made",
            "grammar_tip": "Fronted 'scarcely' describing an earlier past event takes Past Perfect inversion and is followed by 'when'.",
            "cefr_level": "C1",
        },
        {
            "sentence": "It is essential that every applicant ___ valid identification.",
            "options": ["submit", "submits", "submitted", "will submit"],
            "correct_answer": "submit",
            "grammar_tip": "After 'it is essential that', formal English uses the mandative subjunctive base form.",
            "cefr_level": "C1",
        },
        {
            "sentence": "Only after reviewing the evidence ___ its significance.",
            "options": ["did the jury recognize", "the jury recognized", "had the jury recognized", "the jury did recognize"],
            "correct_answer": "did the jury recognize",
            "grammar_tip": "When 'only after' is fronted, the main clause requires auxiliary-subject inversion.",
            "cefr_level": "C1",
        },
    ],
    "C2": [
        {
            "sentence": "Were it not for her intervention, the negotiations ___ collapsed.",
            "options": ["would have", "will have", "had", "would"],
            "correct_answer": "would have",
            "grammar_tip": "'Were it not for' is an inverted formal conditional; a past unreal result takes would have + past participle.",
            "cefr_level": "C2",
        },
        {
            "sentence": "No sooner ___ the ruling than both parties filed an appeal.",
            "options": ["had the court issued", "the court had issued", "did the court issue", "the court issued"],
            "correct_answer": "had the court issued",
            "grammar_tip": "Fronted 'no sooner' takes Past Perfect inversion and pairs with 'than'.",
            "cefr_level": "C2",
        },
        {
            "sentence": "Much as I ___ the proposal's ambition, its costs remain prohibitive.",
            "options": ["admire", "am admiring", "admired", "would admire"],
            "correct_answer": "admire",
            "grammar_tip": "'Much as + subject + verb' forms a concessive clause meaning 'although'. Use the tense required by the present context.",
            "cefr_level": "C2",
        },
        {
            "sentence": "So intricate ___ that even specialists disagreed about its meaning.",
            "options": ["was the clause", "the clause was", "did the clause", "had the clause been"],
            "correct_answer": "was the clause",
            "grammar_tip": "Fronted 'so + adjective' triggers subject-verb inversion: so intricate was the clause that...",
            "cefr_level": "C2",
        },
        {
            "sentence": "___ the evidence presented, the panel declined to revise its decision.",
            "options": ["Notwithstanding", "Whereas", "Unless", "Albeit"],
            "correct_answer": "Notwithstanding",
            "grammar_tip": "'Notwithstanding' can precede a noun phrase and means 'despite'. The other conjunctions require different clause structures.",
            "cefr_level": "C2",
        },
    ],
}

# ── Grammar Quiz Question Bank ────────────────────────────────────────────────
# Separate from FILL_BLANK_BANK. Organized by CEFR level and grammar topic.
# Topics per level:
#   A1 → present_simple, to_be
#   A2 → past_simple, future
#   B1 → present_perfect, modals
#   B2 → passive, conditional
#
# Each entry: question (str), options (4), correct_answer (str),
#             explanation, topic, cefr_level

GRAMMAR_QUIZ_BANK: dict = {
    "A1": [
        {
            "question": "She ___ a teacher.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "explanation": "'She' is 3rd person singular → use 'is'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "There ___ two cats in the garden.",
            "options": ["are", "is", "am", "be"],
            "correct_answer": "are",
            "explanation": "'Two cats' is plural → 'are'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "I ___ a student.",
            "options": ["am", "is", "are", "be"],
            "correct_answer": "am",
            "explanation": "With 'I', always use 'am'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "They ___ from France.",
            "options": ["are", "is", "am", "been"],
            "correct_answer": "are",
            "explanation": "'They' is plural → 'are'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "She ___ to school every day.",
            "options": ["goes", "go", "going", "gone"],
            "correct_answer": "goes",
            "explanation": "3rd person singular Present Simple: add -s/-es to the verb.",
            "topic": "present_simple",
            "cefr_level": "A1",
        },
        {
            "question": "___ you like coffee?",
            "options": ["Do", "Does", "Did", "Are"],
            "correct_answer": "Do",
            "explanation": "Yes/No questions with 'you' → Do + you + base verb?",
            "topic": "present_simple",
            "cefr_level": "A1",
        },
        {
            "question": "He doesn't ___ pizza.",
            "options": ["like", "likes", "liked", "liking"],
            "correct_answer": "like",
            "explanation": "After 'doesn't', use the bare infinitive (base form).",
            "topic": "present_simple",
            "cefr_level": "A1",
        },
        {
            "question": "___ is your name?",
            "options": ["What", "Where", "Who", "Why"],
            "correct_answer": "What",
            "explanation": "'What' asks for information about a thing or fact.",
            "topic": "present_simple",
            "cefr_level": "A1",
        },
        {
            "question": "I have ___ apple.",
            "options": ["an", "a", "the", "—"],
            "correct_answer": "an",
            "explanation": "'Apple' starts with a vowel sound → use 'an'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "We ___ happy today.",
            "options": ["are", "is", "am", "be"],
            "correct_answer": "are",
            "explanation": "'We' is plural → 'are'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
        {
            "question": "He ___ football every Saturday.",
            "options": ["plays", "play", "playing", "played"],
            "correct_answer": "plays",
            "explanation": "He/She/It + verb + -s in Present Simple.",
            "topic": "present_simple",
            "cefr_level": "A1",
        },
        {
            "question": "This is ___ book.",
            "options": ["a", "an", "the", "—"],
            "correct_answer": "a",
            "explanation": "'Book' starts with a consonant sound → 'a'.",
            "topic": "to_be",
            "cefr_level": "A1",
        },
    ],
    "A2": [
        {
            "question": "She ___ her homework yesterday.",
            "options": ["did", "do", "does", "done"],
            "correct_answer": "did",
            "explanation": "'Yesterday' signals Past Simple; auxiliary for questions/negatives is 'did'.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "I ___ to Paris next week.",
            "options": ["am going", "go", "went", "gone"],
            "correct_answer": "am going",
            "explanation": "'Next week' = future plan → 'am going to'.",
            "topic": "future",
            "cefr_level": "A2",
        },
        {
            "question": "She is ___ than her sister.",
            "options": ["taller", "tall", "tallest", "most tall"],
            "correct_answer": "taller",
            "explanation": "Comparing two people → comparative form: adjective + -er.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "I ___ watch TV when I was young.",
            "options": ["used to", "use to", "am used to", "would"],
            "correct_answer": "used to",
            "explanation": "'Used to' expresses a past habit that no longer happens.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "This is ___ book I told you about.",
            "options": ["the", "a", "an", "—"],
            "correct_answer": "the",
            "explanation": "'The' is used for specific items previously mentioned.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "___ you at the party last night?",
            "options": ["Were", "Was", "Are", "Did"],
            "correct_answer": "Were",
            "explanation": "Past of 'to be' with 'you' → were.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "It's the ___ movie I've ever seen.",
            "options": ["best", "better", "good", "more good"],
            "correct_answer": "best",
            "explanation": "Superlative of 'good' is 'best' (irregular).",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "I will call you ___ I arrive.",
            "options": ["when", "while", "during", "since"],
            "correct_answer": "when",
            "explanation": "'When' introduces a time clause; use present simple for future.",
            "topic": "future",
            "cefr_level": "A2",
        },
        {
            "question": "She ___ going to start a new job next month.",
            "options": ["is", "are", "am", "be"],
            "correct_answer": "is",
            "explanation": "'She' (3rd person singular) → is going to.",
            "topic": "future",
            "cefr_level": "A2",
        },
        {
            "question": "He ___ the window — it was cold.",
            "options": ["closed", "close", "closing", "closes"],
            "correct_answer": "closed",
            "explanation": "Regular Past Simple: base verb + -d/-ed.",
            "topic": "past_simple",
            "cefr_level": "A2",
        },
        {
            "question": "We ___ going to visit our grandparents.",
            "options": ["are", "is", "am", "be"],
            "correct_answer": "are",
            "explanation": "'We' (plural) → are going to.",
            "topic": "future",
            "cefr_level": "A2",
        },
    ],
    "B1": [
        {
            "question": "I ___ him since last Monday.",
            "options": ["haven't seen", "didn't see", "don't see", "wasn't seeing"],
            "correct_answer": "haven't seen",
            "explanation": "'Since' triggers Present Perfect → 'haven't seen'.",
            "topic": "present_perfect",
            "cefr_level": "B1",
        },
        {
            "question": "If I ___ more time, I would study harder.",
            "options": ["had", "have", "will have", "having"],
            "correct_answer": "had",
            "explanation": "2nd Conditional: If + past simple → would + base verb.",
            "topic": "modals",
            "cefr_level": "B1",
        },
        {
            "question": "The report ___ by the manager yesterday.",
            "options": ["was written", "wrote", "has written", "is written"],
            "correct_answer": "was written",
            "explanation": "'Yesterday' + passive → Past Passive: was + PP.",
            "topic": "present_perfect",
            "cefr_level": "B1",
        },
        {
            "question": "She asked me ___ I had finished.",
            "options": ["if", "whether or not", "what", "that"],
            "correct_answer": "if",
            "explanation": "Reported yes/no question: asked if/whether + subject + verb.",
            "topic": "modals",
            "cefr_level": "B1",
        },
        {
            "question": "By the time we arrived, they ___ already left.",
            "options": ["had", "have", "were", "did"],
            "correct_answer": "had",
            "explanation": "Past Perfect: action completed before another past action.",
            "topic": "present_perfect",
            "cefr_level": "B1",
        },
        {
            "question": "You ___ smoke here — it's not allowed.",
            "options": ["mustn't", "must", "should", "needn't"],
            "correct_answer": "mustn't",
            "explanation": "'Mustn't' expresses prohibition.",
            "topic": "modals",
            "cefr_level": "B1",
        },
        {
            "question": "I remember ___ seen that film before.",
            "options": ["having", "to have", "have", "to having"],
            "correct_answer": "having",
            "explanation": "Remember + -ing = memory of a past action.",
            "topic": "present_perfect",
            "cefr_level": "B1",
        },
        {
            "question": "It's time they ___ the problem.",
            "options": ["fixed", "fix", "will fix", "are fixing"],
            "correct_answer": "fixed",
            "explanation": "'It's time + subject + past simple' means it should happen now.",
            "topic": "modals",
            "cefr_level": "B1",
        },
        {
            "question": "She ___ to have more patience.",
            "options": ["ought", "should", "must", "can"],
            "correct_answer": "ought",
            "explanation": "'Ought to' expresses moral obligation or advice.",
            "topic": "modals",
            "cefr_level": "B1",
        },
        {
            "question": "Have you ever ___ sushi?",
            "options": ["eaten", "eat", "ate", "eating"],
            "correct_answer": "eaten",
            "explanation": "Present Perfect: have/has + past participle.",
            "topic": "present_perfect",
            "cefr_level": "B1",
        },
        {
            "question": "He ___ be a doctor — he's always in a white coat.",
            "options": ["must", "can", "should", "would"],
            "correct_answer": "must",
            "explanation": "'Must' for logical deduction: I'm sure he is a doctor.",
            "topic": "modals",
            "cefr_level": "B1",
        },
    ],
    "B2": [
        {
            "question": "Had I known, I ___ helped you.",
            "options": ["would have", "will have", "could", "had"],
            "correct_answer": "would have",
            "explanation": "3rd Conditional with inversion: Had I known... would have + PP.",
            "topic": "conditional",
            "cefr_level": "B2",
        },
        {
            "question": "The car needs ___.",
            "options": ["repairing", "to repair", "being repaired", "repaired"],
            "correct_answer": "repairing",
            "explanation": "'Need + -ing' carries a passive meaning.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "Rarely ___ such a beautiful sunset.",
            "options": ["have I seen", "I had seen", "I have seen", "had I seen"],
            "correct_answer": "have I seen",
            "explanation": "Negative adverb 'Rarely' at the front requires subject-auxiliary inversion.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "He is said ___ a genius.",
            "options": ["to be", "being", "to have been", "that he is"],
            "correct_answer": "to be",
            "explanation": "Passive reporting: is said/believed/thought + to-infinitive.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "If I ___ rich, I would buy a yacht.",
            "options": ["were", "was", "am", "be"],
            "correct_answer": "were",
            "explanation": "2nd Conditional: 'If I were' (formal/written English uses 'were').",
            "topic": "conditional",
            "cefr_level": "B2",
        },
        {
            "question": "The new policy ___ introduced last week.",
            "options": ["was", "is", "has", "did"],
            "correct_answer": "was",
            "explanation": "Past Passive: was + past participle.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "If it ___ rain, we'll have a picnic.",
            "options": ["doesn't", "don't", "won't", "didn't"],
            "correct_answer": "doesn't",
            "explanation": "Câu điều kiện loại 1 (If + hiện tại đơn): chủ ngữ 'it' đi với 'doesn't + V-nguyên thể'. Nghĩa: Nếu trời không mưa, chúng ta sẽ đi dã ngoại.",
            "topic": "conditional",
            "cefr_level": "B2",
        },
        {
            "question": "By next year, the bridge ___ completed.",
            "options": ["will have been", "will be", "has been", "is"],
            "correct_answer": "will have been",
            "explanation": "Future Perfect Passive: will have been + past participle.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "I wish I ___ harder when I was at school.",
            "options": ["had studied", "studied", "have studied", "would study"],
            "correct_answer": "had studied",
            "explanation": "'I wish + Past Perfect' expresses regret about the past.",
            "topic": "conditional",
            "cefr_level": "B2",
        },
        {
            "question": "The project ___ being reviewed by the committee.",
            "options": ["is", "are", "was", "has"],
            "correct_answer": "is",
            "explanation": "Present Continuous Passive: is/are + being + PP.",
            "topic": "passive",
            "cefr_level": "B2",
        },
        {
            "question": "Supposing you ___ a million dollars, what would you do?",
            "options": ["won", "win", "will win", "winning"],
            "correct_answer": "won",
            "explanation": "'Supposing/Suppose + past simple' opens a 2nd Conditional.",
            "topic": "conditional",
            "cefr_level": "B2",
        },
    ],
    "C1": [
        {
            "question": "Rarely ___ such a carefully argued report.",
            "options": ["have I read", "I have read", "did I read", "I read"],
            "correct_answer": "have I read",
            "explanation": "A fronted negative-frequency adverb triggers inversion; Present Perfect fits an experience up to now.",
            "topic": "inversion",
            "cefr_level": "C1",
        },
        {
            "question": "The director insisted that the figures ___ independently verified.",
            "options": ["be", "are", "were", "being"],
            "correct_answer": "be",
            "explanation": "Formal mandative subjunctive: insist that + subject + base verb; the passive form is 'be verified'.",
            "topic": "subjunctive",
            "cefr_level": "C1",
        },
        {
            "question": "Only when the data were reanalysed ___ the error.",
            "options": ["did researchers detect", "researchers detected", "had researchers detected", "researchers did detect"],
            "correct_answer": "did researchers detect",
            "explanation": "Fronted 'only when' requires inversion in the main clause: did + subject + base verb.",
            "topic": "inversion",
            "cefr_level": "C1",
        },
        {
            "question": "She speaks as though she ___ the decision herself.",
            "options": ["had made", "made", "has made", "would make"],
            "correct_answer": "had made",
            "explanation": "For an unreal comparison about an earlier past action, 'as though' takes the Past Perfect.",
            "topic": "unreal_forms",
            "cefr_level": "C1",
        },
        {
            "question": "The policy is believed ___ unintended consequences.",
            "options": ["to have caused", "to cause", "causing", "to be caused"],
            "correct_answer": "to have caused",
            "explanation": "After a passive reporting verb, use a perfect infinitive for an action believed to have happened earlier.",
            "topic": "reporting_passive",
            "cefr_level": "C1",
        },
        {
            "question": "Little ___ that the system had already been patched.",
            "options": ["did they know", "they knew", "had they known", "knew they"],
            "correct_answer": "did they know",
            "explanation": "Negative adverbials like 'little' at the start of a sentence trigger subject-auxiliary inversion.",
            "topic": "inversion",
            "cefr_level": "C1",
        },
        {
            "question": "___ from the outside, the building looks much smaller than it is.",
            "options": ["Seen", "Seeing", "Having seen", "To see"],
            "correct_answer": "Seen",
            "explanation": "A past participle clause expresses a passive meaning ('When it is seen from the outside').",
            "topic": "participle_clauses",
            "cefr_level": "C1",
        },
        {
            "question": "It is imperative that every applicant ___ the form before Friday.",
            "options": ["submit", "submits", "submitted", "will submit"],
            "correct_answer": "submit",
            "explanation": "Mandative adjectives like 'imperative' take the bare subjunctive base verb.",
            "topic": "subjunctive",
            "cefr_level": "C1",
        },
        {
            "question": "Seldom ___ such a clear explanation of the problem.",
            "options": ["have I heard", "I have heard", "did I heard", "heard I"],
            "correct_answer": "have I heard",
            "explanation": "Fronted 'seldom' requires auxiliary-subject inversion.",
            "topic": "inversion",
            "cefr_level": "C1",
        },
    ],
    "C2": [
        {
            "question": "Had the warning been heeded, the disruption ___ avoided.",
            "options": ["might have been", "might be", "was", "would avoid"],
            "correct_answer": "might have been",
            "explanation": "This is an inverted third conditional; the passive result is might have been + past participle.",
            "topic": "advanced_conditionals",
            "cefr_level": "C2",
        },
        {
            "question": "Try as they ___, the researchers could not reproduce the result.",
            "options": ["might", "would", "did", "had"],
            "correct_answer": "might",
            "explanation": "'Try as + subject + might' is a fixed concessive pattern meaning 'however hard they tried'.",
            "topic": "concession",
            "cefr_level": "C2",
        },
        {
            "question": "Under no circumstances ___ disclosed to unauthorized staff.",
            "options": ["should the data be", "the data should be", "the data are", "should be the data"],
            "correct_answer": "should the data be",
            "explanation": "A fronted negative prepositional phrase triggers auxiliary-subject inversion; the passive is should + subject + be + participle.",
            "topic": "inversion",
            "cefr_level": "C2",
        },
        {
            "question": "The findings are inconclusive, ___ compelling they may initially appear.",
            "options": ["however", "although", "despite", "whereas"],
            "correct_answer": "however",
            "explanation": "The concessive pattern is 'however + adjective + subject + may be/appear'.",
            "topic": "concession",
            "cefr_level": "C2",
        },
        {
            "question": "Not only ___ the deadline, but it also exceeded the budget.",
            "options": ["did the project miss", "the project missed", "had the project missed", "the project did miss"],
            "correct_answer": "did the project miss",
            "explanation": "Fronted 'not only' requires inversion in its clause: did + subject + base verb.",
            "topic": "inversion",
            "cefr_level": "C2",
        },
        {
            "question": "Were the committee ___ the proposal, funding would start next quarter.",
            "options": ["to approve", "approved", "approving", "approves"],
            "correct_answer": "to approve",
            "explanation": "Inverted second conditional uses 'Were + subject + to-infinitive'.",
            "topic": "advanced_conditionals",
            "cefr_level": "C2",
        },
        {
            "question": "So complex ___ that only two specialists could verify it.",
            "options": ["was the proof", "the proof was", "did the proof", "is the proof was"],
            "correct_answer": "was the proof",
            "explanation": "Fronted 'so + adjective' triggers subject-verb inversion.",
            "topic": "inversion",
            "cefr_level": "C2",
        },
        {
            "question": "___ it not for the backup generator, the server would have failed.",
            "options": ["Were", "Had", "Should", "Was"],
            "correct_answer": "Were",
            "explanation": "'Were it not for...' is the formal inverted conditional equivalent of 'If it were not for...'.",
            "topic": "advanced_conditionals",
            "cefr_level": "C2",
        },
        {
            "question": "Be that as it ___, we must still document every edge case.",
            "options": ["may", "might", "will", "can"],
            "correct_answer": "may",
            "explanation": "'Be that as it may' is an idiomatic C2 concessive subjunctive expression.",
            "topic": "concession",
            "cefr_level": "C2",
        },
    ],
}

GrammarDifficultyTier = Literal["easy", "medium", "hard"]
GRAMMAR_DIFFICULTY_TIERS: tuple[str, ...] = ("easy", "medium", "hard")
GRAMMAR_TIMER_BY_TIER: dict[str, int] = {
    "easy": 15,
    "medium": 12,
    "hard": 9,
}


from app.data.game_bank_expansions import FILL_BLANK_EXPANSION, GRAMMAR_QUIZ_EXPANSION

for _cefr_lvl, _extra_fb in FILL_BLANK_EXPANSION.items():
    FILL_BLANK_BANK.setdefault(_cefr_lvl, []).extend(_extra_fb)

for _cefr_lvl, _extra_gq in GRAMMAR_QUIZ_EXPANSION.items():
    GRAMMAR_QUIZ_BANK.setdefault(_cefr_lvl, []).extend(_extra_gq)


def _annotate_grammar_tiers() -> None:
    """Ensure every item in GRAMMAR_QUIZ_BANK carries an explicit difficulty_tier."""
    for _level, items in GRAMMAR_QUIZ_BANK.items():
        total = len(items)
        for idx, item in enumerate(items):
            if item.get("difficulty_tier") in GRAMMAR_DIFFICULTY_TIERS:
                continue
            if idx < total // 3:
                item["difficulty_tier"] = "easy"
            elif idx < (2 * total) // 3:
                item["difficulty_tier"] = "medium"
            else:
                item["difficulty_tier"] = "hard"


_annotate_grammar_tiers()

# ── Auto-seed helper ───────────────────────────────────────────────────────────

_seed_done = False  # In-process flag to avoid re-seeding on every request


async def _ensure_seeded(db: AsyncSession) -> None:
    """Seed the game_words table if it is empty (runs at most once per process)."""
    global _seed_done
    if _seed_done:
        return

    existing_result = await db.execute(
        select(GameWord.word, GameWord.cefr_level)
    )
    existing = {
        (str(row.word).casefold(), str(row.cefr_level).upper())
        for row in existing_result.all()
    }
    missing = [
        word
        for word in GAME_WORDS_SEED
        if (word["word"].casefold(), word["cefr_level"].upper()) not in existing
    ]
    for word in missing:
        db.add(GameWord(**word))
    if missing:
        await db.commit()
        logger.info("Added %s missing project-owned game words.", len(missing))
    _seed_done = True


def _build_readonly_seed_candidates(
    *,
    cefr_level: str,
    topic: str | None = None,
    variant: str | None = None,
    difficulty: str | None = None,
) -> list[GameWordCandidate]:
    """Build in-memory GameWordCandidate list from GAME_WORDS_SEED without DB writes."""
    norm_level = (cefr_level or "A1").strip().upper()
    norm_topic = normalize_topic_filter(topic)
    out: list[GameWordCandidate] = []
    for idx, w in enumerate(GAME_WORDS_SEED):
        if str(w["cefr_level"]).upper() != norm_level:
            continue
        cat = str(w.get("category") or "general").lower()
        if norm_topic and cat != norm_topic:
            continue
        if variant == "synonym" and not (w.get("synonyms") or []):
            continue
        if variant == "vietnamese" and not w.get("vietnamese_translation"):
            continue
        cand_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"readonly-seed:{norm_level}:{w['word']}:{idx}"))
        out.append(
            GameWordCandidate(
                id=cand_id,
                word=w["word"],
                definition=w["definition"],
                hint=w.get("hint"),
                example_sentence=w.get("example_sentence"),
                ipa_pronunciation=w.get("ipa_pronunciation"),
                cefr_level=norm_level,
                category=cat,
                synonyms=list(w.get("synonyms") or []),
                vietnamese_translation=w.get("vietnamese_translation"),
                letter_count=int(w.get("letter_count") or len(w["word"])),
                xp_value=int(w.get("xp_value") or 10),
                part_of_speech=None,
                examples=[{"en": w["example_sentence"], "vi": ""}] if w.get("example_sentence") else [],
                source_type="verified_authored",
                game_word_id=None,
                vocabulary_id=None,
            )
        )
    if difficulty and out:
        out, _ = filter_words_by_difficulty(out, difficulty)
    return out


# ============================================================================
# Shared Replay Clone & Read-Only vs Stateful Helper
# ============================================================================

async def _clone_session_for_replay(
    db: AsyncSession,
    *,
    source_session: GameSession,
    expected_game_type: str,
    user_id: uuid.UUID,
    caps,
    create_session: bool = True,
) -> dict:
    if source_session.game_type != expected_game_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Source session is '{source_session.game_type}', expected '{expected_game_type}'.",
        )
    sdata = dict(source_session.session_data or {})
    snap = _sanitize_content_for_in_progress(dict(sdata.get("content_snapshot") or {}))
    expected_items = [
        dict(item)
        for item in (sdata.get("expected_items") or [])
        if isinstance(item, dict)
    ]

    meta: dict = {
        "round_mode": "replay",
        "source_session_id": str(source_session.id),
    }
    for k in ("variant", "topic", "difficulty_tier", "hint_costs", "max_lives"):
        if k in sdata:
            meta[k] = sdata[k]

    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=user_id,
            game_type=expected_game_type,
            cefr_level=source_session.cefr_level or "A1",
            category=source_session.category,
            expected_items=expected_items,
            session_metadata=meta,
            content_snapshot=snap,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode="replay",
            source_session_id=source_session.id,
            caps=caps,
        )
        session_id_value = _session_id(session)
    return {
        **snap,
        "session_id": session_id_value,
        "read_only": not create_session,
        "round_mode": "replay",
        "source_session_id": str(source_session.id),
        "eligible_pool_count": len(expected_items),
        "unseen_pool_count": 0,
        "pool_exhausted": False,
        "pool_notice": "Đang chơi lại bộ câu hỏi từ round trước (chế độ không cộng thưởng).",
        "mix_breakdown": {"new": 0, "review": 0, "mastered": 0},
    }


async def _load_word_pool_for_request(
    db: AsyncSession,
    *,
    cefr_level: str,
    topic: str | None,
    variant: str | None = None,
    word_ids: list[str] | None = None,
    difficulty: str | None = None,
    game_type: str | None = None,
    create_session: bool,
) -> list[GameWordCandidate]:
    if create_session:
        await _ensure_seeded(db)
    pool = await load_eligible_word_pool(
        db,
        cefr_level=cefr_level,
        topic=topic,
        variant=variant,
        word_ids=word_ids or None,
        strict_cefr=True,
        game_type=game_type,
        difficulty=difficulty,
    )
    if not pool and not create_session and not word_ids:
        return _build_readonly_seed_candidates(
            cefr_level=cefr_level,
            topic=topic,
            variant=variant,
            difficulty=difficulty,
        )
    return pool


# ============================================================================
# Game 1: Word Scramble
# ============================================================================

async def _handle_word_scramble(
    *,
    level: Optional[str],
    count: int,
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[GrammarDifficultyTier] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="word_scramble",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    level, norm_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    topic_notice: str | None = None
    pool = await _load_word_pool_for_request(
        db,
        cefr_level=level,
        topic=norm_topic,
        word_ids=requested_word_ids or None,
        difficulty=norm_diff,
        game_type="word_scramble",
        create_session=create_session,
    )
    if not pool and norm_topic and not requested_word_ids:
        pool = await _load_word_pool_for_request(
            db,
            cefr_level=level,
            topic=None,
            difficulty=norm_diff,
            game_type="word_scramble",
            create_session=create_session,
        )
        if pool:
            topic_notice = f"Chủ đề '{topic}' chưa có từ riêng ở cấp độ {level}; đang hiển thị từ hợp lệ ở {level}."

    selection = await select_words_for_round(
        db,
        user_id=current_user.id,
        game_type="word_scramble",
        pool=pool,
        count=count,
        mode=mode,
        source_session=source_session,
        word_ids=requested_word_ids or None,
        exclude_ids=excluded_word_ids or None,
        caps=caps,
    )

    items: List[dict] = []
    for w in selection.selected:
        letters = list(w.word.upper())
        shuffled = letters.copy()
        attempts = 0
        while shuffled == letters and len(letters) > 1 and attempts < 20:
            random.shuffle(shuffled)
            attempts += 1

        clean_hint = _format_hangman_hint(
            w.hint,
            word=w.word,
            example_sentence=w.example_sentence,
            part_of_speech=w.part_of_speech,
            category=w.category,
            vietnamese_translation=w.vietnamese_translation,
        )
        items.append({
            "word_id": w.id,
            "word": w.word,
            "shuffled_letters": shuffled,
            "letter_count": len(w.word),
            "hint": clean_hint,
            "definition": w.definition,
            "example_sentence": w.example_sentence,
            "ipa_pronunciation": w.ipa_pronunciation,
            "xp_value": w.xp_value,
            "cefr_level": w.cefr_level,
            "category": w.category,
            "difficulty_tier": w.difficulty_tier or norm_diff or "medium",
            "vietnamese_translation": w.vietnamese_translation,
        })

    expected_items = [
        {
            "id": item["word_id"],
            "word": item["word"],
            "cefr_level": item["cefr_level"],
            "category": item["category"],
            "answer": item["word"],
            "xp_value": item["xp_value"],
            "explanation": _vocabulary_explanation(
                word=item["word"],
                definition=item["definition"],
                example=item.get("example_sentence"),
                translation=item.get("vietnamese_translation"),
                ipa=item.get("ipa_pronunciation"),
                part_of_speech=w.part_of_speech,
                cefr_level=item["cefr_level"],
                category=item.get("category"),
                synonyms=w.synonyms,
                antonyms=w.antonyms,
                extra_examples=w.examples,
                common_mistakes=w.common_mistakes,
                memory_tip=w.memory_tip,
                usage_context=w.usage_context,
                game_type="word_scramble",
                source_type=w.source_type,
            ),
        }
        for item, w in zip(items, selection.selected)
    ]
    resolved_tier = norm_diff or "mixed"
    base_timer = TIMER_BY_LEVEL.get(level, 60)
    timer_seconds = (
        base_timer + 15 if norm_diff == "easy" else (max(25, base_timer - 15) if norm_diff == "hard" else base_timer)
    )
    snapshot = {
        "game": "word_scramble",
        "cefr_level": level,
        "topic": norm_topic or "mixed",
        "difficulty_tier": resolved_tier,
        "timer_seconds": timer_seconds,
        "base_xp_per_word": XP_BY_LEVEL.get(level, 10),
        "streak_bonus_threshold": 3,
        "words": items,
        "total": len(items),
    }
    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="word_scramble",
            cefr_level=level,
            category=norm_topic,
            expected_items=expected_items,
            session_metadata={
                "topic": norm_topic or "mixed",
                "difficulty_tier": resolved_tier,
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": selection.eligible_pool_count,
        "unseen_pool_count": selection.unseen_pool_count,
        "pool_exhausted": selection.pool_exhausted,
        "pool_notice": topic_notice or selection.pool_notice,
        "mix_breakdown": selection.mix_breakdown,
    }


@router.get("/word-scramble")
async def get_word_scramble(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(10, ge=3, le=20, description="Number of words to return"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of scrambled words for Word Scramble (never creates game_sessions)."""
    return await _handle_word_scramble(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/word-scramble")
async def start_word_scramble_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(10, ge=3, le=20, description="Number of words to return"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Word Scramble session with persistent smart rotation."""
    return await _handle_word_scramble(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game 2: Matching
# ============================================================================

async def _handle_matching_game(
    *,
    level: Optional[str],
    count: int,
    variant: Optional[str],
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[GrammarDifficultyTier] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="matching",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    level, norm_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )
    sdata = (
        source_session.session_data
        if source_session is not None and isinstance(source_session.session_data, dict)
        else {}
    )
    variant = (
        variant.strip().lower()
        if variant and variant.strip()
        else (
            str(sdata.get("variant") or "definition").strip().lower()
            if mode == "review" and source_session is not None
            else "definition"
        )
    )

    if count not in (4, 6, 8):
        count = 6

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    topic_notice: str | None = None
    pool = await _load_word_pool_for_request(
        db,
        cefr_level=level,
        topic=norm_topic,
        variant=variant,
        word_ids=requested_word_ids or None,
        difficulty=norm_diff,
        game_type="matching",
        create_session=create_session,
    )
    if not pool and norm_topic and not requested_word_ids:
        pool = await _load_word_pool_for_request(
            db,
            cefr_level=level,
            topic=None,
            variant=variant,
            difficulty=norm_diff,
            game_type="matching",
            create_session=create_session,
        )
        if pool:
            topic_notice = f"Chủ đề '{topic}' chưa có cặp từ riêng ở cấp độ {level}; đang hiển thị cặp từ ở {level}."

    selection = await select_words_for_round(
        db,
        user_id=current_user.id,
        game_type="matching",
        pool=pool,
        count=count,
        mode=mode,
        source_session=source_session,
        word_ids=requested_word_ids or None,
        exclude_ids=excluded_word_ids or None,
        caps=caps,
    )

    pairs: List[dict] = []
    chosen_candidates: List[GameWordCandidate] = []
    seen_match_texts: set[str] = set()
    for w in selection.selected:
        candidate_texts: list[str] = []
        if variant == "synonym" and w.synonyms:
            candidate_texts.extend(w.synonyms)
            candidate_texts.append(w.definition)
        elif variant == "vietnamese" and w.vietnamese_translation:
            candidate_texts.append(w.vietnamese_translation)
            candidate_texts.append(w.definition)
        else:
            candidate_texts.append(w.definition)
            if w.vietnamese_translation:
                candidate_texts.append(w.vietnamese_translation)

        match_text = next(
            (t for t in candidate_texts if t and t.strip().casefold() not in seen_match_texts),
            candidate_texts[0] if candidate_texts else w.definition,
        )
        if match_text.strip().casefold() in seen_match_texts:
            continue
        seen_match_texts.add(match_text.strip().casefold())
        chosen_candidates.append(w)
        pairs.append({
            "word_id": w.id,
            "word": w.word,
            "match_text": match_text,
            "variant": variant,
            "definition": w.definition,
            "example_sentence": w.example_sentence,
            "vietnamese_translation": w.vietnamese_translation,
            "synonyms": w.synonyms,
            "difficulty_tier": w.difficulty_tier or norm_diff or "medium",
        })

    words_column = [p["word"] for p in pairs]
    definitions_column = [p["match_text"] for p in pairs]
    random.shuffle(words_column)
    random.shuffle(definitions_column)

    base_timer = {"A1": 60, "A2": 60, "B1": 45, "B2": 45, "C1": 30, "C2": 30}.get(level, 45)
    timer = base_timer + 15 if norm_diff == "easy" else (max(25, base_timer - 10) if norm_diff == "hard" else base_timer)
    resolved_tier = norm_diff or "mixed"
    expected_items = [
        {
            "id": pair["word_id"],
            "word": pair["word"],
            "cefr_level": w.cefr_level,
            "category": w.category,
            "answer": pair["match_text"],
            "xp_value": w.xp_value,
            "explanation": build_matching_explanation(
                word=pair["word"],
                match_text=pair["match_text"],
                definition=pair["definition"],
                example=pair.get("example_sentence"),
                translation=pair.get("vietnamese_translation"),
                ipa=w.ipa_pronunciation,
                part_of_speech=w.part_of_speech,
                cefr_level=w.cefr_level,
                category=w.category,
                synonyms=w.synonyms,
                antonyms=w.antonyms,
                common_mistakes=w.common_mistakes,
                memory_tip=w.memory_tip,
                usage_context=w.usage_context,
                variant=variant,
                source_type=w.source_type,
            ),
        }
        for pair, w in zip(pairs, chosen_candidates)
    ]
    snapshot = {
        "game": "matching",
        "cefr_level": level,
        "topic": norm_topic or "mixed",
        "difficulty_tier": resolved_tier,
        "variant": variant,
        "timer_seconds": timer,
        "time_bonus_threshold": 0.5,
        "base_xp": sum(w.xp_value for w in chosen_candidates),
        "pairs": pairs,
        "words_column": words_column,
        "definitions_column": definitions_column,
        "total_pairs": len(pairs),
    }
    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="matching",
            cefr_level=level,
            category=norm_topic,
            expected_items=expected_items,
            session_metadata={
                "variant": variant,
                "topic": norm_topic or "mixed",
                "difficulty_tier": resolved_tier,
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": selection.eligible_pool_count,
        "unseen_pool_count": selection.unseen_pool_count,
        "pool_exhausted": selection.pool_exhausted,
        "pool_notice": topic_notice or selection.pool_notice,
        "mix_breakdown": selection.mix_breakdown,
    }


@router.get("/matching")
async def get_matching_game(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(6, description="Number of pairs: 4, 6, or 8"),
    variant: Optional[str] = Query(None, description="Match type: definition | synonym | vietnamese"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of word pairs for Matching (never creates game_sessions)."""
    return await _handle_matching_game(
        level=level,
        count=count,
        variant=variant,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/matching")
async def start_matching_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(6, description="Number of pairs: 4, 6, or 8"),
    variant: Optional[str] = Query(None, description="Match type: definition | synonym | vietnamese"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Matching session with persistent smart rotation."""
    return await _handle_matching_game(
        level=level,
        count=count,
        variant=variant,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game 3: Spelling Bee
# ============================================================================

async def _handle_spelling_bee(
    *,
    level: Optional[str],
    count: int,
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[GrammarDifficultyTier] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="spelling_bee",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    level, norm_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    topic_notice: str | None = None
    pool = await _load_word_pool_for_request(
        db,
        cefr_level=level,
        topic=norm_topic,
        word_ids=requested_word_ids or None,
        difficulty=norm_diff,
        game_type="spelling_bee",
        create_session=create_session,
    )
    if not pool and norm_topic and not requested_word_ids:
        pool = await _load_word_pool_for_request(
            db,
            cefr_level=level,
            topic=None,
            difficulty=norm_diff,
            game_type="spelling_bee",
            create_session=create_session,
        )
        if pool:
            topic_notice = f"Chủ đề '{topic}' chưa có từ riêng ở cấp độ {level}; đang hiển thị từ hợp lệ ở {level}."

    selection = await select_words_for_round(
        db,
        user_id=current_user.id,
        game_type="spelling_bee",
        pool=pool,
        count=count,
        mode=mode,
        source_session=source_session,
        word_ids=requested_word_ids or None,
        exclude_ids=excluded_word_ids or None,
        caps=caps,
    )

    items: List[dict] = []
    for w in selection.selected:
        items.append({
            "word_id": w.id,
            "word": w.word,
            "ipa_pronunciation": w.ipa_pronunciation,
            "definition": w.definition,
            "example_sentence": w.example_sentence,
            "xp_value": w.xp_value,
            "cefr_level": w.cefr_level,
            "category": w.category,
            "difficulty_tier": w.difficulty_tier or norm_diff or "medium",
            "audio_url": None,
            "vietnamese_translation": w.vietnamese_translation,
        })

    expected_items = [
        {
            "id": item["word_id"],
            "word": item["word"],
            "cefr_level": item["cefr_level"],
            "category": item["category"],
            "answer": item["word"],
            "xp_value": item["xp_value"],
            "explanation": _vocabulary_explanation(
                word=item["word"],
                definition=item["definition"],
                example=item.get("example_sentence"),
                translation=item.get("vietnamese_translation"),
                ipa=item.get("ipa_pronunciation"),
                part_of_speech=w.part_of_speech,
                cefr_level=item["cefr_level"],
                category=item.get("category"),
                synonyms=w.synonyms,
                antonyms=w.antonyms,
                extra_examples=w.examples,
                common_mistakes=w.common_mistakes,
                memory_tip=w.memory_tip,
                usage_context=w.usage_context,
                game_type="spelling_bee",
                source_type=w.source_type,
            ),
        }
        for item, w in zip(items, selection.selected)
    ]
    resolved_tier = norm_diff or "mixed"
    base_timer = TIMER_BY_LEVEL.get(level, 90)
    timer_seconds = (
        base_timer + 15 if norm_diff == "easy" else (max(30, base_timer - 15) if norm_diff == "hard" else base_timer)
    )
    snapshot = {
        "game": "spelling_bee",
        "cefr_level": level,
        "topic": norm_topic or "mixed",
        "difficulty_tier": resolved_tier,
        "timer_seconds": timer_seconds,
        "words": items,
        "total": len(items),
    }
    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="spelling_bee",
            cefr_level=level,
            category=norm_topic,
            expected_items=expected_items,
            session_metadata={
                "topic": norm_topic or "mixed",
                "difficulty_tier": resolved_tier,
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": selection.eligible_pool_count,
        "unseen_pool_count": selection.unseen_pool_count,
        "pool_exhausted": selection.pool_exhausted,
        "pool_notice": topic_notice or selection.pool_notice,
        "mix_breakdown": selection.mix_breakdown,
    }


@router.get("/spelling-bee")
async def get_spelling_bee(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(8, ge=3, le=15, description="Number of words"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of Spelling Bee words (never creates game_sessions)."""
    return await _handle_spelling_bee(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/spelling-bee")
async def start_spelling_bee_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(8, ge=3, le=15, description="Number of words"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    topic: Optional[str] = Query(None, description="Optional category/topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Spelling Bee session with persistent smart rotation."""
    return await _handle_spelling_bee(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game 4: Hangman
# ============================================================================

_HANGMAN_TOPIC_VI: dict[str, str] = {
    "daily": "Đời sống hằng ngày",
    "general": "Tổng quát",
    "travel": "Du lịch",
    "business": "Công việc",
    "science": "Khoa học",
    "technology": "Công nghệ",
    "nature": "Thiên nhiên",
    "education": "Giáo dục",
    "health": "Sức khỏe",
    "history": "Lịch sử",
    "people": "Con người",
    "society": "Xã hội",
    "adjectives": "Tính từ",
    "verbs": "Động từ",
}

_HANGMAN_POS_VI: dict[str, str] = {
    "noun": "Danh từ",
    "verb": "Động từ",
    "adjective": "Tính từ",
    "adj": "Tính từ",
    "adverb": "Trạng từ",
    "adv": "Trạng từ",
    "preposition": "Giới từ",
    "prep": "Giới từ",
    "pronoun": "Đại từ",
    "conjunction": "Liên từ",
    "interjection": "Thán từ",
    "determiner": "Hạn định từ",
}

_HANGMAN_HINT_PATTERN = re.compile(
    r"^\s*([A-Za-z][A-Za-z\s/-]*?)\s*\(([^)]+)\)\s*-\s*(.+?)\s*$"
)


def _hangman_topic_vi(category: Optional[str]) -> str:
    key = (category or "").strip().lower()
    return _HANGMAN_TOPIC_VI.get(key, (category or "Tổng quát").strip() or "Tổng quát")


def _mask_word_in_example(example_sentence: Optional[str], word: Optional[str]) -> Optional[str]:
    """Mask target word (and common inflections) inside example sentence for Hint 1."""
    ex = (example_sentence or "").strip()
    w = (word or "").strip()
    if not ex or not w:
        return None
    forms = [re.escape(w)]
    if w.lower().endswith("y") and len(w) >= 3:
        forms.append(re.escape(w[:-1]) + r"(?:ies|ied|ier|iest)")
    pattern = re.compile(
        rf"\b(?:{'|'.join(forms)})(?:s|es|ed|ing|d|er|est)?\b",
        re.IGNORECASE,
    )
    masked = pattern.sub("____", ex)
    return masked if "____" in masked else None


def _format_hangman_hint(
    raw_hint: Optional[str],
    *,
    word: Optional[str] = None,
    example_sentence: Optional[str] = None,
    part_of_speech: Optional[str] = None,
    category: Optional[str] = None,
    vietnamese_translation: Optional[str] = None,
) -> str:
    """Build non-spoiler Hint 1: part of speech + topic + masked context sentence (never leaks Vietnamese answer)."""
    topic_vi = _hangman_topic_vi(category)
    text = (raw_hint or "").strip()
    pos_key = (part_of_speech or "").strip().lower()
    cat_resolved = category

    m = _HANGMAN_HINT_PATTERN.match(text)
    if m:
        pos_key = pos_key or m.group(1).strip().lower()
        cat_resolved = cat_resolved or m.group(2).strip()
        topic_vi = _hangman_topic_vi(cat_resolved)

    parts: list[str] = []
    if pos_key:
        parts.append(f"Loại từ: {_HANGMAN_POS_VI.get(pos_key, pos_key)}")
    parts.append(f"Chủ đề: {topic_vi}")

    masked_ex = _mask_word_in_example(example_sentence, word)
    if masked_ex:
        return f"{' · '.join(parts)} — Ngữ cảnh: \"{masked_ex}\""

    vi_norm = (vietnamese_translation or "").strip().lower()
    if (
        text
        and not m
        and text.lower() != vi_norm
        and not text.lower().startswith("part of speech:")
    ):
        return f"{' · '.join(parts)} — Gợi ý: {text}"
    letter_len = len((word or "").replace(" ", ""))
    if letter_len > 0:
        return f"{' · '.join(parts)} ({letter_len} chữ cái)"
    return " · ".join(parts)


async def _handle_hangman_word(
    *,
    level: Optional[str],
    category: Optional[str],
    topic: Optional[str],
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    difficulty: Optional[GrammarDifficultyTier] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="hangman",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    level, resolved_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic or category,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )
    max_lives = 7 if norm_diff == "easy" else (5 if norm_diff == "hard" else 6)

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    topic_notice: str | None = None
    pool = await _load_word_pool_for_request(
        db,
        cefr_level=level,
        topic=resolved_topic,
        word_ids=requested_word_ids or None,
        difficulty=norm_diff,
        game_type="hangman",
        create_session=create_session,
    )
    if not pool and resolved_topic and not requested_word_ids:
        pool = await _load_word_pool_for_request(
            db,
            cefr_level=level,
            topic=None,
            difficulty=norm_diff,
            game_type="hangman",
            create_session=create_session,
        )
        if pool:
            topic_notice = (
                f"Chủ đề '{topic or category}' chưa có từ riêng ở cấp độ {level}; "
                f"đang hiển thị từ hợp lệ ở {level}."
            )

    if pool:
        selection = await select_words_for_round(
            db,
            user_id=current_user.id,
            game_type="hangman",
            pool=pool,
            count=1,
            mode=mode,
            source_session=source_session,
            word_ids=requested_word_ids or None,
            exclude_ids=excluded_word_ids or None,
            caps=caps,
        )
        word_obj: GameWordCandidate = selection.selected[0]
        hint2_cost = max(1, word_obj.xp_value // 4)
        hint3_cost = max(1, word_obj.xp_value // 3)
        resolved_tier = word_obj.difficulty_tier or norm_diff or "mixed"
        formatted_hint = _format_hangman_hint(
            word_obj.hint,
            word=word_obj.word,
            example_sentence=word_obj.example_sentence,
            part_of_speech=word_obj.part_of_speech,
            category=word_obj.category,
            vietnamese_translation=word_obj.vietnamese_translation,
        )
        snapshot = {
            "word_id": word_obj.id,
            "word": word_obj.word,
            "category": word_obj.category,
            "category_label": _hangman_topic_vi(word_obj.category),
            "topic": word_obj.category,
            "difficulty_tier": resolved_tier,
            "hint": formatted_hint,
            "definition": word_obj.definition,
            "example_sentence": word_obj.example_sentence,
            "letter_count": word_obj.letter_count,
            "xp_value": word_obj.xp_value,
            "base_xp": word_obj.xp_value,
            "max_lives": max_lives,
            "vietnamese_translation": word_obj.vietnamese_translation,
            "hints": {
                "hint1_free": formatted_hint,
                "hint2_xp_cost": hint2_cost,
                "hint2_definition": word_obj.definition or "",
                "hint3_xp_cost": hint3_cost,
            },
            "cefr_level": word_obj.cefr_level,
        }
        session_id_value: str | None = None
        if create_session:
            session = await _create_game_session_safe(
                db,
                caps=caps,
                user_id=current_user.id,
                game_type="hangman",
                cefr_level=word_obj.cefr_level,
                category=word_obj.category,
                expected_items=[
                    {
                        "id": word_obj.id,
                        "word": word_obj.word,
                        "cefr_level": word_obj.cefr_level,
                        "category": word_obj.category,
                        "answer": word_obj.word,
                        "xp_value": word_obj.xp_value,
                        "explanation": _vocabulary_explanation(
                            word=word_obj.word,
                            definition=word_obj.definition,
                            example=word_obj.example_sentence,
                            translation=word_obj.vietnamese_translation,
                            ipa=word_obj.ipa_pronunciation,
                            part_of_speech=word_obj.part_of_speech,
                            cefr_level=word_obj.cefr_level,
                            category=word_obj.category,
                            synonyms=word_obj.synonyms,
                            antonyms=word_obj.antonyms,
                            extra_examples=word_obj.examples,
                            common_mistakes=word_obj.common_mistakes,
                            memory_tip=word_obj.memory_tip,
                            usage_context=word_obj.usage_context,
                            game_type="hangman",
                            source_type=word_obj.source_type,
                        ),
                    }
                ],
                session_metadata={
                    "hint_costs": [hint2_cost, hint3_cost],
                    "max_lives": max_lives,
                    "topic": resolved_topic or word_obj.category,
                    "difficulty_tier": resolved_tier,
                    "round_mode": mode,
                    "source_session_id": str(source_session_id) if source_session_id else None,
                },
                content_snapshot=snapshot,
            )
            await _persist_round_columns(
                db,
                session=session,
                round_mode=mode,
                source_session_id=source_session_id,
                caps=caps,
            )
            session_id_value = _session_id(session)
        return {
            "session_id": session_id_value,
            "read_only": not create_session,
            **snapshot,
            "round_mode": mode,
            "source_session_id": str(source_session_id) if source_session_id else None,
            "eligible_pool_count": selection.eligible_pool_count,
            "unseen_pool_count": selection.unseen_pool_count,
            "pool_exhausted": selection.pool_exhausted,
            "pool_notice": topic_notice or selection.pool_notice,
            "mix_breakdown": selection.mix_breakdown,
        }

    # Final fallback: hardcoded minimal word set when DB has no words
    matching_fallback = [
        w for w in HANGMAN_FALLBACK_WORDS if w["cefr_level"] == level
    ]
    fb_pool = matching_fallback if matching_fallback else HANGMAN_FALLBACK_WORDS
    if excluded_word_ids:
        excl_lower = {e.casefold() for e in excluded_word_ids}
        non_excl_fb = [w for w in fb_pool if w["word"].casefold() not in excl_lower]
        if non_excl_fb:
            fb_pool = non_excl_fb
    fb_word = random.choice(fb_pool)
    hint2_cost = max(1, fb_word["xp_value"] // 4)
    hint3_cost = max(1, fb_word["xp_value"] // 3)
    fallback_word_id = str(uuid.uuid4())
    formatted_fb_hint = _format_hangman_hint(
        fb_word["hint"],
        word=fb_word["word"],
        example_sentence=fb_word.get("example_sentence"),
        category=fb_word["category"],
        vietnamese_translation=fb_word.get("vietnamese_translation"),
    )
    snapshot = {
        "word_id": fallback_word_id,
        "word": fb_word["word"],
        "category": fb_word["category"],
        "category_label": _hangman_topic_vi(fb_word["category"]),
        "topic": fb_word["category"],
        "difficulty_tier": norm_diff or "mixed",
        "hint": formatted_fb_hint,
        "definition": fb_word["definition"],
        "example_sentence": fb_word.get("example_sentence"),
        "letter_count": fb_word["letter_count"],
        "xp_value": fb_word["xp_value"],
        "base_xp": fb_word["xp_value"],
        "max_lives": max_lives,
        "vietnamese_translation": fb_word.get("vietnamese_translation"),
        "hints": {
            "hint1_free": formatted_fb_hint,
            "hint2_xp_cost": hint2_cost,
            "hint2_definition": fb_word["definition"],
            "hint3_xp_cost": hint3_cost,
        },
        "cefr_level": fb_word["cefr_level"],
    }
    session_id_value = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="hangman",
            cefr_level=fb_word["cefr_level"],
            category=fb_word["category"],
            expected_items=[
                {
                    "id": fallback_word_id,
                    "word": fb_word["word"],
                    "cefr_level": fb_word["cefr_level"],
                    "category": fb_word["category"],
                    "answer": fb_word["word"],
                    "xp_value": fb_word["xp_value"],
                    "explanation": _vocabulary_explanation(
                        word=fb_word["word"],
                        definition=fb_word["definition"],
                        example=fb_word.get("example_sentence"),
                        translation=fb_word.get("vietnamese_translation"),
                        cefr_level=fb_word["cefr_level"],
                        category=fb_word["category"],
                        game_type="hangman",
                        source_type="ai_generated",
                    ),
                }
            ],
            session_metadata={
                "hint_costs": [hint2_cost, hint3_cost],
                "max_lives": max_lives,
                "topic": fb_word["category"],
                "difficulty_tier": norm_diff or "mixed",
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": len(fb_pool),
        "unseen_pool_count": len(fb_pool),
        "pool_exhausted": False,
        "pool_notice": topic_notice,
        "mix_breakdown": {"new": 1, "review": 0, "mastered": 0},
    }


@router.get("/hangman")
async def get_hangman_word(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    category: Optional[str] = Query(None, description="Optional category filter"),
    topic: Optional[str] = Query(None, description="Optional topic/category filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of a single word for Hangman (never creates game_sessions)."""
    return await _handle_hangman_word(
        level=level,
        category=category,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/hangman")
async def start_hangman_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    category: Optional[str] = Query(None, description="Optional category filter"),
    topic: Optional[str] = Query(None, description="Optional topic/category filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Comma-separated word IDs for replay/review"),
    exclude_ids: Optional[str] = Query(None, description="Comma-separated word IDs/words to exclude"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Hangman session with persistent smart rotation."""
    return await _handle_hangman_word(
        level=level,
        category=category,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game 5: Fill in the Blank
# ============================================================================

def _infer_fill_blank_topic(q: dict) -> str:
    if q.get("topic"):
        return str(q["topic"])
    from app.services.game_explanation_service import _infer_topic
    return _infer_topic(q.get("sentence", ""), q.get("grammar_tip", ""), None)


def _question_explanation_from_item(
    q: dict,
    *,
    prompt_text: str,
    shuffled_options: list[str],
    topic: str | None,
    cefr_level: str,
) -> dict:
    raw_exp = q.get("explanation")
    exp_dict = raw_exp if isinstance(raw_exp, dict) else {}
    rule = str(
        q.get("grammar_tip")
        or (raw_exp if isinstance(raw_exp, str) else "")
        or q.get("explanation_vi")
        or exp_dict.get("grammar_rule")
        or ""
    ).strip()
    return _choice_explanation(
        prompt=prompt_text,
        options=shuffled_options,
        correct_answer=q["correct_answer"],
        rule=rule,
        topic=topic,
        cefr_level=cefr_level,
        vietnamese_translation=q.get("prompt_vi") or exp_dict.get("vietnamese_meaning"),
        accepted_answers=q.get("accepted_answers"),
        source_type=str(q.get("source_type") or "verified_authored"),
        usage_context=exp_dict.get("usage_context"),
        alternatives=exp_dict.get("alternatives") if isinstance(exp_dict.get("alternatives"), list) else None,
        common_mistakes=exp_dict.get("common_mistakes") if isinstance(exp_dict.get("common_mistakes"), list) else None,
        memory_tip=exp_dict.get("memory_tip"),
        bilingual_examples=exp_dict.get("bilingual_examples") if isinstance(exp_dict.get("bilingual_examples"), list) else None,
        grammar_rule_override=exp_dict.get("grammar_rule"),
    )


async def _handle_fill_blank(
    *,
    level: Optional[str],
    count: int,
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[GrammarDifficultyTier] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="fill_blank",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    resolved_level, norm_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )
    norm_level = resolved_level if resolved_level in FILL_BLANK_BANK else "B1"

    static_items = list(FILL_BLANK_BANK[norm_level])
    topic_notice: str | None = None
    pool = await load_eligible_question_pool(
        db,
        game_type="fill_blank",
        cefr_level=norm_level,
        static_items=static_items,
        topic=norm_topic,
        difficulty=norm_diff,
    )
    if norm_topic and not pool:
        pool = await load_eligible_question_pool(
            db,
            game_type="fill_blank",
            cefr_level=norm_level,
            static_items=static_items,
            topic=None,
            difficulty=norm_diff,
        )
        topic_notice = f"Chủ đề '{topic}' chưa có câu riêng ở cấp độ {norm_level}; đang hiển thị toàn bộ bộ câu hỏi {norm_level}."

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    selection = await select_questions_for_round(
        db,
        user_id=current_user.id,
        game_type="fill_blank",
        pool=pool,
        count=count,
        prompt_fn=lambda q: str(q["sentence"]),
        mode=mode,
        source_session=source_session,
        word_ids=requested_word_ids or None,
        exclude_ids=excluded_word_ids or None,
        caps=caps,
    )

    resolved_tier = norm_diff or "mixed"
    timer_per_q = 18 if norm_diff == "easy" else (12 if norm_diff == "hard" else 15)
    public_questions: List[dict] = []
    expected_items: List[dict] = []
    for i, q in enumerate(selection.selected, start=1):
        shuffled_options = q["options"].copy()
        random.shuffle(shuffled_options)
        q_topic = _infer_fill_blank_topic(q)
        q_cefr = str(q.get("cefr_level") or norm_level).upper()
        q_tier = str(q.get("difficulty_tier") or norm_diff or "medium")
        explanation_detail = _question_explanation_from_item(
            q,
            prompt_text=q["sentence"],
            shuffled_options=shuffled_options,
            topic=q_topic,
            cefr_level=q_cefr,
        )
        q_key = stable_question_key("fill_blank", q["sentence"])
        public_questions.append({
            "id": i,
            "question_key": q_key,
            "sentence": q["sentence"],
            "options": shuffled_options,
            "topic": q_topic,
            "cefr_level": q_cefr,
            "difficulty_tier": q_tier,
        })
        expected_items.append({
            "id": str(i),
            "question_key": q_key,
            "prompt": q["sentence"],
            "answer": q["correct_answer"],
            "accepted_answers": explanation_detail["accepted_answers"],
            "xp_value": XP_BY_LEVEL.get(norm_level, 15),
            "topic": q_topic,
            "cefr_level": q_cefr,
            "difficulty_tier": q_tier,
            "explanation": explanation_detail,
        })

    snapshot = {
        "game": "fill_blank",
        "cefr_level": norm_level,
        "topic": norm_topic or "mixed",
        "difficulty_tier": resolved_tier,
        "timer_seconds_per_question": timer_per_q,
        "total_xp": len(public_questions) * XP_BY_LEVEL.get(norm_level, 15),
        "questions": public_questions,
        "total": len(public_questions),
    }
    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="fill_blank",
            cefr_level=norm_level,
            category=norm_topic,
            expected_items=expected_items,
            session_metadata={
                "topic": norm_topic or "mixed",
                "difficulty_tier": resolved_tier,
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": selection.eligible_pool_count,
        "unseen_pool_count": selection.unseen_pool_count,
        "pool_exhausted": selection.pool_exhausted,
        "pool_notice": topic_notice or selection.pool_notice,
        "mix_breakdown": selection.mix_breakdown,
    }


@router.get("/fill-blank")
async def get_fill_blank(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(8, ge=3, le=15, description="Number of questions"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs"),
    exclude_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs/prompts to exclude"),
    topic: Optional[str] = Query(None, description="Optional grammar topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of fill-in-the-blank questions without leaking answers/explanations."""
    return await _handle_fill_blank(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/fill-blank")
async def start_fill_blank_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    count: int = Query(8, ge=3, le=15, description="Number of questions"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs"),
    exclude_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs/prompts to exclude"),
    topic: Optional[str] = Query(None, description="Optional grammar topic filter"),
    difficulty: Optional[GrammarDifficultyTier] = Query(None, description="Difficulty tier: easy | medium | hard"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Fill in the Blank session without leaking answers/explanations."""
    return await _handle_fill_blank(
        level=level,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        topic=topic,
        difficulty=difficulty,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game 6: Grammar Quiz
# ============================================================================

async def _handle_grammar_quiz(
    *,
    level: Optional[str],
    topic: Optional[str],
    difficulty: Optional[GrammarDifficultyTier],
    count: int,
    mode: GameRoundMode,
    source_session_id: Optional[uuid.UUID],
    word_ids: Optional[str],
    exclude_ids: Optional[str] = None,
    db: AsyncSession,
    current_user: User,
    create_session: bool,
) -> dict:
    caps = await detect_game_schema_capabilities(db)
    source_session = await _load_source_session(
        db, source_session_id=source_session_id, user_id=current_user.id
    )
    if mode == "replay" and source_session is not None:
        return await _clone_session_for_replay(
            db,
            source_session=source_session,
            expected_game_type="grammar_quiz",
            user_id=current_user.id,
            caps=caps,
            create_session=create_session,
        )
    resolved_level, norm_topic, norm_diff = _resolve_round_filters(
        level=level,
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        source_session=source_session,
        default_level="A1",
    )
    norm_level = resolved_level if resolved_level in GRAMMAR_QUIZ_BANK else "B1"

    static_items = list(GRAMMAR_QUIZ_BANK[norm_level])
    base_pool = await load_eligible_question_pool(
        db,
        game_type="grammar_quiz",
        cefr_level=norm_level,
        static_items=static_items,
        topic=None,
        difficulty=norm_diff,
    )
    if norm_diff:
        base_pool = [q for q in base_pool if q.get("difficulty_tier") == norm_diff]
        if not base_pool:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Insufficient grammar questions for difficulty tier '{norm_diff}' at level '{norm_level}'",
            )

    topic_notice: str | None = None
    pool = base_pool
    if norm_topic:
        filtered = await load_eligible_question_pool(
            db,
            game_type="grammar_quiz",
            cefr_level=norm_level,
            static_items=static_items,
            topic=norm_topic,
            difficulty=norm_diff,
        )
        if norm_diff:
            filtered = [q for q in filtered if q.get("difficulty_tier") == norm_diff]
        if filtered:
            pool = filtered
        else:
            topic_notice = f"Chủ đề '{topic}' chưa có câu riêng ở cấp độ {norm_level}; đang hiển thị toàn bộ bộ câu hỏi {norm_level}."

    requested_word_ids = parse_word_ids_param(word_ids)
    excluded_word_ids = parse_word_ids_param(exclude_ids)
    selection = await select_questions_for_round(
        db,
        user_id=current_user.id,
        game_type="grammar_quiz",
        pool=pool,
        count=count,
        prompt_fn=lambda q: str(q["question"]),
        mode=mode,
        source_session=source_session,
        word_ids=requested_word_ids or None,
        exclude_ids=excluded_word_ids or None,
        caps=caps,
    )
    timer_seconds = GRAMMAR_TIMER_BY_TIER.get(norm_diff or "medium", 12)
    resolved_tier = norm_diff or "mixed"

    public_questions: List[dict] = []
    expected_items: List[dict] = []
    for i, q in enumerate(selection.selected, start=1):
        shuffled_options = q["options"].copy()
        random.shuffle(shuffled_options)
        q_topic = str(q.get("topic") or "general")
        q_cefr = str(q.get("cefr_level") or norm_level).upper()
        q_tier = str(q.get("difficulty_tier") or norm_diff or "medium")
        explanation_detail = _question_explanation_from_item(
            q,
            prompt_text=q["question"],
            shuffled_options=shuffled_options,
            topic=q_topic,
            cefr_level=q_cefr,
        )
        q_key = stable_question_key("grammar_quiz", q["question"])
        public_questions.append({
            "id": i,
            "question_key": q_key,
            "question": q["question"],
            "options": shuffled_options,
            "topic": q_topic,
            "cefr_level": q_cefr,
            "difficulty_tier": q_tier,
        })
        expected_items.append({
            "id": str(i),
            "question_key": q_key,
            "prompt": q["question"],
            "answer": q["correct_answer"],
            "accepted_answers": explanation_detail["accepted_answers"],
            "xp_value": XP_BY_LEVEL.get(norm_level, 15),
            "topic": q_topic,
            "cefr_level": q_cefr,
            "difficulty_tier": q_tier,
            "explanation": explanation_detail,
        })

    snapshot = {
        "game": "grammar_quiz",
        "cefr_level": norm_level,
        "topic": norm_topic or "mixed",
        "difficulty_tier": resolved_tier,
        "timer_seconds_per_question": timer_seconds,
        "total_xp": len(public_questions) * XP_BY_LEVEL.get(norm_level, 15),
        "questions": public_questions,
        "total": len(public_questions),
    }
    session_id_value: str | None = None
    if create_session:
        session = await _create_game_session_safe(
            db,
            caps=caps,
            user_id=current_user.id,
            game_type="grammar_quiz",
            cefr_level=norm_level,
            category=norm_topic,
            expected_items=expected_items,
            session_metadata={
                "topic": norm_topic or "mixed",
                "difficulty_tier": resolved_tier,
                "round_mode": mode,
                "source_session_id": str(source_session_id) if source_session_id else None,
            },
            content_snapshot=snapshot,
        )
        await _persist_round_columns(
            db,
            session=session,
            round_mode=mode,
            source_session_id=source_session_id,
            caps=caps,
        )
        session_id_value = _session_id(session)

    return {
        "session_id": session_id_value,
        "read_only": not create_session,
        **snapshot,
        "round_mode": mode,
        "source_session_id": str(source_session_id) if source_session_id else None,
        "eligible_pool_count": selection.eligible_pool_count,
        "unseen_pool_count": selection.unseen_pool_count,
        "pool_exhausted": selection.pool_exhausted,
        "pool_notice": topic_notice or selection.pool_notice,
        "mix_breakdown": selection.mix_breakdown,
    }


@router.get("/grammar-quiz")
async def get_grammar_quiz(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    topic: Optional[str] = Query(None, description="Grammar topic filter (optional)"),
    difficulty: Optional[GrammarDifficultyTier] = Query(
        None,
        description="Difficulty tier (easy, medium, hard) — distinct from CEFR level",
    ),
    count: int = Query(10, ge=3, le=15, description="Number of questions"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs"),
    exclude_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs/prompts to exclude"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Read-only preview of grammar quiz questions without leaking answers/explanations."""
    return await _handle_grammar_quiz(
        level=level,
        topic=topic,
        difficulty=difficulty,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        db=db,
        current_user=current_user,
        create_session=False,
    )


@router.post("/grammar-quiz")
async def start_grammar_quiz_session(
    level: Optional[str] = Query(None, description="CEFR level (A1-C2)"),
    topic: Optional[str] = Query(None, description="Grammar topic filter (optional)"),
    difficulty: Optional[GrammarDifficultyTier] = Query(
        None,
        description="Difficulty tier (easy, medium, hard) — distinct from CEFR level",
    ),
    count: int = Query(10, ge=3, le=15, description="Number of questions"),
    mode: GameRoundMode = Query("new", description="Round mode: new | replay | review"),
    source_session_id: Optional[uuid.UUID] = Query(None, description="Prior session ID for replay/review"),
    word_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs"),
    exclude_ids: Optional[str] = Query(None, description="Optional comma-separated item IDs/prompts to exclude"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a stateful Grammar Quiz session without leaking answers/explanations."""
    return await _handle_grammar_quiz(
        level=level,
        topic=topic,
        difficulty=difficulty,
        count=count,
        mode=mode,
        source_session_id=source_session_id,
        word_ids=word_ids,
        exclude_ids=exclude_ids,
        db=db,
        current_user=current_user,
        create_session=True,
    )


# ============================================================================
# Game Session Progress & Completion
# ============================================================================

@router.get(
    "/sessions/{session_id}",
    response_model=GameSessionProgressResponse,
)
@router.get(
    "/sessions/{session_id}/progress",
    response_model=GameSessionProgressResponse,
)
async def get_game_session_progress(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = await get_game_session_for_update(
        db,
        session_id=session_id,
        user_id=current_user.id,
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found.",
        )
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This game session belongs to another user.",
        )

    session_data = session.session_data or {}
    expected_by_id = {
        str(item.get("id") or ""): item
        for item in (session_data.get("expected_items") or [])
    }
    answers = _stored_answer_map(session_data)
    progress_answers = [
        _progress_answer_response(
            session=session,
            expected=expected_by_id[item_id],
            answer=answer,
            already_submitted=True,
        )
        for item_id, answer in answers.items()
        if item_id in expected_by_id
    ]
    progress_status = (
        "completed"
        if session.completed_at
        else "expired"
        if _game_session_expired(session)
        else "in_progress"
    )
    raw_content = session_data.get("content_snapshot") or {}
    public_content = (
        raw_content
        if session.completed_at is not None
        else _sanitize_content_for_in_progress(raw_content)
    )
    return GameSessionProgressResponse(
        session_id=str(session.id),
        game_type=session.game_type,
        cefr_level=session.cefr_level,
        round_mode=_resolve_session_round_mode(session),
        source_session_id=_resolve_session_source_id(session),
        status=progress_status,
        content=public_content,
        answers=progress_answers,
    )


@router.post(
    "/sessions/{session_id}/answers/{item_id}",
    response_model=GameAnswerProgressResponse,
)
async def save_game_answer(
    session_id: uuid.UUID,
    item_id: str,
    body: GameAnswerProgressRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = await get_game_session_for_update(
        db,
        session_id=session_id,
        user_id=current_user.id,
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found.",
        )
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This game session belongs to another user.",
        )
    if session.completed_at is not None or session.xp_awarded:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Completed game answers cannot be changed.",
        )
    if _game_session_expired(session):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Game session has expired.",
        )

    session_data = dict(session.session_data or {})
    expected_by_id = {
        str(item.get("id") or ""): item
        for item in (session_data.get("expected_items") or [])
    }
    normalized_item_id = item_id.strip()
    expected = expected_by_id.get(normalized_item_id)
    if expected is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game item not found in this session.",
        )

    stored_answers = _stored_answer_map(session_data)
    if normalized_item_id in stored_answers:
        stored = stored_answers[normalized_item_id]
        if _normalize_game_answer(stored) != _normalize_game_answer(body.answer):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This answer has already been finalized.",
            )
        return _progress_answer_response(
            session=session,
            expected=expected,
            answer=stored,
            already_submitted=True,
        )

    stored_answers[normalized_item_id] = body.answer
    session.session_data = {
        **session_data,
        "submitted_answers": stored_answers,
    }
    await db.commit()
    return _progress_answer_response(
        session=session,
        expected=expected,
        answer=body.answer,
        already_submitted=False,
    )


@router.post(
    "/sessions/{session_id}/complete",
    response_model=GameSessionCompleteResponse,
)
async def complete_game_session(
    session_id: uuid.UUID,
    body: GameSessionCompleteRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = await get_game_session_for_update(
        db,
        session_id=session_id,
        user_id=current_user.id,
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found.",
        )
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This game session belongs to another user.",
        )

    round_mode = _resolve_session_round_mode(session)
    caps = await detect_game_schema_capabilities(db)

    if session.completed_at is not None and round_mode == "replay":
        sdata = session.session_data or {}
        score_result = sdata.get("score_result") or {}
        total_q = session.total_questions or 0
        correct_q = session.correct_answers or 0
        acc = score_result.get(
            "accuracy",
            round(100.0 * correct_q / total_q, 1) if total_q else 0.0,
        )
        return GameSessionCompleteResponse(
            session_id=str(session.id),
            game_type=session.game_type,
            correct_count=correct_q,
            total_count=total_q,
            raw_xp=score_result.get("raw_xp", 0),
            penalties=score_result.get("penalties", 0),
            base_xp=score_result.get("base_xp", 0),
            xp_awarded=0,
            gems_awarded=0,
            accuracy=acc,
            round_mode="replay",
            award_status="replay_no_reward",
            duration_seconds=session.duration_seconds or 0,
            xp_result=None,
            encountered_words=sdata.get("encountered_words") or [],
            review_words=sdata.get("review_words") or [],
        )

    if session.completed_at is not None and (
        session.xp_awarded
        or (round_mode != "replay" and session.xp_earned == 0)
    ):
        existing_award = await get_existing_xp_award(
            db=db,
            user=current_user,
            source="game",
            source_id=str(session.id),
        )
        if existing_award is None and session.xp_awarded:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Completed game session has no XP transaction.",
            )
        sdata = session.session_data or {}
        score_result = sdata.get("score_result") or {}
        total_q = session.total_questions or 0
        correct_q = session.correct_answers or 0
        acc = score_result.get(
            "accuracy",
            round(100.0 * correct_q / total_q, 1) if total_q else 0.0,
        )
        return GameSessionCompleteResponse(
            session_id=str(session.id),
            game_type=session.game_type,
            correct_count=correct_q,
            total_count=total_q,
            raw_xp=score_result.get("raw_xp", session.xp_earned or 0),
            penalties=score_result.get("penalties", 0),
            base_xp=score_result.get(
                "base_xp",
                existing_award.base_xp if existing_award else 0,
            ),
            xp_awarded=existing_award.xp_awarded if existing_award else 0,
            gems_awarded=int(score_result.get("gems_awarded", 0) or 0),
            accuracy=acc,
            round_mode=round_mode,
            award_status="already_awarded",
            duration_seconds=session.duration_seconds or 0,
            xp_result=existing_award.to_dict() if existing_award else None,
            encountered_words=sdata.get("encountered_words") or [],
            review_words=sdata.get("review_words") or [],
        )
    if session.completed_at is not None or session.xp_awarded:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Game session is in an inconsistent completion state.",
        )

    if (
        body.round_completion_key
        and caps.has_session_integrity_cols
        and is_real_async_db(db)
    ):
        dup = await db.execute(
            select(GameSession.id).where(
                GameSession.user_id == current_user.id,
                GameSession.round_completion_key == body.round_completion_key,
            )
        )
        dup_id = dup.scalar_one_or_none()
        if dup_id is not None and dup_id != session.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This round_completion_key has already been used.",
            )

    started_at = session.started_at or session.created_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    completed_at = datetime.now(timezone.utc)
    duration_seconds = max(0, int((completed_at - started_at).total_seconds()))
    if duration_seconds > GAME_SESSION_TTL_SECONDS:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Game session has expired.",
        )
    if duration_seconds < 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Game session completed too quickly.",
        )

    session_data = session.session_data or {}
    expected_items = session_data.get("expected_items") or []
    hint_costs = session_data.get("hint_costs") or []
    hint_penalty = sum(hint_costs[:body.hints_used])

    persisted_answers = _stored_answer_map(session_data)
    submitted_ids = [answer.id.strip() for answer in body.answers]
    if len(submitted_ids) != len(set(submitted_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate answer IDs are not allowed.",
        )
    request_answers = {
        answer.id.strip(): answer.answer for answer in body.answers
    }
    for item_id, persisted_answer in persisted_answers.items():
        requested_answer = request_answers.get(item_id)
        if (
            requested_answer is not None
            and _normalize_game_answer(requested_answer)
            != _normalize_game_answer(persisted_answer)
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Answer {item_id} has already been finalized.",
            )
        request_answers[item_id] = persisted_answer
    effective_answers = [
        {"id": item_id, "answer": answer}
        for item_id, answer in request_answers.items()
    ]

    try:
        score = score_game(
            game_type=session.game_type,
            expected_items=expected_items,
            submitted_answers=effective_answers,
            hint_penalty=hint_penalty,
        )
    except GameScoringError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    submitted_by_id = {
        answer["id"].strip(): answer["answer"] for answer in effective_answers
    }
    accuracy = (
        round(100.0 * score.correct_count / score.total_count, 1)
        if score.total_count > 0
        else 0.0
    )

    encountered_words: list[dict] = []
    review_words: list[dict] = []
    if is_real_async_db(db):
        encountered_words, review_words = await record_session_encounters(
            db,
            user_id=current_user.id,
            session_id=session.id,
            game_type=session.game_type,
            round_mode=round_mode,
            cefr_level=session.cefr_level,
            expected_items=expected_items,
            submitted_by_id=submitted_by_id,
            item_xp_awarded=(round_mode != "replay"),
            caps=caps,
        )
    else:
        for expected in expected_items:
            iid = str(expected["id"]).strip()
            is_ok = iid not in score.incorrect_ids
            summary = {
                "item_id": iid,
                "word": str(expected.get("word") or expected.get("answer") or ""),
                "vietnamese_translation": (expected.get("explanation") or {}).get("vietnamese_translation"),
                "cefr_level": expected.get("cefr_level") or session.cefr_level,
                "is_correct": is_ok,
                "knowledge_state": "learning" if is_ok else "unknown",
            }
            encountered_words.append(summary)
            if not is_ok:
                review_words.append(summary)

    # Replay mode: record non-farming logs accurately, award 0 XP and 0 Gems
    if round_mode == "replay":
        session.score = score.correct_count
        session.correct_answers = score.correct_count
        session.total_questions = score.total_count
        session.duration_seconds = duration_seconds
        session.xp_earned = 0
        session.xp_awarded = False
        session.completed_at = completed_at
        session.session_data = {
            **session_data,
            "submitted_answers": effective_answers,
            "client_duration_seconds": body.client_duration_seconds,
            "hints_used": body.hints_used,
            "round_completion_key": body.round_completion_key,
            "encountered_words": encountered_words,
            "review_words": review_words,
            "score_result": {
                "raw_xp": score.raw_xp,
                "penalties": score.penalties,
                "base_xp": 0,
                "gems_awarded": 0,
                "accuracy": accuracy,
            },
        }
        if caps.has_session_integrity_cols and is_real_async_db(db):
            await db.execute(
                update(GameSession)
                .where(GameSession.id == session.id)
                .values(
                    round_mode="replay",
                    round_completion_key=body.round_completion_key,
                    gems_awarded=0,
                )
            )
        try:
            await db.commit()
        except IntegrityError as exc:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate round completion key.",
            ) from exc

        return GameSessionCompleteResponse(
            session_id=str(session.id),
            game_type=session.game_type,
            correct_count=score.correct_count,
            total_count=score.total_count,
            raw_xp=score.raw_xp,
            penalties=score.penalties,
            base_xp=0,
            xp_awarded=0,
            gems_awarded=0,
            accuracy=accuracy,
            round_mode="replay",
            award_status="replay_no_reward",
            duration_seconds=duration_seconds,
            xp_result=None,
            encountered_words=encountered_words,
            review_words=review_words,
        )

    # Normal ("new") or "review" round: record lapses + atomically award XP & fair Gems
    for expected in expected_items:
        item_id = str(expected["id"]).strip()
        if item_id in score.incorrect_ids:
            submitted_answer = submitted_by_id[item_id]
            expected_answer = expected["answer"]
            try:
                async with db.begin_nested():
                    await record_learner_error(
                        db,
                        user_id=current_user.id,
                        source="game",
                        is_correct=False,
                        submitted_answer=submitted_answer,
                        correct_answer=str(expected_answer or ""),
                        context={
                            "game_type": session.game_type,
                            "session_id": str(session.id),
                        },
                    )
                    if session.game_type in {
                        "word_scramble",
                        "spelling_bee",
                        "matching",
                        "hangman",
                    }:
                        await record_game_vocab_lapse(
                            db,
                            user_id=current_user.id,
                            game_word_id=str(expected["id"]),
                        )
                    elif session.game_type == "grammar_quiz" and expected.get("topic"):
                        await record_game_grammar_lapse(
                            db,
                            user_id=current_user.id,
                            topic=expected["topic"],
                        )
            except Exception as lapse_exc:
                logger.warning(
                    "Best-effort lapse logging skipped for session %s item %s: %s",
                    session.id,
                    item_id,
                    lapse_exc,
                )

    item_multiplier = await ItemEffectsService(db).get_xp_multiplier(current_user.id)
    xp_result = await award_xp_transaction(
        db=db,
        user=current_user,
        source="game",
        base_xp=score.final_base_xp,
        source_id=str(session.id),
        source_detail=session.game_type,
        duration_seconds=duration_seconds,
        commit=False,
        item_multiplier=item_multiplier,
    )

    gems_earned = _compute_fair_game_gems(
        game_type=session.game_type,
        round_mode=round_mode,
        correct_count=score.correct_count,
        total_count=score.total_count,
        accuracy=accuracy,
    )
    if gems_earned > 0 and is_real_async_db(db):
        await WalletCRUD.add_gems(
            db,
            current_user.id,
            gems_earned,
            source="game_complete",
            description=f"Completed {session.game_type} ({round_mode}, {accuracy}%)",
            commit=False,
        )

    session.score = score.correct_count
    session.correct_answers = score.correct_count
    session.total_questions = score.total_count
    session.duration_seconds = duration_seconds
    session.xp_earned = xp_result.xp_awarded
    session.xp_awarded = True
    session.completed_at = completed_at
    session.session_data = {
        **session_data,
        "submitted_answers": effective_answers,
        "client_duration_seconds": body.client_duration_seconds,
        "hints_used": body.hints_used,
        "round_completion_key": body.round_completion_key,
        "encountered_words": encountered_words,
        "review_words": review_words,
        "score_result": {
            "raw_xp": score.raw_xp,
            "penalties": score.penalties,
            "base_xp": score.final_base_xp,
            "gems_awarded": gems_earned,
            "accuracy": accuracy,
        },
    }
    if caps.has_session_integrity_cols and is_real_async_db(db):
        await db.execute(
            update(GameSession)
            .where(GameSession.id == session.id)
            .values(
                round_mode=round_mode,
                round_completion_key=body.round_completion_key,
                gems_awarded=gems_earned,
            )
        )
    try:
        await update_user_streak(db, current_user.id)
    except Exception as e:
        logger.error("Error updating streak on game completion: %s", e, exc_info=True)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate round completion key.",
        ) from exc

    await invalidate_cache("leaderboard")
    if gems_earned > 0:
        await delete_cached(build_cache_key("wallet", user_id=str(current_user.id)))

    # CEFR proficiency tracking (capture scalar ID/level before any helper commit)
    user_id = current_user.id
    user_level = current_user.level
    try:
        level_code = session.cefr_level or user_level
        if level_code in {lvl.value for lvl in ProficiencyLevel}:
            total = score.total_count or 1
            await record_exercise_results_for_user(
                db,
                current_user,
                [
                    ExerciseResult(
                        exercise_type="game",
                        skill=ProficiencyService.skill_for_game(session.game_type),
                        difficulty_level=ProficiencyLevel(level_code),
                        is_correct=score.correct_count >= total,
                        score=min(100.0, 100.0 * score.correct_count / total),
                        time_spent_seconds=duration_seconds,
                    )
                ],
            )
    except Exception as e:
        logger.warning("Proficiency update error: %s", e)
        await db.rollback()

    try:
        unlocked_achievements = await check_achievements_for_user(
            db,
            user_id,
            "game_complete",
        )
        if unlocked_achievements:
            await db.commit()
            await delete_cached(
                build_cache_key(
                    "achievements_me",
                    user_id=str(user_id),
                )
            )
            await delete_cached(
                build_cache_key("wallet", user_id=str(user_id))
            )
    except Exception:
        logger.exception(
            "Achievement evaluation failed after game session %s",
            session.id,
        )
        await db.rollback()

    return GameSessionCompleteResponse(
        session_id=str(session.id),
        game_type=session.game_type,
        correct_count=score.correct_count,
        total_count=score.total_count,
        raw_xp=score.raw_xp,
        penalties=score.penalties,
        base_xp=score.final_base_xp,
        xp_awarded=xp_result.xp_awarded,
        gems_awarded=gems_earned,
        accuracy=accuracy,
        round_mode=round_mode,
        award_status=(
            "awarded" if (xp_result.xp_awarded > 0 or gems_earned > 0) else "no_reward"
        ),
        duration_seconds=duration_seconds,
        xp_result=xp_result.to_dict(),
        encountered_words=encountered_words,
        review_words=review_words,
    )


# ============================================================================
# Game Categories Metadata
# ============================================================================

@router.get("/categories")
async def get_game_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get distinct word categories and their word counts from the game_words table."""
    await _ensure_seeded(db)

    result = await db.execute(
        select(GameWord.category, func.count(GameWord.id).label("count"))
        .group_by(GameWord.category)
    )
    rows = result.all()

    return {
        "categories": [
            {
                "id": row.category,
                "label": row.category.replace("_", " ").title(),
                "count": row.count,
            }
            for row in rows
        ]
    }


# ============================================================================
# Phase 4: Persistent Vocabulary Encounter History APIs
# ============================================================================

@router.get(
    "/vocabulary-history",
    response_model=VocabularyHistoryListResponse,
)
async def get_vocabulary_history(
    category: Literal[
        "all", "wrong", "unknown", "known", "needs_review", "recent"
    ] = Query("all", description="History category filter"),
    game_type: Optional[str] = Query(None, description="Filter by last game type"),
    cefr_level: Optional[str] = Query(None, description="Filter by CEFR level (A1-C2)"),
    topic: Optional[str] = Query(None, description="Filter by topic/category"),
    search: Optional[str] = Query(None, max_length=100, description="Search word or translation"),
    sort: Literal["recent", "most_missed", "alpha"] = Query(
        "recent", description="Sort order"
    ),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List current user's encountered game vocabulary with category counts."""
    data = await list_vocabulary_history(
        db,
        user_id=current_user.id,
        category=category,
        game_type=game_type,
        cefr_level=cefr_level,
        topic=topic,
        search=search,
        sort=sort,
        limit=limit,
        offset=offset,
    )
    return VocabularyHistoryListResponse(**data)


@router.get(
    "/vocabulary-history/{entry_id}",
    response_model=VocabularyHistoryItemResponse,
)
async def get_vocabulary_history_item(
    entry_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single encountered vocabulary entry owned by the current user."""
    item = await get_vocabulary_history_detail(
        db, user_id=current_user.id, entry_id=entry_id
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vocabulary history entry not found.",
        )
    return VocabularyHistoryItemResponse(**item)


@router.patch(
    "/vocabulary-history/{entry_id}/state",
    response_model=VocabularyHistoryItemResponse,
)
async def patch_vocabulary_history_state(
    entry_id: str,
    body: VocabularyHistoryStateUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update user's Known/Unknown/Learning state without overwriting SM-2 schedules."""
    updated = await update_vocabulary_history_state(
        db,
        user_id=current_user.id,
        entry_id=entry_id,
        knowledge_state=body.knowledge_state,
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vocabulary history entry not found.",
        )
    return VocabularyHistoryItemResponse(**updated)


@router.post(
    "/vocabulary-history/{entry_id}/add-to-review",
    response_model=VocabularyHistoryAddToReviewResponse,
)
async def post_vocabulary_history_add_to_review(
    entry_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add encountered word to user's SM-2 review queue only if absent (non-destructive)."""
    result = await add_vocabulary_history_to_review(
        db, user_id=current_user.id, entry_id=entry_id
    )
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vocabulary history entry not found.",
        )
    return VocabularyHistoryAddToReviewResponse(**result)
