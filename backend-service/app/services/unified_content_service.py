"""Unified Content Engine shared across Vocabulary, Skills, Speaking Studio, and Practice.

Enforces:
- Strict CEFR level filtering (never mixes wrong levels silently to pad counts)
- Zero intra-session duplicate items & explicit `exclude_ids` support
- Per-user 60% new / 30% review / 10% mastered adaptive distribution
- Honest pool exhaustion telemetry (eligible_pool_count, unseen_pool_count, pool_notice)
- Safe live-DB compatibility (falls back cleanly to `curated_starter` when the
  live DB has not been migrated to `g1b2c3d4e5f6` yet, never failing 500)
"""

from __future__ import annotations

import hashlib
import random
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable, Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.curated_starter_bank import SPEAKING_MODES, get_curated_starter_items
from app.models.content_bank import (
    ContentBankAuditLog,
    ContentBankItem,
    UserContentEncounter,
)
from app.models.mistake import MistakeNotebookEntry
from app.services.game_rotation_service import _compute_adaptive_mix_buckets
from app.services.vocabulary_catalog_policy import CANONICAL_TOPICS, canonical_topic
from app.services.vocabulary_staging_service import CEFR_LEVELS

CONTENT_TYPES: tuple[str, ...] = (
    "vocabulary",
    "sentence",
    "grammar",
    "speaking",
    "listening",
    "reading",
    "writing",
    "dialogue",
    "game_question",
)

SKILLS: tuple[str, ...] = (
    "vocabulary",
    "grammar",
    "speaking",
    "listening",
    "reading",
    "writing",
    "game",
)

LEXI_CHAT_MODES: tuple[str, ...] = (
    "smart_auto",
    "free_chat",
    "tutor",
    "speaking_partner",
    "grammar_coach",
    "writing_assistant",
    "translator",
    "roleplay",
    "interview",
)

BETA_CONTENT_TARGETS: dict[str, int] = {
    "vocabulary": 1500,
    "sentence": 2000,
    "grammar": 1000,
    "speaking": 500,
    "listening": 150,
    "reading": 100,
    "writing": 100,
    "dialogue": 200,
}

LONG_TERM_CEFR_TARGETS: dict[str, dict[str, int]] = {
    "A1": {"vocabulary": 500, "sentence": 1000, "grammar": 500, "speaking": 300, "listening": 100, "reading": 60, "writing": 60, "dialogue": 150, "game_question": 1500},
    "A2": {"vocabulary": 750, "sentence": 1500, "grammar": 750, "speaking": 400, "listening": 150, "reading": 80, "writing": 80, "dialogue": 150, "game_question": 2000},
    "B1": {"vocabulary": 1000, "sentence": 1800, "grammar": 1000, "speaking": 500, "listening": 200, "reading": 100, "writing": 100, "dialogue": 200, "game_question": 2500},
    "B2": {"vocabulary": 1250, "sentence": 2200, "grammar": 1250, "speaking": 550, "listening": 200, "reading": 110, "writing": 110, "dialogue": 200, "game_question": 2500},
    "C1": {"vocabulary": 1500, "sentence": 2500, "grammar": 1250, "speaking": 600, "listening": 250, "reading": 120, "writing": 120, "dialogue": 250, "game_question": 3000},
    "C2": {"vocabulary": 2000, "sentence": 3000, "grammar": 1250, "speaking": 650, "listening": 300, "reading": 130, "writing": 130, "dialogue": 250, "game_question": 3500},
}

_STOPWORDS = frozenset({"a", "an", "the", "is", "are", "was", "were", "am", "to", "of", "in", "on", "at", "for"})


@dataclass(frozen=True)
class ContentBankCapabilities:
    has_content_bank_table: bool = False
    has_encounters_table: bool = False
    has_audit_logs_table: bool = False


@dataclass
class AdaptiveContentSessionResult:
    items: list[dict[str, Any]]
    eligible_pool_count: int
    unseen_pool_count: int
    pool_exhausted: bool
    pool_notice: str | None
    mix_breakdown: dict[str, int] = field(
        default_factory=lambda: {"new": 0, "review": 0, "mastered": 0}
    )
    repetition_rate: float = 0.0
    topic_diversity: int = 0
    source_tier: str = "db_published"


