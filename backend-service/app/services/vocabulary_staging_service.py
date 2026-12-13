"""Vocabulary staging validation, deduplication, learner gating, and Admin QA policy.

Enforces Phase 2 Large Vocabulary Database quality & provenance rules:
- Validates rich lexical records (lemma, inflections, IPA, senses, EN/VI examples,
  collocations, common mistakes, canonical topics, source & license provenance).
- Never auto-promotes staging or AI-generated entries to VERIFIED / PUBLISHED.
- Blocks malformed, DRAFT, NEEDS_REVIEW, CONFLICT, or BLOCKED records from
  learner discovery and game word pools.
- Enforces an explicit human QA publish gate before promoting entries.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from app.services.content_publication_policy import (
    PUBLICATION_DRAFT,
    PUBLICATION_PUBLISHED,
    PUBLICATION_QUARANTINED,
    classify_vocabulary_publication,
    is_vocabulary_learner_visible,
)
from app.services.vocabulary_catalog_policy import (
    CANONICAL_TOPICS,
    canonical_topic,
    is_placeholder_definition,
    normalize_all_tags,
    normalize_topic_tags,
)

CEFR_LEVELS: tuple[str, ...] = ("A1", "A2", "B1", "B2", "C1", "C2")
ALLOWED_PARTS_OF_SPEECH: frozenset[str] = frozenset(
    {
        "noun",
        "verb",
        "adjective",
        "adverb",
        "pronoun",
        "preposition",
        "conjunction",
        "interjection",
        "phrase",
    }
)
ALLOWED_QA_STATUSES: frozenset[str] = frozenset(
    {"NEEDS_REVIEW", "VERIFIED", "UNREVIEWED", "AI_GENERATED"}
)
ALLOWED_PUBLICATION_STATUSES: frozenset[str] = frozenset(
    {PUBLICATION_DRAFT, PUBLICATION_PUBLISHED, PUBLICATION_QUARANTINED}
)
ALLOWED_AUDIT_STATUSES: frozenset[str] = frozenset(
    {"CONFIRMED_SOURCE", "CONFLICT", "BLOCKED"}
)

REQUIRED_LEXICAL_FIELDS: tuple[str, ...] = (
    "word",
    "lemma",
    "inflections",
    "part_of_speech",
    "cefr_level",
    "ipa",
    "definition",
    "vietnamese_meaning",
    "senses",
    "examples_en",
    "examples_vi",
    "collocations",
    "common_mistakes",
    "topic_tags",
    "source_attribution",
    "license_provenance",
    "qa_status",
    "publication_status",
)

CEFR_TARGET_COUNTS: dict[str, int] = {
    "A1": 500,
    "A2": 750,
    "B1": 1000,
    "B2": 1250,
    "C1": 1500,
    "C2": 2000,
}
TARGET_VERIFIED_VOCABULARY_COUNT = sum(CEFR_TARGET_COUNTS.values())
DEFAULT_STAGING_CATALOG_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "cefr_vocab_staging.json"
)

_HEADWORD_PATTERN = re.compile(r"^[a-zA-Z]+(?:[-' ][a-zA-Z]+)*$")
_MOJIBAKE_MARKERS = (
    "\ufffd",
    "â€",
    "Ãƒ",
    "Ã¡",
    "Ã©",
    "Ã­",
    "Ã³",
    "Ãº",
    "Ã¢",
    "Ãª",
    "Ã´",
    "Ã¨",
    "Ã¬",
    "Ã²",
    "Ã¹",
    "Ã£",
    "Ã±",
    "Ã§",
    "Â©",
    "Â®",
    "Â°",
    "Â±",
    "Â·",
)
_PLACEHOLDER_PATTERNS = ("seeded from crawled", "#n/a", "tbd", "todo")


@dataclass
class LexicalValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    normalized: Optional[dict[str, Any]] = None
    completeness_score: float = 0.0


@dataclass
class PublishGateResult:
    can_publish: bool
    blockers: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _has_mojibake(value: Any) -> bool:
    if isinstance(value, str):
        return any(marker in value for marker in _MOJIBAKE_MARKERS)
    if isinstance(value, Mapping):
        return any(_has_mojibake(v) for v in value.values())
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return any(_has_mojibake(item) for item in value)
    return False


def _has_attribution_value(value: Any) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, Mapping):
        for key in ("primary_source", "source_name", "source", "reference", "dictionary_check", "license", "license_name"):
            raw = value.get(key)
            if isinstance(raw, str) and raw.strip():
                return True
        return any(isinstance(v, str) and bool(v.strip()) for v in value.values())
    return False


def _normalize_string_list(raw: Any) -> list[str]:
    if isinstance(raw, str):
        return [item.strip() for item in raw.split(",") if item.strip()]
    if isinstance(raw, Sequence) and not isinstance(raw, (str, bytes)):
        return [str(item).strip() for item in raw if str(item).strip()]
    return []


def _extract_source_reference(source_attribution: Any, explicit_ref: Optional[str] = None) -> Optional[str]:
    if explicit_ref and explicit_ref.strip():
        return explicit_ref.strip()
    if isinstance(source_attribution, str) and source_attribution.strip():
        return source_attribution.strip()
    if isinstance(source_attribution, Mapping):
        parts: list[str] = []
        for key in ("primary_source", "dictionary_check", "reference", "source_name"):
            val = source_attribution.get(key)
            if isinstance(val, str) and val.strip():
                parts.append(val.strip())
        if parts:
            return " | ".join(dict.fromkeys(parts))
    return None


def validate_lexical_record(
    record: Mapping[str, Any],
    *,
    allow_verified: bool = False,
) -> LexicalValidationResult:
    """Validate and normalize a rich lexical staging record."""
    if not isinstance(record, Mapping):
        return LexicalValidationResult(valid=False, errors=["Record must be a JSON object"])

    errors: list[str] = []
    warnings: list[str] = []

    missing_keys = [key for key in REQUIRED_LEXICAL_FIELDS if key not in record]
    if missing_keys:
        errors.append(f"Missing required keys: {', '.join(missing_keys)}")

    word = str(record.get("word") or "").strip()
    lemma = str(record.get("lemma") or "").strip().lower()
    pos = str(record.get("part_of_speech") or "").strip().lower()
    cefr_level = str(record.get("cefr_level") or "").strip().upper()
    ipa = str(record.get("ipa") or "").strip()
    definition = str(record.get("definition") or "").strip()
    vi_meaning = str(record.get("vietnamese_meaning") or "").strip()
    qa_status = str(record.get("qa_status") or "").strip().upper()
    publication_status = str(record.get("publication_status") or "").strip().upper()
    audit_status_raw = record.get("audit_status")
    audit_status = str(audit_status_raw).strip().upper() if audit_status_raw is not None else None

    if not word or not _HEADWORD_PATTERN.fullmatch(word):
        errors.append("Invalid or empty headword 'word'")
    if not lemma or not _HEADWORD_PATTERN.fullmatch(lemma):
        errors.append("Invalid or empty 'lemma'")
    if pos not in ALLOWED_PARTS_OF_SPEECH:
        errors.append(f"Unsupported part_of_speech '{pos}'")
    if cefr_level not in CEFR_LEVELS:
        errors.append(f"Invalid cefr_level '{cefr_level}'")

    if not ipa or not ((ipa.startswith("/") and ipa.endswith("/")) or (ipa.startswith("[") and ipa.endswith("]"))):
        errors.append("Missing or unbracketed IPA transcription ('/…/' or '[…]')")

    if not definition or is_placeholder_definition(definition):
        errors.append("Definition is missing or placeholder")
    else:
        lower_def = definition.lower()
        if any(lower_def.startswith(prefix) for prefix in _PLACEHOLDER_PATTERNS):
            errors.append("Definition contains placeholder crawl text")
        if len(definition.split()) < 3:
            errors.append("Definition is too short (minimum 3 words)")
        if word and lower_def.rstrip(".") == word.lower():
            errors.append("Definition is circular (matches headword)")

    if not vi_meaning or is_placeholder_definition(vi_meaning):
        errors.append("vietnamese_meaning is missing or placeholder")

    raw_inflections = record.get("inflections")
    if not isinstance(raw_inflections, list) or any(
        not isinstance(item, str) or not item.strip() for item in raw_inflections
    ):
        errors.append("inflections must be a list of non-empty strings")
        inflections: list[str] = []
    else:
        inflections = [item.strip() for item in raw_inflections]

    raw_senses = record.get("senses")
    senses: list[dict[str, Any]] = []
    if not isinstance(raw_senses, list) or len(raw_senses) == 0:
        errors.append("senses must be a non-empty list")
    else:
        for idx, sense in enumerate(raw_senses):
            if not isinstance(sense, Mapping):
                errors.append(f"senses[{idx}] must be an object")
                continue
            s_def = str(sense.get("definition") or "").strip()
            s_vi = str(sense.get("vietnamese_meaning") or sense.get("meaning_vi") or "").strip()
            s_level = str(sense.get("cefr_level") or cefr_level).strip().upper()
            if not s_def or is_placeholder_definition(s_def):
                errors.append(f"senses[{idx}] missing valid definition")
            if not s_vi or is_placeholder_definition(s_vi):
                errors.append(f"senses[{idx}] missing valid vietnamese_meaning")
            if s_level not in CEFR_LEVELS:
                errors.append(f"senses[{idx}] has invalid cefr_level '{s_level}'")
            senses.append(
                {
                    "sense_id": str(sense.get("sense_id") or f"{word.lower()}.{pos}.{idx + 1}"),
                    "cefr_level": s_level,
                    "definition": s_def,
                    "vietnamese_meaning": s_vi,
                    "register": str(sense.get("register") or "neutral").strip(),
                }
            )

    examples_en = _normalize_string_list(record.get("examples_en")) if isinstance(record.get("examples_en"), list) else []
    examples_vi = _normalize_string_list(record.get("examples_vi")) if isinstance(record.get("examples_vi"), list) else []
    if not isinstance(record.get("examples_en"), list) or len(examples_en) == 0:
        errors.append("examples_en must be a non-empty list of sentences")
    elif any(len(ex.split()) < 4 or is_placeholder_definition(ex) for ex in examples_en):
        errors.append("examples_en must contain full contextual sentences (>= 4 words)")

    if not isinstance(record.get("examples_vi"), list) or len(examples_vi) == 0:
        errors.append("examples_vi must be a non-empty list of Vietnamese translations")
    elif len(examples_vi) != len(examples_en):
        errors.append("examples_vi length must match examples_en length")

    raw_collocations = record.get("collocations")
    if not isinstance(raw_collocations, list) or len(raw_collocations) == 0 or any(
        not isinstance(item, str) or not item.strip() for item in raw_collocations
    ):
        errors.append("collocations must be a non-empty list of strings")
        collocations: list[str] = []
    else:
        collocations = [item.strip() for item in raw_collocations]

    raw_mistakes = record.get("common_mistakes")
    common_mistakes: list[dict[str, str]] = []
    if not isinstance(raw_mistakes, list) or len(raw_mistakes) == 0:
        errors.append("common_mistakes must be a non-empty list")
    else:
        for idx, item in enumerate(raw_mistakes):
            if isinstance(item, Mapping):
                mistake = str(item.get("mistake") or "").strip()
                correction = str(item.get("correction") or "").strip()
                explanation_vi = str(item.get("explanation_vi") or item.get("note") or "").strip()
                if not mistake or not correction:
                    errors.append(f"common_mistakes[{idx}] must include 'mistake' and 'correction'")
                common_mistakes.append(
                    {
                        "mistake": mistake,
                        "correction": correction,
                        "explanation_vi": explanation_vi,
                    }
                )
            elif isinstance(item, str) and item.strip():
                common_mistakes.append(
                    {
                        "mistake": item.strip(),
                        "correction": "",
                        "explanation_vi": "",
                    }
                )
            else:
                errors.append(f"common_mistakes[{idx}] must be an object or non-empty string")

    raw_topics = record.get("topic_tags")
    topic_tags: list[str] = []
    if not isinstance(raw_topics, list) or len(raw_topics) == 0:
        errors.append("topic_tags must be a non-empty list")
    else:
        for raw_topic in raw_topics:
            canon = canonical_topic(str(raw_topic))
            if canon not in CANONICAL_TOPICS:
                errors.append(f"Unsupported canonical topic '{raw_topic}' in topic_tags")
            elif canon not in topic_tags:
                topic_tags.append(canon)

    source_attribution = record.get("source_attribution")
    if not _has_attribution_value(source_attribution):
        errors.append("source_attribution is missing or empty")

    license_provenance = record.get("license_provenance")
    if not _has_attribution_value(license_provenance):
        errors.append("license_provenance is missing or empty")

    if qa_status not in ALLOWED_QA_STATUSES:
        errors.append(f"Unsupported qa_status '{qa_status}'")

    synonyms: list[str] = []
    if "synonyms" in record and record.get("synonyms") is not None:
        raw_synonyms = record.get("synonyms")
        if not isinstance(raw_synonyms, list) or any(
            not isinstance(item, str) or not item.strip() or is_placeholder_definition(item)
            for item in raw_synonyms
        ):
            errors.append("synonyms must be a list of non-empty strings")
        else:
            synonyms = [item.strip() for item in raw_synonyms]
            if word and any(item.casefold() == word.casefold() for item in synonyms):
                errors.append("synonyms cannot repeat the headword itself")

    antonyms: list[str] = []
    if "antonyms" in record and record.get("antonyms") is not None:
        raw_antonyms = record.get("antonyms")
        if not isinstance(raw_antonyms, list) or any(
            not isinstance(item, str) or not item.strip() or is_placeholder_definition(item)
            for item in raw_antonyms
        ):
            errors.append("antonyms must be a list of non-empty strings")
        else:
            antonyms = [item.strip() for item in raw_antonyms]
            if word and any(item.casefold() == word.casefold() for item in antonyms):
                errors.append("antonyms cannot repeat the headword itself")

    memory_tip: Optional[str] = None
    if "memory_tip" in record and record.get("memory_tip") is not None:
        raw_tip = record.get("memory_tip")
        if not isinstance(raw_tip, str) or not raw_tip.strip() or is_placeholder_definition(raw_tip):
            errors.append("memory_tip must be a non-empty valid string")
        elif len(raw_tip.strip().split()) < 3:
            errors.append("memory_tip is too short (minimum 3 words)")
        else:
            memory_tip = raw_tip.strip()
    if publication_status not in ALLOWED_PUBLICATION_STATUSES:
        errors.append(f"Unsupported publication_status '{publication_status}'")
    if audit_status is not None and audit_status not in ALLOWED_AUDIT_STATUSES:
        errors.append(f"Unsupported audit_status '{audit_status}'")

    if not allow_verified:
        if qa_status != "NEEDS_REVIEW":
            errors.append("Staging records must remain qa_status='NEEDS_REVIEW' (no auto-promotion)")
        if publication_status != PUBLICATION_DRAFT:
            errors.append("Staging records must remain publication_status='DRAFT' (no auto-publishing)")

    if qa_status == "VERIFIED" and audit_status in {"CONFLICT", "BLOCKED"}:
        errors.append("CONFLICT or BLOCKED entries cannot be VERIFIED")

    if _has_mojibake(record):
        errors.append("Possible UTF-8 mojibake detected in lexical fields")

    if audit_status in {"CONFLICT", "BLOCKED"}:
        warnings.append(f"Audit status is {audit_status}; blocked from learner publication until resolved")

    present_count = sum(1 for field in REQUIRED_LEXICAL_FIELDS if field in record and record.get(field) not in (None, ""))
    completeness_score = round(present_count / len(REQUIRED_LEXICAL_FIELDS), 2)

    if errors:
        return LexicalValidationResult(
            valid=False,
            errors=errors,
            warnings=warnings,
            normalized=None,
            completeness_score=completeness_score,
        )

    normalized = {
        "word": word,
        "lemma": lemma,
        "inflections": inflections,
        "part_of_speech": pos,
        "cefr_level": cefr_level,
        "ipa": ipa,
        "definition": definition,
        "vietnamese_meaning": vi_meaning,
        "senses": senses,
        "examples_en": examples_en,
        "examples_vi": examples_vi,
        "collocations": collocations,
        "common_mistakes": common_mistakes,
        "synonyms": synonyms,
        "antonyms": antonyms,
        "memory_tip": memory_tip,
        "topic_tags": topic_tags,
        "source_attribution": source_attribution,
        "license_provenance": license_provenance,
        "qa_status": qa_status,
        "publication_status": publication_status,
        "audit_status": audit_status or "CONFIRMED_SOURCE",
        "source_reference": _extract_source_reference(
            source_attribution,
            record.get("source_reference") if isinstance(record.get("source_reference"), str) else None,
        ),
    }
    return LexicalValidationResult(
        valid=True,
        errors=[],
        warnings=warnings,
        normalized=normalized,
        completeness_score=completeness_score,
    )


def deduplicate_lexical_records(
    records: Iterable[Mapping[str, Any]],
    *,
    allow_verified: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Validate and deduplicate staging lexical records by `(word.casefold(), part_of_speech)`."""
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()

    for idx, raw in enumerate(records):
        result = validate_lexical_record(raw, allow_verified=allow_verified)
        if not result.valid or result.normalized is None:
            rejected.append(
                {
                    "index": idx,
                    "word": raw.get("word") if isinstance(raw, Mapping) else None,
                    "errors": result.errors,
                }
            )
            continue

        norm = result.normalized
        dedupe_key = (norm["word"].casefold(), norm["part_of_speech"].casefold())
        if dedupe_key in seen_keys:
            rejected.append(
                {
                    "index": idx,
                    "word": norm["word"],
                    "errors": [f"Duplicate headword+POS '{norm['word']}' ({norm['part_of_speech']})"],
                }
            )
            continue

        seen_keys.add(dedupe_key)
        accepted.append(norm)

    return accepted, rejected


