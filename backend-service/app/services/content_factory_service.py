"""Reusable 10-stage CEFR Content Factory pipeline with checkpoint/resume and near-dup gating.

Pipeline stages:
  1. SOURCE               - Accept normalized or raw RichVocabTuple/dict candidates
  2. LICENSE_CHECK        - Require non-empty, redistribution-safe license metadata
  3. NORMALIZE            - Normalize casing, IPA formatting, topic tags, POS
  4. DEDUPLICATE          - Deduplicate by key + near-dup hash + Jaccard >= 0.85 clone rejection
  5. CEFR_CLASSIFICATION  - Verify A1-C2 tag alignment (project scale targets: 500..2000)
  6. ENRICH               - Verify/enforce IPA, inflections, senses, bilingual examples, collocations, mistakes, synonyms, antonyms, memory tips
  7. VALIDATE             - Run validate_lexical_record strict checks (0 placeholders, 0 mojibake)
  8. STAGING              - Lock qa_status='NEEDS_REVIEW' & publication_status='DRAFT' (no auto-VERIFIED)
  9. HUMAN_REVIEW         - Expose review-readiness metadata for Admin QA operators
 10. PUBLISH              - Delegate promotion strictly to check_publish_gate
"""

from __future__ import annotations

import json
import math
import uuid
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from app.core.cefr_vocabulary_data import AUDIT_STATUS_CONFIRMED_SOURCE
from app.services.content_publication_policy import PUBLICATION_DRAFT
from app.services.unified_content_service import (
    _STOPWORDS,
    _normalized_tokens_for_similarity,
    compute_near_dup_hash,
    token_jaccard_similarity,
)
from app.services.vocabulary_catalog_policy import canonical_topic, is_placeholder_definition
from app.services.vocabulary_staging_service import (
    CANONICAL_TOPICS,
    CEFR_LEVELS,
    CEFR_TARGET_COUNTS,
    PublishGateResult,
    TARGET_VERIFIED_VOCABULARY_COUNT,
    check_publish_gate,
    validate_lexical_record,
)

PIPELINE_STAGES: tuple[str, ...] = (
    "SOURCE",
    "LICENSE_CHECK",
    "NORMALIZE",
    "DEDUPLICATE",
    "CEFR_CLASSIFICATION",
    "ENRICH",
    "VALIDATE",
    "STAGING",
    "HUMAN_REVIEW",
    "PUBLISH",
)

NEAR_DUP_JACCARD_THRESHOLD = 0.85

_FORBIDDEN_LICENSE_MARKERS = (
    "all rights reserved",
    "copyrighted copy",
    "copied verbatim",
    "unlicensed",
    "pirated",
    "do not redistribute",
)


def _record_key(word: str, part_of_speech: str) -> str:
    return f"{word.strip().casefold()}|{part_of_speech.strip().lower()}"


@dataclass(frozen=True)
class NearDuplicateMatch:
    is_duplicate: bool
    near_dup_hash: str
    reason: Optional[str] = None
    matched_key: Optional[str] = None
    similarity: float = 0.0


