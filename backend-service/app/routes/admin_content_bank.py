"""Admin Content Bank lifecycle routes: CRUD, Bulk Import, Preview, QA Gates, Audit, Coverage."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import uuid
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.data.curated_starter_bank import get_curated_starter_items
from app.models.content_bank import ContentBankAuditLog, ContentBankItem
from app.models.user import User
from app.services.content_factory_service import check_license_provenance
from app.services.unified_content_service import (
    BETA_CONTENT_TARGETS,
    CONTENT_TYPES,
    LONG_TERM_CEFR_TARGETS,
    SKILLS,
    append_content_audit_log,
    compute_near_dup_hash,
    detect_content_bank_capabilities,
    token_jaccard_similarity,
)
from app.services.vocabulary_catalog_policy import canonical_topic, is_placeholder_definition
from app.services.vocabulary_staging_service import CEFR_LEVELS, _has_mojibake

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/admin/content-bank",
    tags=["Admin Content Bank"],
    dependencies=[Depends(get_current_admin)],
)

_DATA_DIR = Path(__file__).resolve().parents[1] / "data"
_CONTENT_BANK_DATA_DIR = _DATA_DIR / "content_bank"
_DUPLICATE_REPORT_PATH = _CONTENT_BANK_DATA_DIR / "duplicate_report.json"

_DEFAULT_SKILL_BY_CONTENT_TYPE: dict[str, str] = {
    "vocabulary": "vocabulary",
    "sentence": "vocabulary",
    "grammar": "grammar",
    "speaking": "speaking",
    "listening": "listening",
    "reading": "reading",
    "writing": "writing",
    "dialogue": "speaking",
    "game_question": "game",
}

_NEAR_DUP_JACCARD_THRESHOLD = 0.85


# ── Pydantic Schemas ──────────────────────────────────────────────────────────


class ContentBankItemCreate(BaseModel):
    slug: str | None = Field(default=None, max_length=160)
    content_type: str = Field(..., min_length=1, max_length=40)
    skill: str | None = Field(default=None, max_length=32)
    sub_mode: str | None = Field(default=None, max_length=64)
    cefr_level: str = Field(..., min_length=2, max_length=2)
    topic: str = Field(default="general", max_length=64)
    difficulty: int = Field(default=1, ge=1, le=5)
    title: str = Field(..., min_length=1, max_length=255)
    prompt_en: str = Field(..., min_length=1)
    prompt_vi: str | None = None
    ipa: str | None = Field(default=None, max_length=255)
    payload: dict[str, Any] = Field(default_factory=dict)
    source_attribution: dict[str, Any] | str = Field(default_factory=dict)
    license_provenance: dict[str, Any] | str = Field(default_factory=dict)
    generation_origin: str = Field(default="editorial", max_length=40)


class ContentBankItemUpdate(BaseModel):
    slug: str | None = Field(default=None, max_length=160)
    content_type: str | None = Field(default=None, max_length=40)
    skill: str | None = Field(default=None, max_length=32)
    sub_mode: str | None = Field(default=None, max_length=64)
    cefr_level: str | None = Field(default=None, min_length=2, max_length=2)
    topic: str | None = Field(default=None, max_length=64)
    difficulty: int | None = Field(default=None, ge=1, le=5)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    prompt_en: str | None = Field(default=None, min_length=1)
    prompt_vi: str | None = None
    ipa: str | None = Field(default=None, max_length=255)
    payload: dict[str, Any] | None = None
    source_attribution: dict[str, Any] | str | None = None
    license_provenance: dict[str, Any] | str | None = None
    generation_origin: str | None = Field(default=None, max_length=40)


class ContentBankReviewRequest(BaseModel):
    action: Literal["approve", "reject", "publish", "unpublish"]
    review_notes: str | None = Field(default=None, max_length=2000)
    approve_and_publish: bool = False


class ContentBankBulkImportRequest(BaseModel):
    items: list[dict[str, Any]] = Field(default_factory=list)
    dry_run: bool = True


# ── Helpers ───────────────────────────────────────────────────────────────────


def _slugify(text_value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", str(text_value or "").lower()).strip("-")
    return cleaned[:64] or "item"


def _make_slug(content_type: str, cefr_level: str, title: str, prompt_en: str) -> str:
    digest = hashlib.sha256(f"{content_type}|{cefr_level}|{title}|{prompt_en}".encode()).hexdigest()[:8]
    base = _slugify(title or prompt_en)
    return f"{content_type[:16]}-{cefr_level.lower()}-{base[:64]}-{digest}"[:160]


def _normalize_provenance_dict(value: Any, *, key_name: str) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, str) and value.strip():
        return {key_name: value.strip()}
    return {}


def _normalize_topic(raw_topic: Any) -> str:
    value = str(raw_topic or "general").strip()
    if not value:
        return "general"
    return canonical_topic(value)[:64]


def _validate_content_text(
    *,
    title: str,
    prompt_en: str,
    prompt_vi: str | None,
    ipa: str | None,
    payload: Mapping[str, Any],
    source_attribution: Mapping[str, Any],
    license_provenance: Mapping[str, Any],
) -> list[str]:
    errors: list[str] = []
    if not title.strip() or is_placeholder_definition(title):
        errors.append("title must be a non-empty, non-placeholder string")
    if not prompt_en.strip() or is_placeholder_definition(prompt_en):
        errors.append("prompt_en must be a non-empty, non-placeholder string")
    if _has_mojibake(
        {
            "title": title,
            "prompt_en": prompt_en,
            "prompt_vi": prompt_vi,
            "ipa": ipa,
            "payload": payload,
            "source_attribution": source_attribution,
            "license_provenance": license_provenance,
        }
    ):
        errors.append("UTF-8 mojibake detected in content fields")
    return errors


def _reject_if_unsafe_license(
    source_attribution: Mapping[str, Any],
    license_provenance: Mapping[str, Any],
) -> None:
    if not license_provenance and not source_attribution:
        return
    if license_provenance:
        ok, err = check_license_provenance(
            {
                "source_attribution": source_attribution or {"primary_source": "Admin Draft"},
                "license_provenance": license_provenance,
            }
        )
        if not ok and err and (
            "copyright" in err.lower()
            or "redistribution" in err.lower()
            or "placeholder" in err.lower()
        ):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=err)


def _serialize_item(item: ContentBankItem) -> dict[str, Any]:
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
        "generation_origin": item.generation_origin,
        "qa_status": item.qa_status,
        "publication_status": item.publication_status,
        "near_dup_hash": item.near_dup_hash,
        "reviewer_id": str(item.reviewer_id) if item.reviewer_id else None,
        "review_notes": item.review_notes,
        "reviewed_at": item.reviewed_at.isoformat() if item.reviewed_at else None,
        "published_at": item.published_at.isoformat() if item.published_at else None,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


def _provenance_is_valid(item: ContentBankItem | Mapping[str, Any]) -> tuple[bool, str | None]:
    if isinstance(item, Mapping):
        src = item.get("source_attribution") or {}
        lic = item.get("license_provenance") or {}
    else:
        src = item.source_attribution or {}
        lic = item.license_provenance or {}
    return check_license_provenance({"source_attribution": src, "license_provenance": lic})


def _build_learner_preview(item: ContentBankItem) -> dict[str, Any]:
    payload = dict(item.payload or {})
    prov_ok, prov_error = _provenance_is_valid(item)
    return {
        "id": str(item.id),
        "slug": item.slug,
        "content_type": item.content_type,
        "skill": item.skill,
        "sub_mode": item.sub_mode,
        "cefr_level": item.cefr_level,
        "topic": item.topic,
        "difficulty": item.difficulty,
        "qa_status": item.qa_status,
        "publication_status": item.publication_status,
        "learner_visible": item.qa_status == "VERIFIED" and item.publication_status == "PUBLISHED",
        "learner_card": {
            "title": item.title,
            "prompt_en": item.prompt_en,
            "prompt_vi": item.prompt_vi,
            "ipa": item.ipa,
            "options": payload.get("options"),
            "correct_answer": payload.get("correct_answer"),
            "explanation_vi": payload.get("explanation_vi") or item.prompt_vi,
            "examples": payload.get("examples") or payload.get("examples_en"),
            "sample_response": payload.get("sample_response"),
            "alternative_expressions": payload.get("alternative_expressions"),
            "focus_criteria": payload.get("focus_criteria"),
            "passage": payload.get("passage"),
            "transcript": payload.get("transcript"),
            "dialogue_turns": payload.get("dialogue_turns") or payload.get("turns"),
            "checklist": payload.get("checklist"),
            "payload": payload,
        },
        "provenance": {
            "source_attribution": dict(item.source_attribution or {}),
            "license_provenance": dict(item.license_provenance or {}),
            "provenance_complete": prov_ok,
            "provenance_error": prov_error,
        },
    }


def _coerce_import_record(raw: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize ContentBankItem, multi-skill staging, or vocab staging dict."""
    if "content_type" in raw and "prompt_en" in raw:
        content_type = str(raw.get("content_type") or "").strip().lower()
        cefr = str(raw.get("cefr_level") or "").strip().upper()
        skill = str(raw.get("skill") or _DEFAULT_SKILL_BY_CONTENT_TYPE.get(content_type, "")).strip().lower()
        title = str(raw.get("title") or "").strip()
        prompt_en = str(raw.get("prompt_en") or "").strip()
        prompt_vi = str(raw.get("prompt_vi")).strip() if raw.get("prompt_vi") is not None else None
        topic = _normalize_topic(raw.get("topic") or (raw.get("topic_tags") or ["general"])[0])
        payload = dict(raw.get("payload") or {})
        slug = str(raw.get("slug") or "").strip() or _make_slug(content_type, cefr, title, prompt_en)
    elif "word" in raw and "definition" in raw:
        content_type = "vocabulary"
        skill = "vocabulary"
        cefr = str(raw.get("cefr_level") or "").strip().upper()
        title = str(raw.get("word") or "").strip()
        prompt_en = str(raw.get("definition") or "").strip()
        prompt_vi = str(raw.get("vietnamese_meaning") or "").strip() or None
        raw_topics = raw.get("topic_tags") or ["general"]
        topic = _normalize_topic(raw_topics[0] if isinstance(raw_topics, Sequence) and not isinstance(raw_topics, str) and raw_topics else "general")
        payload = {
            "word": title,
            "lemma": raw.get("lemma") or title.lower(),
            "part_of_speech": raw.get("part_of_speech"),
            "definition": prompt_en,
            "vietnamese_meaning": prompt_vi,
            "examples_en": raw.get("examples_en") or [],
            "examples_vi": raw.get("examples_vi") or [],
            "collocations": raw.get("collocations") or [],
            "common_mistakes": raw.get("common_mistakes") or [],
            "senses": raw.get("senses") or [],
            "memory_tip": raw.get("memory_tip"),
        }
        slug = str(raw.get("slug") or "").strip() or _make_slug(content_type, cefr, title, prompt_en)
    else:
        skill_raw = str(raw.get("skill") or raw.get("content_type") or "").strip().lower()
        content_type = str(raw.get("content_type") or skill_raw or "").strip().lower()
        skill = str(raw.get("skill") or _DEFAULT_SKILL_BY_CONTENT_TYPE.get(content_type, "")).strip().lower()
        cefr = str(raw.get("cefr_level") or "").strip().upper()
        title = str(raw.get("title") or "").strip()
        prompt_en = str(raw.get("prompt_en") or raw.get("prompt") or "").strip()
        prompt_vi = str(raw.get("prompt_vi") or raw.get("explanation_vi") or "").strip() or None
        raw_topics = raw.get("topic_tags") or [raw.get("topic") or "general"]
        topic = _normalize_topic(raw_topics[0] if isinstance(raw_topics, Sequence) and not isinstance(raw_topics, str) and raw_topics else "general")
        payload = dict(raw.get("payload") or {})
        for extra_key in (
            "options",
            "correct_answer",
            "explanation_vi",
            "memory_tip",
            "passage",
            "audio_transcript",
            "target_structure",
            "focus_sound",
            "sample_response",
        ):
            if extra_key in raw and extra_key not in payload:
                payload[extra_key] = raw[extra_key]
        slug = str(raw.get("slug") or raw.get("id") or "").strip() or _make_slug(content_type, cefr, title, prompt_en)

    return {
        "slug": slug[:160],
        "content_type": content_type,
        "skill": skill,
        "sub_mode": str(raw.get("sub_mode")).strip() if raw.get("sub_mode") else None,
        "cefr_level": cefr,
        "topic": topic,
        "difficulty": int(raw.get("difficulty") or 1),
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": str(raw.get("ipa")).strip() if raw.get("ipa") else None,
        "payload": payload,
        "source_attribution": _normalize_provenance_dict(raw.get("source_attribution"), key_name="primary_source"),
        "license_provenance": _normalize_provenance_dict(raw.get("license_provenance"), key_name="license"),
        "generation_origin": str(raw.get("generation_origin") or "staged_import").strip()[:40],
    }