def is_vocabulary_item_learner_eligible(item: Any) -> bool:
    """Return True only when a VocabularyItem/record is published, valid, and non-malformed."""
    if item is None:
        return False

    if isinstance(item, Mapping):
        word = str(item.get("word") or "").strip()
        definition = str(item.get("definition") or "").strip()
        level = str(item.get("difficulty_level") or item.get("cefr_level") or "").strip().upper()
        raw_tags = item.get("tags")
        raw_translation = item.get("translation")
        pub_status = str(item.get("publication_status") or "").strip().upper()
        qa_status = str(item.get("qa_status") or "").strip().upper()
        audit_status = str(item.get("audit_status") or "").strip().upper()
    else:
        word = str(getattr(item, "word", "") or "").strip()
        definition = str(getattr(item, "definition", "") or "").strip()
        raw_level = getattr(item, "difficulty_level", "")
        level = (raw_level.value if hasattr(raw_level, "value") else str(raw_level or "")).strip().upper()
        raw_tags = getattr(item, "tags", None)
        raw_translation = getattr(item, "translation", None)
        pub_status = ""
        qa_status = ""
        audit_status = ""

    if not word or not definition or is_placeholder_definition(definition):
        return False
    if any(definition.lower().startswith(prefix) for prefix in _PLACEHOLDER_PATTERNS):
        return False
    if level not in CEFR_LEVELS:
        return False
    if _has_mojibake(word) or _has_mojibake(definition):
        return False
    if not is_vocabulary_learner_visible(raw_tags):
        return False

    tag_qa = (
        str(raw_tags.get("qa_status") or "").strip().upper()
        if isinstance(raw_tags, Mapping)
        else ""
    )
    if pub_status in {PUBLICATION_DRAFT, PUBLICATION_QUARANTINED}:
        return False
    if qa_status in {"NEEDS_REVIEW", "AI_GENERATED", "DRAFT", "CONFLICT", "BLOCKED"}:
        return False
    if tag_qa in {"NEEDS_REVIEW", "AI_GENERATED", "DRAFT", "CONFLICT", "BLOCKED"}:
        return False
    if audit_status in {"CONFLICT", "BLOCKED"}:
        return False

    if isinstance(raw_translation, Mapping):
        t_pub = str(raw_translation.get("publication_status") or "").strip().upper()
        t_qa = str(raw_translation.get("qa_status") or "").strip().upper()
        t_audit = str(raw_translation.get("audit_status") or "").strip().upper()
        if t_pub in {PUBLICATION_DRAFT, PUBLICATION_QUARANTINED}:
            return False
        if t_qa in {"NEEDS_REVIEW", "AI_GENERATED", "DRAFT", "CONFLICT", "BLOCKED"}:
            return False
        if t_audit in {"CONFLICT", "BLOCKED"}:
            return False

    return True


