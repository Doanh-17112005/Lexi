"""Multi-type CEFR Content Bank Factory pipeline with near-duplicate rejection and checkpoint/resume.

Supports all 8 beta content types defined in `BETA_CONTENT_TARGETS`:
- `vocabulary`
- `sentence`
- `grammar`
- `speaking`
- `listening`
- `reading`
- `writing`
- `dialogue`
(plus `game_question` from `CONTENT_TYPES`).

Enforces:
- Strict `qa_status="NEEDS_REVIEW"` and `publication_status="DRAFT"` on all staged items
- Redistribution-safe `license_provenance` & non-fabricated `source_attribution`
- Canonical `CANONICAL_TOPICS` and `CEFR_LEVELS` (`A1..C2`) validation
- Zero placeholders and zero UTF-8 mojibake across English & accented Vietnamese
- Automated near-duplicate rejection (`compute_near_dup_hash` + `token_jaccard_similarity >= 0.85`)
- Atomic batch checkpoints & `--resume` support plus quality/duplicate report generation
"""

from __future__ import annotations

import json
import re
import uuid
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from app.core.cefr_vocabulary_data import AUDIT_STATUS_CONFIRMED_SOURCE
from app.data.curated_starter_bank import SPEAKING_MODES
from app.services.content_factory_service import (
    NEAR_DUP_JACCARD_THRESHOLD,
    NearDuplicateIndex,
    check_license_provenance,
)
from app.services.content_publication_policy import PUBLICATION_DRAFT
from app.services.unified_content_service import (
    BETA_CONTENT_TARGETS,
    CONTENT_TYPES,
    SKILLS,
)
from app.services.vocabulary_catalog_policy import canonical_topic, is_placeholder_definition
from app.services.vocabulary_staging_service import (
    CANONICAL_TOPICS,
    CEFR_LEVELS,
    _has_mojibake,
)

GRAMMAR_EXERCISE_TYPES: tuple[str, ...] = (
    "mcq",
    "fill_blank",
    "error_correction",
    "sentence_transform",
)

LISTENING_TYPES: tuple[str, ...] = (
    "sentence",
    "dialogue",
    "story",
    "announcement",
    "interview",
    "dictation",
)

READING_TYPES: tuple[str, ...] = (
    "message",
    "email",
    "story",
    "article",
    "news",
    "academic",
)

WRITING_TYPES: tuple[str, ...] = (
    "sentence_construction",
    "message",
    "email",
    "paragraph",
    "essay",
    "report",
)

DEFAULT_SKILL_BY_CONTENT_TYPE: dict[str, str] = {
    "vocabulary": "vocabulary",
    "sentence": "speaking",
    "grammar": "grammar",
    "speaking": "speaking",
    "listening": "listening",
    "reading": "reading",
    "writing": "writing",
    "dialogue": "speaking",
    "game_question": "game",
}

DIFFICULTY_BY_CEFR: dict[str, int] = {
    "A1": 1,
    "A2": 2,
    "B1": 3,
    "B2": 4,
    "C1": 5,
    "C2": 6,
}

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,158}[a-z0-9]$")
_VI_ACCENT_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)

DEFAULT_BANK_ATTRIBUTION: dict[str, Any] = {
    "primary_source": "LexiLingo Editorial Authoring (Public CEFR Descriptor Alignment)",
    "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
    "editorial_note": "Original LexiLingo authored content aligned with CEFR A1-C2 descriptors; pending Admin QA review.",
}

DEFAULT_BANK_LICENSE: dict[str, Any] = {
    "license": "Original LexiLingo authored educational content",
    "redistribution_safe": True,
    "copyright_status": "Original authoring; no copyrighted textbook or dictionary text copied",
}


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9_-]+", "-", value.strip().lower())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-_")
    return cleaned[:158] or f"item-{uuid.uuid4().hex[:8]}"


def _has_vietnamese_diacritics(text_value: str) -> bool:
    return bool(_VI_ACCENT_RE.search(str(text_value or "")))


