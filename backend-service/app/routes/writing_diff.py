"""Writing Diff Review proxy & Mistake Notebook saving routes."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.ai_service_client import review_writing_diff
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.mistake import MistakeNotebookEntry
from app.models.user import User
from app.routes.mistakes import (
    _find_existing_entry,
    _question_hash,
    _refresh_existing_entry,
    _to_response,
)
from app.schemas.common import ApiResponse
from app.schemas.mistakes import MistakeNotebookEntryCreate, MistakeNotebookEntryResponse
from app.services.writing_diff_fallback import build_backend_writing_diff_fallback

router = APIRouter(prefix="/writing", tags=["Writing Diff"])

DiffCategory = Literal["vietlish", "grammar", "word_choice", "cohesion"]
TargetLevel = Literal["B2", "C1"]

_DIFF_CATEGORY_ERROR_KEYS: dict[str, str] = {
    "vietlish": "vietlish_collocation",
    "grammar": "sentence_structure",
    "word_choice": "vocabulary_usage",
    "cohesion": "sentence_structure",
}

_DIFF_CATEGORY_VI_LABELS: dict[str, str] = {
    "vietlish": "Vietlish",
    "grammar": "Ngữ pháp",
    "word_choice": "Từ vựng",
    "cohesion": "Liên kết câu",
}


class WritingDiffItemSchema(BaseModel):
    original_segment: str = Field(..., min_length=1, max_length=600)
    upgraded_segment: str = Field(..., min_length=1, max_length=600)
    category: DiffCategory
    explanation_vi: str = Field(..., min_length=1, max_length=600)


class WritingDiffReviewRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=6000)
    prompt_en: str = Field(default="", max_length=2000)
    target_level: TargetLevel = "B2"
    writing_type: str = Field(default="paragraph", max_length=64)

    @field_validator("text", "prompt_en", "writing_type")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @field_validator("text")
    @classmethod
    def _require_non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Writing text cannot be empty")
        return value.strip()


class WritingDiffReviewResponse(BaseModel):
    original_text: str
    upgraded_text: str
    target_level: TargetLevel
    diffs: list[WritingDiffItemSchema] = Field(default_factory=list)
    source: str = "backend_fallback"


class SaveWritingDiffMistakeRequest(BaseModel):
    original_segment: str = Field(..., min_length=1, max_length=600)
    upgraded_segment: str = Field(..., min_length=1, max_length=600)
    category: DiffCategory = "grammar"
    explanation_vi: str = Field(..., min_length=1, max_length=600)
    source_title: str = Field(default="AI Writing Diff", max_length=500)
    source_id: str = Field(default="writing_diff", max_length=255)
    prompt_en: str = Field(default="", max_length=2000)
    target_level: TargetLevel = "B2"

    @field_validator(
        "original_segment",
        "upgraded_segment",
        "explanation_vi",
        "source_title",
        "source_id",
        "prompt_en",
    )
    @classmethod
    def _strip_text(cls, value: str) -> str:
        return value.strip()


def _infer_grammar_error_key(original_segment: str, upgraded_segment: str, explanation_vi: str) -> str:
    combined = f"{original_segment} {upgraded_segment} {explanation_vi}".lower()
    if any(k in combined for k in ("tense", "thì", "quá khứ", "did ", "didn't", "went", "yesterday")):
        return "verb_tense"
    if any(k in combined for k in ("số ít", "số nhiều", "chủ ngữ", "agree", "goes", "people is", "is/are")):
        return "subject_verb_agreement"
    if any(k in combined for k in ("mạo từ", "a/an/the", "article")):
        return "articles"
    if any(k in combined for k in ("giới từ", "preposition", "about", "in/on/at")):
        return "prepositions"
    if any(k in combined for k in ("danh động từ", "v-ing", "từ loại", "word form", "không đếm được")):
        return "word_form"
    return "sentence_structure"


@router.post("/diff-review", response_model=ApiResponse[WritingDiffReviewResponse])
async def writing_diff_review_proxy(
    body: WritingDiffReviewRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
) -> ApiResponse[WritingDiffReviewResponse]:
    """Analyze learner writing into Original vs B2/C1 Upgraded diff segments."""
    if not body.text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Writing text cannot be empty",
        )

    ai_payload = await review_writing_diff(
        text=body.text,
        prompt_en=body.prompt_en,
        target_level=body.target_level,
        writing_type=body.writing_type,
        user_id=str(current_user.id),
        authorization_header=request.headers.get("authorization"),
    )

    if ai_payload is not None:
        try:
            validated = WritingDiffReviewResponse.model_validate(ai_payload)
            return ApiResponse(
                success=True,
                message="Writing diff review generated",
                data=validated,
            )
        except Exception:
            pass

    fallback = build_backend_writing_diff_fallback(
        body.text,
        target_level=body.target_level,
    )
    validated_fallback = WritingDiffReviewResponse.model_validate(fallback)
    return ApiResponse(
        success=True,
        message="Writing diff review generated (fallback)",
        data=validated_fallback,
    )


@router.post(
    "/diff-review/save-mistake",
    response_model=ApiResponse[MistakeNotebookEntryResponse],
    status_code=status.HTTP_201_CREATED,
)
async def save_writing_diff_to_mistakes(
    body: SaveWritingDiffMistakeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApiResponse[MistakeNotebookEntryResponse]:
    """Save one highlighted writing diff segment into the user's Mistake Notebook."""
    error_key = (
        _infer_grammar_error_key(
            body.original_segment,
            body.upgraded_segment,
            body.explanation_vi,
        )
        if body.category == "grammar"
        else _DIFF_CATEGORY_ERROR_KEYS.get(body.category, "sentence_structure")
    )
    category_label = _DIFF_CATEGORY_VI_LABELS.get(body.category, body.category)
    stable_digest = hashlib.sha256(
        f"writing_diff|{body.category}|{body.original_segment.lower()}|{body.upgraded_segment.lower()}".encode("utf-8")
    ).hexdigest()[:16]
    question_text = f"Nâng cấp câu ({category_label} • {body.target_level}): \"{body.original_segment}\""

    mistake_payload = MistakeNotebookEntryCreate(
        id=f"wdiff_{stable_digest}",
        source_type="writing_diff",
        source_id=body.source_id or "writing_diff",
        source_title=body.source_title or "AI Writing Diff",
        question=question_text,
        selected_answer=body.original_segment,
        correct_answer=body.upgraded_segment,
        explanation=body.explanation_vi,
        skill="writing",
        metadata={
            "diff_category": body.category,
            "error_key": error_key,
            "target_level": body.target_level,
            "prompt_en": body.prompt_en[:300] if body.prompt_en else "",
        },
    )

    now = datetime.now(UTC)
    existing = await _find_existing_entry(db, current_user.id, mistake_payload)
    if existing:
        _refresh_existing_entry(existing, mistake_payload, now)
        await db.commit()
        await db.refresh(existing)
        return ApiResponse(
            success=True,
            message="Writing diff saved to mistake notebook",
            data=_to_response(existing),
        )

    entry = MistakeNotebookEntry(
        user_id=current_user.id,
        client_id=mistake_payload.id,
        source_type=mistake_payload.source_type,
        source_id=mistake_payload.source_id,
        source_title=mistake_payload.source_title,
        question=mistake_payload.question,
        question_hash=_question_hash(mistake_payload.question),
        selected_answer=mistake_payload.selected_answer,
        correct_answer=mistake_payload.correct_answer,
        explanation=mistake_payload.explanation,
        skill=mistake_payload.skill,
        status="open",
        review_count=0,
        attempt_count=1,
        extra_data=mistake_payload.metadata,
        created_at=now,
        updated_at=now,
        reviewed_at=None,
        last_seen_at=now,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return ApiResponse(
        success=True,
        message="Writing diff saved to mistake notebook",
        data=_to_response(entry),
    )
