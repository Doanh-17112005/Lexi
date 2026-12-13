"""Build & validate the 8-type beta CEFR Content Bank staging JSONs and reports.

Generates modular staging JSON banks under `app/data/content_bank/` for:
  - vocabulary (>= 1,500)
  - sentence   (>= 2,000)
  - grammar    (>= 1,000)
  - speaking   (>= 500, all 12 modes covered)
  - listening  (>= 150)
  - reading    (>= 100)
  - writing    (>= 100)
  - dialogue   (>= 200)

Strictly preserves `qa_status="NEEDS_REVIEW"` and `publication_status="DRAFT"`.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.data.content_bank.dialogues_corpus import build_dialogue_items
from app.data.content_bank.grammar_corpus import build_grammar_items
from app.data.content_bank.listening_corpus import build_listening_items
from app.data.content_bank.reading_corpus import build_reading_items
from app.data.content_bank.sentences_corpus import build_sentence_items
from app.data.content_bank.speaking_corpus import build_speaking_items
from app.data.content_bank.writing_corpus import build_writing_items
from app.services.content_factory_service import PUBLICATION_DRAFT
from app.services.multiskill_factory_service import (
    BETA_CONTENT_TARGETS,
    MultiSkillFactoryPipeline,
    MultiSkillRunResult,
    SPEAKING_MODES,
    vocab_record_to_content_bank_item,
)

DEFAULT_VOCAB_STAGING_PATH = BACKEND_ROOT / "app" / "data" / "cefr_vocab_staging.json"
DEFAULT_OUTPUT_DIR = BACKEND_ROOT / "app" / "data" / "content_bank"
DEFAULT_LEGACY_MULTISKILL_PATH = BACKEND_ROOT / "app" / "data" / "cefr_multiskill_staging.json"

CONTENT_BANK_OUTPUT_FILES: dict[str, str] = {
    "vocabulary": "vocabulary_staging.json",
    "sentence": "sentences_staging.json",
    "grammar": "grammar_staging.json",
    "speaking": "speaking_staging.json",
    "listening": "listening_staging.json",
    "reading": "reading_staging.json",
    "writing": "writing_staging.json",
    "dialogue": "dialogues_staging.json",
}


def load_vocab_bank_candidates(vocab_staging_path: Path = DEFAULT_VOCAB_STAGING_PATH) -> list[dict[str, Any]]:
    """Convert validated `cefr_vocab_staging.json` headwords into ContentBankItem dicts."""
    data = json.loads(Path(vocab_staging_path).read_text(encoding="utf-8"))
    records = list(data.get("records") or [])
    return [vocab_record_to_content_bank_item(rec) for rec in records]


def build_all_content_bank_candidates(
    vocab_staging_path: Path = DEFAULT_VOCAB_STAGING_PATH,
) -> list[dict[str, Any]]:
    """Collect raw candidate items across all 8 beta Content Bank types."""
    return [
        *load_vocab_bank_candidates(vocab_staging_path),
        *build_sentence_items(),
        *build_grammar_items(),
        *build_speaking_items(),
        *build_listening_items(),
        *build_reading_items(),
        *build_writing_items(),
        *build_dialogue_items(),
    ]


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def _sync_legacy_multiskill_summary(
    summary_report: dict[str, Any],
    legacy_path: Path = DEFAULT_LEGACY_MULTISKILL_PATH,
) -> None:
    """Refresh `cefr_multiskill_staging.json` cleanly while embedding beta bank summary metadata."""
    try:
        from scripts.build_multiskill_staging import build_multiskill_catalog_payload

        payload = build_multiskill_catalog_payload()
    except Exception:
        if legacy_path.exists():
            payload = json.loads(legacy_path.read_text(encoding="utf-8"))
        else:
            return

    meta = dict(payload.get("metadata") or {})
    meta["beta_content_bank_summary"] = {
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "total_staged_items": summary_report["accepted_count"],
        "by_content_type": summary_report["by_content_type"],
        "beta_targets": summary_report["beta_targets"],
        "near_duplicates_rejected": summary_report["near_duplicates_rejected"],
        "qa_policy": summary_report["qa_policy"],
    }
    payload["metadata"] = meta
    _atomic_write_json(legacy_path, payload)


def run_content_bank_build(
    *,
    vocab_staging_path: Path = DEFAULT_VOCAB_STAGING_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    checkpoint_path: Path | None = None,
    resume: bool = False,
    batch_size: int = 250,
    validate_only: bool = False,
    dry_run: bool = False,
    sync_legacy: bool = True,
) -> tuple[MultiSkillRunResult, dict[str, Any], dict[str, Any]]:
    """Validate, deduplicate, and optionally write all modular Content Bank staging JSONs."""
    candidates = build_all_content_bank_candidates(vocab_staging_path=vocab_staging_path)
    pipeline = MultiSkillFactoryPipeline()
    result = pipeline.run(
        candidates,
        batch_size=batch_size,
        checkpoint_path=checkpoint_path,
        resume=resume,
        dry_run=dry_run,
        validate_only=validate_only,
    )

    summary_report = result.build_quality_report()
    duplicate_report = result.build_duplicate_report()

    # Add speaking-mode & exercise-type diagnostics to summary report.
    speaking_items = [r for r in result.accepted_records if r["content_type"] == "speaking"]
    speaking_modes_dist = dict(Counter(str(r.get("sub_mode") or "") for r in speaking_items))
    grammar_items = [r for r in result.accepted_records if r["content_type"] == "grammar"]
    grammar_types_dist = dict(Counter(str(r.get("sub_mode") or "") for r in grammar_items))
    summary_report["speaking_mode_counts"] = {mode: speaking_modes_dist.get(mode, 0) for mode in SPEAKING_MODES}
    summary_report["all_12_speaking_modes_covered"] = all(
        summary_report["speaking_mode_counts"].get(mode, 0) >= 1 for mode in SPEAKING_MODES
    )
    summary_report["grammar_exercise_type_counts"] = grammar_types_dist

    if not validate_only and not dry_run:
        out_dir = Path(output_dir)
        by_type: dict[str, list[dict[str, Any]]] = {ctype: [] for ctype in CONTENT_BANK_OUTPUT_FILES}
        for rec in result.accepted_records:
            rec["qa_status"] = "NEEDS_REVIEW"
            rec["publication_status"] = PUBLICATION_DRAFT
            by_type.setdefault(rec["content_type"], []).append(rec)

        for ctype, filename in CONTENT_BANK_OUTPUT_FILES.items():
            recs = by_type.get(ctype, [])
            type_cefr = dict(Counter(r["cefr_level"] for r in recs))
            bank_payload = {
                "metadata": {
                    "schema_version": "1.0.0",
                    "content_type": ctype,
                    "total_records": len(recs),
                    "target": BETA_CONTENT_TARGETS.get(ctype, 0),
                    "by_cefr": type_cefr,
                    "qa_status": "NEEDS_REVIEW",
                    "publication_status": PUBLICATION_DRAFT,
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                },
                "records": recs,
            }
            _atomic_write_json(out_dir / filename, bank_payload)

        _atomic_write_json(out_dir / "staging_summary_report.json", summary_report)
        _atomic_write_json(out_dir / "duplicate_report.json", duplicate_report)
        if sync_legacy:
            _sync_legacy_multiskill_summary(summary_report)

    return result, summary_report, duplicate_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build & validate LexiLingo 8-type beta Content Bank staging.")
    parser.add_argument("--vocab-staging", type=str, default=str(DEFAULT_VOCAB_STAGING_PATH))
    parser.add_argument("--output-dir", type=str, default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--batch-size", type=int, default=250)
    parser.add_argument("--checkpoint", type=str, default=None)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-legacy-sync", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result, summary_report, _dup_report = run_content_bank_build(
        vocab_staging_path=Path(args.vocab_staging),
        output_dir=Path(args.output_dir),
        checkpoint_path=Path(args.checkpoint) if args.checkpoint else None,
        resume=args.resume,
        batch_size=args.batch_size,
        validate_only=args.validate_only,
        dry_run=args.dry_run,
        sync_legacy=not args.no_legacy_sync,
    )
    print(json.dumps(summary_report, ensure_ascii=False, indent=2))
    return 0 if summary_report["quality_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
