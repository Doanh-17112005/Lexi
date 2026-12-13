"""Persistent vocabulary encounter & question attempt service for games.

Handles:
- Runtime DB schema capability detection (so unmigrated live DB keeps serving 200 OK)
- Recording persistent per-(user, item) vocabulary encounters without mutating SM-2
- Recording non-vocab question attempts (grammar_quiz, fill_blank) & replay logs
- Querying, filtering, updating knowledge state, and non-destructive SM-2 add-to-review
"""

from __future__ import annotations

import hashlib
import inspect
import logging
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.games import (
    GameWord,
    UserQuestionAttempt,
    UserVocabularyEncounter,
)
from app.models.vocabulary import (
    DifficultyLevel,
    PartOfSpeech,
    UserVocabulary,
    VocabularyItem,
    VocabularyStatus,
)
from app.services.game_scoring_service import is_answer_correct
from app.services.vocabulary_catalog_policy import (
    is_placeholder_definition,
    normalize_all_tags,
)
from app.services.vocabulary_staging_service import (
    _PLACEHOLDER_PATTERNS,
    _has_mojibake,
    is_vocabulary_item_learner_eligible,
)

logger = logging.getLogger(__name__)

VOCAB_GAME_TYPES = {"word_scramble", "matching", "spelling_bee", "hangman"}


@dataclass(frozen=True)
class GameSchemaCapabilities:
    has_encounters_table: bool = False
    has_question_attempts_table: bool = False
    has_session_integrity_cols: bool = False


def is_real_async_db(db: Any) -> bool:
    """Return True when `db` is a real AsyncSession (not a synchronous unit-test MagicMock)."""
    if isinstance(db, AsyncSession):
        return True
    execute_attr = getattr(db, "execute", None)
    return inspect.iscoroutinefunction(execute_attr) and hasattr(db, "begin_nested")


async def detect_game_schema_capabilities(db: Any) -> GameSchemaCapabilities:
    """Safely inspect whether Phase 4/6 game tables and columns exist in the active DB."""
    if not isinstance(db, AsyncSession):
        return GameSchemaCapabilities()

    has_encounters = False
    has_attempts = False
    has_session_cols = False

    for table_name in ("user_vocabulary_encounters", "user_question_attempts"):
        try:
            async with db.begin_nested():
                await db.execute(text(f"SELECT 1 FROM {table_name} LIMIT 0"))
            if table_name == "user_vocabulary_encounters":
                has_encounters = True
            else:
                has_attempts = True
        except Exception:
            pass

    try:
        async with db.begin_nested():
            await db.execute(
                text(
                    "SELECT round_mode, source_session_id, round_completion_key, gems_awarded "
                    "FROM game_sessions LIMIT 0"
                )
            )
        has_session_cols = True
    except Exception:
        has_session_cols = False

    return GameSchemaCapabilities(
        has_encounters_table=has_encounters,
        has_question_attempts_table=has_attempts,
        has_session_integrity_cols=has_session_cols,
    )


def stable_question_key(game_type: str, prompt: str) -> str:
    """Generate a deterministic, compact key for a grammar/fill-blank prompt."""
    normalized = " ".join(str(prompt or "").strip().casefold().split())
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:24]
    return f"{game_type}:{digest}"


def is_valid_game_word_text(word: str | None) -> bool:
    """Reject empty, placeholder, or obviously corrupted word strings."""
    text_val = str(word or "").strip()
    if len(text_val) < 2 or len(text_val) > 60:
        return False
    if any(ch.isdigit() for ch in text_val):
        return False
    if not re.fullmatch(r"[A-Za-z][A-Za-z\s'\-]*", text_val):
        return False
    return True