def _normalized_tokens_for_similarity(text_value: str) -> list[str]:
    """Normalize text while replacing numbers and capitalized mid-sentence proper names."""
    raw = str(text_value or "").strip()
    raw = re.sub(r"\d+(?:[.,:]\d+)*", "<num>", raw)
    words = raw.split()
    normalized: list[str] = []
    for idx, tok in enumerate(words):
        cleaned = re.sub(r"[^A-Za-z0-9<>]", "", tok)
        if not cleaned:
            continue
        # Mid-sentence capitalized token that isn't "I" / "I'..." → likely proper noun
        if idx > 0 and cleaned[0].isupper() and cleaned not in {"I", "English", "Vietnamese", "CEFR"}:
            normalized.append("<name>")
        else:
            normalized.append(cleaned.casefold())
    return normalized


def compute_near_dup_hash(text_value: str, *, content_type: str = "", sub_mode: str | None = None) -> str:
    """Deterministic clone-resistant hash stripping proper names & numbers."""
    tokens = _normalized_tokens_for_similarity(text_value)
    skeleton = " ".join(t for t in tokens if t not in _STOPWORDS)
    material = f"{content_type.lower()}|{(sub_mode or '').lower()}|{skeleton}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:32]


def token_jaccard_similarity(text_a: str, text_b: str) -> float:
    """Return Jaccard overlap (0..1) over normalized clone-stripped token sets."""
    set_a = set(_normalized_tokens_for_similarity(text_a)) - _STOPWORDS
    set_b = set(_normalized_tokens_for_similarity(text_b)) - _STOPWORDS
    if not set_a or not set_b:
        return 0.0
    inter = len(set_a & set_b)
    union = len(set_a | set_b)
    return inter / union if union else 0.0


async def detect_content_bank_capabilities(db: Any) -> ContentBankCapabilities:
    """Safely check whether unified content bank tables exist in active DB."""
    if not isinstance(db, AsyncSession):
        return ContentBankCapabilities()

    found: dict[str, bool] = {}
    for tbl in ("content_bank_items", "user_content_encounters", "content_bank_audit_logs"):
        try:
            async with db.begin_nested():
                await db.execute(text(f"SELECT 1 FROM {tbl} LIMIT 0"))
            found[tbl] = True
        except Exception:
            found[tbl] = False

    return ContentBankCapabilities(
        has_content_bank_table=found["content_bank_items"],
        has_encounters_table=found["user_content_encounters"],
        has_audit_logs_table=found["content_bank_audit_logs"],
    )


def serialize_content_item(
    item: ContentBankItem | dict[str, Any],
    *,
    encounter: UserContentEncounter | None = None,
) -> dict[str, Any]:
    """Serialize ORM row or starter dict into uniform learner response payload."""
    if isinstance(item, dict):
        data = dict(item)
        data.setdefault("source_tier", "curated_starter")
        data["mastery_state"] = encounter.mastery_state if encounter else "new"
        data["seen_count"] = encounter.seen_count if encounter else 0
        return data

    return {
        "id": str(item.id),
        "slug": item.slug,
        "content_type": item.content_type,
        "skill": item.skill,
        "sub_mode": item.sub_mode,
        "cefr_level": item.cefr_level,
        "topic": item.topic,
        "difficulty": item.difficulty,
        "title": item.title,
        "prompt_en": item.prompt_en,
        "prompt_vi": item.prompt_vi,
        "ipa": item.ipa,
        "payload": dict(item.payload or {}),
        "source_attribution": dict(item.source_attribution or {}),
        "license_provenance": dict(item.license_provenance or {}),
        "qa_status": item.qa_status,
        "publication_status": item.publication_status,
        "source_tier": "db_published",
        "mastery_state": encounter.mastery_state if encounter else "new",
        "seen_count": encounter.seen_count if encounter else 0,
    }


def _filter_starter_items(
    *,
    skill: str | None = None,
    content_type: str | None = None,
    sub_mode: str | None = None,
    cefr_level: str | None = None,
    topic: str | None = None,
    difficulty: int | None = None,
) -> list[dict[str, Any]]:
    norm_cefr = cefr_level.strip().upper() if cefr_level else None
    norm_topic = canonical_topic(topic) if topic and topic.strip() else None
    out: list[dict[str, Any]] = []
    for raw in get_curated_starter_items():
        if skill and raw.get("skill") != skill:
            continue
        if content_type and raw.get("content_type") != content_type:
            continue
        if sub_mode and raw.get("sub_mode") != sub_mode:
            continue
        if norm_cefr and str(raw.get("cefr_level") or "").upper() != norm_cefr:
            continue
        if norm_topic and canonical_topic(str(raw.get("topic") or "")) != norm_topic:
            continue
        if difficulty is not None and int(raw.get("difficulty") or 1) != difficulty:
            continue
        out.append(raw)
    return out