def filter_learner_eligible_vocabulary(items: Iterable[Any]) -> list[Any]:
    """Filter out unverified, quarantined, or malformed vocabulary rows."""
    return [item for item in items if is_vocabulary_item_learner_eligible(item)]


def extract_admin_vocab_metadata(raw_tags: Any, raw_translation: Any = None) -> dict[str, Any]:
    """Extract normalized QA, audit, publication, and attribution metadata for Admin UI."""
    tags = normalize_all_tags(raw_tags)
    topics = list(normalize_topic_tags(raw_tags))
    qa_status = "UNREVIEWED"
    audit_status: Optional[str] = None
    provenance = "LEGACY"
    source_reference: Optional[str] = None
    review_notes: Optional[str] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[str] = None

    if isinstance(raw_tags, Mapping):
        raw_qa = str(raw_tags.get("qa_status") or "").strip().upper()
        if raw_qa in ALLOWED_QA_STATUSES:
            qa_status = raw_qa
        raw_audit = str(raw_tags.get("audit_status") or "").strip().upper()
        if raw_audit in ALLOWED_AUDIT_STATUSES:
            audit_status = raw_audit
        raw_source = str(raw_tags.get("source") or "").strip()
        if raw_source:
            provenance = raw_source.upper()
        raw_ref = str(raw_tags.get("source_reference") or "").strip()
        if raw_ref:
            source_reference = raw_ref
        if isinstance(raw_tags.get("review_notes"), str) and raw_tags["review_notes"].strip():
            review_notes = raw_tags["review_notes"].strip()
        if isinstance(raw_tags.get("reviewed_by"), str) and raw_tags["reviewed_by"].strip():
            reviewed_by = raw_tags["reviewed_by"].strip()
        if isinstance(raw_tags.get("reviewed_at"), str) and raw_tags["reviewed_at"].strip():
            reviewed_at = raw_tags["reviewed_at"].strip()
    elif isinstance(raw_tags, list):
        upper_tags = {str(t).strip().upper() for t in raw_tags if isinstance(t, str)}
        if "VERIFIED" in upper_tags:
            qa_status = "VERIFIED"
        elif "NEEDS_REVIEW" in upper_tags:
            qa_status = "NEEDS_REVIEW"
        if "CONFLICT" in upper_tags:
            audit_status = "CONFLICT"
        elif "BLOCKED" in upper_tags:
            audit_status = "BLOCKED"
        elif "CONFIRMED_SOURCE" in upper_tags:
            audit_status = "CONFIRMED_SOURCE"
        if "AI_GENERATED" in upper_tags:
            provenance = "AI_GENERATED"
        elif "ADMIN_AUTHORED" in upper_tags:
            provenance = "ADMIN_AUTHORED"

    publication_status = classify_vocabulary_publication(raw_tags)
    if isinstance(raw_translation, Mapping):
        t_pub = str(raw_translation.get("publication_status") or "").strip().upper()
        if t_pub in ALLOWED_PUBLICATION_STATUSES and publication_status == PUBLICATION_PUBLISHED:
            # Explicit non-published marker inside translation also holds back DRAFT/QUARANTINED
            if t_pub != PUBLICATION_PUBLISHED:
                publication_status = t_pub

    return {
        "tags": tags,
        "topics": topics,
        "qa_status": qa_status,
        "audit_status": audit_status,
        "publication_status": publication_status,
        "publication_state": publication_status,
        "provenance": provenance,
        "source_reference": source_reference,
        "review_notes": review_notes,
        "reviewed_by": reviewed_by,
        "reviewed_at": reviewed_at,
    }