def _extract_staging_records_from_file(path: Path, default_type: str | None = None) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []

    if isinstance(raw, list):
        records = [r for r in raw if isinstance(r, Mapping)]
    elif isinstance(raw, Mapping):
        candidate_list = raw.get("records") if isinstance(raw.get("records"), list) else raw.get("items")
        records = [r for r in (candidate_list or []) if isinstance(r, Mapping)]
    else:
        return []

    out: list[dict[str, Any]] = []
    for rec in records:
        coerced = _coerce_import_record(rec)
        if not coerced["content_type"] and default_type:
            coerced["content_type"] = default_type
        if not coerced["skill"] and coerced["content_type"]:
            coerced["skill"] = _DEFAULT_SKILL_BY_CONTENT_TYPE.get(coerced["content_type"], "vocabulary")
        out.append(coerced)
    return out


def _allocate_beta_targets_by_cefr(content_type: str) -> dict[str, int]:
    """Distribute BETA_CONTENT_TARGETS[content_type] across A1..C2 proportionally."""
    total_beta = int(BETA_CONTENT_TARGETS.get(content_type, 0))
    if total_beta <= 0:
        return {lvl: 0 for lvl in CEFR_LEVELS}

    weights = {lvl: max(1, int(LONG_TERM_CEFR_TARGETS[lvl].get(content_type, 1))) for lvl in CEFR_LEVELS}
    weight_sum = sum(weights.values())
    raw_alloc = {lvl: (total_beta * weights[lvl]) / weight_sum for lvl in CEFR_LEVELS}
    floors = {lvl: int(raw_alloc[lvl]) for lvl in CEFR_LEVELS}
    remainder = total_beta - sum(floors.values())
    ranked = sorted(CEFR_LEVELS, key=lambda lvl: raw_alloc[lvl] - floors[lvl], reverse=True)
    for lvl in ranked[:remainder]:
        floors[lvl] += 1
    return floors


