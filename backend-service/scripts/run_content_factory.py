"""CLI runner for the LexiLingo 10-stage Vocab + 8-type Beta Content Bank Factory.

Supports validation, checkpoint & resume, and quality/duplicate report emission
across both the CEFR Vocabulary pipeline (`ContentFactoryPipeline`) and the
multi-skill Content Bank pipeline (`MultiSkillFactoryPipeline`).

Usage examples:
    cd backend-service
    venv/Scripts/python.exe -m scripts.run_content_factory --validate-only
    venv/Scripts/python.exe -m scripts.run_content_factory --batch-size 200 --checkpoint ../.tmp/factory_ckpt.json
    venv/Scripts/python.exe -m scripts.run_content_factory --batch-size 200 --checkpoint ../.tmp/factory_ckpt.json --resume
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.cefr_vocabulary_data import AUDIT_STATUS_BLOCKED, CEFR_VOCABULARY
from app.services.content_factory_service import ContentFactoryPipeline
from app.services.multiskill_factory_service import MultiSkillFactoryPipeline, SPEAKING_MODES
from scripts.build_content_bank_staging import (
    DEFAULT_VOCAB_STAGING_PATH,
    build_all_content_bank_candidates,
)
from scripts.build_vocab_staging import build_beta_staging_candidates


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run LexiLingo CEFR Vocabulary + Multi-Skill Content Factory pipelines."
    )
    parser.add_argument(
        "--scope",
        choices=("all", "vocab", "multiskill"),
        default="all",
        help="Which factory pipeline(s) to execute (default: all).",
    )
    parser.add_argument("--batch-size", type=int, default=200, help="Records processed per checkpointed batch.")
    parser.add_argument("--checkpoint", type=str, default=None, help="Path to JSON checkpoint file (or prefix in 'all' scope).")
    parser.add_argument("--resume", action="store_true", help="Resume from existing --checkpoint state.")
    parser.add_argument("--validate-only", action="store_true", help="Validate all stages in memory without writing checkpoints.")
    parser.add_argument("--dry-run", action="store_true", help="Non-writing dry run across all stages.")
    parser.add_argument("--vocab-staging", type=str, default=str(DEFAULT_VOCAB_STAGING_PATH), help="Path to staged vocab JSON used by multiskill pipeline.")
    parser.add_argument("--quality-report", type=str, default=None, help="Optional JSON quality summary output path.")
    parser.add_argument("--duplicate-report", type=str, default=None, help="Optional JSON duplicate/near-duplicate report path.")
    return parser.parse_args(argv)


def _derive_checkpoint_path(base: Path | None, suffix_tag: str, single_scope: bool) -> Path | None:
    if base is None:
        return None
    if single_scope:
        return base
    return base.with_name(f"{base.stem}.{suffix_tag}{base.suffix or '.json'}")


def _write_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def run_factory_cli(args: argparse.Namespace) -> tuple[int, dict[str, Any], dict[str, Any]]:
    ckpt_base = Path(args.checkpoint) if args.checkpoint else None
    single_scope = args.scope in ("vocab", "multiskill")

    quality_payload: dict[str, Any] = {"scope": args.scope}
    duplicate_payload: dict[str, Any] = {"scope": args.scope}
    all_ok = True

    if args.scope in ("all", "vocab"):
        vocab_candidates = build_beta_staging_candidates()
        quarantined_keys = [
            (str(item.get("word") or ""), str(item.get("part_of_speech") or "noun"))
            for item in CEFR_VOCABULARY
            if (item.get("audit_status") or "") == AUDIT_STATUS_BLOCKED
        ]
        vocab_pipeline = ContentFactoryPipeline()
        vocab_ckpt = _derive_checkpoint_path(ckpt_base, "vocab", single_scope)
        vocab_res = vocab_pipeline.run(
            vocab_candidates,
            existing_keys=quarantined_keys,
            batch_size=args.batch_size,
            checkpoint_path=vocab_ckpt,
            resume=args.resume,
            dry_run=args.dry_run,
            validate_only=args.validate_only,
            strict_example_near_dup=True,
        )
        vocab_summary = vocab_res.summary()
        vocab_dup = vocab_res.build_duplicate_report()
        quality_payload["vocabulary_pipeline"] = vocab_summary
        duplicate_payload["vocabulary_pipeline"] = vocab_dup
        if vocab_res.rejected_count != 0:
            all_ok = False

    if args.scope in ("all", "multiskill"):
        bank_candidates = build_all_content_bank_candidates(vocab_staging_path=Path(args.vocab_staging))
        multi_pipeline = MultiSkillFactoryPipeline()
        multi_ckpt = _derive_checkpoint_path(ckpt_base, "multiskill", single_scope)
        multi_res = multi_pipeline.run(
            bank_candidates,
            batch_size=args.batch_size,
            checkpoint_path=multi_ckpt,
            resume=args.resume,
            dry_run=args.dry_run,
            validate_only=args.validate_only,
        )
        multi_summary = multi_res.build_quality_report()
        speaking_modes = dict(
            Counter(str(r.get("sub_mode") or "") for r in multi_res.accepted_records if r["content_type"] == "speaking")
        )
        multi_summary["speaking_mode_counts"] = {m: speaking_modes.get(m, 0) for m in SPEAKING_MODES}
        multi_summary["all_12_speaking_modes_covered"] = all(
            multi_summary["speaking_mode_counts"].get(m, 0) >= 1 for m in SPEAKING_MODES
        )
        multi_dup = multi_res.build_duplicate_report()
        quality_payload["multiskill_pipeline"] = multi_summary
        duplicate_payload["multiskill_pipeline"] = multi_dup
        if not multi_summary["quality_checks_passed"] or not multi_summary["all_12_speaking_modes_covered"]:
            all_ok = False

    quality_payload["overall_passed"] = all_ok
    if args.quality_report:
        _write_json_atomic(Path(args.quality_report), quality_payload)
    if args.duplicate_report:
        _write_json_atomic(Path(args.duplicate_report), duplicate_payload)

    return (0 if all_ok else 1), quality_payload, duplicate_payload


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    exit_code, quality_payload, _ = run_factory_cli(args)
    print(json.dumps(quality_payload, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