class NearDuplicateIndex:
    """Fast exact-lossless near-duplicate detector using hash + inverted Jaccard index.

    Uses `compute_near_dup_hash` and `token_jaccard_similarity` from
    `app.services.unified_content_service`. Exact mathematical overlap bound:
    if `|A ∩ B| / |A ∪ B| >= threshold`, then `|A ∩ B| >= ceil(threshold * |A|)`.
    """

    def __init__(self, threshold: float = NEAR_DUP_JACCARD_THRESHOLD) -> None:
        self.threshold = float(threshold)
        self.seen_hashes: dict[str, str] = {}
        self.entries: list[tuple[str, str, frozenset[str]]] = []
        self.inverted: dict[str, list[int]] = defaultdict(list)

    @staticmethod
    def _meaningful_tokens(text_value: str) -> frozenset[str]:
        return frozenset(_normalized_tokens_for_similarity(text_value)) - _STOPWORDS

    def check(
        self,
        text_value: str,
        *,
        content_type: str = "",
        sub_mode: str | None = None,
        check_jaccard: bool = True,
        min_jaccard_tokens: int = 3,
    ) -> NearDuplicateMatch:
        nd_hash = compute_near_dup_hash(
            text_value,
            content_type=content_type,
            sub_mode=sub_mode,
        )
        if nd_hash in self.seen_hashes:
            return NearDuplicateMatch(
                is_duplicate=True,
                near_dup_hash=nd_hash,
                reason="near_dup_hash_collision",
                matched_key=self.seen_hashes[nd_hash],
                similarity=1.0,
            )

        if check_jaccard:
            tokens = self._meaningful_tokens(text_value)
            if len(tokens) >= min_jaccard_tokens:
                min_overlap = math.ceil(self.threshold * len(tokens))
                overlap_counts: Counter[int] = Counter()
                for tok in tokens:
                    for idx in self.inverted.get(tok, ()):
                        overlap_counts[idx] += 1

                for idx, count in overlap_counts.items():
                    if count < min_overlap:
                        continue
                    cand_key, cand_text, cand_tokens = self.entries[idx]
                    if len(cand_tokens) < min_jaccard_tokens:
                        continue
                    sim = token_jaccard_similarity(text_value, cand_text)
                    if sim >= self.threshold:
                        return NearDuplicateMatch(
                            is_duplicate=True,
                            near_dup_hash=nd_hash,
                            reason="token_jaccard_near_duplicate",
                            matched_key=cand_key,
                            similarity=round(sim, 4),
                        )

        return NearDuplicateMatch(is_duplicate=False, near_dup_hash=nd_hash)

    def register(
        self,
        item_key: str,
        text_value: str,
        *,
        content_type: str = "",
        sub_mode: str | None = None,
        near_dup_hash: str | None = None,
    ) -> str:
        nd_hash = near_dup_hash or compute_near_dup_hash(
            text_value,
            content_type=content_type,
            sub_mode=sub_mode,
        )
        self.seen_hashes.setdefault(nd_hash, item_key)
        tokens = self._meaningful_tokens(text_value)
        idx = len(self.entries)
        self.entries.append((item_key, text_value, tokens))
        for tok in tokens:
            self.inverted[tok].append(idx)
        return nd_hash

    def check_and_register(
        self,
        item_key: str,
        text_value: str,
        *,
        content_type: str = "",
        sub_mode: str | None = None,
        check_jaccard: bool = True,
        min_jaccard_tokens: int = 3,
    ) -> NearDuplicateMatch:
        match = self.check(
            text_value,
            content_type=content_type,
            sub_mode=sub_mode,
            check_jaccard=check_jaccard,
            min_jaccard_tokens=min_jaccard_tokens,
        )
        if match.is_duplicate:
            return match
        self.register(
            item_key,
            text_value,
            content_type=content_type,
            sub_mode=sub_mode,
            near_dup_hash=match.near_dup_hash,
        )
        return match


def check_license_provenance(record: Mapping[str, Any]) -> tuple[bool, Optional[str]]:
    """Verify source attribution & redistribution-safe license metadata."""
    source_attr = record.get("source_attribution")
    license_prov = record.get("license_provenance")

    if isinstance(source_attr, str):
        has_source = bool(source_attr.strip()) and not is_placeholder_definition(source_attr)
        source_text = source_attr.lower()
    elif isinstance(source_attr, Mapping):
        primary = str(
            source_attr.get("primary_source")
            or source_attr.get("source_name")
            or source_attr.get("reference")
            or ""
        ).strip()
        has_source = bool(primary) and not is_placeholder_definition(primary)
        source_text = " ".join(str(v) for v in source_attr.values()).lower()
    else:
        has_source = False
        source_text = ""

    if not has_source:
        return False, "Missing or placeholder source_attribution"

    if isinstance(license_prov, str):
        lic_text = license_prov.strip().lower()
        if not lic_text or is_placeholder_definition(lic_text):
            return False, "Missing or placeholder license_provenance"
        if any(marker in lic_text for marker in _FORBIDDEN_LICENSE_MARKERS):
            return False, "Copyrighted or non-redistributable license_provenance"
        return True, None

    if isinstance(license_prov, Mapping):
        lic_desc = str(license_prov.get("license") or "").strip()
        if not lic_desc or is_placeholder_definition(lic_desc):
            return False, "Missing license description in license_provenance"
        if license_prov.get("redistribution_safe") is False:
            return False, "redistribution_safe=False blocks redistribution"
        combined = f"{lic_desc} {license_prov.get('copyright_status', '')} {source_text}".lower()
        if any(marker in combined for marker in _FORBIDDEN_LICENSE_MARKERS):
            return False, "Copyrighted or non-redistributable provenance marker detected"
        return True, None

    return False, "license_provenance is missing or malformed"