def _empty_coverage_cell(beta_target: int = 0, long_term_target: int = 0) -> dict[str, int]:
    return {
        "staged_draft": 0,
        "validated": 0,
        "source_confirmed": 0,
        "human_reviewed": 0,
        "verified": 0,
        "published_learner_accessible": 0,
        "beta_target": beta_target,
        "beta_gap": beta_target,
        "long_term_target": long_term_target,
    }


_DISK_STAGING_CACHE: dict[tuple[tuple[str, int, int], ...], tuple[list[dict[str, Any]], list[str]]] = {}


def _load_disk_staging_items() -> tuple[list[dict[str, Any]], list[str]]:
    """Safely load staged JSON items from `content_bank/*_staging.json`, `cefr_vocab_staging.json`, `cefr_multiskill_staging.json`."""
    candidate_files: list[tuple[Path, str | None]] = []
    if _CONTENT_BANK_DATA_DIR.exists():
        for path in sorted(_CONTENT_BANK_DATA_DIR.glob("*_staging.json")):
            inferred_type = path.stem.replace("_staging", "").lower()
            candidate_files.append((path, inferred_type if inferred_type in CONTENT_TYPES else None))

    vocab_staging = _DATA_DIR / "cefr_vocab_staging.json"
    if vocab_staging.exists():
        candidate_files.append((vocab_staging, "vocabulary"))

    multiskill_staging = _DATA_DIR / "cefr_multiskill_staging.json"
    if multiskill_staging.exists():
        candidate_files.append((multiskill_staging, None))

    cache_key: list[tuple[str, int, int]] = []
    for path, _ in candidate_files:
        try:
            st = path.stat()
            cache_key.append((str(path), st.st_mtime_ns, st.st_size))
        except OSError:
            pass
    key_tuple = tuple(cache_key)
    if key_tuple and key_tuple in _DISK_STAGING_CACHE:
        cached_items, cached_sources = _DISK_STAGING_CACHE[key_tuple]
        return cached_items, list(cached_sources)

    collected: list[dict[str, Any]] = []
    sources_loaded: list[str] = []
    seen_slugs: set[tuple[str, str, str]] = set()
    seen_prompts: set[tuple[str, str, str]] = set()

    for path, default_type in candidate_files:
        records = _extract_staging_records_from_file(path, default_type=default_type)
        if not records:
            continue
        sources_loaded.append(str(path.relative_to(_DATA_DIR)).replace("\\", "/"))
        for rec in records:
            ctype = rec["content_type"]
            cefr = rec["cefr_level"]
            if ctype not in CONTENT_TYPES or cefr not in CEFR_LEVELS:
                continue
            dedup_slug = (ctype, cefr, rec["slug"].casefold())
            dedup_prompt = (ctype, cefr, rec["prompt_en"].strip().casefold())
            if dedup_slug in seen_slugs or dedup_prompt in seen_prompts:
                continue
            seen_slugs.add(dedup_slug)
            seen_prompts.add(dedup_prompt)
            collected.append(rec)

    if key_tuple:
        _DISK_STAGING_CACHE.clear()
        _DISK_STAGING_CACHE[key_tuple] = (collected, list(sources_loaded))
    return collected, sources_loaded


def _read_duplicate_report_file() -> tuple[list[dict[str, Any]], bool]:
    if not _DUPLICATE_REPORT_PATH.exists():
        return [], False
    try:
        raw = json.loads(_DUPLICATE_REPORT_PATH.read_text(encoding="utf-8"))
    except Exception:
        return [], True

    if isinstance(raw, list):
        return [dict(item) for item in raw if isinstance(item, Mapping)], True
    if isinstance(raw, Mapping):
        entries: list[dict[str, Any]] = []
        for bucket in ("duplicates", "near_duplicates", "collisions", "entries", "records"):
            vals = raw.get(bucket)
            if isinstance(vals, list):
                for val in vals:
                    if isinstance(val, Mapping):
                        item = dict(val)
                        item.setdefault("category", bucket)
                        entries.append(item)
        return entries, True
    return [], True


# ── Routes ────────────────────────────────────────────────────────────────────