def serialize_admin_vocabulary_item(item: Any) -> dict[str, Any]:
    """Serialize a VocabularyItem ORM object into a rich Admin lexical payload."""
    raw_tags = getattr(item, "tags", None)
    raw_translation = getattr(item, "translation", None)
    meta = extract_admin_vocab_metadata(raw_tags, raw_translation)
    t_dict = raw_translation if isinstance(raw_translation, Mapping) else {}

    pos = getattr(item, "part_of_speech", "noun")
    pos_val = pos.value if hasattr(pos, "value") else str(pos)
    level = getattr(item, "difficulty_level", "A1")
    level_val = level.value if hasattr(level, "value") else str(level)

    examples_en = _normalize_string_list(t_dict.get("examples_en") or t_dict.get("examples") or [])
    examples_vi = _normalize_string_list(t_dict.get("examples_vi") or [])
    vi_meaning = str(t_dict.get("vi") or (raw_translation if isinstance(raw_translation, str) else "") or "").strip()
    ipa = getattr(item, "pronunciation", None) or str(t_dict.get("ipa") or "").strip() or None
    lemma = str(t_dict.get("lemma") or getattr(item, "word", "") or "").strip().lower()
    inflections = _normalize_string_list(t_dict.get("inflections") or [])
    senses = list(t_dict.get("senses") or [])
    collocations = _normalize_string_list(t_dict.get("collocations") or [])
    common_mistakes = list(t_dict.get("common_mistakes") or [])
    synonyms = _normalize_string_list(t_dict.get("synonyms") or [])
    antonyms = _normalize_string_list(t_dict.get("antonyms") or [])
    raw_memory_tip = t_dict.get("memory_tip")
    memory_tip = raw_memory_tip.strip() if isinstance(raw_memory_tip, str) and raw_memory_tip.strip() else None
    source_attribution = t_dict.get("source_attribution") or meta["source_reference"]
    license_provenance = t_dict.get("license_provenance")

    validation_errors: list[str] = []
    word = str(getattr(item, "word", "") or "").strip()
    definition = str(getattr(item, "definition", "") or "").strip()
    if not word:
        validation_errors.append("Missing word")
    if not definition or is_placeholder_definition(definition):
        validation_errors.append("Missing or placeholder definition")
    if level_val not in CEFR_LEVELS:
        validation_errors.append(f"Invalid CEFR level '{level_val}'")
    if not ipa:
        validation_errors.append("Missing IPA pronunciation")
    if not vi_meaning:
        validation_errors.append("Missing Vietnamese meaning")
    if not examples_en:
        validation_errors.append("Missing English example sentence")
    if not meta["source_reference"] and not _has_attribution_value(source_attribution):
        validation_errors.append("Missing source attribution / reference")
    if not _has_attribution_value(license_provenance):
        validation_errors.append("Missing license provenance")
    if _has_mojibake(word) or _has_mojibake(definition) or _has_mojibake(vi_meaning):
        validation_errors.append("Mojibake detected")

    return {
        "id": str(item.id),
        "word": item.word,
        "lemma": lemma,
        "inflections": inflections,
        "definition": definition,
        "translation": raw_translation,
        "vietnamese_meaning": vi_meaning,
        "part_of_speech": pos_val,
        "pronunciation": ipa,
        "ipa": ipa,
        "difficulty_level": level_val,
        "cefr_level": level_val,
        "senses": senses,
        "examples_en": examples_en,
        "examples_vi": examples_vi,
        "collocations": collocations,
        "common_mistakes": common_mistakes,
        "synonyms": synonyms,
        "antonyms": antonyms,
        "memory_tip": memory_tip,
        "tags": meta["tags"],
        "topics": meta["topics"],
        "topic_tags": meta["topics"],
        "qa_status": meta["qa_status"],
        "audit_status": meta["audit_status"],
        "publication_status": meta["publication_status"],
        "publication_state": meta["publication_state"],
        "provenance": meta["provenance"],
        "source_reference": meta["source_reference"],
        "source_attribution": source_attribution,
        "license_provenance": license_provenance,
        "review_notes": meta["review_notes"],
        "reviewed_by": meta["reviewed_by"],
        "reviewed_at": meta["reviewed_at"],
        "validation_errors": validation_errors,
        "is_complete": len(validation_errors) == 0,
        "created_at": item.created_at.isoformat() if getattr(item, "created_at", None) else None,
        "updated_at": item.updated_at.isoformat() if getattr(item, "updated_at", None) else None,
    }


