"""Smart persistent rotation and round-cloning service for LexiLingo games.

Supports all 6 games (`word_scramble`, `matching`, `spelling_bee`, `hangman`,
`fill_blank`, `grammar_quiz`) with:
- Strict QA/publication gate (never serves DRAFT, QUARANTINED, or malformed entries)
- Strict CEFR and topic filtering with zero intra-round duplicates
- Persistent rotation priority: unseen -> oldest encountered -> due/missed (review)
- Honest pool exhaustion metrics & Vietnamese/English pool notices
- Safe `replay` cloning & `review` targeting from `source_session_id` or `word_ids`
"""

from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.games import (
    GameSession,
    GameWord,
    UserQuestionAttempt,
    UserVocabularyEncounter,
)
from app.models.vocabulary import UserVocabulary, VocabularyItem
from app.services.content_publication_policy import is_vocabulary_learner_visible
from app.services.game_encounter_service import (
    GameSchemaCapabilities,
    detect_game_schema_capabilities,
    is_real_async_db,
    is_valid_game_word,
    is_valid_game_word_text,
    is_valid_published_vocab_item,
    stable_question_key,
)
from app.services.game_scoring_service import is_answer_correct
from app.services.vocabulary_catalog_policy import (
    CANONICAL_TOPICS,
    canonical_topic,
    is_placeholder_definition,
    normalize_all_tags,
)
from app.services.vocabulary_staging_service import CEFR_LEVELS, _PLACEHOLDER_PATTERNS, _has_mojibake

_CEFR_BASE_DIFFICULTY: dict[str, int] = {
    "A1": 1,
    "A2": 2,
    "B1": 3,
    "B2": 4,
    "C1": 5,
    "C2": 5,
}
_VALID_DIFFICULTY_TIERS = frozenset({"easy", "medium", "hard"})
_UNFILTERED_TOPICS = frozenset({"", "all", "mixed", "any"})


def normalize_topic_filter(topic: str | None) -> str | None:
    """Return canonical topic string or None when topic represents all/unfiltered."""
    if not topic:
        return None
    cleaned = topic.strip().casefold()
    if cleaned in _UNFILTERED_TOPICS:
        return None
    return canonical_topic(topic)


def normalize_difficulty_tier(difficulty: str | None) -> str | None:
    """Normalize optional difficulty query/request filter to easy/medium/hard."""
    if not difficulty:
        return None
    cleaned = difficulty.strip().casefold()
    return cleaned if cleaned in _VALID_DIFFICULTY_TIERS else None


@dataclass
class GameWordCandidate:
    id: str
    word: str
    definition: str
    hint: str | None
    example_sentence: str | None
    ipa_pronunciation: str | None
    cefr_level: str
    category: str
    synonyms: list[str]
    vietnamese_translation: str | None
    letter_count: int
    xp_value: int
    part_of_speech: str | None = None
    examples: list[dict[str, str]] = field(default_factory=list)
    source_type: str = "verified_authored"
    game_word_id: uuid.UUID | None = None
    vocabulary_id: uuid.UUID | None = None
    content_bank_id: uuid.UUID | None = None
    difficulty: int = 1
    difficulty_tier: str | None = None
    antonyms: list[str] = field(default_factory=list)
    common_mistakes: list[str] = field(default_factory=list)
    memory_tip: str | None = None
    usage_context: str | None = None
    subtopic: str | None = None


@dataclass
class PoolSelectionResult:
    selected: list[Any]
    eligible_pool_count: int
    unseen_pool_count: int
    pool_exhausted: bool
    pool_notice: str | None
    mix_breakdown: dict[str, int] = field(
        default_factory=lambda: {"new": 0, "review": 0, "mastered": 0}
    )