async def list_published_content_items(
    db: AsyncSession,
    *,
    skill: str | None = None,
    content_type: str | None = None,
    sub_mode: str | None = None,
    cefr_level: str | None = None,
    topic: str | None = None,
    difficulty: int | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int, str]:
    """List strictly VERIFIED + PUBLISHED DB items, or curated starter on unmigrated DB."""
    caps = await detect_content_bank_capabilities(db)
    if caps.has_content_bank_table:
        stmt = select(ContentBankItem).where(
            ContentBankItem.qa_status == "VERIFIED",
            ContentBankItem.publication_status == "PUBLISHED",
        )
        if skill:
            stmt = stmt.where(ContentBankItem.skill == skill)
        if content_type:
            stmt = stmt.where(ContentBankItem.content_type == content_type)
        if sub_mode:
            stmt = stmt.where(ContentBankItem.sub_mode == sub_mode)
        if cefr_level:
            stmt = stmt.where(ContentBankItem.cefr_level == cefr_level.strip().upper())
        if topic and topic.strip():
            stmt = stmt.where(ContentBankItem.topic == canonical_topic(topic))
        if difficulty is not None:
            stmt = stmt.where(ContentBankItem.difficulty == difficulty)

        stmt = stmt.order_by(ContentBankItem.created_at.desc())
        rows = list((await db.execute(stmt)).scalars().all())
        if rows:
            sliced = rows[offset : offset + limit]
            return [serialize_content_item(r) for r in sliced], len(rows), "db_published"

    fallback = _filter_starter_items(
        skill=skill,
        content_type=content_type,
        sub_mode=sub_mode,
        cefr_level=cefr_level,
        topic=topic,
        difficulty=difficulty,
    )
    return (
        [serialize_content_item(r) for r in fallback[offset : offset + limit]],
        len(fallback),
        "curated_starter",
    )