def check_publish_gate(
    item: Any,
    *,
    source_reference: Optional[str] = None,
    source_attribution: Any = None,
    license_provenance: Any = None,
    resolve_audit_conflict: bool = False,
    confirm_ai_review: bool = False,
) -> PublishGateResult:
    """Verify a VocabularyItem satisfies all editorial & provenance rules before publishing."""
    serialized = serialize_admin_vocabulary_item(item)
    blockers: list[str] = []
    warnings: list[str] = []

    if not serialized["word"]:
        blockers.append("Headword is empty")
    definition = serialized["definition"] or ""
    if not definition or is_placeholder_definition(definition):
        blockers.append("Definition is missing or a placeholder")
    elif len(definition.split()) < 3:
        blockers.append("Definition is too short (minimum 3 words)")

    if serialized["cefr_level"] not in CEFR_LEVELS:
        blockers.append(f"Invalid CEFR level '{serialized['cefr_level']}'")
    if serialized["part_of_speech"] not in ALLOWED_PARTS_OF_SPEECH:
        blockers.append(f"Unsupported part_of_speech '{serialized['part_of_speech']}'")
    if not serialized["ipa"]:
        blockers.append("IPA pronunciation is required before publishing")
    if not serialized["vietnamese_meaning"]:
        blockers.append("Vietnamese meaning is required before publishing")
    if not serialized["examples_en"]:
        blockers.append("At least one English example sentence is required before publishing")
    if _has_mojibake(definition) or _has_mojibake(serialized["vietnamese_meaning"]):
        blockers.append("UTF-8 mojibake detected in text fields")

    resolved_attr = source_attribution if _has_attribution_value(source_attribution) else serialized["source_attribution"]
    resolved_ref = _extract_source_reference(resolved_attr, source_reference or serialized["source_reference"])
    if not resolved_ref and not _has_attribution_value(resolved_attr):
        blockers.append("Source attribution / source_reference is required before publishing")

    resolved_license = license_provenance if _has_attribution_value(license_provenance) else serialized["license_provenance"]
    if not _has_attribution_value(resolved_license):
        blockers.append("license_provenance is required before publishing")

    audit_status = serialized["audit_status"]
    if audit_status == "BLOCKED":
        blockers.append(
            "Entry is flagged BLOCKED (no verifiable CEFR source badge); quarantine or replace before publishing"
        )
    elif audit_status == "CONFLICT" and not resolve_audit_conflict:
        blockers.append(
            "Entry is flagged CONFLICT across reference dictionaries; confirm resolution with source evidence first"
        )
    if serialized["qa_status"] == "AI_GENERATED" and not confirm_ai_review:
        blockers.append(
            "AI-generated vocabulary must be reviewed and verified before publishing"
        )

    if not serialized["collocations"]:
        warnings.append("No collocations recorded yet")
    if not serialized["common_mistakes"]:
        warnings.append("No common learner mistakes recorded yet")

    return PublishGateResult(
        can_publish=len(blockers) == 0,
        blockers=blockers,
        warnings=warnings,
    )


