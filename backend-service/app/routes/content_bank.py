"""Unified Content Bank API Routes.

Serves learner-facing adaptive sessions, published multi-skill items,
encounter/mastery tracking, Word of the Day / Daily Mix, and honest rubric
evaluation for Speaking Studio and Six-Skill Studio Writing.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.speaking_evaluation_service import evaluate_speaking_attempt
from app.services.unified_content_service import (
    CONTENT_TYPES,
    SKILLS,
    list_published_content_items,
    record_content_encounter,
    select_adaptive_content_items,
)
from app.services.vocabulary_staging_service import CEFR_LEVELS
from app.services.writing_evaluation_service import evaluate_writing_submission

router = APIRouter(prefix="/content-bank", tags=["Unified Content Bank"])


def _normalize_optional_filter(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned or cleaned.lower() == "all":
        return None
    return cleaned


def _normalize_cefr(cefr: str | None) -> str | None:
    cleaned = _normalize_optional_filter(cefr)
    if cleaned is None:
        return None
    upper = cleaned.upper()
    if upper not in CEFR_LEVELS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported CEFR level '{cefr}'. Expected one of {CEFR_LEVELS}.",
        )
    return upper


def _normalize_choice(value: str | None, allowed: tuple[str, ...], label: str) -> str | None:
    cleaned = _normalize_optional_filter(value)
    if cleaned is None:
        return None
    low = cleaned.lower()
    if low not in allowed:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported {label} '{value}'. Expected one of {allowed}.",
        )
    return low


class ContentEncounterRequest(BaseModel):
    content_item_id: str = Field(..., min_length=1, max_length=160)
    is_correct: bool
    score: float | None = Field(default=None, ge=0.0, le=100.0)
    session_id: str | None = Field(default=None, max_length=128)
    user_answer: str = Field(default="", max_length=4000)
    correct_answer: str = Field(default="", max_length=4000)
    explanation: str = Field(default="", max_length=4000)


class SpeakingEvaluateRequest(BaseModel):
    prompt_en: str = Field(..., max_length=4000)
    transcript: str = Field(default="", max_length=8000)
    sub_mode: str = Field(default="read_aloud", max_length=64)
    cefr_level: str = Field(default="B1", max_length=8)
    target_ipa: str | None = Field(default=None, max_length=512)
    has_acoustic_alignment: bool = False
    acoustic_scores: dict[str, Any] | None = None


class WritingEvaluateRequest(BaseModel):
    prompt_en: str = Field(..., max_length=4000)
    response_text: str = Field(default="", max_length=15000)
    writing_type: str = Field(default="paragraph", max_length=64)
    cefr_level: str = Field(default="B1", max_length=8)
    min_words: int | None = Field(default=None, ge=1, le=2000)
    max_words: int | None = Field(default=None, ge=1, le=5000)
    checklist: list[str] | None = None


@router.get("/items")
async def get_content_bank_items(
    cefr: str | None = Query(None, description="Strict CEFR filter A1..C2"),
    topic: str | None = Query(None, description="Canonical topic filter"),
    skill: str | None = Query(None, description="Skill filter"),
    content_type: str | None = Query(None, description="Content type filter"),
    sub_mode: str | None = Query(None, description="Sub-mode filter"),
    difficulty: int | None = Query(None, ge=1, le=5),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """List learner-visible VERIFIED + PUBLISHED content items (with starter fallback)."""
    norm_cefr = _normalize_cefr(cefr)
    norm_skill = _normalize_choice(skill, SKILLS, "skill")
    norm_type = _normalize_choice(content_type, CONTENT_TYPES, "content_type")
    norm_topic = _normalize_optional_filter(topic)
    norm_sub = _normalize_optional_filter(sub_mode)

    items, total, source_tier = await list_published_content_items(
        db,
        skill=norm_skill,
        content_type=norm_type,
        sub_mode=norm_sub.lower() if norm_sub else None,
        cefr_level=norm_cefr,
        topic=norm_topic,
        difficulty=difficulty,
        limit=limit,
        offset=offset,
    )
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "source_tier": source_tier,
    }


@router.get("/adaptive-session")
async def get_adaptive_content_session(
    count: int = Query(8, ge=1, le=50),
    skill: str | None = Query(None),
    content_type: str | None = Query(None),
    sub_mode: str | None = Query(None),
    cefr: str | None = Query(None),
    topic: str | None = Query(None),
    exclude_ids: str | None = Query(None, description="Comma-separated item IDs to exclude"),
    session_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Build a 60% new / 30% review / 10% mastered non-repeating adaptive session."""
    norm_cefr = _normalize_cefr(cefr)
    norm_skill = _normalize_choice(skill, SKILLS, "skill")
    norm_type = _normalize_choice(content_type, CONTENT_TYPES, "content_type")
    norm_topic = _normalize_optional_filter(topic)
    norm_sub = _normalize_optional_filter(sub_mode)
    excluded = [x.strip() for x in (exclude_ids or "").split(",") if x.strip()]

    result = await select_adaptive_content_items(
        db,
        user_id=current_user.id,
        count=count,
        skill=norm_skill,
        content_type=norm_type,
        sub_mode=norm_sub.lower() if norm_sub else None,
        cefr_level=norm_cefr,
        topic=norm_topic,
        exclude_ids=excluded,
    )
    return {
        "session_id": session_id or str(uuid.uuid4()),
        "items": result.items,
        "mix_breakdown": result.mix_breakdown,
        "eligible_pool_count": result.eligible_pool_count,
        "unseen_pool_count": result.unseen_pool_count,
        "pool_exhausted": result.pool_exhausted,
        "pool_notice": result.pool_notice,
        "repetition_rate": result.repetition_rate,
        "topic_diversity": result.topic_diversity,
        "source_tier": result.source_tier,
    }