@router.get("/items")
async def list_content_bank_items(
    search: str | None = Query(default=None),
    content_type: str | None = Query(default=None),
    skill: str | None = Query(default=None),
    cefr_level: str | None = Query(default=None),
    topic: str | None = Query(default=None),
    source: str | None = Query(default=None),
    qa_status: str | None = Query(default=None),
    publication_status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """List and filter ContentBankItem rows cleanly across all CEFR levels and statuses."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_content_bank_table:
        return {
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
            "has_more": False,
            "db_content_bank_migrated": False,
        }

    stmt = select(ContentBankItem).order_by(ContentBankItem.updated_at.desc(), ContentBankItem.slug)
    if content_type and content_type.strip():
        stmt = stmt.where(ContentBankItem.content_type == content_type.strip().lower())
    if skill and skill.strip():
        stmt = stmt.where(ContentBankItem.skill == skill.strip().lower())
    if cefr_level and cefr_level.strip():
        stmt = stmt.where(ContentBankItem.cefr_level == cefr_level.strip().upper())
    if topic and topic.strip():
        stmt = stmt.where(ContentBankItem.topic == _normalize_topic(topic))
    if qa_status and qa_status.strip():
        stmt = stmt.where(ContentBankItem.qa_status == qa_status.strip().upper())
    if publication_status and publication_status.strip():
        stmt = stmt.where(ContentBankItem.publication_status == publication_status.strip().upper())

    rows = list((await db.execute(stmt)).scalars().all())
    search_term = search.strip().casefold() if search and search.strip() else None
    source_term = source.strip().casefold() if source and source.strip() else None

    matched: list[dict[str, Any]] = []
    for row in rows:
        if search_term:
            haystack = " ".join(
                [
                    row.slug or "",
                    row.title or "",
                    row.prompt_en or "",
                    row.prompt_vi or "",
                    row.topic or "",
                ]
            ).casefold()
            if search_term not in haystack:
                continue
        if source_term:
            src_haystack = " ".join(
                [
                    row.generation_origin or "",
                    json.dumps(row.source_attribution or {}, ensure_ascii=False),
                    json.dumps(row.license_provenance or {}, ensure_ascii=False),
                ]
            ).casefold()
            if source_term not in src_haystack:
                continue
        matched.append(_serialize_item(row))

    page = matched[offset : offset + limit]
    return {
        "items": page,
        "total": len(matched),
        "limit": limit,
        "offset": offset,
        "has_more": (offset + len(page)) < len(matched),
        "db_content_bank_migrated": True,
    }


@router.post("/items", status_code=status.HTTP_201_CREATED)
async def create_content_bank_item(
    payload: ContentBankItemCreate,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Create a validated ContentBankItem strictly in NEEDS_REVIEW / DRAFT state."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_content_bank_table:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Content bank tables not migrated yet (run alembic upgrade head).",
        )

    content_type = payload.content_type.strip().lower()
    if content_type not in CONTENT_TYPES:
        raise HTTPException(status_code=422, detail=f"Unsupported content_type '{payload.content_type}'")

    skill = (payload.skill or _DEFAULT_SKILL_BY_CONTENT_TYPE.get(content_type, "")).strip().lower()
    if skill not in SKILLS:
        raise HTTPException(status_code=422, detail=f"Unsupported skill '{payload.skill}'")

    cefr_level = payload.cefr_level.strip().upper()
    if cefr_level not in CEFR_LEVELS:
        raise HTTPException(status_code=422, detail=f"Unsupported cefr_level '{payload.cefr_level}'")

    src_attr = _normalize_provenance_dict(payload.source_attribution, key_name="primary_source")
    lic_prov = _normalize_provenance_dict(payload.license_provenance, key_name="license")
    _reject_if_unsafe_license(src_attr, lic_prov)

    text_errors = _validate_content_text(
        title=payload.title,
        prompt_en=payload.prompt_en,
        prompt_vi=payload.prompt_vi,
        ipa=payload.ipa,
        payload=payload.payload,
        source_attribution=src_attr,
        license_provenance=lic_prov,
    )
    if text_errors:
        raise HTTPException(status_code=422, detail="; ".join(text_errors))

    slug = (
        payload.slug.strip()
        if payload.slug and payload.slug.strip()
        else _make_slug(content_type, cefr_level, payload.title, payload.prompt_en)
    )
    existing = (
        await db.execute(select(ContentBankItem).where(ContentBankItem.slug == slug))
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=409, detail=f"Content item with slug '{slug}' already exists")

    near_dup_hash = compute_near_dup_hash(
        payload.prompt_en,
        content_type=content_type,
        sub_mode=payload.sub_mode,
    )

    item = ContentBankItem(
        slug=slug,
        content_type=content_type,
        skill=skill,
        sub_mode=payload.sub_mode.strip() if payload.sub_mode else None,
        cefr_level=cefr_level,
        topic=_normalize_topic(payload.topic),
        difficulty=payload.difficulty,
        title=payload.title.strip(),
        prompt_en=payload.prompt_en.strip(),
        prompt_vi=payload.prompt_vi.strip() if payload.prompt_vi else None,
        ipa=payload.ipa.strip() if payload.ipa else None,
        payload=dict(payload.payload or {}),
        source_attribution=src_attr,
        license_provenance=lic_prov,
        generation_origin=payload.generation_origin.strip() or "editorial",
        qa_status="NEEDS_REVIEW",
        publication_status="DRAFT",
        near_dup_hash=near_dup_hash,
    )
    db.add(item)
    await db.flush()

    await append_content_audit_log(
        db,
        content_item_id=item.id,
        actor_id=admin_user.id,
        action="create",
        previous_status=None,
        new_status="NEEDS_REVIEW/DRAFT",
        details={
            "slug": item.slug,
            "content_type": item.content_type,
            "cefr_level": item.cefr_level,
        },
    )
    await db.commit()
    await db.refresh(item)
    return _serialize_item(item)


@router.put("/items/{item_id}")
async def update_content_bank_item(
    item_id: uuid.UUID,
    payload: ContentBankItemUpdate,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Edit a ContentBankItem; resets verified/published items back to NEEDS_REVIEW/DRAFT on content edit."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_content_bank_table:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Content bank tables not migrated yet (run alembic upgrade head).",
        )

    item = (
        await db.execute(select(ContentBankItem).where(ContentBankItem.id == item_id))
    ).scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="Content bank item not found")

    prev_status = f"{item.qa_status}/{item.publication_status}"
    changed_fields: list[str] = []

    if payload.content_type is not None:
        ctype = payload.content_type.strip().lower()
        if ctype not in CONTENT_TYPES:
            raise HTTPException(status_code=422, detail=f"Unsupported content_type '{payload.content_type}'")
        item.content_type = ctype
        changed_fields.append("content_type")
    if payload.skill is not None:
        sk = payload.skill.strip().lower()
        if sk not in SKILLS:
            raise HTTPException(status_code=422, detail=f"Unsupported skill '{payload.skill}'")
        item.skill = sk
        changed_fields.append("skill")
    if payload.sub_mode is not None:
        item.sub_mode = payload.sub_mode.strip() or None
        changed_fields.append("sub_mode")
    if payload.cefr_level is not None:
        lvl = payload.cefr_level.strip().upper()
        if lvl not in CEFR_LEVELS:
            raise HTTPException(status_code=422, detail=f"Unsupported cefr_level '{payload.cefr_level}'")
        item.cefr_level = lvl
        changed_fields.append("cefr_level")
    if payload.topic is not None:
        item.topic = _normalize_topic(payload.topic)
        changed_fields.append("topic")
    if payload.difficulty is not None:
        item.difficulty = payload.difficulty
        changed_fields.append("difficulty")
    if payload.title is not None:
        item.title = payload.title.strip()
        changed_fields.append("title")
    if payload.prompt_en is not None:
        item.prompt_en = payload.prompt_en.strip()
        changed_fields.append("prompt_en")
    if payload.prompt_vi is not None:
        item.prompt_vi = payload.prompt_vi.strip() or None
        changed_fields.append("prompt_vi")
    if payload.ipa is not None:
        item.ipa = payload.ipa.strip() or None
        changed_fields.append("ipa")
    if payload.payload is not None:
        item.payload = dict(payload.payload)
        changed_fields.append("payload")
    if payload.source_attribution is not None:
        item.source_attribution = _normalize_provenance_dict(payload.source_attribution, key_name="primary_source")
        changed_fields.append("source_attribution")
    if payload.license_provenance is not None:
        item.license_provenance = _normalize_provenance_dict(payload.license_provenance, key_name="license")
        changed_fields.append("license_provenance")
    if payload.generation_origin is not None:
        item.generation_origin = payload.generation_origin.strip() or item.generation_origin
        changed_fields.append("generation_origin")
    if payload.slug is not None and payload.slug.strip() and payload.slug.strip() != item.slug:
        new_slug = payload.slug.strip()
        conflict = (
            await db.execute(select(ContentBankItem).where(ContentBankItem.slug == new_slug))
        ).scalar_one_or_none()
        if conflict is not None:
            raise HTTPException(status_code=409, detail=f"Slug '{new_slug}' is already in use")
        item.slug = new_slug
        changed_fields.append("slug")

    _reject_if_unsafe_license(item.source_attribution or {}, item.license_provenance or {})
    text_errors = _validate_content_text(
        title=item.title,
        prompt_en=item.prompt_en,
        prompt_vi=item.prompt_vi,
        ipa=item.ipa,
        payload=item.payload or {},
        source_attribution=item.source_attribution or {},
        license_provenance=item.license_provenance or {},
    )
    if text_errors:
        raise HTTPException(status_code=422, detail="; ".join(text_errors))

    item.near_dup_hash = compute_near_dup_hash(
        item.prompt_en,
        content_type=item.content_type,
        sub_mode=item.sub_mode,
    )
    if item.publication_status == "PUBLISHED" or item.qa_status in {"VERIFIED", "REJECTED"}:
        item.qa_status = "NEEDS_REVIEW"
        item.publication_status = "DRAFT"
        item.published_at = None

    new_status = f"{item.qa_status}/{item.publication_status}"
    await append_content_audit_log(
        db,
        content_item_id=item.id,
        actor_id=admin_user.id,
        action="update",
        previous_status=prev_status,
        new_status=new_status,
        details={"changed_fields": changed_fields, "slug": item.slug},
    )
    await db.commit()
    await db.refresh(item)
    return _serialize_item(item)


@router.post("/bulk-import")
async def bulk_import_content_bank(
    request: Request,
    dry_run: bool = Query(default=True),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Validate, deduplicate (exact + near-dup), and optionally import staged items into NEEDS_REVIEW/DRAFT."""
    caps = await detect_content_bank_capabilities(db)
    effective_dry_run = dry_run
    raw_items: list[Any] = []

    content_type_header = (request.headers.get("content-type") or "").lower()
    if "multipart/form-data" in content_type_header:
        form = await request.form()
        if "dry_run" in form:
            effective_dry_run = str(form["dry_run"]).strip().lower() not in {"false", "0", "no"}
        upload = form.get("file")
        if upload is None or not hasattr(upload, "read"):
            raise HTTPException(status_code=422, detail="Multipart bulk-import requires 'file'")
        raw_bytes = await upload.read()
        try:
            parsed = json.loads(raw_bytes.decode("utf-8"))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid JSON upload: {exc}") from exc
        if isinstance(parsed, list):
            raw_items = parsed
        elif isinstance(parsed, Mapping):
            raw_items = list(parsed.get("items") or parsed.get("records") or [])
        else:
            raise HTTPException(status_code=422, detail="Uploaded JSON must be an array or {items: [...]}")
    else:
        try:
            body = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid JSON request body: {exc}") from exc
        if isinstance(body, list):
            raw_items = body
        elif isinstance(body, Mapping):
            if "dry_run" in body:
                effective_dry_run = bool(body["dry_run"])
            raw_items = list(body.get("items") or body.get("records") or [])
        else:
            raise HTTPException(status_code=422, detail="Request body must be a JSON array or {items: [...], dry_run}")

    if not effective_dry_run and not caps.has_content_bank_table:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Content bank tables not migrated yet (run alembic upgrade head).",
        )

    existing_slugs: set[str] = set()
    existing_prompts: dict[tuple[str, str], str] = {}
    existing_hashes: dict[str, str] = {}
    existing_by_type: dict[str, list[tuple[str, str]]] = defaultdict(list)

    if caps.has_content_bank_table:
        db_rows = (
            await db.execute(
                select(
                    ContentBankItem.slug,
                    ContentBankItem.content_type,
                    ContentBankItem.prompt_en,
                    ContentBankItem.near_dup_hash,
                )
            )
        ).all()
        for row_slug, row_ctype, row_prompt, row_hash in db_rows:
            existing_slugs.add(row_slug)
            existing_prompts[(row_ctype, row_prompt.strip().casefold())] = row_slug
            existing_hashes[row_hash] = row_slug
            existing_by_type[row_ctype].append((row_slug, row_prompt))

    valid_items: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    near_duplicates: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for idx, raw_entry in enumerate(raw_items):
        if not isinstance(raw_entry, Mapping):
            errors.append({"index": idx, "slug": None, "error": "Item must be a JSON object"})
            continue

        item = _coerce_import_record(raw_entry)
        slug = item["slug"]
        ctype = item["content_type"]
        skill = item["skill"]
        cefr = item["cefr_level"]

        row_errors: list[str] = []
        if ctype not in CONTENT_TYPES:
            row_errors.append(f"Unsupported content_type '{ctype}'")
        if skill not in SKILLS:
            row_errors.append(f"Unsupported skill '{skill}'")
        if cefr not in CEFR_LEVELS:
            row_errors.append(f"Unsupported cefr_level '{cefr}'")
        row_errors.extend(
            _validate_content_text(
                title=item["title"],
                prompt_en=item["prompt_en"],
                prompt_vi=item["prompt_vi"],
                ipa=item["ipa"],
                payload=item["payload"],
                source_attribution=item["source_attribution"],
                license_provenance=item["license_provenance"],
            )
        )
        prov_ok, prov_err = check_license_provenance(
            {
                "source_attribution": item["source_attribution"],
                "license_provenance": item["license_provenance"],
            }
        )
        if not prov_ok:
            row_errors.append(prov_err or "Invalid source_attribution or license_provenance")

        if row_errors:
            errors.append({"index": idx, "slug": slug, "error": "; ".join(row_errors)})
            continue

        norm_prompt_key = (ctype, item["prompt_en"].strip().casefold())
        if slug in existing_slugs:
            duplicates.append(
                {
                    "index": idx,
                    "slug": slug,
                    "matched_slug": slug,
                    "reason": "duplicate_slug",
                }
            )
            continue
        if norm_prompt_key in existing_prompts:
            duplicates.append(
                {
                    "index": idx,
                    "slug": slug,
                    "matched_slug": existing_prompts[norm_prompt_key],
                    "reason": "duplicate_prompt",
                }
            )
            continue

        near_hash = compute_near_dup_hash(
            item["prompt_en"],
            content_type=ctype,
            sub_mode=item["sub_mode"],
        )
        if near_hash in existing_hashes:
            near_duplicates.append(
                {
                    "index": idx,
                    "slug": slug,
                    "matched_slug": existing_hashes[near_hash],
                    "similarity": 1.0,
                    "reason": "near_dup_hash_match",
                }
            )
            continue

        best_sim = 0.0
        best_slug = None
        for cand_slug, cand_prompt in existing_by_type.get(ctype, []):
            sim = token_jaccard_similarity(item["prompt_en"], cand_prompt)
            if sim >= _NEAR_DUP_JACCARD_THRESHOLD and sim > best_sim:
                best_sim = sim
                best_slug = cand_slug

        if best_slug is not None:
            near_duplicates.append(
                {
                    "index": idx,
                    "slug": slug,
                    "matched_slug": best_slug,
                    "similarity": round(best_sim, 3),
                    "reason": "token_jaccard >= 0.85",
                }
            )
            continue

        item["near_dup_hash"] = near_hash
        valid_items.append(item)
        existing_slugs.add(slug)
        existing_prompts[norm_prompt_key] = slug
        existing_hashes[near_hash] = slug
        existing_by_type[ctype].append((slug, item["prompt_en"]))

    created_count = 0
    if not effective_dry_run and valid_items:
        for item in valid_items:
            db.add(
                ContentBankItem(
                    slug=item["slug"],
                    content_type=item["content_type"],
                    skill=item["skill"],
                    sub_mode=item["sub_mode"],
                    cefr_level=item["cefr_level"],
                    topic=item["topic"],
                    difficulty=item["difficulty"],
                    title=item["title"],
                    prompt_en=item["prompt_en"],
                    prompt_vi=item["prompt_vi"],
                    ipa=item["ipa"],
                    payload=item["payload"],
                    source_attribution=item["source_attribution"],
                    license_provenance=item["license_provenance"],
                    generation_origin=item["generation_origin"],
                    qa_status="NEEDS_REVIEW",
                    publication_status="DRAFT",
                    near_dup_hash=item["near_dup_hash"],
                )
            )
            created_count += 1
        await db.flush()

    summary = {
        "dry_run": effective_dry_run,
        "total_submitted": len(raw_items),
        "valid_count": len(valid_items),
        "created_count": created_count,
        "duplicate_count": len(duplicates),
        "near_duplicate_count": len(near_duplicates),
        "error_count": len(errors),
        "duplicates": duplicates,
        "near_duplicates": near_duplicates,
        "errors": errors,
        "sample_valid_slugs": [v["slug"] for v in valid_items[:20]],
    }

    if caps.has_audit_logs_table:
        await append_content_audit_log(
            db,
            content_item_id=None,
            actor_id=admin_user.id,
            action="import_dry_run" if effective_dry_run else "import",
            previous_status=None,
            new_status="NEEDS_REVIEW/DRAFT" if not effective_dry_run else "DRY_RUN",
            details={
                "total_submitted": summary["total_submitted"],
                "valid_count": summary["valid_count"],
                "created_count": created_count,
                "duplicate_count": summary["duplicate_count"],
                "near_duplicate_count": summary["near_duplicate_count"],
                "error_count": summary["error_count"],
            },
        )
        await db.commit()

    return summary