def build_tags_payload(
    *,
    existing_tags: Any = None,
    topics: Optional[Sequence[str]] = None,
    qa_status: str = "NEEDS_REVIEW",
    publication_status: str = PUBLICATION_DRAFT,
    audit_status: Optional[str] = None,
    source: Optional[str] = None,
    source_reference: Optional[str] = None,
    review_notes: Optional[str] = None,
    reviewed_by: Optional[str] = None,
    reviewed_at: Optional[str] = None,
) -> dict[str, Any]:
    """Build canonical PortableJSON `tags` dict preserving QA/publication gates."""
    meta = extract_admin_vocab_metadata(existing_tags)
    raw_topics = list(topics) if topics is not None else meta["topics"]
    resolved_topics: list[str] = []
    for topic in raw_topics:
        canon = canonical_topic(str(topic))
        if canon in CANONICAL_TOPICS and canon not in resolved_topics:
            resolved_topics.append(canon)
    if not resolved_topics:
        resolved_topics = ["general"]

    resolved_qa = qa_status.strip().upper() if qa_status else meta["qa_status"]
    if resolved_qa not in ALLOWED_QA_STATUSES:
        resolved_qa = "NEEDS_REVIEW"

    resolved_pub = publication_status.strip().upper() if publication_status else meta["publication_status"]
    if resolved_pub not in ALLOWED_PUBLICATION_STATUSES:
        resolved_pub = PUBLICATION_DRAFT

    resolved_audit = audit_status.strip().upper() if audit_status else meta["audit_status"]
    if resolved_audit not in ALLOWED_AUDIT_STATUSES:
        resolved_audit = meta["audit_status"]

    resolved_source = (
        source.strip().upper()
        if source and source.strip()
        else (meta["provenance"] if meta["provenance"] != "LEGACY" else "ADMIN_AUTHORED")
    )
    resolved_ref = (
        source_reference.strip()
        if source_reference is not None and source_reference.strip()
        else meta["source_reference"]
    )

    payload: dict[str, Any] = {
        "tags": resolved_topics,
        "topic": resolved_topics[0],
        "source": resolved_source,
        "qa_status": resolved_qa,
        "publication_status": resolved_pub,
        "is_published": resolved_pub == PUBLICATION_PUBLISHED and resolved_qa == "VERIFIED",
    }
    if resolved_audit:
        payload["audit_status"] = resolved_audit
    if resolved_ref:
        payload["source_reference"] = resolved_ref
    if review_notes is not None and review_notes.strip():
        payload["review_notes"] = review_notes.strip()
    elif meta["review_notes"]:
        payload["review_notes"] = meta["review_notes"]
    if reviewed_by:
        payload["reviewed_by"] = reviewed_by
    elif meta["reviewed_by"]:
        payload["reviewed_by"] = meta["reviewed_by"]
    if reviewed_at:
        payload["reviewed_at"] = reviewed_at
    elif meta["reviewed_at"]:
        payload["reviewed_at"] = meta["reviewed_at"]
    return payload