def _normalize_candidate(candidate: Mapping[str, Any]) -> dict[str, Any]:
    raw = dict(candidate)
    word = str(raw.get("word") or "").strip()
    pos = str(raw.get("part_of_speech") or "noun").strip().lower()
    cefr = str(raw.get("cefr_level") or "").strip().upper()
    lemma = str(raw.get("lemma") or word).strip().lower()

    raw_topics = raw.get("topic_tags") or ["general"]
    topics: list[str] = []
    if isinstance(raw_topics, Sequence) and not isinstance(raw_topics, (str, bytes)):
        for topic in raw_topics:
            canon = canonical_topic(str(topic))
            if canon in CANONICAL_TOPICS and canon not in topics:
                topics.append(canon)
    if not topics:
        topics = ["general"]

    raw["word"] = word
    raw["lemma"] = lemma
    raw["part_of_speech"] = pos
    raw["cefr_level"] = cefr
    raw["topic_tags"] = topics
    # Stage 8 invariant: never auto-promote to VERIFIED or PUBLISHED in staging.
    raw["qa_status"] = "NEEDS_REVIEW"
    raw["publication_status"] = PUBLICATION_DRAFT
    raw.setdefault("audit_status", AUDIT_STATUS_CONFIRMED_SOURCE)
    raw.setdefault(
        "source_attribution",
        {
            "primary_source": "LexiLingo Editorial Authoring (Public CEFR Descriptor Alignment)",
            "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
        },
    )
    return raw


@dataclass
class ContentFactoryCheckpoint:
    run_id: str
    batch_size: int
    last_completed_batch: int = -1
    processed_keys: list[str] = field(default_factory=list)
    stage_counts: dict[str, int] = field(default_factory=lambda: {stage: 0 for stage in PIPELINE_STAGES})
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
            "processed_keys": list(self.processed_keys),
            "stage_counts": dict(self.stage_counts),
            "rejected_reasons": list(self.rejected_reasons),
            "duplicate_rejections": list(self.duplicate_rejections),
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "accepted_records": list(self.accepted_records),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "ContentFactoryCheckpoint":
        counts = {stage: 0 for stage in PIPELINE_STAGES}
        for stage, count in (payload.get("stage_counts") or {}).items():
            if stage in counts:
                counts[stage] = int(count)
        return cls(
            run_id=str(payload.get("run_id") or uuid.uuid4().hex[:12]),
            batch_size=max(1, int(payload.get("batch_size") or 50)),
            last_completed_batch=int(payload.get("last_completed_batch", -1)),
            processed_keys=[str(k) for k in (payload.get("processed_keys") or [])],
            stage_counts=counts,
            rejected_reasons=list(payload.get("rejected_reasons") or []),
            duplicate_rejections=list(payload.get("duplicate_rejections") or []),
            near_duplicates_rejected=int(payload.get("near_duplicates_rejected") or 0),
            accepted_records=list(payload.get("accepted_records") or []),
            updated_at=str(payload.get("updated_at") or datetime.now(timezone.utc).isoformat()),
        )