@router.get("/items/{item_id}/preview")
async def preview_content_bank_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Return learner-facing preview structure for any ContentBankItem."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_content_bank_table:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Content bank tables not migrated yet (run alembic upgrade head).",
        )

    item = (
        await db.execute(select(ContentBankItem).where(ContentBankItem.id == item_id))
    ).scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="Content bank item not found")

    return _build_learner_preview(item)


@router.post("/items/{item_id}/review")
async def review_content_bank_item(
    item_id: uuid.UUID,
    payload: ContentBankReviewRequest,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Enforce strict QA & provenance gates for approve/reject/publish/unpublish transitions."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_content_bank_table:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Content bank tables not migrated yet (run alembic upgrade head).",
        )

    item = (
        await db.execute(select(ContentBankItem).where(ContentBankItem.id == item_id))
    ).scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="Content bank item not found")

    prev_status = f"{item.qa_status}/{item.publication_status}"
    now_utc = datetime.now(UTC)
    action = payload.action

    if action == "approve":
        prov_ok, prov_err = _provenance_is_valid(item)
        if not prov_ok:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot approve item with incomplete provenance: {prov_err}",
            )
        text_errors = _validate_content_text(
            title=item.title,
            prompt_en=item.prompt_en,
            prompt_vi=item.prompt_vi,
            ipa=item.ipa,
            payload=item.payload or {},
            source_attribution=item.source_attribution or {},
            license_provenance=item.license_provenance or {},
        )
        if text_errors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot approve item with validation issues: {'; '.join(text_errors)}",
            )

        item.qa_status = "VERIFIED"
        item.reviewer_id = admin_user.id
        item.reviewed_at = now_utc
        if payload.review_notes is not None:
            item.review_notes = payload.review_notes.strip() or None
        if payload.approve_and_publish:
            item.publication_status = "PUBLISHED"
            item.published_at = now_utc

    elif action == "publish":
        if item.qa_status != "VERIFIED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot publish item unless qa_status == 'VERIFIED' (current: '{item.qa_status}')",
            )
        prov_ok, prov_err = _provenance_is_valid(item)
        if not prov_ok:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot publish item with incomplete provenance: {prov_err}",
            )
        item.publication_status = "PUBLISHED"
        item.published_at = now_utc
        item.reviewer_id = admin_user.id
        if payload.review_notes is not None:
            item.review_notes = payload.review_notes.strip() or None

    elif action == "reject":
        item.qa_status = "REJECTED"
        item.publication_status = "DRAFT"
        item.published_at = None
        item.reviewer_id = admin_user.id
        item.reviewed_at = now_utc
        if payload.review_notes is not None:
            item.review_notes = payload.review_notes.strip() or None

    elif action == "unpublish":
        item.publication_status = "DRAFT"
        item.published_at = None
        item.reviewer_id = admin_user.id
        if payload.review_notes is not None:
            item.review_notes = payload.review_notes.strip() or None

    new_status = f"{item.qa_status}/{item.publication_status}"
    audit_action = "approve_and_publish" if (action == "approve" and payload.approve_and_publish) else action
    await append_content_audit_log(
        db,
        content_item_id=item.id,
        actor_id=admin_user.id,
        action=audit_action,
        previous_status=prev_status,
        new_status=new_status,
        details={
            "slug": item.slug,
            "review_notes": payload.review_notes,
        },
    )
    await db.commit()
    await db.refresh(item)
    return _serialize_item(item)