def build_translation_payload(
    *,
    existing_translation: Any = None,
    vietnamese_meaning: Optional[str] = None,
    lemma: Optional[str] = None,
    inflections: Optional[Sequence[str]] = None,
    senses: Optional[Sequence[Mapping[str, Any]]] = None,
    examples_en: Optional[Sequence[str]] = None,
    examples_vi: Optional[Sequence[str]] = None,
    collocations: Optional[Sequence[str]] = None,
    common_mistakes: Optional[Sequence[Any]] = None,
    synonyms: Optional[Sequence[str]] = None,
    antonyms: Optional[Sequence[str]] = None,
    memory_tip: Optional[str] = None,
    source_attribution: Any = None,
    license_provenance: Any = None,
) -> dict[str, Any]:
    """Merge rich lexical fields into `VocabularyItem.translation` non-destructively."""
    merged: dict[str, Any] = (
        dict(existing_translation) if isinstance(existing_translation, Mapping) else {}
    )
    if vietnamese_meaning is not None:
        merged["vi"] = vietnamese_meaning.strip()
    if lemma is not None:
        merged["lemma"] = lemma.strip().lower()
    if inflections is not None:
        merged["inflections"] = [str(item).strip() for item in inflections if str(item).strip()]
    if senses is not None:
        merged["senses"] = [dict(s) for s in senses]
    if examples_en is not None:
        cleaned_en = [str(item).strip() for item in examples_en if str(item).strip()]
        merged["examples"] = cleaned_en
        merged["examples_en"] = cleaned_en
    if examples_vi is not None:
        merged["examples_vi"] = [str(item).strip() for item in examples_vi if str(item).strip()]
    if collocations is not None:
        merged["collocations"] = [str(item).strip() for item in collocations if str(item).strip()]
    if common_mistakes is not None:
        merged["common_mistakes"] = list(common_mistakes)
    if synonyms is not None:
        merged["synonyms"] = [str(item).strip() for item in synonyms if str(item).strip()]
    if antonyms is not None:
        merged["antonyms"] = [str(item).strip() for item in antonyms if str(item).strip()]
    if memory_tip is not None:
        cleaned_tip = memory_tip.strip()
        if cleaned_tip:
            merged["memory_tip"] = cleaned_tip
    if source_attribution is not None:
        merged["source_attribution"] = source_attribution
    if license_provenance is not None:
        merged["license_provenance"] = license_provenance
    return merged


_STAGING_CATALOG_CACHE: dict[tuple[str, int, int], dict[str, Any]] = {}
_STAGING_DEDUPED_CACHE: dict[tuple[str, int, int], tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]] = {}


def _stat_cache_key(target: Path) -> Optional[tuple[str, int, int]]:
    try:
        st = target.stat()
    except OSError:
        return None
    return (str(target.resolve()), st.st_mtime_ns, st.st_size)


def load_staging_catalog(path: Optional[Path] = None) -> dict[str, Any]:
    """Load curated staging catalog JSON from disk (safe empty fallback if missing)."""
    target = path or DEFAULT_STAGING_CATALOG_PATH
    if not target.exists():
        return {"metadata": {}, "records": [], "quarantined_blocked": []}
    key = _stat_cache_key(target)
    if key is not None and key in _STAGING_CATALOG_CACHE:
        cached = _STAGING_CATALOG_CACHE[key]
        return {
            "metadata": dict(cached["metadata"]),
            "records": cached["records"],
            "quarantined_blocked": cached["quarantined_blocked"],
        }

    with target.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if isinstance(data, list):
        parsed = {"metadata": {}, "records": data, "quarantined_blocked": []}
    else:
        meta = data.get("metadata") or {}
        quarantined = list(data.get("quarantined_blocked") or meta.get("quarantined_blocked") or [])
        parsed = {
            "metadata": meta,
            "records": list(data.get("records") or []),
            "quarantined_blocked": quarantined,
        }
    if key is not None:
        _STAGING_CATALOG_CACHE.clear()
        _STAGING_CATALOG_CACHE[key] = parsed
    return {
        "metadata": dict(parsed["metadata"]),
        "records": parsed["records"],
        "quarantined_blocked": parsed["quarantined_blocked"],
    }