def is_valid_game_word(word_obj: GameWord, blocked_words: set[str] | None = None) -> bool:
    """Return True if a GameWord is clean, non-placeholder, and not blocked/quarantined."""
    if not is_valid_game_word_text(word_obj.word):
        return False
    definition = str(word_obj.definition or "").strip()
    if is_placeholder_definition(definition):
        return False
    if any(definition.lower().startswith(prefix) for prefix in _PLACEHOLDER_PATTERNS):
        return False
    if _has_mojibake(
        [
            word_obj.word,
            definition,
            word_obj.hint,
            word_obj.example_sentence,
            word_obj.vietnamese_translation,
        ]
    ):
        return False
    if blocked_words and word_obj.word.strip().casefold() in blocked_words:
        return False
    return True


def is_valid_published_vocab_item(vocab: VocabularyItem) -> bool:
    """Return True only if a VocabularyItem is PUBLISHED and lexically valid."""
    if not is_valid_game_word_text(vocab.word):
        return False
    return is_vocabulary_item_learner_eligible(vocab)


def _parse_uuid(value: Any) -> uuid.UUID | None:
    try:
        return uuid.UUID(str(value))
    except (TypeError, ValueError, AttributeError):
        return None


def _extract_vocab_examples(
    vocab: VocabularyItem | None,
    game_word: GameWord | None,
) -> list[dict[str, str]]:
    examples: list[dict[str, str]] = []
    if game_word and game_word.example_sentence:
        examples.append(
            {
                "en": game_word.example_sentence,
                "vi": (
                    f"Ví dụ dùng từ '{game_word.word}'"
                    + (f" ({game_word.vietnamese_translation})" if game_word.vietnamese_translation else "")
                    + "."
                ),
            }
        )
    if vocab and isinstance(vocab.translation, dict):
        raw_en = vocab.translation.get("examples_en") or vocab.translation.get("examples") or []
        raw_vi = vocab.translation.get("examples_vi") or []
        if isinstance(raw_en, list):
            for idx, ex in enumerate(raw_en):
                if isinstance(ex, dict):
                    en_txt = str(ex.get("en") or "").strip()
                    vi_txt = str(ex.get("vi") or "").strip()
                    if en_txt:
                        examples.append({"en": en_txt, "vi": vi_txt})
                elif isinstance(ex, str) and ex.strip():
                    vi_txt = str(raw_vi[idx]).strip() if isinstance(raw_vi, list) and idx < len(raw_vi) else ""
                    examples.append({"en": ex.strip(), "vi": vi_txt})
    # Deduplicate by English sentence
    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for item in examples:
        key = item["en"].casefold()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def _extract_vocab_vi(
    vocab: VocabularyItem | None,
    game_word: GameWord | None,
) -> str | None:
    if game_word and game_word.vietnamese_translation:
        return game_word.vietnamese_translation
    if vocab and isinstance(vocab.translation, dict):
        vi = vocab.translation.get("vi") or vocab.translation.get("vietnamese_meaning")
        if isinstance(vi, str) and vi.strip():
            return vi.strip()
    return None


def _extract_topics(
    encounter: UserVocabularyEncounter,
    vocab: VocabularyItem | None,
    game_word: GameWord | None,
) -> list[str]:
    topics: list[str] = []
    if encounter.topic:
        topics.append(encounter.topic)
    if game_word and game_word.category and game_word.category not in topics:
        topics.append(game_word.category)
    if vocab and vocab.tags:
        for tag in normalize_all_tags(vocab.tags):
            if tag not in {"verified", "needs_review", "draft", "conflict", "blocked"} and tag not in topics:
                topics.append(tag)
    return topics