def _aware_dt(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.fromtimestamp(0, tz=timezone.utc)
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _compute_adaptive_mix_buckets(
    *,
    count: int,
    new_pool: list[Any],
    review_pool: list[Any],
    mastered_pool: list[Any],
    learning_fallback_pool: list[Any],
    key_fn: Callable[[Any], str],
) -> tuple[list[Any], dict[str, int]]:
    """Allocate ~60% new / ~30% review / ~10% mastered with adaptive zero-duplicate backfill."""
    if count <= 0:
        return [], {"new": 0, "review": 0, "mastered": 0}

    review_quota = round(count * 0.3) if review_pool else 0
    if mastered_pool:
        mastered_quota = 1 if 5 <= count < 10 else round(count * 0.1)
    else:
        mastered_quota = 0

    if review_quota + mastered_quota > count:
        mastered_quota = max(0, count - review_quota)

    selected: list[Any] = []
    chosen_keys: set[str] = set()
    mix_counts = {"new": 0, "review": 0, "mastered": 0}

    def _take(items: list[Any], limit: int, bucket: str) -> None:
        added = 0
        for item in items:
            if added >= limit or len(selected) >= count:
                break
            k = key_fn(item)
            if k in chosen_keys:
                continue
            chosen_keys.add(k)
            selected.append(item)
            mix_counts[bucket] += 1
            added += 1

    review_target = min(review_quota, len(review_pool))
    mastered_target = min(mastered_quota, len(mastered_pool))
    new_target = max(0, count - review_target - mastered_target)

    # Order presented in round: new first, then review, then mastered reinforcement
    _take(new_pool, new_target, "new")
    _take(review_pool, review_target, "review")
    _take(mastered_pool, mastered_target, "mastered")

    # Adaptive backfill when any target bucket is smaller than ideal quota:
    # remaining unseen -> remaining review -> oldest learning reinforcement -> remaining mastered
    if len(selected) < count:
        _take(new_pool, count - len(selected), "new")
    if len(selected) < count:
        _take(review_pool, count - len(selected), "review")
    if len(selected) < count:
        _take(learning_fallback_pool, count - len(selected), "review")
    if len(selected) < count:
        _take(mastered_pool, count - len(selected), "mastered")

    return selected, mix_counts


def parse_word_ids_param(word_ids: str | None) -> list[str]:
    if not word_ids:
        return []
    seen: set[str] = set()
    parsed: list[str] = []
    for raw in word_ids.split(","):
        cleaned = raw.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            parsed.append(cleaned)
    return parsed


_INTERNAL_VOCAB_TAGS = frozenset({
    "verified",
    "needs_review",
    "draft",
    "conflict",
    "blocked",
    "published",
    "quarantined",
    "archived",
    "staging_7k",
    "confirmed_source",
    "editorial_authored",
    "qa_status:verified",
    "true",
    "false",
})


def _vocab_topics(vocab: VocabularyItem) -> list[str]:
    raw_tags = getattr(vocab, "tags", None)
    preferred_topic = None
    if isinstance(raw_tags, dict):
        t_val = raw_tags.get("topic")
        if isinstance(t_val, str) and t_val.strip():
            preferred_topic = canonical_topic(t_val)
    topics = normalize_all_tags(raw_tags)
    cleaned = [
        t
        for t in topics
        if t not in _INTERNAL_VOCAB_TAGS
        and not t.startswith(("qa_status:", "staging_", "source:", "audit_", "cefr:", "pos:"))
        and " " not in t
    ]
    if preferred_topic and preferred_topic not in _INTERNAL_VOCAB_TAGS:
        cleaned = [preferred_topic, *[t for t in cleaned if t != preferred_topic]]
    return cleaned


def _vocab_examples(vocab: VocabularyItem) -> tuple[str | None, list[dict[str, str]]]:
    tr = vocab.translation if isinstance(vocab.translation, dict) else {}
    vi_meaning = tr.get("vi") or tr.get("vietnamese_meaning")
    raw_en = tr.get("examples_en") or tr.get("examples") or []
    raw_vi = tr.get("examples_vi") or []
    pairs: list[dict[str, str]] = []
    if isinstance(raw_en, list):
        for idx, ex in enumerate(raw_en):
            if isinstance(ex, dict):
                en_s = str(ex.get("en") or "").strip()
                vi_s = str(ex.get("vi") or "").strip()
                if en_s:
                    pairs.append({"en": en_s, "vi": vi_s})
            elif isinstance(ex, str) and ex.strip():
                vi_s = str(raw_vi[idx]).strip() if isinstance(raw_vi, list) and idx < len(raw_vi) else ""
                pairs.append({"en": ex.strip(), "vi": vi_s})
    first_en = pairs[0]["en"] if pairs else None
    if not first_en and isinstance(vi_meaning, str):
        first_en = None
    return first_en, pairs


def _xp_for_level(level: str) -> int:
    return {
        "A1": 8,
        "A2": 10,
        "B1": 15,
        "B2": 20,
        "C1": 28,
        "C2": 35,
    }.get((level or "A1").upper(), 10)


async def _resolve_encounter_requested_words(
    db: AsyncSession,
    requested_ids: set[str],
    caps: GameSchemaCapabilities | None,
) -> tuple[set[str], set[str]]:
    """Resolve encounter IDs / word:<text> tokens back to game_word/vocab/content IDs + words."""
    resolved_ids = set(requested_ids)
    resolved_words: set[str] = set()
    uuid_ids: list[uuid.UUID] = []
    for raw in requested_ids:
        if raw.startswith("word:"):
            w = raw[5:].strip().casefold()
            if w:
                resolved_words.add(w)
            continue
        try:
            uuid_ids.append(uuid.UUID(raw))
        except (TypeError, ValueError):
            pass

    if not uuid_ids or not caps or not caps.has_encounters_table:
        return resolved_ids, resolved_words

    try:
        async with db.begin_nested():
            enc_res = await db.execute(
                select(UserVocabularyEncounter).where(
                    UserVocabularyEncounter.id.in_(uuid_ids)
                )
            )
            for enc in enc_res.scalars().all():
                if enc.item_id:
                    resolved_ids.add(str(enc.item_id))
                if enc.game_word_id:
                    resolved_ids.add(str(enc.game_word_id))
                if enc.vocabulary_id:
                    resolved_ids.add(str(enc.vocabulary_id))
                if enc.word:
                    resolved_words.add(enc.word.strip().casefold())
    except Exception:
        pass

    return resolved_ids, resolved_words


async def _safe_fetch_published_content_bank(
    db: AsyncSession,
    *,
    content_types: tuple[str, ...],
) -> list[Any]:
    """Safely load VERIFIED + PUBLISHED ContentBankItems, returning [] on unmigrated DBs."""
    try:
        from app.models.content_bank import ContentBankItem
        from app.services.unified_content_service import detect_content_bank_capabilities

        cb_caps = await detect_content_bank_capabilities(db)
        if not cb_caps.has_content_bank_table:
            return []
        async with db.begin_nested():
            res = await db.execute(
                select(ContentBankItem).where(
                    ContentBankItem.content_type.in_(content_types),
                    ContentBankItem.qa_status == "VERIFIED",
                    ContentBankItem.publication_status == "PUBLISHED",
                )
            )
            return list(res.scalars().all())
    except Exception:
        return []


def _parse_cb_examples(payload: dict[str, Any]) -> tuple[str | None, list[dict[str, str]]]:
    pairs: list[dict[str, str]] = []
    raw_examples = payload.get("examples") or payload.get("bilingual_examples") or []
    if isinstance(raw_examples, list):
        for ex in raw_examples:
            if isinstance(ex, dict):
                en_s = str(ex.get("en") or "").strip()
                vi_s = str(ex.get("vi") or "").strip()
                if en_s:
                    pairs.append({"en": en_s, "vi": vi_s})
            elif isinstance(ex, str) and ex.strip():
                pairs.append({"en": ex.strip(), "vi": ""})
    first_en = pairs[0]["en"] if pairs else (str(payload.get("example_sentence") or "").strip() or None)
    return first_en, pairs


def filter_words_by_difficulty(
    candidates: list[GameWordCandidate],
    difficulty: str | None,
) -> tuple[list[GameWordCandidate], bool]:
    """Filter candidates by easy/medium/hard tier; returns (items, fell_back)."""
    tier = normalize_difficulty_tier(difficulty)
    if not tier or not candidates:
        return candidates, False

    explicit_tiers: dict[str, str] = {}
    untagged: list[GameWordCandidate] = []
    for cand in candidates:
        if cand.difficulty_tier in _VALID_DIFFICULTY_TIERS:
            explicit_tiers[cand.id] = str(cand.difficulty_tier)
        elif cand.content_bank_id is not None and cand.difficulty != _CEFR_BASE_DIFFICULTY.get(
            cand.cefr_level, cand.difficulty
        ):
            explicit_tiers[cand.id] = (
                "easy" if cand.difficulty <= 2 else ("medium" if cand.difficulty == 3 else "hard")
            )
        else:
            untagged.append(cand)

    if len(untagged) >= 3:
        ranked = sorted(
            untagged,
            key=lambda c: (
                c.difficulty,
                len(c.word.strip()),
                1 if (" " in c.word or "-" in c.word) else 0,
                c.xp_value,
                c.word.casefold(),
            ),
        )
        n = len(ranked)
        cut1 = max(1, n // 3)
        cut2 = max(cut1 + 1, (2 * n) // 3)
        for idx, cand in enumerate(ranked):
            if idx < cut1:
                explicit_tiers[cand.id] = "easy"
            elif idx < cut2:
                explicit_tiers[cand.id] = "medium"
            else:
                explicit_tiers[cand.id] = "hard"
    else:
        for cand in untagged:
            wlen = len(cand.word.strip())
            if cand.difficulty <= 1 and wlen <= 5:
                explicit_tiers[cand.id] = "easy"
            elif cand.difficulty >= 4 or wlen >= 9:
                explicit_tiers[cand.id] = "hard"
            else:
                explicit_tiers[cand.id] = "medium"

    for cand in candidates:
        cand.difficulty_tier = explicit_tiers.get(cand.id, "medium")

    matched = [c for c in candidates if explicit_tiers.get(c.id) == tier]
    if matched:
        return matched, False
    return candidates, True


async def load_eligible_word_pool(
    db: AsyncSession,
    *,
    cefr_level: str,
    topic: str | None = None,
    variant: str | None = None,
    word_ids: list[str] | None = None,
    strict_cefr: bool = True,
    game_type: str | None = None,
    difficulty: str | None = None,
) -> list[GameWordCandidate]:
    """Load strictly published/reviewed GameWord + VocabularyItem + ContentBankItem candidates."""
    norm_level = (cefr_level or "A1").strip().upper()
    norm_topic = normalize_topic_filter(topic)

    caps = await detect_game_schema_capabilities(db)
    requested_id_set, requested_word_set = await _resolve_encounter_requested_words(
        db, set(word_ids or []), caps
    )

    gw_query = select(GameWord)
    if strict_cefr and not word_ids:
        gw_query = gw_query.where(GameWord.cefr_level == norm_level)
    gw_res = await db.execute(gw_query)
    game_words = list(gw_res.scalars().all())

    cb_items = await _safe_fetch_published_content_bank(
        db, content_types=("vocabulary", "game_question")
    )

    needed_words: set[str] = {gw.word.strip().casefold() for gw in game_words if gw.word}
    for item in cb_items:
        payload = item.payload if isinstance(item.payload, dict) else {}
        cb_w = str(payload.get("word") or item.title or "").strip().casefold()
        if cb_w:
            needed_words.add(cb_w)

    blocked_words: set[str] = set()
    published_vocabs: list[VocabularyItem] = []
    vocab_by_word: dict[str, VocabularyItem] = {}

    if not is_real_async_db(db):
        all_vocab_res = await db.execute(select(VocabularyItem))
        all_vocabs = list(all_vocab_res.scalars().all())
        for v in all_vocabs:
            if not is_valid_published_vocab_item(v):
                if v.word:
                    blocked_words.add(v.word.strip().casefold())
                continue
            published_vocabs.append(v)
            vocab_by_word.setdefault(v.word.strip().casefold(), v)
    else:
        # Lightweight projection avoids loading 8k+ multi-KB JSON blobs per round.
        light_res = await db.execute(
            select(
                VocabularyItem.id,
                VocabularyItem.word,
                VocabularyItem.definition,
                VocabularyItem.difficulty_level,
                VocabularyItem.tags,
            )
        )
        hydrate_ids: list[uuid.UUID] = []
        for row_id, raw_word, raw_def, raw_level, raw_tags in light_res.all():
            word_s = str(raw_word or "").strip()
            word_k = word_s.casefold()
            defn_s = str(raw_def or "").strip()
            level_s = (
                raw_level.value if hasattr(raw_level, "value") else str(raw_level or "")
            ).strip().upper()
            tag_qa = (
                str(raw_tags.get("qa_status") or "").strip().upper()
                if isinstance(raw_tags, dict)
                else ""
            )
            tag_audit = (
                str(raw_tags.get("audit_status") or "").strip().upper()
                if isinstance(raw_tags, dict)
                else ""
            )

            tags_eligible = (
                is_valid_game_word_text(word_s)
                and bool(defn_s)
                and not is_placeholder_definition(defn_s)
                and not any(defn_s.lower().startswith(p) for p in _PLACEHOLDER_PATTERNS)
                and level_s in CEFR_LEVELS
                and not _has_mojibake(word_s)
                and not _has_mojibake(defn_s)
                and is_vocabulary_learner_visible(raw_tags)
                and tag_qa not in {"NEEDS_REVIEW", "AI_GENERATED", "DRAFT", "CONFLICT", "BLOCKED"}
                and tag_audit not in {"CONFLICT", "BLOCKED"}
            )
            if not tags_eligible:
                if word_k:
                    blocked_words.add(word_k)
                continue

            should_hydrate = (
                (word_ids and (str(row_id) in requested_id_set or word_k in requested_word_set))
                or (word_k in needed_words)
                or (
                    not word_ids
                    and (not strict_cefr or level_s == norm_level)
                    and (
                        not norm_topic
                        or norm_topic in normalize_all_tags(raw_tags)
                    )
                )
            )
            if should_hydrate:
                hydrate_ids.append(row_id)

        if hydrate_ids:
            hydrated_res = await db.execute(
                select(VocabularyItem).where(VocabularyItem.id.in_(hydrate_ids))
            )
            for v in hydrated_res.scalars().all():
                if not is_valid_published_vocab_item(v):
                    if v.word:
                        blocked_words.add(v.word.strip().casefold())
                    continue
                published_vocabs.append(v)
                vocab_by_word.setdefault(v.word.strip().casefold(), v)

    candidates: list[GameWordCandidate] = []
    seen_words: set[str] = set()

    def _matches_requested_word_ids(item_id: str, word_val: str) -> bool:
        if not word_ids:
            return True
        if item_id in requested_id_set:
            return True
        return word_val.strip().casefold() in requested_word_set

    for gw in game_words:
        if not is_valid_game_word(gw, blocked_words=blocked_words):
            continue
        word_key = gw.word.strip().casefold()
        if word_key in seen_words:
            continue
        if word_ids and not _matches_requested_word_ids(str(gw.id), gw.word):
            continue
        if not word_ids and strict_cefr and gw.cefr_level.upper() != norm_level:
            continue
        if not word_ids and norm_topic:
            gw_cat = canonical_topic(gw.category or "")
            if gw_cat != norm_topic:
                continue

        linked_vocab = vocab_by_word.get(word_key)
        vi_examples: list[dict[str, str]] = []
        pos = None
        if linked_vocab:
            _, vi_examples = _vocab_examples(linked_vocab)
            pos = getattr(linked_vocab.part_of_speech, "value", linked_vocab.part_of_speech)
        if gw.example_sentence and not any(
            ex.get("en", "").strip().casefold() == gw.example_sentence.strip().casefold()
            for ex in vi_examples
        ):
            vi_examples = [
                {"en": gw.example_sentence.strip(), "vi": ""},
                *vi_examples,
            ]

        seen_words.add(word_key)
        gw_level = gw.cefr_level.upper()
        candidates.append(
            GameWordCandidate(
                id=str(gw.id),
                word=gw.word.strip(),
                definition=gw.definition.strip(),
                hint=gw.hint,
                example_sentence=gw.example_sentence,
                ipa_pronunciation=gw.ipa_pronunciation or (linked_vocab.pronunciation if linked_vocab else None),
                cefr_level=gw_level,
                category=gw.category or "general",
                synonyms=list(gw.synonyms or []),
                vietnamese_translation=gw.vietnamese_translation,
                letter_count=gw.letter_count or len(gw.word.strip()),
                xp_value=gw.xp_value or _xp_for_level(gw_level),
                part_of_speech=pos,
                examples=vi_examples,
                source_type="verified_authored",
                game_word_id=gw.id,
                vocabulary_id=linked_vocab.id if linked_vocab else None,
                difficulty=_CEFR_BASE_DIFFICULTY.get(gw_level, 1),
            )
        )

    # Also include published VocabularyItems not already present in GameWords
    for v in published_vocabs:
        word_key = v.word.strip().casefold()
        if word_key in seen_words:
            continue
        v_level = str(getattr(v.difficulty_level, "value", v.difficulty_level) or "A1").upper()
        if word_ids and not _matches_requested_word_ids(str(v.id), v.word):
            continue
        if not word_ids and strict_cefr and v_level != norm_level:
            continue
        v_topics = _vocab_topics(v)
        if not word_ids and norm_topic and norm_topic not in v_topics:
            continue

        tr = v.translation if isinstance(v.translation, dict) else {}
        vi_text = tr.get("vi") or tr.get("vietnamese_meaning")
        first_ex, ex_pairs = _vocab_examples(v)
        syns = tr.get("synonyms") if isinstance(tr.get("synonyms"), list) else []
        ants = tr.get("antonyms") if isinstance(tr.get("antonyms"), list) else []
        cat = next((t for t in v_topics if t in CANONICAL_TOPICS), v_topics[0]) if v_topics else "general"

        seen_words.add(word_key)
        candidates.append(
            GameWordCandidate(
                id=str(v.id),
                word=v.word.strip(),
                definition=v.definition.strip(),
                hint=f"Part of speech: {getattr(v.part_of_speech, 'value', v.part_of_speech)}",
                example_sentence=first_ex,
                ipa_pronunciation=v.pronunciation,
                cefr_level=v_level,
                category=cat,
                synonyms=[str(s) for s in syns if s],
                antonyms=[str(a) for a in ants if a],
                vietnamese_translation=str(vi_text).strip() if isinstance(vi_text, str) and vi_text.strip() else None,
                letter_count=len(v.word.strip()),
                xp_value=_xp_for_level(v_level),
                part_of_speech=str(getattr(v.part_of_speech, "value", v.part_of_speech)),
                examples=ex_pairs,
                source_type="verified_authored",
                game_word_id=None,
                vocabulary_id=v.id,
                difficulty=_CEFR_BASE_DIFFICULTY.get(v_level, 1),
            )
        )

    # Also merge VERIFIED + PUBLISHED ContentBankItems (vocabulary / vocab game_questions)
    for item in cb_items:
        payload = dict(item.payload or {}) if isinstance(item.payload, dict) else {}
        if item.content_type == "game_question":
            # Exclude MCQ items meant for fill_blank / grammar_quiz from word pool
            if isinstance(payload.get("options"), list) and payload.get("options"):
                continue
            sub_mode = str(item.sub_mode or "").strip().lower()
            if game_type and sub_mode and sub_mode not in {game_type, "vocabulary", "flashcard", "all"}:
                continue

        word_val = str(payload.get("word") or item.title or "").strip()
        if not word_val or word_val.casefold() in blocked_words:
            continue
        word_key = word_val.casefold()
        if word_key in seen_words:
            continue
        if not _is_clean_word_text(word_val):
            continue

        cb_level = str(item.cefr_level or "A1").strip().upper()
        if word_ids and not _matches_requested_word_ids(str(item.id), word_val):
            continue
        if not word_ids and strict_cefr and cb_level != norm_level:
            continue

        cb_topic = canonical_topic(str(item.topic or "general"))
        cb_subtopic = str(payload.get("subtopic") or "").strip().lower() or None
        raw_tags = [canonical_topic(str(t)) for t in (payload.get("topic_tags") or []) if str(t).strip()]
        if not word_ids and norm_topic:
            if cb_topic != norm_topic and cb_subtopic != norm_topic and norm_topic not in raw_tags:
                continue

        defn = str(payload.get("definition") or item.prompt_en or "").strip()
        vi_val = str(payload.get("vietnamese_meaning") or item.prompt_vi or "").strip() or None
        if not defn or any(defn.lower().startswith(p) for p in _PLACEHOLDER_PATTERNS):
            continue
        if _has_mojibake([word_val, defn, vi_val]):
            continue

        first_ex, ex_pairs = _parse_cb_examples(payload)
        syns = [str(s).strip() for s in (payload.get("synonyms") or []) if str(s).strip()]
        ants = [str(a).strip() for a in (payload.get("antonyms") or []) if str(a).strip()]
        mistakes = [str(m).strip() for m in (payload.get("common_mistakes") or []) if str(m).strip()]
        tip_val = str(payload.get("memory_tip") or "").strip() or None
        usage_ctx = str(payload.get("usage_context") or "").strip() or None
        pos_val = str(payload.get("part_of_speech") or "").strip() or None
        raw_diff_tier = normalize_difficulty_tier(payload.get("difficulty_tier"))

        seen_words.add(word_key)
        candidates.append(
            GameWordCandidate(
                id=str(item.id),
                word=word_val,
                definition=defn,
                hint=str(payload.get("hint") or "").strip() or (f"Từ loại: {pos_val}" if pos_val else None),
                example_sentence=first_ex,
                ipa_pronunciation=item.ipa or (str(payload.get("ipa") or "").strip() or None),
                cefr_level=cb_level,
                category=cb_topic or "general",
                synonyms=syns,
                antonyms=ants,
                vietnamese_translation=vi_val,
                letter_count=len(word_val),
                xp_value=_xp_for_level(cb_level),
                part_of_speech=pos_val,
                examples=ex_pairs,
                source_type="content_bank_verified",
                game_word_id=None,
                vocabulary_id=None,
                content_bank_id=item.id,
                difficulty=int(getattr(item, "difficulty", 1) or 1),
                difficulty_tier=raw_diff_tier,
                common_mistakes=mistakes,
                memory_tip=tip_val,
                usage_context=usage_ctx,
                subtopic=cb_subtopic,
            )
        )

    # Variant-specific filter for Matching game
    if variant == "synonym":
        with_syn = [c for c in candidates if c.synonyms]
        if with_syn:
            candidates = with_syn
    elif variant == "vietnamese":
        with_vi = [c for c in candidates if c.vietnamese_translation]
        if with_vi:
            candidates = with_vi

    if difficulty and not word_ids:
        candidates, _ = filter_words_by_difficulty(candidates, difficulty)

    return candidates


def _is_clean_word_text(word: str) -> bool:
    from app.services.game_encounter_service import is_valid_game_word_text

    return is_valid_game_word_text(word)


async def _recent_session_vocab_ids(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    game_type: str,
    limit: int = 5,
) -> dict[str, datetime]:
    """Fallback recency map from GameSession.session_data when encounters table is absent."""
    res = await db.execute(
        select(GameSession.session_data, GameSession.created_at)
        .where(
            GameSession.user_id == user_id,
            GameSession.game_type == game_type,
        )
        .order_by(GameSession.created_at.desc())
        .limit(limit)
    )
    seen: dict[str, datetime] = {}
    for sdata, created_at in res.all():
        if isinstance(sdata, dict):
            for item in sdata.get("expected_items") or []:
                if isinstance(item, dict) and item.get("id"):
                    seen.setdefault(str(item["id"]), created_at)
    return seen


async def select_words_for_round(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    game_type: str,
    pool: list[GameWordCandidate],
    count: int,
    mode: str = "new",
    source_session: GameSession | None = None,
    word_ids: list[str] | None = None,
    exclude_ids: list[str] | set[str] | None = None,
    caps: GameSchemaCapabilities | None = None,
) -> PoolSelectionResult:
    """Select unique words for a round following persistent rotation priority."""
    if not pool:
        return PoolSelectionResult(
            selected=[],
            eligible_pool_count=0,
            unseen_pool_count=0,
            pool_exhausted=True,
            pool_notice="Chưa có từ vựng phù hợp cho cấp độ/chủ đề này.",
        )

    if caps is None:
        caps = await detect_game_schema_capabilities(db)

    encounters_by_key: dict[str, UserVocabularyEncounter] = {}
    due_vocab_ids: set[uuid.UUID] = set()

    if caps.has_encounters_table:
        enc_res = await db.execute(
            select(UserVocabularyEncounter).where(
                UserVocabularyEncounter.user_id == user_id
            )
        )
        for enc in enc_res.scalars().all():
            if getattr(enc, "id", None):
                encounters_by_key[f"enc:{enc.id}"] = enc
            encounters_by_key[enc.item_id] = enc
            if enc.game_word_id:
                encounters_by_key[str(enc.game_word_id)] = enc
            if enc.vocabulary_id:
                encounters_by_key[str(enc.vocabulary_id)] = enc
            if enc.word:
                encounters_by_key[f"word:{enc.word.casefold()}"] = enc
    else:
        recent_map = await _recent_session_vocab_ids(
            db, user_id=user_id, game_type=game_type
        )
        for item_id, dt in recent_map.items():
            encounters_by_key[item_id] = UserVocabularyEncounter(
                user_id=user_id,
                item_id=item_id,
                word="",
                last_encountered_at=dt,
                first_encountered_at=dt,
                total_encounters=1,
                correct_attempts=0,
                incorrect_attempts=0,
                last_result="correct",
                knowledge_state="learning",
                needs_review=False,
            )

    if mode in ("new", "review"):
        try:
            now = datetime.now(timezone.utc)
            uv_res = await db.execute(
                select(UserVocabulary.vocabulary_id).where(
                    UserVocabulary.user_id == user_id,
                    UserVocabulary.next_review_date <= now,
                )
            )
            due_vocab_ids = set(uv_res.scalars().all())
        except Exception:
            due_vocab_ids = set()

    def _encounter_for(cand: GameWordCandidate) -> UserVocabularyEncounter | None:
        return (
            encounters_by_key.get(cand.id)
            or (encounters_by_key.get(str(cand.game_word_id)) if cand.game_word_id else None)
            or (encounters_by_key.get(str(cand.vocabulary_id)) if cand.vocabulary_id else None)
            or (encounters_by_key.get(str(cand.content_bank_id)) if cand.content_bank_id else None)
            or encounters_by_key.get(f"word:{cand.word.casefold()}")
        )

    unseen: list[GameWordCandidate] = []
    seen_with_enc: list[tuple[GameWordCandidate, UserVocabularyEncounter]] = []
    for cand in pool:
        enc = _encounter_for(cand)
        if enc is None:
            unseen.append(cand)
        else:
            seen_with_enc.append((cand, enc))

    eligible_count = len(pool)
    unseen_count = len(unseen)

    # Explicit word_ids (e.g., from Played Vocabulary screen)
    if word_ids:
        id_order = {wid: idx for idx, wid in enumerate(word_ids)}

        def _match_rank(c: GameWordCandidate) -> int:
            enc = _encounter_for(c)
            ranks = [
                id_order.get(c.id, 9999),
                id_order.get(str(c.game_word_id), 9999) if c.game_word_id else 9999,
                id_order.get(str(c.vocabulary_id), 9999) if c.vocabulary_id else 9999,
                id_order.get(str(c.content_bank_id), 9999) if c.content_bank_id else 9999,
                id_order.get(f"word:{c.word.strip().casefold()}", 9999),
            ]
            if enc and getattr(enc, "id", None):
                ranks.append(id_order.get(str(enc.id), 9999))
            return min(ranks)

        matched = [c for c in pool if _match_rank(c) < 9999]
        matched.sort(key=_match_rank)
        selected = matched[:count]
        return PoolSelectionResult(
            selected=selected,
            eligible_pool_count=eligible_count,
            unseen_pool_count=unseen_count,
            pool_exhausted=False,
            pool_notice=(
                f"Đang luyện {len(selected)} từ bạn đã chọn."
                if selected
                else "Không tìm thấy từ đã chọn trong kho từ hợp lệ."
            ),
        )

    if mode == "review":
        missed_ids: set[str] = set()
        session_item_ids: list[str] = []
        if source_session is not None and isinstance(source_session.session_data, dict):
            sdata = source_session.session_data
            submitted = sdata.get("submitted_answers") or {}
            if isinstance(submitted, list):
                submitted = {
                    str(x.get("id")): str(x.get("answer") or "")
                    for x in submitted
                    if isinstance(x, dict) and x.get("id")
                }
            for item in sdata.get("expected_items") or []:
                if not isinstance(item, dict):
                    continue
                iid = str(item.get("id") or "")
                session_item_ids.append(iid)
                ans = submitted.get(iid)
                if ans is None or not is_answer_correct(ans, item):
                    missed_ids.add(iid)

        def _review_sort_key(cand: GameWordCandidate) -> tuple[int, int, int, float]:
            enc = _encounter_for(cand)
            in_source_missed = 0 if cand.id in missed_ids else 1
            in_source_all = 0 if cand.id in session_item_ids else 1
            is_wrong_or_unknown = (
                0
                if (
                    enc is not None
                    and (
                        enc.last_result == "incorrect"
                        or enc.needs_review
                        or enc.knowledge_state == "unknown"
                        or (enc.incorrect_attempts or 0) > 0
                    )
                )
                else 1
            )
            is_due = 0 if (cand.vocabulary_id and cand.vocabulary_id in due_vocab_ids) else 1
            incorrect_score = -(enc.incorrect_attempts or 0) if enc else 0
            ts = (
                enc.last_encountered_at.timestamp()
                if enc and enc.last_encountered_at
                else 0.0
            )
            return (
                in_source_missed,
                is_wrong_or_unknown,
                is_due if not source_session else in_source_all,
                incorrect_score * 1e12 + ts,
            )

        ordered = sorted(pool, key=_review_sort_key)
        selected = ordered[: min(count, len(ordered))]
        notice: str | None = None
        if source_session is not None and not missed_ids:
            notice = "Bạn đã trả lời đúng 100% ở round trước — hệ thống chọn lại các từ vừa gặp để ôn tập thêm."
        elif not any(
            (_encounter_for(c) is not None and (_encounter_for(c).incorrect_attempts > 0 or _encounter_for(c).needs_review))
            for c in selected
        ):
            notice = "Bạn chưa có từ trả lời sai nào — hệ thống gợi ý các từ cần ôn định kỳ."
        return PoolSelectionResult(
            selected=selected,
            eligible_pool_count=eligible_count,
            unseen_pool_count=unseen_count,
            pool_exhausted=unseen_count == 0,
            pool_notice=notice,
        )

    excluded_set = {
        str(val).strip().casefold()
        for val in (exclude_ids or [])
        if str(val).strip()
    }

    def _is_excluded(cand: GameWordCandidate) -> bool:
        if not excluded_set:
            return False
        keys = {
            cand.id.casefold(),
            cand.word.strip().casefold(),
        }
        if cand.game_word_id:
            keys.add(str(cand.game_word_id).casefold())
        if cand.vocabulary_id:
            keys.add(str(cand.vocabulary_id).casefold())
        if cand.content_bank_id:
            keys.add(str(cand.content_bank_id).casefold())
        return bool(keys & excluded_set)

    # mode == "new" (adaptive ~60% new / ~30% review / ~10% mastered smart rotation)
    shuffled_unseen = [c for c in unseen if not _is_excluded(c)]
    random.shuffle(shuffled_unseen)
    excluded_unseen = [c for c in unseen if _is_excluded(c)]
    random.shuffle(excluded_unseen)

    review_candidates: list[tuple[int, float, int, GameWordCandidate]] = []
    mastered_candidates: list[tuple[float, GameWordCandidate]] = []
    learning_candidates: list[tuple[float, GameWordCandidate]] = []
    excluded_seen_fallback: list[GameWordCandidate] = []

    now_utc = datetime.now(timezone.utc)
    for cand, enc in seen_with_enc:
        if _is_excluded(cand):
            excluded_seen_fallback.append(cand)
            continue
        ts_dt = _aware_dt(enc.last_encountered_at)
        ts = ts_dt.timestamp()
        incorrect_count = enc.incorrect_attempts or 0
        correct_count = enc.correct_attempts or 0
        is_due = bool(cand.vocabulary_id and cand.vocabulary_id in due_vocab_ids)
        outside_cooldown = ts_dt <= now_utc - timedelta(minutes=2)
        active_incorrect = (
            enc.last_result == "incorrect"
            or enc.knowledge_state == "unknown"
            or (bool(enc.needs_review) and enc.last_result != "correct")
        )
        if (active_incorrect and outside_cooldown) or is_due:
            review_candidates.append(
                (0 if active_incorrect else 1, ts, -incorrect_count, cand)
            )
        elif enc.knowledge_state == "known" or (
            enc.last_result == "correct"
            and correct_count >= 2
            and correct_count > incorrect_count
        ):
            mastered_candidates.append((ts, cand))
        else:
            learning_candidates.append((ts, cand))

    review_candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    mastered_candidates.sort(key=lambda item: item[0])
    learning_candidates.sort(key=lambda item: item[0])

    selected, mix_breakdown = _compute_adaptive_mix_buckets(
        count=count,
        new_pool=shuffled_unseen,
        review_pool=[item[3] for item in review_candidates],
        mastered_pool=[item[1] for item in mastered_candidates],
        learning_fallback_pool=[item[1] for item in learning_candidates],
        key_fn=lambda c: c.word.strip().casefold(),
    )
    if len(selected) < count:
        chosen = {c.word.strip().casefold() for c in selected}
        for cand in [*excluded_unseen, *excluded_seen_fallback]:
            if len(selected) >= count:
                break
            k = cand.word.strip().casefold()
            if k not in chosen:
                chosen.add(k)
                selected.append(cand)
                mix_breakdown["review"] += 1

    remaining_after = max(0, unseen_count - mix_breakdown["new"])
    pool_exhausted = unseen_count == 0
    if unseen_count == 0:
        pool_notice = (
            f"Bạn đã gặp hết {eligible_count} từ vựng hợp lệ ở cấp độ này — "
            "hệ thống đang xoay vòng từ cần ôn và từ lâu chưa gặp nhất để bạn tiếp tục luyện tập."
        )
    elif len(selected) < count:
        pool_notice = (
            f"Cấp độ/chủ đề này hiện có {eligible_count} từ hợp lệ ({unseen_count} từ mới) — "
            "đã chọn toàn bộ từ khả dụng mà không lặp lại trong round."
        )
    elif mix_breakdown["review"] > 0 or mix_breakdown["mastered"] > 0:
        pool_notice = (
            f"Vòng học thích ứng: {mix_breakdown['new']} từ mới · "
            f"{mix_breakdown['review']} từ ôn tập · {mix_breakdown['mastered']} từ đã thành thạo."
        )
    elif 0 < remaining_after <= 3:
        pool_notice = f"Chỉ còn {remaining_after} từ mới chưa gặp ở cấp độ này."
    else:
        pool_notice = None

    return PoolSelectionResult(
        selected=selected,
        eligible_pool_count=eligible_count,
        unseen_pool_count=unseen_count,
        pool_exhausted=pool_exhausted,
        pool_notice=pool_notice,
        mix_breakdown=mix_breakdown,
    )


async def _recent_question_attempts_map(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    game_type: str,
    caps: GameSchemaCapabilities,
) -> dict[str, tuple[datetime, bool, int]]:
    """Return {question_key: (last_attempted_at, last_is_correct, incorrect_count)}."""
    if caps.has_question_attempts_table:
        res = await db.execute(
            select(UserQuestionAttempt)
            .where(
                UserQuestionAttempt.user_id == user_id,
                UserQuestionAttempt.game_type == game_type,
            )
            .order_by(UserQuestionAttempt.attempted_at.asc())
        )
        stats: dict[str, tuple[datetime, bool, int]] = {}
        for row in res.scalars().all():
            prev = stats.get(row.question_key)
            incorrect_cnt = (prev[2] if prev else 0) + (0 if row.is_correct else 1)
            dt = row.attempted_at
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            stats[row.question_key] = (dt, row.is_correct, incorrect_cnt)
        return stats

    # Fallback: read recent GameSession snapshots when table doesn't exist
    res = await db.execute(
        select(GameSession.session_data, GameSession.created_at)
        .where(
            GameSession.user_id == user_id,
            GameSession.game_type == game_type,
        )
        .order_by(GameSession.created_at.desc())
        .limit(5)
    )
    fallback_stats: dict[str, tuple[datetime, bool, int]] = {}
    for sdata, created_at in res.all():
        if not isinstance(sdata, dict):
            continue
        snap = sdata.get("content_snapshot") or {}
        for q in snap.get("questions") or []:
            if isinstance(q, dict):
                prompt = q.get("sentence") or q.get("question")
                if prompt:
                    q_key = stable_question_key(game_type, str(prompt))
                    dt = created_at.replace(tzinfo=timezone.utc) if created_at.tzinfo is None else created_at
                    fallback_stats.setdefault(q_key, (dt, True, 0))
    return fallback_stats


def _infer_question_difficulty_tier(q: dict[str, Any], cefr_level: str) -> str:
    explicit = normalize_difficulty_tier(q.get("difficulty_tier"))
    if explicit:
        return explicit
    raw_diff = q.get("difficulty")
    if isinstance(raw_diff, int):
        base = _CEFR_BASE_DIFFICULTY.get(cefr_level.upper(), 3)
        if q.get("source_type") == "content_bank_verified" and raw_diff != base:
            if raw_diff <= 2:
                return "easy"
            if raw_diff == 3:
                return "medium"
            return "hard"
    prompt = str(q.get("sentence") or q.get("question") or q.get("prompt") or "")
    word_cnt = len(prompt.split())
    if word_cnt <= 9:
        return "easy"
    if word_cnt <= 14:
        return "medium"
    return "hard"


def filter_questions_by_difficulty(
    questions: list[dict[str, Any]],
    *,
    difficulty: str | None,
    cefr_level: str,
) -> tuple[list[dict[str, Any]], bool]:
    """Filter questions by difficulty tier; returns (matched, fell_back)."""
    tier = normalize_difficulty_tier(difficulty)
    if not tier or not questions:
        return questions, False

    annotated: list[dict[str, Any]] = []
    explicit_matched: list[dict[str, Any]] = []
    untagged: list[dict[str, Any]] = []

    for q in questions:
        q_copy = dict(q)
        explicit = normalize_difficulty_tier(q_copy.get("difficulty_tier"))
        if explicit:
            q_copy["difficulty_tier"] = explicit
            annotated.append(q_copy)
            if explicit == tier:
                explicit_matched.append(q_copy)
        else:
            untagged.append(q_copy)

    if len(untagged) >= 3:
        ranked = sorted(
            untagged,
            key=lambda item: (
                int(item.get("difficulty") or _CEFR_BASE_DIFFICULTY.get(cefr_level, 2)),
                len(str(item.get("sentence") or item.get("question") or "").split()),
                len(str(item.get("sentence") or item.get("question") or "")),
            ),
        )
        n = len(ranked)
        c1 = max(1, n // 3)
        c2 = max(c1 + 1, (2 * n) // 3)
        for idx, q_copy in enumerate(ranked):
            assigned = "easy" if idx < c1 else ("medium" if idx < c2 else "hard")
            q_copy["difficulty_tier"] = assigned
            annotated.append(q_copy)
    else:
        for q_copy in untagged:
            q_copy["difficulty_tier"] = _infer_question_difficulty_tier(q_copy, cefr_level)
            annotated.append(q_copy)

    matched = [q for q in annotated if q.get("difficulty_tier") == tier]
    if matched:
        return matched, False
    return annotated, True


async def load_eligible_question_pool(
    db: AsyncSession,
    *,
    game_type: str,
    cefr_level: str,
    static_items: list[dict[str, Any]],
    topic: str | None = None,
    difficulty: str | None = None,
) -> list[dict[str, Any]]:
    """Merge static question bank with VERIFIED + PUBLISHED ContentBankItems."""
    norm_level = (cefr_level or "B1").strip().upper()
    norm_topic = normalize_topic_filter(topic)

    merged: list[dict[str, Any]] = []
    seen_prompts: set[str] = set()

    # Include VERIFIED + PUBLISHED ContentBankItems (grammar / game_question) first so authored DB content enriches pool
    cb_items = await _safe_fetch_published_content_bank(
        db, content_types=("grammar", "game_question")
    )
    for item in cb_items:
        cb_level = str(item.cefr_level or "B1").strip().upper()
        if cb_level != norm_level:
            continue
        payload = dict(item.payload or {}) if isinstance(item.payload, dict) else {}
        options = payload.get("options")
        correct_answer = payload.get("correct_answer")
        if not isinstance(options, list) or len(options) < 2 or not correct_answer:
            continue

        sub_mode = str(item.sub_mode or "").strip().lower()
        prompt_text = str(item.prompt_en or payload.get("sentence") or payload.get("question") or "").strip()
        if not prompt_text or any(prompt_text.lower().startswith(p) for p in _PLACEHOLDER_PATTERNS):
            continue
        if _has_mojibake([prompt_text, str(correct_answer), item.prompt_vi]):
            continue

        if game_type == "fill_blank":
            if sub_mode and sub_mode not in {"fill_blank", "grammar", "mcq", "all"}:
                continue
            if not sub_mode and "___" not in prompt_text:
                continue
            if sub_mode in {"grammar", "mcq"} and "___" not in prompt_text:
                continue
        elif game_type == "grammar_quiz":
            if sub_mode and sub_mode not in {"grammar_quiz", "grammar", "mcq", "all"}:
                continue

        cb_topic = canonical_topic(str(item.topic or "general"))
        cb_subtopic = str(payload.get("subtopic") or "").strip().lower() or None
        topic_haystack = f"{cb_topic} {cb_subtopic or ''} {item.title or ''} {prompt_text}".lower()
        if norm_topic:
            if cb_topic != norm_topic and cb_subtopic != norm_topic and norm_topic not in topic_haystack:
                continue

        q_key = stable_question_key(game_type, prompt_text)
        if q_key in seen_prompts:
            continue
        seen_prompts.add(q_key)

        raw_tier = normalize_difficulty_tier(payload.get("difficulty_tier"))
        if not raw_tier:
            diff_int = int(getattr(item, "difficulty", 3) or 3)
            base_diff = _CEFR_BASE_DIFFICULTY.get(cb_level, 3)
            if diff_int != base_diff:
                raw_tier = "easy" if diff_int <= 2 else ("medium" if diff_int == 3 else "hard")

        q_dict: dict[str, Any] = {
            "id": str(item.id),
            "content_bank_id": str(item.id),
            "cefr_level": cb_level,
            "topic": cb_topic,
            "subtopic": cb_subtopic or item.title,
            "options": [str(o) for o in options],
            "correct_answer": str(correct_answer),
            "accepted_answers": [str(a) for a in (payload.get("accepted_answers") or []) if str(a).strip()],
            "grammar_tip": (
                str(payload.get("grammar_tip") or payload.get("theory") or payload.get("form") or "").strip()
                or None
            ),
            "explanation_vi": str(payload.get("explanation_vi") or "").strip() or None,
            "explanation": payload.get("explanation"),
            "prompt_vi": str(item.prompt_vi).strip() if item.prompt_vi else None,
            "difficulty": int(getattr(item, "difficulty", 3) or 3),
            "difficulty_tier": raw_tier,
            "source_type": "content_bank_verified",
        }
        if game_type == "fill_blank":
            q_dict["sentence"] = prompt_text
        else:
            q_dict["question"] = prompt_text
        merged.append(q_dict)

    for raw in static_items:
        q = dict(raw)
        prompt_text = str(q.get("sentence") or q.get("question") or "").strip()
        if not prompt_text:
            continue
        if norm_topic:
            haystack = " ".join(
                str(q.get(k) or "")
                for k in ("topic", "subtopic", "sentence", "question", "grammar_tip")
            ).lower()
            if norm_topic not in haystack and canonical_topic(str(q.get("topic") or "")) != norm_topic:
                continue
        q_key = stable_question_key(game_type, prompt_text)
        if q_key in seen_prompts:
            continue
        seen_prompts.add(q_key)
        q.setdefault("cefr_level", norm_level)
        q.setdefault("source_type", "verified_authored")
        merged.append(q)

    if difficulty and merged:
        merged, _ = filter_questions_by_difficulty(
            merged, difficulty=difficulty, cefr_level=norm_level
        )
    return merged


async def select_questions_for_round(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    game_type: str,
    pool: list[dict[str, Any]],
    count: int,
    prompt_fn: Callable[[dict[str, Any]], str],
    mode: str = "new",
    source_session: GameSession | None = None,
    word_ids: list[str] | None = None,
    exclude_ids: list[str] | set[str] | None = None,
    caps: GameSchemaCapabilities | None = None,
) -> PoolSelectionResult:
    """Select unique grammar/fill-blank questions using persistent attempt history."""
    if not pool:
        return PoolSelectionResult(
            selected=[],
            eligible_pool_count=0,
            unseen_pool_count=0,
            pool_exhausted=True,
            pool_notice="Chưa có câu hỏi phù hợp cho bộ lọc hiện tại.",
        )

    if caps is None:
        caps = await detect_game_schema_capabilities(db)

    # Deduplicate pool by prompt text
    deduped_pool: list[dict[str, Any]] = []
    seen_prompts: set[str] = set()
    for q in pool:
        key = stable_question_key(game_type, prompt_fn(q))
        if key not in seen_prompts:
            seen_prompts.add(key)
            deduped_pool.append(q)

    if word_ids:
        id_order = {wid: idx for idx, wid in enumerate(word_ids)}

        def _q_id_rank(q: dict[str, Any]) -> int:
            q_key = stable_question_key(game_type, prompt_fn(q))
            return min(
                id_order.get(str(q.get("id") or ""), 9999),
                id_order.get(str(q.get("content_bank_id") or ""), 9999),
                id_order.get(q_key, 9999),
            )

        matched = [q for q in deduped_pool if _q_id_rank(q) < 9999]
        matched.sort(key=_q_id_rank)
        if matched:
            selected = matched[:count]
            return PoolSelectionResult(
                selected=selected,
                eligible_pool_count=len(deduped_pool),
                unseen_pool_count=len(selected),
                pool_exhausted=False,
                pool_notice=f"Đang luyện {len(selected)} câu hỏi bạn đã chọn.",
            )

    attempts_map = await _recent_question_attempts_map(
        db, user_id=user_id, game_type=game_type, caps=caps
    )

    unseen: list[dict[str, Any]] = []
    seen: list[tuple[dict[str, Any], tuple[datetime, bool, int]]] = []
    for q in deduped_pool:
        q_key = stable_question_key(game_type, prompt_fn(q))
        st = attempts_map.get(q_key)
        if st is None:
            unseen.append(q)
        else:
            seen.append((q, st))

    eligible_count = len(deduped_pool)
    unseen_count = len(unseen)

    if mode == "review":
        missed_keys: set[str] = set()
        source_keys: set[str] = set()
        if source_session is not None and isinstance(source_session.session_data, dict):
            sdata = source_session.session_data
            submitted = sdata.get("submitted_answers") or {}
            if isinstance(submitted, list):
                submitted = {
                    str(x.get("id")): str(x.get("answer") or "")
                    for x in submitted
                    if isinstance(x, dict) and x.get("id")
                }
            for item in sdata.get("expected_items") or []:
                if not isinstance(item, dict):
                    continue
                iid = str(item.get("id") or "")
                q_key = str(
                    item.get("question_key")
                    or stable_question_key(game_type, str(item.get("prompt") or ""))
                )
                source_keys.add(q_key)
                ans = submitted.get(iid)
                if ans is None or not is_answer_correct(ans, item):
                    missed_keys.add(q_key)

        def _q_review_key(q: dict[str, Any]) -> tuple[int, int, int, float]:
            q_key = stable_question_key(game_type, prompt_fn(q))
            st = attempts_map.get(q_key)
            in_missed = 0 if q_key in missed_keys else 1
            was_wrong = 0 if (st is not None and (not st[1] or st[2] > 0)) else 1
            in_source = 0 if q_key in source_keys else 1
            miss_count = -(st[2] if st else 0)
            ts = st[0].timestamp() if st else 0.0
            return (in_missed, was_wrong, in_source, miss_count * 1e12 + ts)

        ordered = sorted(deduped_pool, key=_q_review_key)
        selected = ordered[: min(count, len(ordered))]
        notice = None
        if source_session is not None and not missed_keys:
            notice = "Bạn đã trả lời đúng 100% ở round trước — hệ thống chọn lại câu hỏi để củng cố."
        return PoolSelectionResult(
            selected=selected,
            eligible_pool_count=eligible_count,
            unseen_pool_count=unseen_count,
            pool_exhausted=unseen_count == 0,
            pool_notice=notice,
        )

    excluded_set = {
        str(val).strip().casefold()
        for val in (exclude_ids or [])
        if str(val).strip()
    }

    def _is_q_excluded(q: dict[str, Any]) -> bool:
        if not excluded_set:
            return False
        q_key = stable_question_key(game_type, prompt_fn(q))
        keys = {
            q_key.casefold(),
            str(q.get("id") or "").casefold(),
            str(q.get("content_bank_id") or "").casefold(),
            " ".join(prompt_fn(q).strip().casefold().split()),
        }
        keys.discard("")
        return bool(keys & excluded_set)

    shuffled_unseen = [q for q in unseen if not _is_q_excluded(q)]
    random.shuffle(shuffled_unseen)
    excluded_unseen = [q for q in unseen if _is_q_excluded(q)]
    random.shuffle(excluded_unseen)

    now_utc = datetime.now(timezone.utc)
    q_review_candidates: list[tuple[float, int, dict[str, Any]]] = []
    q_mastered_candidates: list[tuple[float, dict[str, Any]]] = []
    q_learning_candidates: list[tuple[float, dict[str, Any]]] = []
    excluded_q_seen: list[dict[str, Any]] = []

    for q, st in seen:
        if _is_q_excluded(q):
            excluded_q_seen.append(q)
            continue
        dt_aware = _aware_dt(st[0])
        ts = dt_aware.timestamp()
        last_ok = bool(st[1])
        miss_cnt = int(st[2] or 0)
        outside_cooldown = dt_aware <= now_utc - timedelta(minutes=2)
        if not last_ok and outside_cooldown:
            q_review_candidates.append((ts, -miss_cnt, q))
        elif dt_aware <= now_utc - timedelta(minutes=2) and miss_cnt == 0:
            q_mastered_candidates.append((ts, q))
        else:
            q_learning_candidates.append((ts, q))

    q_review_candidates.sort(key=lambda item: (item[0], item[1]))
    q_mastered_candidates.sort(key=lambda item: item[0])
    q_learning_candidates.sort(key=lambda item: item[0])

    selected, mix_breakdown = _compute_adaptive_mix_buckets(
        count=count,
        new_pool=shuffled_unseen,
        review_pool=[item[2] for item in q_review_candidates],
        mastered_pool=[item[1] for item in q_mastered_candidates],
        learning_fallback_pool=[item[1] for item in q_learning_candidates],
        key_fn=lambda q: stable_question_key(game_type, prompt_fn(q)),
    )
    if len(selected) < count:
        chosen_q = {stable_question_key(game_type, prompt_fn(q)) for q in selected}
        for q in [*excluded_unseen, *excluded_q_seen]:
            if len(selected) >= count:
                break
            qk = stable_question_key(game_type, prompt_fn(q))
            if qk not in chosen_q:
                chosen_q.add(qk)
                selected.append(q)
                mix_breakdown["review"] += 1

    remaining_after = max(0, unseen_count - mix_breakdown["new"])
    pool_exhausted = unseen_count == 0
    if unseen_count == 0:
        pool_notice = (
            f"Bạn đã làm qua tất cả {eligible_count} câu hỏi ở cấp độ/chủ đề này — "
            "đang xoay vòng lại các câu cũ nhất để ôn luyện."
        )
    elif len(selected) < count:
        pool_notice = (
            f"Cấp độ/chủ đề này có {eligible_count} câu hỏi ({unseen_count} câu mới) — "
            "đã lấy toàn bộ câu hỏi hiện có."
        )
    elif mix_breakdown["review"] > 0 or mix_breakdown["mastered"] > 0:
        pool_notice = (
            f"Vòng luyện thích ứng: {mix_breakdown['new']} câu mới · "
            f"{mix_breakdown['review']} câu cần ôn · {mix_breakdown['mastered']} câu củng cố."
        )
    elif 0 < remaining_after <= 3:
        pool_notice = f"Chỉ còn {remaining_after} câu hỏi mới ở cấp độ này."
    else:
        pool_notice = None

    return PoolSelectionResult(
        selected=selected,
        eligible_pool_count=eligible_count,
        unseen_pool_count=unseen_count,
        pool_exhausted=pool_exhausted,
        pool_notice=pool_notice,
        mix_breakdown=mix_breakdown,
    )