async def select_adaptive_content_items(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    count: int = 8,
    skill: str | None = None,
    content_type: str | None = None,
    sub_mode: str | None = None,
    cefr_level: str | None = None,
    topic: str | None = None,
    exclude_ids: Iterable[str] = (),
    seed_random: bool = True,
) -> AdaptiveContentSessionResult:
    """Select non-repeating adaptive content items (60% new / 30% review / 10% mastered)."""
    requested_count = max(1, min(int(count), 50))
    exclude_set = {str(x).strip() for x in exclude_ids if str(x).strip()}

    caps = await detect_content_bank_capabilities(db)
    db_rows: list[ContentBankItem] = []
    encounters_by_id: dict[str, UserContentEncounter] = {}
    source_tier = "curated_starter"

    if caps.has_content_bank_table:
        stmt = select(ContentBankItem).where(
            ContentBankItem.qa_status == "VERIFIED",
            ContentBankItem.publication_status == "PUBLISHED",
        )
        if skill:
            stmt = stmt.where(ContentBankItem.skill == skill)
        if content_type:
            stmt = stmt.where(ContentBankItem.content_type == content_type)
        if sub_mode:
            stmt = stmt.where(ContentBankItem.sub_mode == sub_mode)
        if cefr_level:
            stmt = stmt.where(ContentBankItem.cefr_level == cefr_level.strip().upper())
        if topic and topic.strip():
            stmt = stmt.where(ContentBankItem.topic == canonical_topic(topic))
        db_rows = list((await db.execute(stmt)).scalars().all())
        if db_rows:
            source_tier = "db_published"

    if source_tier == "db_published" and caps.has_encounters_table:
        item_ids = [r.id for r in db_rows]
        enc_res = await db.execute(
            select(UserContentEncounter).where(
                UserContentEncounter.user_id == user_id,
                UserContentEncounter.content_item_id.in_(item_ids),
            )
        )
        for enc in enc_res.scalars().all():
            encounters_by_id[str(enc.content_item_id)] = enc

    if source_tier == "db_published":
        raw_pool: list[tuple[str, ContentBankItem | dict[str, Any]]] = [
            (str(r.id), r) for r in db_rows
        ]
    else:
        starter_pool = _filter_starter_items(
            skill=skill,
            content_type=content_type,
            sub_mode=sub_mode,
            cefr_level=cefr_level,
            topic=topic,
        )
        raw_pool = [(str(r["id"]), r) for r in starter_pool]

    # Respect strict CEFR & exclude_ids first; if exclude_ids removes everything,
    # still honor strict CEFR rather than silently leaking wrong CEFR level.
    filtered_pool = [(iid, obj) for iid, obj in raw_pool if iid not in exclude_set]
    excluded_all = bool(raw_pool) and not filtered_pool
    working_pool = filtered_pool if filtered_pool else raw_pool

    if not working_pool:
        level_label = cefr_level or "đã chọn"
        return AdaptiveContentSessionResult(
            items=[],
            eligible_pool_count=0,
            unseen_pool_count=0,
            pool_exhausted=True,
            pool_notice=f"Chưa có nội dung đã xuất bản ở cấp độ {level_label} cho bộ lọc hiện tại.",
            source_tier=source_tier,
        )

    now_utc = datetime.now(timezone.utc)
    new_items: list[dict[str, Any]] = []
    review_candidates: list[tuple[int, float, dict[str, Any]]] = []
    mastered_candidates: list[tuple[float, dict[str, Any]]] = []
    learning_candidates: list[tuple[float, dict[str, Any]]] = []

    for iid, obj in working_pool:
        enc = encounters_by_id.get(iid)
        serialized = serialize_content_item(obj, encounter=enc)
        if enc is None:
            new_items.append(serialized)
            continue

        last_seen = enc.last_seen_at
        if last_seen.tzinfo is None:
            last_seen = last_seen.replace(tzinfo=timezone.utc)
        ts = last_seen.timestamp()
        is_due = enc.next_review_at is not None and (
            (enc.next_review_at.replace(tzinfo=timezone.utc) if enc.next_review_at.tzinfo is None else enc.next_review_at)
            <= now_utc
        )
        if enc.mastery_state == "review_due" or enc.wrong_count > 0 or is_due:
            review_candidates.append((-enc.wrong_count, ts, serialized))
        elif enc.mastery_state == "mastered":
            mastered_candidates.append((ts, serialized))
        else:
            learning_candidates.append((ts, serialized))

    if seed_random:
        random.shuffle(new_items)
    review_candidates.sort(key=lambda x: (x[0], x[1]))
    mastered_candidates.sort(key=lambda x: x[0])
    learning_candidates.sort(key=lambda x: x[0])

    selected, mix_breakdown = _compute_adaptive_mix_buckets(
        count=requested_count,
        new_pool=new_items,
        review_pool=[item[2] for item in review_candidates],
        mastered_pool=[item[1] for item in mastered_candidates],
        learning_fallback_pool=[item[1] for item in learning_candidates],
        key_fn=lambda item: str(item["id"]),
    )

    eligible_count = len(raw_pool)
    unseen_count = len(new_items)
    pool_exhausted = unseen_count == 0 or excluded_all or len(selected) < requested_count

    seen_selected = sum(1 for item in selected if int(item.get("seen_count") or 0) > 0)
    repetition_rate = round(seen_selected / len(selected), 3) if selected else 0.0
    topics_present = {str(item.get("topic") or "general") for item in selected}

    if excluded_all:
        pool_notice = (
            f"Bạn đã xoay hết {eligible_count} mục hiện có cho bộ lọc này — "
            "đã mở vòng ôn tập lại để bạn không bị gián đoạn."
        )
    elif unseen_count == 0:
        pool_notice = (
            f"Bạn đã gặp hết {eligible_count} mục ở cấp độ này — "
            "hệ thống ưu tiên mục cần ôn và mục lâu chưa gặp nhất."
        )
    elif len(selected) < requested_count:
        pool_notice = (
            f"Kho hiện có {eligible_count} mục hợp lệ đúng cấp độ CEFR đã chọn "
            f"({unseen_count} mục mới) — không trộn sai cấp độ để bù số lượng."
        )
    elif mix_breakdown["review"] > 0 or mix_breakdown["mastered"] > 0:
        pool_notice = (
            f"Phân phối thích ứng: {mix_breakdown['new']} mới · "
            f"{mix_breakdown['review']} ôn tập · {mix_breakdown['mastered']} củng cố."
        )
    else:
        pool_notice = None

    return AdaptiveContentSessionResult(
        items=selected,
        eligible_pool_count=eligible_count,
        unseen_pool_count=unseen_count,
        pool_exhausted=pool_exhausted,
        pool_notice=pool_notice,
        mix_breakdown=mix_breakdown,
        repetition_rate=repetition_rate,
        topic_diversity=len(topics_present),
        source_tier=source_tier,
    )