def get_cached_staging_deduped(
    path: Optional[Path] = None,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Return `(catalog, valid_records, rejected_records)` cached by file mtime/size."""
    target = path or DEFAULT_STAGING_CATALOG_PATH
    catalog = load_staging_catalog(target)
    key = _stat_cache_key(target)
    if key is not None and key in _STAGING_DEDUPED_CACHE:
        valid_records, rejected_records, _stats = _STAGING_DEDUPED_CACHE[key]
        return catalog, valid_records, rejected_records

    valid_records, rejected_records = deduplicate_lexical_records(
        catalog["records"],
        allow_verified=False,
    )
    staging_by_cefr: dict[str, dict[str, int]] = {
        lvl: {
            "total": 0,
            "CONFIRMED_SOURCE": 0,
            "CONFLICT": 0,
            "BLOCKED": 0,
            "NEEDS_REVIEW": 0,
            "DRAFT": 0,
        }
        for lvl in CEFR_LEVELS
    }
    staging_audit_totals: Counter[str] = Counter()
    staging_qa_totals: Counter[str] = Counter()
    staging_topic_totals: Counter[str] = Counter()

    for rec in valid_records:
        lvl = rec["cefr_level"]
        audit = rec.get("audit_status") or "CONFIRMED_SOURCE"
        qa = rec["qa_status"]
        pub = rec["publication_status"]
        staging_by_cefr[lvl]["total"] += 1
        staging_by_cefr[lvl][audit] = staging_by_cefr[lvl].get(audit, 0) + 1
        if qa == "NEEDS_REVIEW":
            staging_by_cefr[lvl]["NEEDS_REVIEW"] += 1
        if pub == PUBLICATION_DRAFT:
            staging_by_cefr[lvl]["DRAFT"] += 1
        staging_audit_totals[audit] += 1
        staging_qa_totals[qa] += 1
        for topic in rec.get("topic_tags") or []:
            staging_topic_totals[topic] += 1

    stats = {
        "staging_by_cefr": staging_by_cefr,
        "staging_audit_totals": staging_audit_totals,
        "staging_qa_totals": staging_qa_totals,
        "staging_topic_totals": staging_topic_totals,
    }
    if key is not None:
        _STAGING_DEDUPED_CACHE.clear()
        _STAGING_DEDUPED_CACHE[key] = (valid_records, rejected_records, stats)
    return catalog, valid_records, rejected_records


def compute_staging_summary(
    *,
    db_items: Sequence[Any] = (),
    staging_path: Optional[Path] = None,
) -> dict[str, Any]:
    """Compute exact counts by CEFR level, QA status, publication status, and audit flag."""
    target = staging_path or DEFAULT_STAGING_CATALOG_PATH
    catalog, valid_records, rejected_records = get_cached_staging_deduped(target)
    raw_records = catalog["records"]
    key = _stat_cache_key(target)
    if key is not None and key in _STAGING_DEDUPED_CACHE:
        cached_stats = _STAGING_DEDUPED_CACHE[key][2]
        staging_by_cefr = cached_stats["staging_by_cefr"]
        staging_audit_totals = cached_stats["staging_audit_totals"]
        staging_qa_totals = cached_stats["staging_qa_totals"]
        staging_topic_totals = cached_stats["staging_topic_totals"]
    else:
        staging_by_cefr = {
            lvl: {
                "total": 0,
                "CONFIRMED_SOURCE": 0,
                "CONFLICT": 0,
                "BLOCKED": 0,
                "NEEDS_REVIEW": 0,
                "DRAFT": 0,
            }
            for lvl in CEFR_LEVELS
        }
        staging_audit_totals = Counter()
        staging_qa_totals = Counter()
        staging_topic_totals = Counter()

    db_by_cefr: dict[str, dict[str, int]] = {
        lvl: {
            "total": 0,
            "PUBLISHED": 0,
            "DRAFT": 0,
            "QUARANTINED": 0,
            "VERIFIED": 0,
            "NEEDS_REVIEW": 0,
            "AI_GENERATED": 0,
            "UNREVIEWED": 0,
        }
        for lvl in CEFR_LEVELS
    }
    db_pub_totals: Counter[str] = Counter()
    db_qa_totals: Counter[str] = Counter()
    db_audit_totals: Counter[str] = Counter()
    incomplete_count = 0

    for item in db_items:
        serialized = serialize_admin_vocabulary_item(item)
        lvl = serialized["cefr_level"]
        if lvl not in db_by_cefr:
            continue
        pub = serialized["publication_status"]
        qa = serialized["qa_status"]
        audit = serialized["audit_status"]
        db_by_cefr[lvl]["total"] += 1
        db_by_cefr[lvl][pub] = db_by_cefr[lvl].get(pub, 0) + 1
        db_by_cefr[lvl][qa] = db_by_cefr[lvl].get(qa, 0) + 1
        db_pub_totals[pub] += 1
        db_qa_totals[qa] += 1
        if audit:
            db_audit_totals[audit] += 1
        if not serialized["is_complete"]:
            incomplete_count += 1

    verified_published_count = db_pub_totals.get(PUBLICATION_PUBLISHED, 0)
    cefr_progress: dict[str, dict[str, Any]] = {}
    for lvl in CEFR_LEVELS:
        target = CEFR_TARGET_COUNTS[lvl]
        published_lvl = db_by_cefr[lvl].get(PUBLICATION_PUBLISHED, 0)
        staged_lvl = staging_by_cefr[lvl].get("total", 0)
        cefr_progress[lvl] = {
            "target": target,
            "verified_published": published_lvl,
            "staged_valid": staged_lvl,
            "progress_pct": round((published_lvl / target) * 100, 2) if target else 0.0,
        }

    return {
        "target_verified_count": TARGET_VERIFIED_VOCABULARY_COUNT,
        "target_note": "Project vocabulary scale goal (7,000 CEFR-verified headwords)",
        "cefr_targets": dict(CEFR_TARGET_COUNTS),
        "cefr_progress": cefr_progress,
        "verified_progress_pct": round((verified_published_count / TARGET_VERIFIED_VOCABULARY_COUNT) * 100, 2),
        "live_db": {
            "total": len(db_items),
            "incomplete_count": incomplete_count,
            "by_publication_status": {
                PUBLICATION_PUBLISHED: db_pub_totals.get(PUBLICATION_PUBLISHED, 0),
                PUBLICATION_DRAFT: db_pub_totals.get(PUBLICATION_DRAFT, 0),
                PUBLICATION_QUARANTINED: db_pub_totals.get(PUBLICATION_QUARANTINED, 0),
            },
            "by_qa_status": {
                "VERIFIED": db_qa_totals.get("VERIFIED", 0),
                "NEEDS_REVIEW": db_qa_totals.get("NEEDS_REVIEW", 0),
                "AI_GENERATED": db_qa_totals.get("AI_GENERATED", 0),
                "UNREVIEWED": db_qa_totals.get("UNREVIEWED", 0),
            },
            "by_audit_status": {
                "CONFIRMED_SOURCE": db_audit_totals.get("CONFIRMED_SOURCE", 0),
                "CONFLICT": db_audit_totals.get("CONFLICT", 0),
                "BLOCKED": db_audit_totals.get("BLOCKED", 0),
            },
            "by_cefr": db_by_cefr,
        },
        "staging_catalog": {
            "path": str(DEFAULT_STAGING_CATALOG_PATH.relative_to(Path(__file__).resolve().parents[2])).replace("\\", "/"),
            "metadata": catalog["metadata"],
            "total_raw": len(raw_records),
            "valid_count": len(valid_records),
            "rejected_count": len(rejected_records),
            "quarantined_blocked_count": len(catalog.get("quarantined_blocked") or []),
            "quarantined_blocked": list(catalog.get("quarantined_blocked") or []),
            "rejected_samples": rejected_records[:10],
            "by_qa_status": dict(staging_qa_totals),
            "by_verification_status": {
                "VERIFIED": staging_qa_totals.get("VERIFIED", 0),
                "NEEDS_REVIEW": staging_qa_totals.get("NEEDS_REVIEW", 0),
                "AI_GENERATED": staging_qa_totals.get("AI_GENERATED", 0),
                "UNREVIEWED": staging_qa_totals.get("UNREVIEWED", 0),
            },
            "by_audit_status": {
                "CONFIRMED_SOURCE": staging_audit_totals.get("CONFIRMED_SOURCE", 0),
                "CONFLICT": staging_audit_totals.get("CONFLICT", 0),
                "BLOCKED": staging_audit_totals.get("BLOCKED", 0),
            },
            "by_topic": dict(staging_topic_totals),
            "by_cefr": staging_by_cefr,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
