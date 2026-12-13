"""Idempotent Content Bank Importer for staged CEFR beta content JSONs.

Safety guarantees:
- Defaults to `TEST_DATABASE_URL` (or `lexilingo_test` derived from `settings.DATABASE_URL`)
  and strictly REFUSES to run against live PostgreSQL `lexilingo` (or any non-`_test`
  PostgreSQL DB) unless `--allow-live-db` is explicitly passed.
- Defaults to dry-run mode (rolls back changes unless `--apply` is explicitly passed).
- Upserts idempotently by unique `slug` into `content_bank_items`.
- Strictly locks `qa_status="NEEDS_REVIEW"` and `publication_status="DRAFT"`.
- Never overwrites already `VERIFIED` or `PUBLISHED` rows.

Usage:
    cd backend-service
    venv/Scripts/python.exe -m scripts.import_content_bank --dry-run
    venv/Scripts/python.exe -m scripts.import_content_bank --apply
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.models.content_bank import ContentBankItem
from app.services.content_publication_policy import PUBLICATION_DRAFT, PUBLICATION_PUBLISHED
from app.services.multiskill_factory_service import (
    DEFAULT_SKILL_BY_CONTENT_TYPE,
    DIFFICULTY_BY_CEFR,
    extract_near_dup_text,
    normalize_content_bank_item,
    validate_content_bank_item,
)
from app.services.unified_content_service import compute_near_dup_hash
from scripts.build_content_bank_staging import CONTENT_BANK_OUTPUT_FILES, DEFAULT_OUTPUT_DIR


def resolve_import_database_url(
    *,
    database_url: str | None = None,
    allow_live_db: bool = False,
) -> str:
    """Resolve and validate target DB URL, defaulting to TEST_DATABASE_URL safely.

    Refuses live database `lexilingo` (or any PostgreSQL database whose name does
    not end with `_test`) unless `allow_live_db=True` is explicitly provided.
    """
    raw_url = (database_url or "").strip() or os.getenv("TEST_DATABASE_URL", "").strip()
    if not raw_url:
        base = make_url(settings.async_database_url)
        raw_url = base.set(database="lexilingo_test").render_as_string(hide_password=False)

    parsed = make_url(raw_url)
    # Normalize asyncpg scheme when postgres URL was provided without driver.
    if parsed.drivername in ("postgres", "postgresql"):
        parsed = parsed.set(drivername="postgresql+asyncpg")

    db_name = (parsed.database or "").strip()
    is_sqlite = parsed.drivername.startswith("sqlite")
    is_live_name = db_name.casefold() == "lexilingo"

    if not allow_live_db:
        if is_live_name:
            raise RuntimeError(
                "Refusing to run import_content_bank against live database 'lexilingo'. "
                "Use TEST_DATABASE_URL (ending in '_test') or pass --allow-live-db explicitly."
            )
        if not is_sqlite and not db_name.casefold().endswith("_test"):
            raise RuntimeError(
                f"Refusing to run import_content_bank on non-test database '{db_name}'. "
                "Target database name must end with '_test' unless --allow-live-db is explicitly passed."
            )

    return parsed.render_as_string(hide_password=False)


def load_staged_content_bank_records(
    staging_dir: Path = DEFAULT_OUTPUT_DIR,
    *,
    content_types: Sequence[str] | None = None,
    cefr_levels: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    """Load staged JSON records from `app/data/content_bank/*_staging.json`."""
    selected_types = (
        {str(t).strip().lower() for t in content_types if str(t).strip()}
        if content_types
        else set(CONTENT_BANK_OUTPUT_FILES.keys())
    )
    selected_levels = (
        {str(lvl).strip().upper() for lvl in cefr_levels if str(lvl).strip()}
        if cefr_levels
        else None
    )

    records: list[dict[str, Any]] = []
    for ctype, filename in CONTENT_BANK_OUTPUT_FILES.items():
        if ctype not in selected_types:
            continue
        file_path = Path(staging_dir) / filename
        if not file_path.exists():
            continue
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        file_records = raw.get("records") if isinstance(raw, dict) else raw
        for entry in file_records or ():
            if not isinstance(entry, Mapping):
                continue
            item = dict(entry)
            if selected_levels and str(item.get("cefr_level") or "").upper() not in selected_levels:
                continue
            records.append(item)
    return records


def _prepare_item_fields(raw_item: Mapping[str, Any]) -> dict[str, Any]:
    normalized = normalize_content_bank_item(raw_item)
    ctype = normalized["content_type"]
    sub_mode = normalized.get("sub_mode")
    cefr = normalized["cefr_level"]
    near_dup_hash = str(normalized.get("near_dup_hash") or "").strip()
    if not near_dup_hash:
        near_dup_hash = compute_near_dup_hash(
            extract_near_dup_text(normalized),
            content_type=ctype,
            sub_mode=sub_mode,
        )

    return {
        "slug": str(normalized["slug"])[:160],
        "content_type": str(ctype)[:40],
        "skill": str(normalized.get("skill") or DEFAULT_SKILL_BY_CONTENT_TYPE.get(ctype, "speaking"))[:32],
        "sub_mode": str(sub_mode)[:64] if sub_mode else None,
        "cefr_level": str(cefr)[:2],
        "topic": str(normalized.get("topic") or "general")[:64],
        "difficulty": int(normalized.get("difficulty") or DIFFICULTY_BY_CEFR.get(cefr, 1)),
        "title": str(normalized.get("title") or "")[:255],
        "prompt_en": str(normalized.get("prompt_en") or ""),
        "prompt_vi": str(normalized["prompt_vi"]) if normalized.get("prompt_vi") else None,
        "ipa": str(normalized["ipa"])[:255] if normalized.get("ipa") else None,
        "payload": dict(normalized.get("payload") or {}),
        "source_attribution": dict(normalized.get("source_attribution") or {}),
        "license_provenance": dict(normalized.get("license_provenance") or {}),
        "generation_origin": str(normalized.get("generation_origin") or "editorial")[:40],
        # Non-negotiable staging safety invariant: never auto-verify/publish on import.
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
        "near_dup_hash": near_dup_hash[:64],
    }


async def import_content_bank_records(
    db: AsyncSession,
    records: Sequence[Mapping[str, Any]],
    *,
    validate_records: bool = True,
) -> dict[str, Any]:
    """Idempotently upsert staged records by unique `slug` into `content_bank_items`."""
    stats: dict[str, Any] = {
        "total_input": len(records),
        "validated": 0,
        "rejected": 0,
        "created": 0,
        "updated": 0,
        "unchanged": 0,
        "skipped_verified": 0,
        "rejected_samples": [],
    }

    prepared_rows: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()
    for raw in records:
        fields = _prepare_item_fields(raw)
        slug = fields["slug"]
        if slug in seen_slugs:
            stats["rejected"] += 1
            if len(stats["rejected_samples"]) < 20:
                stats["rejected_samples"].append({"slug": slug, "reason": "Duplicate slug in input batch"})
            continue

        if validate_records:
            valid, errs, _norm = validate_content_bank_item(raw, allow_verified=False)
            if not valid:
                stats["rejected"] += 1
                if len(stats["rejected_samples"]) < 20:
                    stats["rejected_samples"].append({"slug": slug, "reason": "; ".join(errs)})
                continue

        seen_slugs.add(slug)
        prepared_rows.append(fields)
        stats["validated"] += 1

    if not prepared_rows:
        return stats

    # Preload existing rows in chunks to avoid giant SQL IN clauses on SQLite/Postgres.
    all_slugs = [r["slug"] for r in prepared_rows]
    existing_by_slug: dict[str, ContentBankItem] = {}
    for idx in range(0, len(all_slugs), 500):
        chunk = all_slugs[idx : idx + 500]
        rows = (
            await db.execute(select(ContentBankItem).where(ContentBankItem.slug.in_(chunk)))
        ).scalars().all()
        for row in rows:
            existing_by_slug[row.slug] = row

    mutable_fields = (
        "content_type",
        "skill",
        "sub_mode",
        "cefr_level",
        "topic",
        "difficulty",
        "title",
        "prompt_en",
        "prompt_vi",
        "ipa",
        "payload",
        "source_attribution",
        "license_provenance",
        "generation_origin",
        "near_dup_hash",
    )

    for fields in prepared_rows:
        existing = existing_by_slug.get(fields["slug"])
        if existing is None:
            new_row = ContentBankItem(**fields)
            db.add(new_row)
            existing_by_slug[fields["slug"]] = new_row
            stats["created"] += 1
            continue

        # Never downgrade or overwrite human-verified / published content.
        if existing.qa_status == "VERIFIED" or existing.publication_status == PUBLICATION_PUBLISHED:
            stats["skipped_verified"] += 1
            continue

        changed = False
        for attr in mutable_fields:
            if getattr(existing, attr) != fields[attr]:
                setattr(existing, attr, fields[attr])
                changed = True

        # Ensure draft rows stay strictly NEEDS_REVIEW + DRAFT.
        if existing.qa_status != "NEEDS_REVIEW":
            existing.qa_status = "NEEDS_REVIEW"
            changed = True
        if existing.publication_status != PUBLICATION_DRAFT:
            existing.publication_status = PUBLICATION_DRAFT
            changed = True

        if changed:
            stats["updated"] += 1
        else:
            stats["unchanged"] += 1

    await db.flush()
    return stats


async def import_content_bank_files(
    db: AsyncSession,
    *,
    staging_dir: Path = DEFAULT_OUTPUT_DIR,
    content_types: Sequence[str] | None = None,
    cefr_levels: Sequence[str] | None = None,
    validate_records: bool = True,
) -> dict[str, Any]:
    """Load modular staging JSONs from disk and upsert idempotently into `db`."""
    records = load_staged_content_bank_records(
        staging_dir=staging_dir,
        content_types=content_types,
        cefr_levels=cefr_levels,
    )
    return await import_content_bank_records(db, records, validate_records=validate_records)


async def _run_cli_import(args: argparse.Namespace) -> dict[str, Any]:
    dsn = resolve_import_database_url(
        database_url=args.database_url,
        allow_live_db=args.allow_live_db,
    )
    engine = create_async_engine(dsn, poolclass=NullPool, echo=False)
    apply = bool(args.apply and not args.dry_run)
    try:
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            stats = await import_content_bank_files(
                db,
                staging_dir=Path(args.staging_dir),
                content_types=args.content_types,
                cefr_levels=args.levels,
                validate_records=not args.skip_validation,
            )
            total_after = await db.scalar(select(func.count(ContentBankItem.id)))
            stats["total_rows_after_flush"] = int(total_after or 0)
            stats["mode"] = "APPLY" if apply else "DRY_RUN_ROLLED_BACK"
            stats["database_name"] = make_url(dsn).database
            if apply:
                await db.commit()
            else:
                await db.rollback()
            return stats
    finally:
        await engine.dispose()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Idempotently import staged CEFR Content Bank JSONs into content_bank_items."
    )
    parser.add_argument("--staging-dir", type=str, default=str(DEFAULT_OUTPUT_DIR), help="Directory containing *_staging.json files.")
    parser.add_argument("--database-url", type=str, default=None, help="Override target DB URL (defaults to TEST_DATABASE_URL).")
    parser.add_argument("--allow-live-db", action="store_true", help="Explicitly allow targeting live 'lexilingo' or non-_test DB.")
    parser.add_argument("--content-types", nargs="*", help="Filter content_type subset (e.g. grammar speaking).")
    parser.add_argument("--levels", nargs="*", help="Filter CEFR levels (e.g. A1 A2).")
    parser.add_argument("--apply", action="store_true", help="Commit changes (default is rollback dry-run).")
    parser.add_argument("--dry-run", action="store_true", help="Roll back DB writes after validation/upsert checks.")
    parser.add_argument("--skip-validation", action="store_true", help="Skip re-running per-record schema validation before upsert.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    stats = asyncio.run(_run_cli_import(args))
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0 if stats["rejected"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