@router.post("/encounters")
async def post_content_encounter(
    body: ContentEncounterRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Record user encounter, mastery state update, and mistake entry if incorrect."""
    outcome = await record_content_encounter(
        db,
        user_id=current_user.id,
        content_item_id=body.content_item_id,
        is_correct=body.is_correct,
        score=body.score,
        session_id=body.session_id,
        user_answer=body.user_answer,
        correct_answer=body.correct_answer,
        explanation=body.explanation,
    )
    if outcome.get("recorded"):
        await db.commit()
    return outcome


@router.get("/word-of-the-day")
async def get_content_word_of_the_day(
    cefr: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Serve a deterministic daily vocabulary item from the Unified Content Engine."""
    norm_cefr = _normalize_cefr(cefr)
    items, total, source_tier = await list_published_content_items(
        db,
        skill="vocabulary",
        content_type="vocabulary",
        cefr_level=norm_cefr,
        limit=100,
        offset=0,
    )
    today = date.today()
    selected = items[today.toordinal() % len(items)] if items else None
    return {
        "date": today.isoformat(),
        "item": selected,
        "eligible_pool_count": total,
        "source_tier": source_tier,
    }


@router.get("/daily-mix")
async def get_content_daily_mix(
    count: int = Query(8, ge=1, le=30),
    cefr: str | None = Query(None),
    topic: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Serve an adaptive daily multi-skill practice mix for the signed-in learner."""
    norm_cefr = _normalize_cefr(cefr)
    norm_topic = _normalize_optional_filter(topic)

    result = await select_adaptive_content_items(
        db,
        user_id=current_user.id,
        count=count,
        cefr_level=norm_cefr,
        topic=norm_topic,
    )
    skills_present = sorted(
        {str(item.get("skill") or "general") for item in result.items}
    )
    return {
        "date": date.today().isoformat(),
        "items": result.items,
        "skills_represented": skills_present,
        "mix_breakdown": result.mix_breakdown,
        "eligible_pool_count": result.eligible_pool_count,
        "unseen_pool_count": result.unseen_pool_count,
        "pool_exhausted": result.pool_exhausted,
        "pool_notice": result.pool_notice,
        "repetition_rate": result.repetition_rate,
        "topic_diversity": result.topic_diversity,
        "source_tier": result.source_tier,
    }


@router.post("/speaking/evaluate")
async def evaluate_speaking(
    body: SpeakingEvaluateRequest,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Evaluate a Speaking Studio response honestly from transcript and optional acoustic data."""
    return evaluate_speaking_attempt(
        prompt_en=body.prompt_en,
        transcript=body.transcript,
        sub_mode=body.sub_mode,
        cefr_level=body.cefr_level,
        target_ipa=body.target_ipa,
        has_acoustic_alignment=body.has_acoustic_alignment,
        acoustic_scores=body.acoustic_scores,
    )


@router.post("/writing/evaluate")
async def evaluate_writing(
    body: WritingEvaluateRequest,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Evaluate a Six-Skill Studio writing response with bilingual corrections."""
    return evaluate_writing_submission(
        prompt_en=body.prompt_en,
        response_text=body.response_text,
        writing_type=body.writing_type,
        cefr_level=body.cefr_level,
        min_words=body.min_words,
        max_words=body.max_words,
        checklist=body.checklist,
    )