def vocab_record_to_content_bank_item(record: Mapping[str, Any]) -> dict[str, Any]:
    """Convert a validated lexical staging record into a `ContentBankItem` staging dict."""
    word = str(record["word"]).strip()
    pos = str(record["part_of_speech"]).strip().lower()
    cefr = str(record["cefr_level"]).strip().upper()
    topics = [canonical_topic(str(t)) for t in (record.get("topic_tags") or ["general"])]
    topic = next((t for t in topics if t in CANONICAL_TOPICS), "general")
    subtopic = topics[0] if topics else topic

    examples_en = list(record.get("examples_en") or [])
    examples_vi = list(record.get("examples_vi") or [])
    paired_examples = [
        {"en": en, "vi": examples_vi[idx] if idx < len(examples_vi) else ""}
        for idx, en in enumerate(examples_en)
    ]

    raw_senses = list(record.get("senses") or [])
    normalized_senses = []
    for s in raw_senses:
        if isinstance(s, Mapping):
            normalized_senses.append(
                {
                    "sense_id": s.get("sense_id"),
                    "pos": pos,
                    "cefr_level": s.get("cefr_level", cefr),
                    "en": s.get("definition", record.get("definition", "")),
                    "vi": s.get("vietnamese_meaning", record.get("vietnamese_meaning", "")),
                    "register": s.get("register", "neutral"),
                }
            )

    slug = _slugify(f"voc-{cefr.lower()}-{word}-{pos}")
    return {
        "slug": slug,
        "content_type": "vocabulary",
        "skill": "vocabulary",
        "sub_mode": "flashcard",
        "cefr_level": cefr,
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR.get(cefr, 1),
        "title": word,
        "prompt_en": str(record["definition"]).strip(),
        "prompt_vi": str(record["vietnamese_meaning"]).strip(),
        "ipa": str(record.get("ipa") or "").strip() or None,
        "payload": {
            "word": word,
            "lemma": str(record.get("lemma") or word).strip().lower(),
            "inflections": list(record.get("inflections") or []),
            "part_of_speech": pos,
            "definition": str(record["definition"]).strip(),
            "vietnamese_meaning": str(record["vietnamese_meaning"]).strip(),
            "senses": normalized_senses,
            "examples": paired_examples,
            "collocations": list(record.get("collocations") or []),
            "common_mistakes": list(record.get("common_mistakes") or []),
            "synonyms": list(record.get("synonyms") or []),
            "antonyms": list(record.get("antonyms") or []),
            "memory_tip": str(record.get("memory_tip") or "").strip(),
            "topic_tags": topics,
            "subtopic": subtopic,
        },
        "source_attribution": dict(record.get("source_attribution") or DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(record.get("license_provenance") or DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def extract_near_dup_text(item: Mapping[str, Any]) -> str:
    """Return canonical primary English text used for near-duplicate comparison."""
    ctype = str(item.get("content_type") or "").strip().lower()
    payload = item.get("payload") if isinstance(item.get("payload"), Mapping) else {}
    if ctype == "vocabulary":
        word = str(payload.get("word") or item.get("title") or "").strip()
        defn = str(payload.get("definition") or item.get("prompt_en") or "").strip()
        return f"{word} {defn}".strip()
    if ctype == "listening":
        return str(payload.get("transcript") or item.get("prompt_en") or "").strip()
    if ctype == "reading":
        return str(payload.get("passage") or item.get("prompt_en") or "").strip()
    if ctype == "dialogue":
        turns = payload.get("turns") or []
        if isinstance(turns, Sequence) and not isinstance(turns, (str, bytes)):
            joined = " ".join(
                str(t.get("en") or "").strip()
                for t in turns
                if isinstance(t, Mapping) and str(t.get("en") or "").strip()
            )
            if joined:
                return joined
    return str(item.get("prompt_en") or "").strip()


def normalize_content_bank_item(candidate: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize a multi-type content bank item while preserving strict DRAFT/NEEDS_REVIEW."""
    raw = dict(candidate)
    ctype = str(raw.get("content_type") or "").strip().lower()
    skill = str(raw.get("skill") or DEFAULT_SKILL_BY_CONTENT_TYPE.get(ctype, "")).strip().lower()
    cefr = str(raw.get("cefr_level") or "").strip().upper()
    raw_topic = str(raw.get("topic") or "general").strip().lower()
    canon_topic = canonical_topic(raw_topic)
    topic = canon_topic if canon_topic in CANONICAL_TOPICS else "general"

    sub_mode_raw = raw.get("sub_mode")
    sub_mode = str(sub_mode_raw).strip().lower() if sub_mode_raw is not None and str(sub_mode_raw).strip() else None

    payload = dict(raw.get("payload") or {}) if isinstance(raw.get("payload"), Mapping) else {}
    if raw_topic and raw_topic != topic and "subtopic" not in payload:
        payload["subtopic"] = raw_topic

    difficulty_raw = raw.get("difficulty")
    try:
        difficulty = int(difficulty_raw) if difficulty_raw is not None else DIFFICULTY_BY_CEFR.get(cefr, 1)
    except (TypeError, ValueError):
        difficulty = DIFFICULTY_BY_CEFR.get(cefr, 1)
    difficulty = max(1, min(difficulty, 6))

    slug = _slugify(str(raw.get("slug") or f"{ctype}-{cefr}-{raw.get('title') or uuid.uuid4().hex[:8]}"))
    title = str(raw.get("title") or "").strip()[:255]
    prompt_en = str(raw.get("prompt_en") or "").strip()
    prompt_vi_raw = raw.get("prompt_vi")
    prompt_vi = str(prompt_vi_raw).strip() if prompt_vi_raw is not None else ""
    ipa_raw = raw.get("ipa")
    ipa = str(ipa_raw).strip()[:255] if ipa_raw is not None and str(ipa_raw).strip() else None

    source_attr = raw.get("source_attribution") or dict(DEFAULT_BANK_ATTRIBUTION)
    license_prov = raw.get("license_provenance") or dict(DEFAULT_BANK_LICENSE)

    return {
        "slug": slug,
        "content_type": ctype,
        "skill": skill,
        "sub_mode": sub_mode,
        "cefr_level": cefr,
        "topic": topic,
        "difficulty": difficulty,
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": payload,
        "source_attribution": source_attr,
        "license_provenance": license_prov,
        "generation_origin": str(raw.get("generation_origin") or "editorial").strip().lower()[:40],
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def _validate_questions_list(
    questions: Any,
    *,
    min_count: int = 1,
    field_name: str = "questions",
) -> list[str]:
    errors: list[str] = []
    if not isinstance(questions, list) or len(questions) < min_count:
        return [f"{field_name} must contain at least {min_count} item(s)"]
    for idx, q in enumerate(questions):
        if not isinstance(q, Mapping):
            errors.append(f"{field_name}[{idx}] must be an object")
            continue
        q_text = str(q.get("question") or "").strip()
        opts = q.get("options")
        ans = q.get("correct_answer")
        exp_vi = str(q.get("explanation_vi") or "").strip()
        if not q_text or is_placeholder_definition(q_text):
            errors.append(f"{field_name}[{idx}] missing question text")
        if not isinstance(opts, list) or len(opts) < 3 or len({str(o).strip() for o in opts}) < 3:
            errors.append(f"{field_name}[{idx}] must have >= 3 distinct options")
        elif ans not in opts:
            errors.append(f"{field_name}[{idx}] correct_answer must be in options")
        if not exp_vi or is_placeholder_definition(exp_vi) or not _has_vietnamese_diacritics(exp_vi):
            errors.append(f"{field_name}[{idx}] requires accented Vietnamese explanation_vi")
    return errors


def validate_content_bank_item(
    record: Mapping[str, Any],
    *,
    allow_verified: bool = False,
) -> tuple[bool, list[str], Optional[dict[str, Any]]]:
    """Validate and normalize a multi-type content bank item."""
    if not isinstance(record, Mapping):
        return False, ["Record must be a mapping"], None

    raw_qa = str(record.get("qa_status") or "NEEDS_REVIEW").strip().upper()
    raw_pub = str(record.get("publication_status") or PUBLICATION_DRAFT).strip().upper()
    if not allow_verified and (raw_qa != "NEEDS_REVIEW" or raw_pub != PUBLICATION_DRAFT):
        return False, ["Staged items must remain qa_status='NEEDS_REVIEW' and publication_status='DRAFT'"], None

    norm = normalize_content_bank_item(record)
    errors: list[str] = []
    ctype = norm["content_type"]
    payload = norm["payload"]

    if not _SLUG_RE.fullmatch(norm["slug"]):
        errors.append(f"Invalid slug '{norm['slug']}'")
    if norm["content_type"] not in CONTENT_TYPES:
        errors.append(f"Unsupported content_type '{norm['content_type']}'")
    if norm["skill"] not in SKILLS:
        errors.append(f"Unsupported skill '{norm['skill']}'")
    if norm["cefr_level"] not in CEFR_LEVELS:
        errors.append(f"Unsupported cefr_level '{norm['cefr_level']}'")
    if norm["topic"] not in CANONICAL_TOPICS:
        errors.append(f"Unsupported canonical topic '{norm['topic']}'")
    if not norm["title"] or is_placeholder_definition(norm["title"]):
        errors.append("Missing or placeholder title")
    if not norm["prompt_en"] or is_placeholder_definition(norm["prompt_en"]):
        errors.append("Missing or placeholder prompt_en")
    if not norm["prompt_vi"] or is_placeholder_definition(norm["prompt_vi"]):
        errors.append("Missing or placeholder prompt_vi")
    elif not _has_vietnamese_diacritics(norm["prompt_vi"]):
        # Genuine Vietnamese ngang-tone headword glosses (e.g. "con chim", "mua", "ho")
        # naturally lack diacritics; verify accented Vietnamese elsewhere in vocab examples/tip.
        if ctype == "vocabulary":
            examples_list = payload.get("examples") or []
            has_vi_context = any(
                _has_vietnamese_diacritics(str(ex.get("vi") or ""))
                for ex in examples_list
                if isinstance(ex, Mapping)
            ) or _has_vietnamese_diacritics(str(payload.get("memory_tip") or ""))
            if not has_vi_context or norm["prompt_vi"].casefold() == norm["prompt_en"].casefold():
                errors.append("prompt_vi must be non-empty accented Vietnamese")
        else:
            errors.append("prompt_vi must be non-empty accented Vietnamese")

    lic_ok, lic_err = check_license_provenance(norm)
    if not lic_ok and lic_err:
        errors.append(lic_err)

    if _has_mojibake(norm):
        errors.append("UTF-8 mojibake detected")

    if ctype == "vocabulary":
        if not norm["ipa"] or not ((norm["ipa"].startswith("/") and norm["ipa"].endswith("/")) or (norm["ipa"].startswith("[") and norm["ipa"].endswith("]"))):
            errors.append("vocabulary requires bracketed IPA")
        for req_k in ("word", "part_of_speech", "definition", "vietnamese_meaning", "senses", "examples", "collocations", "common_mistakes", "memory_tip"):
            if not payload.get(req_k):
                errors.append(f"vocabulary payload missing '{req_k}'")

    elif ctype == "sentence":
        if not norm["ipa"]:
            errors.append("sentence requires ipa focus")
        if not str(payload.get("usage_context") or "").strip():
            errors.append("sentence payload requires usage_context")
        alts = payload.get("alternatives")
        if not isinstance(alts, list) or len(alts) < 2 or any(not str(a).strip() for a in alts):
            errors.append("sentence payload requires >= 2 natural alternatives")

    elif ctype == "grammar":
        ex_type = str(payload.get("exercise_type") or norm["sub_mode"] or "").strip().lower()
        if ex_type not in GRAMMAR_EXERCISE_TYPES:
            errors.append(f"grammar exercise_type must be one of {GRAMMAR_EXERCISE_TYPES}")
        if norm["sub_mode"] != ex_type:
            norm["sub_mode"] = ex_type
        for req_k in ("theory", "form", "usage", "common_mistakes", "correct_answer", "explanation"):
            if not payload.get(req_k):
                errors.append(f"grammar payload missing '{req_k}'")
        if ex_type in {"mcq", "fill_blank", "error_correction"}:
            opts = payload.get("options")
            ans = payload.get("correct_answer")
            if not isinstance(opts, list) or len(opts) < 3 or ans not in opts:
                errors.append(f"grammar {ex_type} requires options containing correct_answer")
        exp = payload.get("explanation")
        if not isinstance(exp, Mapping):
            errors.append("grammar payload.explanation must be an object")
        else:
            for exp_req in ("correct_answer", "vietnamese_meaning", "why_correct", "grammar_rule", "bilingual_examples", "usage_context", "memory_tip"):
                if not exp.get(exp_req):
                    errors.append(f"grammar explanation missing '{exp_req}'")

    elif ctype == "speaking":
        mode = str(payload.get("mode") or norm["sub_mode"] or "").strip().lower()
        if mode not in SPEAKING_MODES:
            errors.append(f"speaking sub_mode must be one of {SPEAKING_MODES}")
        norm["sub_mode"] = mode
        if not norm["ipa"]:
            errors.append("speaking item requires ipa")
        if not str(payload.get("sample_response") or "").strip():
            errors.append("speaking payload requires sample_response")
        alts = payload.get("alternative_expressions")
        if not isinstance(alts, list) or len(alts) < 2:
            errors.append("speaking payload requires >= 2 alternative_expressions")
        criteria = payload.get("focus_criteria")
        if not isinstance(criteria, list) or len(criteria) < 2:
            errors.append("speaking payload requires >= 2 focus_criteria")

    elif ctype == "listening":
        ltype = str(payload.get("listening_type") or norm["sub_mode"] or "").strip().lower()
        if ltype not in LISTENING_TYPES:
            errors.append(f"listening sub_mode must be one of {LISTENING_TYPES}")
        norm["sub_mode"] = ltype
        if not str(payload.get("transcript") or "").strip():
            errors.append("listening payload requires transcript")
        t_vi = str(payload.get("transcript_vi") or "").strip()
        if not t_vi or not _has_vietnamese_diacritics(t_vi):
            errors.append("listening payload requires accented Vietnamese transcript_vi")
        if not str(payload.get("dictation_target") or "").strip():
            errors.append("listening payload requires dictation_target")
        errors.extend(_validate_questions_list(payload.get("questions"), min_count=1))

    elif ctype == "reading":
        rtype = str(payload.get("reading_type") or norm["sub_mode"] or "").strip().lower()
        if rtype not in READING_TYPES:
            errors.append(f"reading sub_mode must be one of {READING_TYPES}")
        norm["sub_mode"] = rtype
        passage = str(payload.get("passage") or "").strip()
        if len(passage.split()) < 18:
            errors.append("reading payload.passage must be a multi-sentence passage (>= 18 words)")
        p_vi = str(payload.get("passage_vi") or "").strip()
        if not p_vi or not _has_vietnamese_diacritics(p_vi):
            errors.append("reading payload requires accented Vietnamese passage_vi")
        glossary = payload.get("contextual_vocabulary")
        if not isinstance(glossary, list) or len(glossary) < 2:
            errors.append("reading payload requires >= 2 contextual_vocabulary entries")
        errors.extend(_validate_questions_list(payload.get("questions"), min_count=2))

    elif ctype == "writing":
        wtype = str(payload.get("writing_type") or norm["sub_mode"] or "").strip().lower()
        if wtype not in WRITING_TYPES:
            errors.append(f"writing sub_mode must be one of {WRITING_TYPES}")
        norm["sub_mode"] = wtype
        checklist = payload.get("checklist")
        phrases = payload.get("useful_phrases")
        if not isinstance(checklist, list) or len(checklist) < 3:
            errors.append("writing payload requires >= 3 checklist points")
        if not isinstance(phrases, list) or len(phrases) < 2:
            errors.append("writing payload requires >= 2 useful_phrases")
        if not str(payload.get("model_outline") or "").strip():
            errors.append("writing payload requires model_outline")

    elif ctype == "dialogue":
        turns = payload.get("turns")
        if not isinstance(turns, list) or len(turns) < 3:
            errors.append("dialogue payload requires >= 3 turns")
        else:
            for idx, turn in enumerate(turns):
                if not isinstance(turn, Mapping):
                    errors.append(f"dialogue turns[{idx}] must be an object")
                    continue
                if not str(turn.get("speaker") or "").strip() or not str(turn.get("en") or "").strip():
                    errors.append(f"dialogue turns[{idx}] missing speaker/en")
                vi_turn = str(turn.get("vi") or "").strip()
                if not vi_turn or not _has_vietnamese_diacritics(vi_turn):
                    errors.append(f"dialogue turns[{idx}] missing accented vi")
        if not str(payload.get("context_vi") or "").strip():
            errors.append("dialogue payload requires context_vi")
        if not isinstance(payload.get("key_phrases"), list) or len(payload.get("key_phrases") or []) < 2:
            errors.append("dialogue payload requires >= 2 key_phrases")

    if errors:
        return False, errors, None

    return True, [], norm


@dataclass
class MultiSkillCheckpoint:
    run_id: str
    batch_size: int
    last_completed_batch: int = -1
    processed_slugs: list[str] = field(default_factory=list)
    rejected_reasons: list[dict[str, Any]] = field(default_factory=list)
    duplicate_rejections: list[dict[str, Any]] = field(default_factory=list)
    near_duplicates_rejected: int = 0
    accepted_records: list[dict[str, Any]] = field(default_factory=list)
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "batch_size": self.batch_size,
            "last_completed_batch": self.last_completed_batch,
            "processed_slugs": list(self.processed_slugs),
            "rejected_reasons": list(self.rejected_reasons),
            "duplicate_rejections": list(self.duplicate_rejections),
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "accepted_records": list(self.accepted_records),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "MultiSkillCheckpoint":
        return cls(
            run_id=str(payload.get("run_id") or uuid.uuid4().hex[:12]),
            batch_size=max(1, int(payload.get("batch_size") or 100)),
            last_completed_batch=int(payload.get("last_completed_batch", -1)),
            processed_slugs=[str(s) for s in (payload.get("processed_slugs") or [])],
            rejected_reasons=list(payload.get("rejected_reasons") or []),
            duplicate_rejections=list(payload.get("duplicate_rejections") or []),
            near_duplicates_rejected=int(payload.get("near_duplicates_rejected") or 0),
            accepted_records=list(payload.get("accepted_records") or []),
            updated_at=str(payload.get("updated_at") or datetime.now(timezone.utc).isoformat()),
        )


def save_multiskill_checkpoint(checkpoint: MultiSkillCheckpoint, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(
        json.dumps(checkpoint.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_path.replace(path)


def load_multiskill_checkpoint(path: Path) -> MultiSkillCheckpoint:
    return MultiSkillCheckpoint.from_dict(json.loads(path.read_text(encoding="utf-8")))


@dataclass
class MultiSkillRunResult:
    run_id: str
    resumed_from_batch: int
    total_candidates: int
    batches_processed: int
    accepted_count: int
    rejected_count: int
    near_duplicates_rejected: int
    by_content_type: dict[str, int]
    by_cefr: dict[str, int]
    by_type_cefr: dict[str, dict[str, int]]
    by_topic: dict[str, int]
    rejected_reasons: list[dict[str, Any]]
    duplicate_rejections: list[dict[str, Any]]
    accepted_records: list[dict[str, Any]]

    def build_quality_report(self) -> dict[str, Any]:
        target_status = {
            ctype: {
                "target": target,
                "staged": self.by_content_type.get(ctype, 0),
                "met": self.by_content_type.get(ctype, 0) >= target,
            }
            for ctype, target in BETA_CONTENT_TARGETS.items()
        }
        return {
            "schema_version": "1.0.0",
            "run_id": self.run_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_candidates": self.total_candidates,
            "accepted_count": self.accepted_count,
            "rejected_count": self.rejected_count,
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "beta_targets": target_status,
            "by_content_type": self.by_content_type,
            "by_cefr": self.by_cefr,
            "by_type_cefr": self.by_type_cefr,
            "by_topic": self.by_topic,
            "qa_policy": "All staged records strictly maintain qa_status='NEEDS_REVIEW' and publication_status='DRAFT'.",
            "quality_checks_passed": self.rejected_count == 0 and all(v["met"] for v in target_status.values()),
            "rejected_samples": self.rejected_reasons[:25],
        }

    def build_duplicate_report(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0.0",
            "run_id": self.run_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_candidates": self.total_candidates,
            "accepted_count": self.accepted_count,
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "total_duplicate_rejections": len(self.duplicate_rejections),
            "similarity_threshold": NEAR_DUP_JACCARD_THRESHOLD,
            "by_reason": dict(Counter(d.get("reason") or "unknown" for d in self.duplicate_rejections)),
            "rejections": list(self.duplicate_rejections[:200]),
        }


class MultiSkillFactoryPipeline:
    """Multi-type CEFR content bank factory with near-duplicate detection & checkpoints."""

    def run(
        self,
        candidates: Sequence[Mapping[str, Any]],
        *,
        existing_slugs: Iterable[str] = (),
        batch_size: int = 200,
        checkpoint_path: Optional[Path] = None,
        resume: bool = False,
        dry_run: bool = False,
        validate_only: bool = False,
        similarity_threshold: float = NEAR_DUP_JACCARD_THRESHOLD,
    ) -> MultiSkillRunResult:
        effective_batch_size = max(1, int(batch_size))
        resumed_from_batch = -1

        if resume and checkpoint_path and checkpoint_path.exists():
            checkpoint = load_multiskill_checkpoint(checkpoint_path)
            resumed_from_batch = checkpoint.last_completed_batch
        else:
            checkpoint = MultiSkillCheckpoint(
                run_id=uuid.uuid4().hex[:12],
                batch_size=effective_batch_size,
            )

        seen_slugs: set[str] = {str(s).strip().lower() for s in existing_slugs if str(s).strip()}
        seen_slugs.update(checkpoint.processed_slugs)

        # Keep near-dup index isolated per content_type so e.g. a listening transcript
        # and a reading passage never block each other unintentionally, while clones
        # within the same content_type are strictly caught.
        dup_indices: dict[str, NearDuplicateIndex] = {}

        def _get_index(ctype: str) -> NearDuplicateIndex:
            if ctype not in dup_indices:
                dup_indices[ctype] = NearDuplicateIndex(threshold=similarity_threshold)
            return dup_indices[ctype]

        for acc in checkpoint.accepted_records:
            slug = str(acc.get("slug") or "").lower()
            seen_slugs.add(slug)
            ctype = str(acc.get("content_type") or "")
            primary_text = extract_near_dup_text(acc)
            _get_index(ctype).register(
                slug,
                primary_text,
                content_type=ctype,
                sub_mode=acc.get("sub_mode"),
                near_dup_hash=acc.get("near_dup_hash"),
            )

        total = len(candidates)
        batches_processed = 0
        total_batches = (total + effective_batch_size - 1) // effective_batch_size if total else 0

        for batch_index in range(total_batches):
            if resume and batch_index <= checkpoint.last_completed_batch:
                continue

            start = batch_index * effective_batch_size
            end = min(start + effective_batch_size, total)
            batch_items = candidates[start:end]
            batches_processed += 1

            for raw in batch_items:
                slug_hint = str((raw or {}).get("slug") or (raw or {}).get("title") or "<missing>").strip()
                valid, errs, norm = validate_content_bank_item(raw, allow_verified=False)
                if not valid or norm is None:
                    checkpoint.rejected_reasons.append(
                        {"stage": "VALIDATE", "slug": slug_hint, "reason": "; ".join(errs)}
                    )
                    continue

                slug = norm["slug"]
                if slug in seen_slugs:
                    checkpoint.rejected_reasons.append(
                        {"stage": "DEDUPLICATE", "slug": slug, "reason": f"Duplicate slug '{slug}'"}
                    )
                    checkpoint.duplicate_rejections.append(
                        {
                            "stage": "DEDUPLICATE",
                            "content_type": norm["content_type"],
                            "item_key": slug,
                            "reason": "exact_slug_duplicate",
                            "matched_key": slug,
                            "similarity": 1.0,
                        }
                    )
                    continue

                ctype = norm["content_type"]
                primary_text = extract_near_dup_text(norm)
                idx_engine = _get_index(ctype)
                # For speaking/grammar/sentence, sub_mode is part of hash uniqueness only
                # if prompts differ; checking Jaccard without sub_mode isolation prevents
                # cloning the exact prompt across sub_modes too.
                match = idx_engine.check(
                    primary_text,
                    content_type=ctype,
                    sub_mode=norm.get("sub_mode"),
                    check_jaccard=True,
                )
                if match.is_duplicate:
                    checkpoint.near_duplicates_rejected += 1
                    reason = (
                        f"Near-duplicate {ctype} ({match.reason}, "
                        f"matched='{match.matched_key}', similarity={match.similarity})"
                    )
                    checkpoint.rejected_reasons.append(
                        {"stage": "DEDUPLICATE", "slug": slug, "reason": reason}
                    )
                    checkpoint.duplicate_rejections.append(
                        {
                            "stage": "DEDUPLICATE",
                            "content_type": ctype,
                            "item_key": slug,
                            "reason": match.reason,
                            "matched_key": match.matched_key,
                            "similarity": match.similarity,
                            "near_dup_hash": match.near_dup_hash,
                        }
                    )
                    continue

                seen_slugs.add(slug)
                checkpoint.processed_slugs.append(slug)
                idx_engine.register(
                    slug,
                    primary_text,
                    content_type=ctype,
                    sub_mode=norm.get("sub_mode"),
                    near_dup_hash=match.near_dup_hash,
                )
                norm["near_dup_hash"] = match.near_dup_hash
                norm["qa_status"] = "NEEDS_REVIEW"
                norm["publication_status"] = PUBLICATION_DRAFT
                checkpoint.accepted_records.append(norm)

            checkpoint.last_completed_batch = batch_index
            if checkpoint_path and not dry_run and not validate_only:
                save_multiskill_checkpoint(checkpoint, checkpoint_path)

        by_type = Counter(rec["content_type"] for rec in checkpoint.accepted_records)
        by_cefr = Counter(rec["cefr_level"] for rec in checkpoint.accepted_records)
        by_topic = Counter(rec["topic"] for rec in checkpoint.accepted_records)
        by_type_cefr: dict[str, dict[str, int]] = {}
        for ctype in sorted(by_type.keys()):
            by_type_cefr[ctype] = {
                lvl: sum(
                    1
                    for rec in checkpoint.accepted_records
                    if rec["content_type"] == ctype and rec["cefr_level"] == lvl
                )
                for lvl in CEFR_LEVELS
            }

        return MultiSkillRunResult(
            run_id=checkpoint.run_id,
            resumed_from_batch=resumed_from_batch,
            total_candidates=total,
            batches_processed=batches_processed,
            accepted_count=len(checkpoint.accepted_records),
            rejected_count=len(checkpoint.rejected_reasons),
            near_duplicates_rejected=checkpoint.near_duplicates_rejected,
            by_content_type=dict(by_type),
            by_cefr={lvl: by_cefr.get(lvl, 0) for lvl in CEFR_LEVELS},
            by_type_cefr=by_type_cefr,
            by_topic=dict(by_topic),
            rejected_reasons=list(checkpoint.rejected_reasons),
            duplicate_rejections=list(checkpoint.duplicate_rejections),
            accepted_records=list(checkpoint.accepted_records),
        )