async def record_session_encounters(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    session_id: uuid.UUID,
    game_type: str,
    round_mode: str,
    cefr_level: str | None,
    expected_items: list[dict[str, Any]],
    submitted_by_id: dict[str, str],
    item_xp_awarded: bool,
    caps: GameSchemaCapabilities | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Persist encounters & non-vocab question attempts for a completed session.

    Returns `(encountered_words, review_words)` summaries for the completion response.
    """
    if caps is None:
        caps = await detect_game_schema_capabilities(db)

    now = datetime.now(timezone.utc)
    encountered_words: list[dict[str, Any]] = []
    review_words: list[dict[str, Any]] = []

    if game_type in VOCAB_GAME_TYPES:
        # Preload matching GameWords and VocabularyItems cleanly in bulk
        candidate_uuids = [
            parsed
            for item in expected_items
            if (parsed := _parse_uuid(item.get("id"))) is not None
        ]
        game_words_by_id: dict[uuid.UUID, GameWord] = {}
        vocab_by_id: dict[uuid.UUID, VocabularyItem] = {}
        if candidate_uuids:
            gw_res = await db.execute(
                select(GameWord).where(GameWord.id.in_(candidate_uuids))
            )
            for gw in gw_res.scalars().all():
                game_words_by_id[gw.id] = gw

            v_res = await db.execute(
                select(VocabularyItem).where(VocabularyItem.id.in_(candidate_uuids))
            )
            for v in v_res.scalars().all():
                vocab_by_id[v.id] = v

        # Resolve words & optional VocabularyItem matches by lowercase word
        words_lower: set[str] = set()
        for item in expected_items:
            raw_word = str(item.get("word") or item.get("answer") or "").strip()
            pid = _parse_uuid(item.get("id"))
            if pid and pid in game_words_by_id:
                raw_word = game_words_by_id[pid].word
            elif pid and pid in vocab_by_id:
                raw_word = vocab_by_id[pid].word
            if raw_word:
                words_lower.add(raw_word.casefold())

        vocab_by_word: dict[str, VocabularyItem] = {}
        if words_lower:
            vw_res = await db.execute(
                select(VocabularyItem).where(
                    func.lower(VocabularyItem.word).in_(list(words_lower))
                )
            )
            for v in vw_res.scalars().all():
                vocab_by_word.setdefault(v.word.casefold(), v)

        # Load existing encounters for this user to avoid N+1
        existing_encounters: dict[str, UserVocabularyEncounter] = {}
        if caps.has_encounters_table:
            enc_res = await db.execute(
                select(UserVocabularyEncounter).where(
                    UserVocabularyEncounter.user_id == user_id
                )
            )
            for enc in enc_res.scalars().all():
                existing_encounters[enc.item_id] = enc

        for item in expected_items:
            raw_id = str(item.get("id") or "").strip()
            submitted = submitted_by_id.get(raw_id, "")
            is_correct = is_answer_correct(submitted, item)

            pid = _parse_uuid(raw_id)
            gw = game_words_by_id.get(pid) if pid else None
            vocab = vocab_by_id.get(pid) if pid else None

            display_word = (
                (gw.word if gw else None)
                or (vocab.word if vocab else None)
                or str(item.get("word") or item.get("answer") or "").strip()
            )
            if vocab is None and display_word:
                vocab = vocab_by_word.get(display_word.casefold())

            vi_translation = (
                _extract_vocab_vi(vocab, gw)
                or (item.get("explanation") or {}).get("vietnamese_translation")
            )
            item_cefr = (
                (gw.cefr_level if gw else None)
                or (getattr(vocab.difficulty_level, "value", vocab.difficulty_level) if vocab else None)
                or item.get("cefr_level")
                or cefr_level
            )
            item_topic = (
                (gw.category if gw else None)
                or item.get("topic")
                or item.get("category")
            )
            stable_item_id = (
                str(gw.id)
                if gw
                else str(vocab.id)
                if vocab
                else f"word:{display_word.casefold()}"
            )

            knowledge_state = "learning" if is_correct else "unknown"
            encounter_entry_id: str | None = None

            if caps.has_encounters_table and display_word:
                enc = existing_encounters.get(stable_item_id)
                if enc is None:
                    enc = UserVocabularyEncounter(
                        id=uuid.uuid4(),
                        user_id=user_id,
                        item_id=stable_item_id,
                        game_word_id=gw.id if gw else None,
                        vocabulary_id=vocab.id if vocab else None,
                        word=display_word,
                        cefr_level=item_cefr,
                        topic=item_topic,
                        last_game_type=game_type,
                        first_encountered_at=now,
                        last_encountered_at=now,
                        total_encounters=1,
                        correct_attempts=1 if is_correct else 0,
                        incorrect_attempts=0 if is_correct else 1,
                        last_result="correct" if is_correct else "incorrect",
                        knowledge_state=knowledge_state,
                        needs_review=not is_correct,
                        created_at=now,
                        updated_at=now,
                    )
                    db.add(enc)
                    existing_encounters[stable_item_id] = enc
                else:
                    enc.last_encountered_at = now
                    enc.last_game_type = game_type
                    enc.total_encounters = (enc.total_encounters or 0) + 1
                    if gw and enc.game_word_id is None:
                        enc.game_word_id = gw.id
                    if vocab and enc.vocabulary_id is None:
                        enc.vocabulary_id = vocab.id
                    if item_cefr and not enc.cefr_level:
                        enc.cefr_level = item_cefr
                    if item_topic and not enc.topic:
                        enc.topic = item_topic
                    if is_correct:
                        enc.correct_attempts = (enc.correct_attempts or 0) + 1
                        enc.last_result = "correct"
                        if enc.knowledge_state == "unknown":
                            enc.knowledge_state = "learning"
                    else:
                        enc.incorrect_attempts = (enc.incorrect_attempts or 0) + 1
                        enc.last_result = "incorrect"
                        enc.needs_review = True
                        if enc.knowledge_state == "known":
                            enc.knowledge_state = "learning"
                    enc.updated_at = now

                knowledge_state = enc.knowledge_state
                encounter_entry_id = str(enc.id)

            if caps.has_question_attempts_table and display_word:
                q_key = f"{game_type}:{stable_item_id}"
                attempt_xp = int(item.get("xp_value") or 0) if (item_xp_awarded and is_correct) else 0
                existing_attempt = await db.execute(
                    select(UserQuestionAttempt.id).where(
                        UserQuestionAttempt.session_id == session_id,
                        UserQuestionAttempt.question_key == q_key,
                    )
                )
                if existing_attempt.scalar_one_or_none() is None:
                    db.add(
                        UserQuestionAttempt(
                            id=uuid.uuid4(),
                            user_id=user_id,
                            session_id=session_id,
                            game_type=game_type,
                            round_mode=round_mode,
                            question_key=q_key,
                            prompt_preview=display_word,
                            topic=item_topic,
                            cefr_level=item_cefr,
                            submitted_answer=submitted,
                            correct_answer=str(item.get("answer") or ""),
                            is_correct=is_correct,
                            xp_awarded=attempt_xp,
                            attempted_at=now,
                        )
                    )

            word_summary = {
                "entry_id": encounter_entry_id,
                "item_id": stable_item_id,
                "word": display_word,
                "vietnamese_translation": vi_translation,
                "cefr_level": item_cefr,
                "is_correct": is_correct,
                "knowledge_state": knowledge_state,
            }
            encountered_words.append(word_summary)
            if not is_correct:
                review_words.append(word_summary)
    else:
        # Non-vocabulary games: fill_blank, grammar_quiz
        for item in expected_items:
            raw_id = str(item.get("id") or "").strip()
            submitted = submitted_by_id.get(raw_id, "")
            is_correct = is_answer_correct(submitted, item)
            prompt_text = str(
                item.get("prompt")
                or (item.get("explanation") or {}).get("complete_sentence")
                or raw_id
            )
            q_key = str(item.get("question_key") or stable_question_key(game_type, prompt_text))

            if caps.has_question_attempts_table:
                attempt_xp = int(item.get("xp_value") or 0) if (item_xp_awarded and is_correct) else 0
                existing_attempt = await db.execute(
                    select(UserQuestionAttempt.id).where(
                        UserQuestionAttempt.session_id == session_id,
                        UserQuestionAttempt.question_key == q_key,
                    )
                )
                if existing_attempt.scalar_one_or_none() is None:
                    db.add(
                        UserQuestionAttempt(
                            id=uuid.uuid4(),
                            user_id=user_id,
                            session_id=session_id,
                            game_type=game_type,
                            round_mode=round_mode,
                            question_key=q_key,
                            prompt_preview=prompt_text[:300],
                            topic=item.get("topic"),
                            cefr_level=item.get("cefr_level") or cefr_level,
                            difficulty_tier=item.get("difficulty_tier"),
                            submitted_answer=submitted,
                            correct_answer=str(item.get("answer") or ""),
                            is_correct=is_correct,
                            xp_awarded=attempt_xp,
                            attempted_at=now,
                        )
                    )

            summary = {
                "item_id": raw_id,
                "question_key": q_key,
                "word": str(item.get("answer") or ""),
                "prompt": prompt_text,
                "topic": item.get("topic"),
                "cefr_level": item.get("cefr_level") or cefr_level,
                "is_correct": is_correct,
                "knowledge_state": "known" if is_correct else "learning",
            }
            encountered_words.append(summary)
            if not is_correct:
                review_words.append(summary)

    return encountered_words, review_words


def _serialize_history_entry(
    enc: UserVocabularyEncounter,
    *,
    gw: GameWord | None,
    vocab: VocabularyItem | None,
    user_vocab: UserVocabulary | None,
) -> dict[str, Any]:
    first_at = enc.first_encountered_at
    last_at = enc.last_encountered_at
    if first_at.tzinfo is None:
        first_at = first_at.replace(tzinfo=timezone.utc)
    if last_at.tzinfo is None:
        last_at = last_at.replace(tzinfo=timezone.utc)

    ipa = (gw.ipa_pronunciation if gw else None) or (vocab.pronunciation if vocab else None)
    pos = (
        getattr(vocab.part_of_speech, "value", vocab.part_of_speech)
        if vocab and vocab.part_of_speech
        else None
    )
    cefr = (
        enc.cefr_level
        or (gw.cefr_level if gw else None)
        or (getattr(vocab.difficulty_level, "value", vocab.difficulty_level) if vocab else None)
    )
    definition = (gw.definition if gw else None) or (vocab.definition if vocab else None) or ""
    vi_translation = _extract_vocab_vi(vocab, gw)
    examples = _extract_vocab_examples(vocab, gw)
    topics = _extract_topics(enc, vocab, gw)

    sm2_status = (
        getattr(user_vocab.status, "value", user_vocab.status)
        if user_vocab is not None
        else None
    )
    next_review_at: str | None = None
    if user_vocab is not None and user_vocab.next_review_date is not None:
        nrd = user_vocab.next_review_date
        if nrd.tzinfo is None:
            nrd = nrd.replace(tzinfo=timezone.utc)
        next_review_at = nrd.isoformat()

    stats = {
        "first_encountered_at": first_at.isoformat(),
        "last_encountered_at": last_at.isoformat(),
        "total_encounters": enc.total_encounters,
        "correct_attempts": enc.correct_attempts,
        "incorrect_attempts": enc.incorrect_attempts,
        "last_result": enc.last_result,
    }
    return {
        "entry_id": str(enc.id),
        "id": str(enc.id),
        "item_id": enc.item_id,
        "game_word_id": str(enc.game_word_id) if enc.game_word_id else None,
        "vocabulary_id": str(enc.vocabulary_id) if enc.vocabulary_id else (str(vocab.id) if vocab else None),
        "word": enc.word,
        "ipa": ipa,
        "ipa_pronunciation": ipa,
        "part_of_speech": pos,
        "pos": pos,
        "cefr_level": cefr,
        "definition": definition,
        "vietnamese_translation": vi_translation,
        "examples": examples,
        "topics": topics,
        "last_game_type": enc.last_game_type,
        "first_encountered_at": first_at.isoformat(),
        "last_encountered_at": last_at.isoformat(),
        "total_encounters": enc.total_encounters,
        "correct_attempts": enc.correct_attempts,
        "incorrect_attempts": enc.incorrect_attempts,
        "last_result": enc.last_result,
        "knowledge_state": enc.knowledge_state,
        "needs_review": bool(enc.needs_review),
        "in_review_queue": user_vocab is not None,
        "sm2_status": sm2_status,
        "next_review_at": next_review_at,
        "encounter_stats": stats,
    }


async def _hydrate_encounters(
    db: AsyncSession,
    user_id: uuid.UUID,
    encounters: list[UserVocabularyEncounter],
) -> list[dict[str, Any]]:
    if not encounters:
        return []

    gw_ids = [e.game_word_id for e in encounters if e.game_word_id]
    vocab_ids = [e.vocabulary_id for e in encounters if e.vocabulary_id]
    words_lower = {e.word.casefold() for e in encounters if e.word}

    gw_map: dict[uuid.UUID, GameWord] = {}
    if gw_ids:
        res = await db.execute(select(GameWord).where(GameWord.id.in_(gw_ids)))
        gw_map = {row.id: row for row in res.scalars().all()}

    vocab_map: dict[uuid.UUID, VocabularyItem] = {}
    vocab_by_word: dict[str, VocabularyItem] = {}
    if vocab_ids:
        res = await db.execute(select(VocabularyItem).where(VocabularyItem.id.in_(vocab_ids)))
        for row in res.scalars().all():
            vocab_map[row.id] = row
            vocab_by_word.setdefault(row.word.casefold(), row)
    if words_lower:
        res = await db.execute(
            select(VocabularyItem).where(func.lower(VocabularyItem.word).in_(list(words_lower)))
        )
        for row in res.scalars().all():
            vocab_map.setdefault(row.id, row)
            vocab_by_word.setdefault(row.word.casefold(), row)

    all_vocab_ids = list(vocab_map.keys())
    uv_map: dict[uuid.UUID, UserVocabulary] = {}
    if all_vocab_ids:
        res = await db.execute(
            select(UserVocabulary).where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.vocabulary_id.in_(all_vocab_ids),
            )
        )
        uv_map = {row.vocabulary_id: row for row in res.scalars().all()}

    results: list[dict[str, Any]] = []
    for enc in encounters:
        gw = gw_map.get(enc.game_word_id) if enc.game_word_id else None
        vocab = (
            vocab_map.get(enc.vocabulary_id)
            if enc.vocabulary_id
            else vocab_by_word.get(enc.word.casefold())
        )
        uv = uv_map.get(vocab.id) if vocab else None
        results.append(_serialize_history_entry(enc, gw=gw, vocab=vocab, user_vocab=uv))
    return results


async def list_vocabulary_history(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    category: str = "all",
    game_type: str | None = None,
    cefr_level: str | None = None,
    topic: str | None = None,
    search: str | None = None,
    sort: str = "recent",
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """Query persistent vocabulary encounter history with category counts and filters."""
    empty_counts = {
        "all": 0,
        "wrong": 0,
        "unknown": 0,
        "known": 0,
        "needs_review": 0,
        "recent": 0,
    }
    caps = await detect_game_schema_capabilities(db)
    if not caps.has_encounters_table:
        return {
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
            "counts_by_category": empty_counts,
        }

    res = await db.execute(
        select(UserVocabularyEncounter).where(
            UserVocabularyEncounter.user_id == user_id
        )
    )
    encounters = list(res.scalars().all())
    hydrated = await _hydrate_encounters(db, user_id, encounters)

    recent_cutoff = datetime.now(timezone.utc) - timedelta(days=7)

    def _is_recent(item: dict[str, Any]) -> bool:
        try:
            dt = datetime.fromisoformat(item["last_encountered_at"])
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt >= recent_cutoff
        except Exception:
            return True

    def _is_wrong(item: dict[str, Any]) -> bool:
        return item["incorrect_attempts"] > 0 or item["last_result"] == "incorrect"

    def _needs_review(item: dict[str, Any]) -> bool:
        return bool(item["needs_review"]) or item["last_result"] == "incorrect"

    counts_by_category = {
        "all": len(hydrated),
        "wrong": sum(1 for item in hydrated if _is_wrong(item)),
        "unknown": sum(1 for item in hydrated if item["knowledge_state"] == "unknown"),
        "known": sum(1 for item in hydrated if item["knowledge_state"] == "known"),
        "needs_review": sum(1 for item in hydrated if _needs_review(item)),
        "recent": sum(1 for item in hydrated if _is_recent(item)),
    }

    filtered = hydrated
    if category == "wrong":
        filtered = [i for i in filtered if _is_wrong(i)]
    elif category == "unknown":
        filtered = [i for i in filtered if i["knowledge_state"] == "unknown"]
    elif category == "known":
        filtered = [i for i in filtered if i["knowledge_state"] == "known"]
    elif category == "needs_review":
        filtered = [i for i in filtered if _needs_review(i)]
    elif category == "recent":
        filtered = [i for i in filtered if _is_recent(i)]

    if game_type and game_type.strip():
        gt = game_type.strip().casefold()
        filtered = [
            i for i in filtered if (i.get("last_game_type") or "").casefold() == gt
        ]
    if cefr_level and cefr_level.strip():
        lvl = cefr_level.strip().upper()
        filtered = [
            i for i in filtered if (i.get("cefr_level") or "").upper() == lvl
        ]
    if topic and topic.strip():
        tp = topic.strip().casefold()
        filtered = [
            i for i in filtered if any(t.casefold() == tp for t in (i.get("topics") or []))
        ]
    if search and search.strip():
        q = search.strip().casefold()
        filtered = [
            i
            for i in filtered
            if q in (i.get("word") or "").casefold()
            or q in (i.get("definition") or "").casefold()
            or q in (i.get("vietnamese_translation") or "").casefold()
        ]

    if sort == "most_missed":
        filtered.sort(
            key=lambda i: (-i["incorrect_attempts"], i["last_encountered_at"]),
        )
        # Re-sort descending on last_encountered_at while keeping incorrect_attempts desc
        filtered.sort(key=lambda i: i["last_encountered_at"], reverse=True)
        filtered.sort(key=lambda i: i["incorrect_attempts"], reverse=True)
    elif sort == "alpha":
        filtered.sort(key=lambda i: (i.get("word") or "").casefold())
    else:
        filtered.sort(key=lambda i: i["last_encountered_at"], reverse=True)

    total = len(filtered)
    page = filtered[offset : offset + limit]
    return {
        "items": page,
        "total": total,
        "limit": limit,
        "offset": offset,
        "counts_by_category": counts_by_category,
    }


async def _find_user_encounter(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    entry_id: str,
) -> UserVocabularyEncounter | None:
    parsed = _parse_uuid(entry_id)
    if parsed is not None:
        res = await db.execute(
            select(UserVocabularyEncounter).where(
                UserVocabularyEncounter.user_id == user_id,
                UserVocabularyEncounter.id == parsed,
            )
        )
        row = res.scalar_one_or_none()
        if row is not None:
            return row

    res = await db.execute(
        select(UserVocabularyEncounter).where(
            UserVocabularyEncounter.user_id == user_id,
            UserVocabularyEncounter.item_id == entry_id,
        )
    )
    return res.scalar_one_or_none()


async def get_vocabulary_history_detail(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    entry_id: str,
) -> dict[str, Any] | None:
    caps = await detect_game_schema_capabilities(db)
    if not caps.has_encounters_table:
        return None
    enc = await _find_user_encounter(db, user_id=user_id, entry_id=entry_id)
    if enc is None:
        return None
    items = await _hydrate_encounters(db, user_id, [enc])
    return items[0] if items else None


async def update_vocabulary_history_state(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    entry_id: str,
    knowledge_state: str,
) -> dict[str, Any] | None:
    caps = await detect_game_schema_capabilities(db)
    if not caps.has_encounters_table:
        return None
    enc = await _find_user_encounter(db, user_id=user_id, entry_id=entry_id)
    if enc is None:
        return None

    enc.knowledge_state = knowledge_state
    if knowledge_state == "known":
        enc.needs_review = False
    elif knowledge_state == "unknown":
        enc.needs_review = True
    enc.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(enc)

    items = await _hydrate_encounters(db, user_id, [enc])
    return items[0]


async def add_vocabulary_history_to_review(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    entry_id: str,
) -> dict[str, Any] | None:
    """Link encounter to UserVocabulary SM-2 queue ONLY if absent; never overwrite existing SM-2."""
    caps = await detect_game_schema_capabilities(db)
    if not caps.has_encounters_table:
        return None
    enc = await _find_user_encounter(db, user_id=user_id, entry_id=entry_id)
    if enc is None:
        return None

    enc.needs_review = True
    enc.updated_at = datetime.now(timezone.utc)

    # Resolve VocabularyItem
    vocab: VocabularyItem | None = None
    if enc.vocabulary_id is not None:
        vocab = (
            await db.execute(
                select(VocabularyItem).where(VocabularyItem.id == enc.vocabulary_id)
            )
        ).scalar_one_or_none()
    if vocab is None:
        vocab = (
            await db.execute(
                select(VocabularyItem)
                .where(func.lower(VocabularyItem.word) == enc.word.casefold())
                .order_by(VocabularyItem.id)
                .limit(1)
            )
        ).scalar_one_or_none()

    if vocab is None:
        gw: GameWord | None = None
        if enc.game_word_id is not None:
            gw = (
                await db.execute(
                    select(GameWord).where(GameWord.id == enc.game_word_id)
                )
            ).scalar_one_or_none()
        level_val = (enc.cefr_level or (gw.cefr_level if gw else None) or "A1").upper()
        if level_val not in {d.value for d in DifficultyLevel}:
            level_val = DifficultyLevel.A1.value
        definition = (gw.definition if gw else None) or f"Vocabulary word from games: {enc.word}"
        vi_text = gw.vietnamese_translation if gw else None
        examples_list = [gw.example_sentence] if gw and gw.example_sentence else []
        vocab = VocabularyItem(
            id=uuid.uuid4(),
            word=enc.word.strip(),
            definition=definition,
            translation={"vi": vi_text, "examples": examples_list} if (vi_text or examples_list) else None,
            pronunciation=gw.ipa_pronunciation if gw else None,
            part_of_speech=PartOfSpeech.NOUN,
            difficulty_level=DifficultyLevel(level_val),
            tags=[enc.topic] if enc.topic else ["game_vocab"],
        )
        db.add(vocab)
        await db.flush()

    enc.vocabulary_id = vocab.id

    existing_uv = (
        await db.execute(
            select(UserVocabulary).where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.vocabulary_id == vocab.id,
            )
        )
    ).scalar_one_or_none()

    added = False
    already_in_review = existing_uv is not None
    sm2_preserved = existing_uv is not None

    if existing_uv is None:
        now = datetime.now(timezone.utc)
        existing_uv = UserVocabulary(
            id=uuid.uuid4(),
            user_id=user_id,
            vocabulary_id=vocab.id,
            status=VocabularyStatus.LEARNING,
            ease_factor=2.5,
            interval=1,
            repetitions=0,
            next_review_date=now + timedelta(days=1),
            fsrs_stability=0.0,
            fsrs_difficulty=0.0,
            fsrs_elapsed_days=0,
            fsrs_scheduled_days=0,
            fsrs_reps=0,
            fsrs_lapses=0,
            fsrs_state=0,
            total_reviews=0,
            correct_reviews=0,
            streak=0,
            longest_streak=0,
            total_xp_earned=0,
            added_at=now,
        )
        db.add(existing_uv)
        added = True

    await db.commit()
    await db.refresh(enc)

    hydrated = await _hydrate_encounters(db, user_id, [enc])
    entry_dict = hydrated[0]
    return {
        "entry": entry_dict,
        "added": added,
        "already_in_review": already_in_review,
        "sm2_preserved": sm2_preserved,
        "sm2_status": entry_dict.get("sm2_status"),
        "next_review_at": entry_dict.get("next_review_at"),
    }