def save_checkpoint(checkpoint: ContentFactoryCheckpoint, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(
        json.dumps(checkpoint.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_path.replace(path)


def load_checkpoint(path: Path) -> ContentFactoryCheckpoint:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return ContentFactoryCheckpoint.from_dict(payload)


@dataclass
class ContentFactoryRunResult:
    run_id: str
    resumed_from_batch: int
    total_candidates: int
    batches_processed: int
    accepted_count: int
    rejected_count: int
    near_duplicates_rejected: int
    stage_counts: dict[str, int]
    by_cefr: dict[str, int]
    rejected_reasons: list[dict[str, Any]]
    duplicate_rejections: list[dict[str, Any]]
    accepted_records: list[dict[str, Any]]

    def build_duplicate_report(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "content_type": "vocabulary",
            "total_candidates": self.total_candidates,
            "accepted_count": self.accepted_count,
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "total_duplicate_rejections": len(self.duplicate_rejections),
            "similarity_threshold": NEAR_DUP_JACCARD_THRESHOLD,
            "rejections": list(self.duplicate_rejections[:100]),
        }

    def summary(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "resumed_from_batch": self.resumed_from_batch,
            "total_candidates": self.total_candidates,
            "batches_processed": self.batches_processed,
            "accepted_count": self.accepted_count,
            "rejected_count": self.rejected_count,
            "near_duplicates_rejected": self.near_duplicates_rejected,
            "stage_counts": self.stage_counts,
            "by_cefr": self.by_cefr,
            "project_targets": dict(CEFR_TARGET_COUNTS),
            "target_verified_vocabulary": TARGET_VERIFIED_VOCABULARY_COUNT,
            "rejected_samples": self.rejected_reasons[:20],
            "duplicate_samples": self.duplicate_rejections[:20],
        }


class ContentFactoryPipeline:
    """Deterministic multi-stage CEFR vocabulary factory with checkpoint/resume & clone rejection."""

    stages: tuple[str, ...] = PIPELINE_STAGES

    @staticmethod
    def _record_rejection(
        checkpoint: ContentFactoryCheckpoint,
        stage: str,
        word: str,
        reason: str,
    ) -> None:
        checkpoint.rejected_reasons.append(
            {
                "stage": stage,
                "word": word,
                "reason": reason,
            }
        )

    @staticmethod
    def _vocab_identity_text(record: Mapping[str, Any]) -> str:
        word = str(record.get("word") or "").strip()
        definition = str(record.get("definition") or "").strip()
        return f"{word} {definition}".strip()

    def run(
        self,
        candidates: Sequence[Mapping[str, Any]],
        *,
        existing_keys: Iterable[tuple[str, str]] = (),
        batch_size: int = 50,
        checkpoint_path: Optional[Path] = None,
        resume: bool = False,
        dry_run: bool = False,
        validate_only: bool = False,
        strict_example_near_dup: bool = False,
        similarity_threshold: float = NEAR_DUP_JACCARD_THRESHOLD,
    ) -> ContentFactoryRunResult:
        effective_batch_size = max(1, int(batch_size))
        resumed_from_batch = -1

        if resume and checkpoint_path and checkpoint_path.exists():
            checkpoint = load_checkpoint(checkpoint_path)
            resumed_from_batch = checkpoint.last_completed_batch
        else:
            checkpoint = ContentFactoryCheckpoint(
                run_id=uuid.uuid4().hex[:12],
                batch_size=effective_batch_size,
            )

        seen_keys: set[str] = {
            _record_key(word, pos) for word, pos in existing_keys
        }
        seen_keys.update(checkpoint.processed_keys)

        identity_index = NearDuplicateIndex(threshold=similarity_threshold)
        example_index = NearDuplicateIndex(threshold=similarity_threshold)

        for accepted in checkpoint.accepted_records:
            acc_key = _record_key(
                str(accepted.get("word") or ""),
                str(accepted.get("part_of_speech") or "noun"),
            )
            seen_keys.add(acc_key)
            identity_index.register(
                acc_key,
                self._vocab_identity_text(accepted),
                content_type="vocabulary",
                sub_mode=str(accepted.get("part_of_speech") or "noun"),
            )
            if strict_example_near_dup:
                for ex in accepted.get("examples_en") or ():
                    if str(ex).strip():
                        example_index.register(
                            acc_key,
                            str(ex).strip(),
                            content_type="vocabulary_example",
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

            for item in batch_items:
                word_hint = str((item or {}).get("word") or "<missing>").strip()
                checkpoint.stage_counts["SOURCE"] += 1

                # Stage 2: LICENSE_CHECK
                lic_ok, lic_error = check_license_provenance(item)
                if not lic_ok:
                    self._record_rejection(checkpoint, "LICENSE_CHECK", word_hint, lic_error or "License check failed")
                    continue
                checkpoint.stage_counts["LICENSE_CHECK"] += 1

                # Stage 3: NORMALIZE
                normalized_input = _normalize_candidate(item)
                checkpoint.stage_counts["NORMALIZE"] += 1

                # Stage 4: DEDUPLICATE (exact key + near-dup hash + Jaccard >= 0.85)
                key = _record_key(normalized_input["word"], normalized_input["part_of_speech"])
                if key in seen_keys:
                    reason = f"Duplicate lexical key '{key}'"
                    self._record_rejection(checkpoint, "DEDUPLICATE", normalized_input["word"], reason)
                    checkpoint.duplicate_rejections.append(
                        {
                            "stage": "DEDUPLICATE",
                            "item_key": key,
                            "reason": "exact_lexical_key_duplicate",
                            "matched_key": key,
                            "similarity": 1.0,
                        }
                    )
                    continue

                identity_text = self._vocab_identity_text(normalized_input)
                id_match = identity_index.check(
                    identity_text,
                    content_type="vocabulary",
                    sub_mode=normalized_input["part_of_speech"],
                )
                if id_match.is_duplicate:
                    reason = (
                        f"Near-duplicate lexical record ({id_match.reason}, "
                        f"matched='{id_match.matched_key}', similarity={id_match.similarity})"
                    )
                    self._record_rejection(checkpoint, "DEDUPLICATE", normalized_input["word"], reason)
                    checkpoint.near_duplicates_rejected += 1
                    checkpoint.duplicate_rejections.append(
                        {
                            "stage": "DEDUPLICATE",
                            "item_key": key,
                            "reason": id_match.reason,
                            "matched_key": id_match.matched_key,
                            "similarity": id_match.similarity,
                            "near_dup_hash": id_match.near_dup_hash,
                        }
                    )
                    continue

                if strict_example_near_dup:
                    raw_examples = normalized_input.get("examples_en") or []
                    ex_dup: Optional[NearDuplicateMatch] = None
                    for ex in raw_examples:
                        ex_str = str(ex).strip()
                        if ex_str:
                            m = example_index.check(ex_str, content_type="vocabulary_example")
                            if m.is_duplicate:
                                ex_dup = m
                                break
                    if ex_dup is not None:
                        reason = (
                            f"Near-duplicate example sentence ({ex_dup.reason}, "
                            f"matched='{ex_dup.matched_key}', similarity={ex_dup.similarity})"
                        )
                        self._record_rejection(checkpoint, "DEDUPLICATE", normalized_input["word"], reason)
                        checkpoint.near_duplicates_rejected += 1
                        checkpoint.duplicate_rejections.append(
                            {
                                "stage": "DEDUPLICATE",
                                "item_key": key,
                                "reason": ex_dup.reason,
                                "matched_key": ex_dup.matched_key,
                                "similarity": ex_dup.similarity,
                                "near_dup_hash": ex_dup.near_dup_hash,
                            }
                        )
                        continue

                seen_keys.add(key)
                checkpoint.processed_keys.append(key)
                identity_index.register(
                    key,
                    identity_text,
                    content_type="vocabulary",
                    sub_mode=normalized_input["part_of_speech"],
                    near_dup_hash=id_match.near_dup_hash,
                )
                if strict_example_near_dup:
                    for ex in normalized_input.get("examples_en") or ():
                        ex_str = str(ex).strip()
                        if ex_str:
                            example_index.register(key, ex_str, content_type="vocabulary_example")
                checkpoint.stage_counts["DEDUPLICATE"] += 1

                # Stage 5: CEFR_CLASSIFICATION
                if normalized_input["cefr_level"] not in CEFR_LEVELS:
                    self._record_rejection(
                        checkpoint,
                        "CEFR_CLASSIFICATION",
                        normalized_input["word"],
                        f"Unsupported CEFR level '{normalized_input['cefr_level']}'",
                    )
                    continue
                checkpoint.stage_counts["CEFR_CLASSIFICATION"] += 1

                # Stage 6: ENRICH check (require complete bilingual examples, collocations, synonyms, antonyms list, memory tip)
                if (
                    not normalized_input.get("synonyms")
                    or normalized_input.get("antonyms") is None
                    or not str(normalized_input.get("memory_tip") or "").strip()
                ):
                    self._record_rejection(
                        checkpoint,
                        "ENRICH",
                        normalized_input["word"],
                        "Missing enrichment fields (synonyms, antonyms list, or memory_tip)",
                    )
                    continue
                checkpoint.stage_counts["ENRICH"] += 1

                # Stage 7: VALIDATE
                validation = validate_lexical_record(normalized_input, allow_verified=False)
                if not validation.valid or validation.normalized is None:
                    self._record_rejection(
                        checkpoint,
                        "VALIDATE",
                        normalized_input["word"],
                        "; ".join(validation.errors) or "Lexical validation failed",
                    )
                    continue
                checkpoint.stage_counts["VALIDATE"] += 1

                # Stage 8: STAGING (strictly NEEDS_REVIEW + DRAFT; Stage 9/10 stay gated for human Admin QA)
                staged = dict(validation.normalized)
                staged["qa_status"] = "NEEDS_REVIEW"
                staged["publication_status"] = PUBLICATION_DRAFT
                staged["near_dup_hash"] = id_match.near_dup_hash
                checkpoint.accepted_records.append(staged)
                checkpoint.stage_counts["STAGING"] += 1

            checkpoint.last_completed_batch = batch_index
            if checkpoint_path and not dry_run and not validate_only:
                save_checkpoint(checkpoint, checkpoint_path)

        cefr_counter = Counter(rec["cefr_level"] for rec in checkpoint.accepted_records)
        by_cefr = {lvl: cefr_counter.get(lvl, 0) for lvl in CEFR_LEVELS}
        return ContentFactoryRunResult(
            run_id=checkpoint.run_id,
            resumed_from_batch=resumed_from_batch,
            total_candidates=total,
            batches_processed=batches_processed,
            accepted_count=len(checkpoint.accepted_records),
            rejected_count=len(checkpoint.rejected_reasons),
            near_duplicates_rejected=checkpoint.near_duplicates_rejected,
            stage_counts=dict(checkpoint.stage_counts),
            by_cefr=by_cefr,
            rejected_reasons=list(checkpoint.rejected_reasons),
            duplicate_rejections=list(checkpoint.duplicate_rejections),
            accepted_records=list(checkpoint.accepted_records),
        )

    @staticmethod
    def inspect_human_review_gate(item: Any) -> dict[str, Any]:
        """Stage 9 (HUMAN_REVIEW): summarize pending QA blockers before publish."""
        gate = check_publish_gate(item)
        return {
            "stage": "HUMAN_REVIEW",
            "ready_for_approval": gate.can_publish,
            "blockers": gate.blockers,
            "warnings": gate.warnings,
        }

    @staticmethod
    def check_publish_readiness(
        item: Any,
        *,
        resolve_audit_conflict: bool = False,
        confirm_ai_review: bool = False,
    ) -> PublishGateResult:
        """Stage 10 (PUBLISH): enforce explicit publish gate (no auto-publish)."""
        return check_publish_gate(
            item,
            resolve_audit_conflict=resolve_audit_conflict,
            confirm_ai_review=confirm_ai_review,
        )