@router.get("/audit-history")
async def list_content_bank_audit_history(
    content_item_id: uuid.UUID | None = Query(default=None),
    action: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """List paginated ContentBankAuditLog entries."""
    caps = await detect_content_bank_capabilities(db)
    if not caps.has_audit_logs_table:
        return {
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
            "has_more": False,
            "db_content_bank_migrated": False,
        }

    stmt = select(ContentBankAuditLog).order_by(ContentBankAuditLog.created_at.desc())
    if content_item_id is not None:
        stmt = stmt.where(ContentBankAuditLog.content_item_id == content_item_id)
    if action and action.strip():
        stmt = stmt.where(ContentBankAuditLog.action == action.strip())

    rows = list((await db.execute(stmt)).scalars().all())
    page = rows[offset : offset + limit]

    slug_by_id: dict[uuid.UUID, str] = {}
    if caps.has_content_bank_table and page:
        item_ids = [r.content_item_id for r in page if r.content_item_id is not None]
        if item_ids:
            item_rows = (
                await db.execute(
                    select(ContentBankItem.id, ContentBankItem.slug).where(ContentBankItem.id.in_(item_ids))
                )
            ).all()
            slug_by_id = {iid: islg for iid, islg in item_rows}

    serialized = [
        {
            "id": str(log.id),
            "content_item_id": str(log.content_item_id) if log.content_item_id else None,
            "item_slug": slug_by_id.get(log.content_item_id) if log.content_item_id else None,
            "actor_id": str(log.actor_id) if log.actor_id else None,
            "action": log.action,
            "previous_status": log.previous_status,
            "new_status": log.new_status,
            "details": dict(log.details or {}),
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in page
    ]

    return {
        "items": serialized,
        "total": len(rows),
        "limit": limit,
        "offset": offset,
        "has_more": (offset + len(page)) < len(rows),
        "db_content_bank_migrated": True,
    }


@router.get("/duplicates")
async def get_content_bank_duplicates(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Combine DB near_dup_hash/Jaccard collisions with content_bank/duplicate_report.json if present."""
    caps = await detect_content_bank_capabilities(db)
    db_collisions: list[dict[str, Any]] = []

    if caps.has_content_bank_table:
        rows = list(
            (
                await db.execute(
                    select(ContentBankItem).order_by(ContentBankItem.content_type, ContentBankItem.slug)
                )
            ).scalars().all()
        )
        by_hash: dict[str, list[ContentBankItem]] = defaultdict(list)
        by_type: dict[str, list[ContentBankItem]] = defaultdict(list)
        for row in rows:
            by_hash[row.near_dup_hash].append(row)
            by_type[row.content_type].append(row)

        seen_pairs: set[tuple[str, str]] = set()
        for dup_hash, group in by_hash.items():
            if len(group) > 1:
                for i in range(len(group)):
                    for j in range(i + 1, len(group)):
                        a, b = group[i], group[j]
                        pair_key = tuple(sorted((str(a.id), str(b.id))))
                        seen_pairs.add(pair_key)
                        db_collisions.append(
                            {
                                "reason": "near_dup_hash_collision",
                                "near_dup_hash": dup_hash,
                                "similarity": 1.0,
                                "content_type": a.content_type,
                                "item_a": {"id": str(a.id), "slug": a.slug, "cefr_level": a.cefr_level, "prompt_en": a.prompt_en},
                                "item_b": {"id": str(b.id), "slug": b.slug, "cefr_level": b.cefr_level, "prompt_en": b.prompt_en},
                            }
                        )

        for ctype, group in by_type.items():
            if len(group) > 300:
                continue
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    a, b = group[i], group[j]
                    pair_key = tuple(sorted((str(a.id), str(b.id))))
                    if pair_key in seen_pairs:
                        continue
                    sim = token_jaccard_similarity(a.prompt_en, b.prompt_en)
                    if sim >= _NEAR_DUP_JACCARD_THRESHOLD:
                        seen_pairs.add(pair_key)
                        db_collisions.append(
                            {
                                "reason": "token_jaccard >= 0.85",
                                "near_dup_hash": a.near_dup_hash,
                                "similarity": round(sim, 3),
                                "content_type": ctype,
                                "item_a": {"id": str(a.id), "slug": a.slug, "cefr_level": a.cefr_level, "prompt_en": a.prompt_en},
                                "item_b": {"id": str(b.id), "slug": b.slug, "cefr_level": b.cefr_level, "prompt_en": b.prompt_en},
                            }
                        )

    report_entries, report_present = _read_duplicate_report_file()
    return {
        "db_collisions": db_collisions,
        "report_entries": report_entries,
        "total_db_collisions": len(db_collisions),
        "total_report_entries": len(report_entries),
        "report_file_present": report_present,
        "db_content_bank_migrated": caps.has_content_bank_table,
    }


@router.get("/coverage")
async def get_content_bank_coverage(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_admin),
):
    """Honest A1-C2 x Content Type Coverage Matrix strictly separating staged vs verified vs published."""
    caps = await detect_content_bank_capabilities(db)

    beta_by_type_cefr: dict[str, dict[str, int]] = {
        ctype: _allocate_beta_targets_by_cefr(ctype) for ctype in CONTENT_TYPES
    }

    matrix: dict[str, dict[str, dict[str, int]]] = {
        lvl: {
            ctype: _empty_coverage_cell(
                beta_target=beta_by_type_cefr[ctype][lvl],
                long_term_target=int(LONG_TERM_CEFR_TARGETS[lvl].get(ctype, 0)),
            )
            for ctype in CONTENT_TYPES
        }
        for lvl in CEFR_LEVELS
    }

    db_slugs: set[str] = set()
    db_prompts: set[tuple[str, str, str]] = set()
    if caps.has_content_bank_table:
        rows = list((await db.execute(select(ContentBankItem))).scalars().all())
        for row in rows:
            db_slugs.add(row.slug.casefold())
            db_prompts.add((row.content_type, row.cefr_level, row.prompt_en.strip().casefold()))
            if row.cefr_level not in matrix or row.content_type not in matrix[row.cefr_level]:
                continue
            cell = matrix[row.cefr_level][row.content_type]

            if row.publication_status == "DRAFT":
                cell["staged_draft"] += 1

            text_ok = not _validate_content_text(
                title=row.title,
                prompt_en=row.prompt_en,
                prompt_vi=row.prompt_vi,
                ipa=row.ipa,
                payload=row.payload or {},
                source_attribution=row.source_attribution or {},
                license_provenance=row.license_provenance or {},
            )
            if text_ok:
                cell["validated"] += 1

            prov_ok, _ = _provenance_is_valid(row)
            if prov_ok:
                cell["source_confirmed"] += 1

            if row.reviewed_at is not None or row.reviewer_id is not None or row.qa_status in {"VERIFIED", "REJECTED"}:
                cell["human_reviewed"] += 1

            if row.qa_status == "VERIFIED":
                cell["verified"] += 1

            if row.qa_status == "VERIFIED" and row.publication_status == "PUBLISHED":
                cell["published_learner_accessible"] += 1

    staging_items, staging_sources = _load_disk_staging_items()
    for st in staging_items:
        prompt_key = (st["content_type"], st["cefr_level"], st["prompt_en"].strip().casefold())
        if st["slug"].casefold() in db_slugs or prompt_key in db_prompts:
            # Already present in DB; do not double-count into staged_draft/validated/source_confirmed.
            continue
        cell = matrix[st["cefr_level"]][st["content_type"]]
        cell["staged_draft"] += 1

        text_ok = not _validate_content_text(
            title=st["title"],
            prompt_en=st["prompt_en"],
            prompt_vi=st["prompt_vi"],
            ipa=st["ipa"],
            payload=st["payload"],
            source_attribution=st["source_attribution"],
            license_provenance=st["license_provenance"],
        )
        if text_ok:
            cell["validated"] += 1

        prov_ok, _ = _provenance_is_valid(st)
        if prov_ok:
            cell["source_confirmed"] += 1

    for lvl in CEFR_LEVELS:
        for ctype in CONTENT_TYPES:
            cell = matrix[lvl][ctype]
            cell["beta_gap"] = max(0, cell["beta_target"] - cell["published_learner_accessible"])

    totals_by_content_type: dict[str, dict[str, int]] = {}
    for ctype in CONTENT_TYPES:
        agg = _empty_coverage_cell(
            beta_target=int(BETA_CONTENT_TARGETS.get(ctype, 0)),
            long_term_target=sum(int(LONG_TERM_CEFR_TARGETS[lvl].get(ctype, 0)) for lvl in CEFR_LEVELS),
        )
        for lvl in CEFR_LEVELS:
            for field_name in (
                "staged_draft",
                "validated",
                "source_confirmed",
                "human_reviewed",
                "verified",
                "published_learner_accessible",
            ):
                agg[field_name] += matrix[lvl][ctype][field_name]
        agg["beta_gap"] = max(0, agg["beta_target"] - agg["published_learner_accessible"])
        totals_by_content_type[ctype] = agg

    totals_by_cefr: dict[str, dict[str, int]] = {}
    for lvl in CEFR_LEVELS:
        agg = _empty_coverage_cell(
            beta_target=sum(matrix[lvl][ctype]["beta_target"] for ctype in CONTENT_TYPES),
            long_term_target=sum(matrix[lvl][ctype]["long_term_target"] for ctype in CONTENT_TYPES),
        )
        for ctype in CONTENT_TYPES:
            for field_name in (
                "staged_draft",
                "validated",
                "source_confirmed",
                "human_reviewed",
                "verified",
                "published_learner_accessible",
            ):
                agg[field_name] += matrix[lvl][ctype][field_name]
        agg["beta_gap"] = max(0, agg["beta_target"] - agg["published_learner_accessible"])
        totals_by_cefr[lvl] = agg

    grand_totals = _empty_coverage_cell(
        beta_target=sum(totals_by_content_type[ctype]["beta_target"] for ctype in CONTENT_TYPES),
        long_term_target=sum(totals_by_content_type[ctype]["long_term_target"] for ctype in CONTENT_TYPES),
    )
    for ctype in CONTENT_TYPES:
        for field_name in (
            "staged_draft",
            "validated",
            "source_confirmed",
            "human_reviewed",
            "verified",
            "published_learner_accessible",
        ):
            grand_totals[field_name] += totals_by_content_type[ctype][field_name]
    grand_totals["beta_gap"] = max(0, grand_totals["beta_target"] - grand_totals["published_learner_accessible"])

    return {
        "db_content_bank_migrated": caps.has_content_bank_table,
        "cefr_levels": list(CEFR_LEVELS),
        "content_types": list(CONTENT_TYPES),
        "beta_targets": dict(BETA_CONTENT_TARGETS),
        "long_term_targets": LONG_TERM_CEFR_TARGETS,
        "matrix": matrix,
        "totals_by_content_type": totals_by_content_type,
        "totals_by_cefr": totals_by_cefr,
        "totals": grand_totals,
        "curated_starter_count": len(get_curated_starter_items()),
        "staging_sources_loaded": staging_sources,
    }