async def record_content_encounter(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    content_item_id: str,
    is_correct: bool,
    score: Optional[float] = None,
    session_id: Optional[str] = None,
    user_answer: str = "",
    correct_answer: str = "",
    explanation: str = "",
) -> dict[str, Any]:
    """Persist user encounter/mastery and log mistakes cleanly."""
    caps = await detect_content_bank_capabilities(db)
    now_utc = datetime.now(timezone.utc)

    # Starter fallback string IDs cannot join FK content_bank_items on unmigrated live DB
    try:
        item_uuid = uuid.UUID(str(content_item_id))
    except ValueError:
        return {
            "recorded": False,
            "reason": "curated_starter_id",
            "mastery_state": "learning",
        }

    if not (caps.has_content_bank_table and caps.has_encounters_table):
        return {
            "recorded": False,
            "reason": "content_bank_not_migrated",
            "mastery_state": "learning",
        }

    item = (
        await db.execute(select(ContentBankItem).where(ContentBankItem.id == item_uuid))
    ).scalar_one_or_none()
    if item is None:
        return {"recorded": False, "reason": "item_not_found", "mastery_state": "new"}

    enc = (
        await db.execute(
            select(UserContentEncounter).where(
                UserContentEncounter.user_id == user_id,
                UserContentEncounter.content_item_id == item.id,
            )
        )
    ).scalar_one_or_none()

    if enc is None:
        correct_cnt = 1 if is_correct else 0
        wrong_cnt = 0 if is_correct else 1
        state = "learning" if is_correct else "review_due"
        next_rev = now_utc + timedelta(days=1 if is_correct else 0)
        enc = UserContentEncounter(
            user_id=user_id,
            content_item_id=item.id,
            skill=item.skill,
            cefr_level=item.cefr_level,
            seen_count=1,
            correct_count=correct_cnt,
            wrong_count=wrong_cnt,
            mastery_state=state,
            last_score=score,
            last_seen_at=now_utc,
            next_review_at=next_rev,
            last_session_id=session_id,
        )
        db.add(enc)
    else:
        enc.seen_count += 1
        if is_correct:
            enc.correct_count += 1
            if enc.correct_count >= 3 and enc.correct_count > enc.wrong_count * 2:
                enc.mastery_state = "mastered"
                enc.next_review_at = now_utc + timedelta(days=7)
            else:
                enc.mastery_state = "learning"
                enc.next_review_at = now_utc + timedelta(days=2)
        else:
            enc.wrong_count += 1
            enc.mastery_state = "review_due"
            enc.next_review_at = now_utc + timedelta(hours=6)
        if score is not None:
            enc.last_score = score
        enc.last_seen_at = now_utc
        if session_id:
            enc.last_session_id = session_id

    if not is_correct:
        q_hash = hashlib.sha256(item.prompt_en.encode("utf-8")).hexdigest()[:64]
        try:
            async with db.begin_nested():
                db.add(
                    MistakeNotebookEntry(
                        user_id=user_id,
                        source_type=f"content_bank_{item.skill}",
                        source_id=str(item.id),
                        source_title=item.title,
                        question=item.prompt_en,
                        question_hash=q_hash,
                        selected_answer=user_answer or "(skipped)",
                        correct_answer=correct_answer or str(item.payload.get("correct_answer") or ""),
                        explanation=explanation or str(item.prompt_vi or ""),
                        skill=item.skill,
                        status="open",
                    )
                )
        except Exception:
            pass

    await db.flush()
    return {
        "recorded": True,
        "item_id": str(item.id),
        "seen_count": enc.seen_count,
        "mastery_state": enc.mastery_state,
        "next_review_at": enc.next_review_at.isoformat() if enc.next_review_at else None,
    }


async def append_content_audit_log(
    db: AsyncSession,
    *,
    content_item_id: Optional[uuid.UUID],
    actor_id: Optional[uuid.UUID],
    action: str,
    previous_status: Optional[str] = None,
    new_status: Optional[str] = None,
    details: Optional[dict[str, Any]] = None,
) -> None:
    """Append an audit entry when `content_bank_audit_logs` table is available."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_audit_logs_table:
        return
    db.add(
        ContentBankAuditLog(
            content_item_id=content_item_id,
            actor_id=actor_id,
            action=action,
            previous_status=previous_status,
            new_status=new_status,
            details=dict(details or {}),
        )
    )
