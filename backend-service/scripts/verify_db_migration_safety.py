"""Isolated DB Migration, Backup, Restore & Idempotent Import Safety Verifier.

Strictly targets `lexilingo_test` (and temporary `lexilingo_restore_verify_test`).
HARD ABORTS if the target database is `lexilingo` or does not end with `_test`.

Usage:
    cd backend-service
    .\\venv\\Scripts\\python.exe scripts/verify_db_migration_safety.py
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import uuid
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_ROOT.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.models.content_bank import ContentBankAuditLog, ContentBankItem  # noqa: E402
from app.models.course import Course, Lesson, Unit  # noqa: E402
from app.models.games import GameSession  # noqa: E402
from app.models.progress import UserProgress  # noqa: E402
from app.models.user import User  # noqa: E402
from app.models.vocabulary import VocabularyItem  # noqa: E402
from app.services.unified_content_service import compute_near_dup_hash  # noqa: E402

BASELINE_REV = "f1a2b3c4d5e6"
TARGET_HEAD_REV = "g1b2c3d4e5f6"
DOCKER_CONTAINER = "lexilingo-postgres"
PG_USER = "lexilingo"
PG_PASS = "lexilingo_pass"
PG_HOST = "localhost"
PG_PORT = 5432


@dataclass
class VerificationReport:
    target_db: str
    restore_db: str
    backup_path: str
    backup_bytes: int
    baseline_rev_after_seed: str
    upgrade_rev: str
    tables_verified: list[str]
    foreign_keys_verified: int
    indexes_verified: list[str]
    pre_upgrade_counts: dict[str, int]
    post_upgrade_counts: dict[str, int]
    import_run1_created: int
    import_run2_created: int
    import_total_rows: int
    downgrade_rev: str
    post_downgrade_counts: dict[str, int]
    reupgrade_rev: str
    restore_verify_rev: str
    restore_verify_counts: dict[str, int]
    live_db_untouched_rev: str


def assert_safe_test_db_name(db_name: str) -> str:
    cleaned = (db_name or "").strip()
    if not cleaned:
        raise SystemExit("ABORT: Empty target database name.")
    if cleaned.lower() == "lexilingo":
        raise SystemExit("SAFETY ABORT: Refusing to run destructive verification against live 'lexilingo' DB!")
    if not cleaned.endswith("_test"):
        raise SystemExit(
            f"SAFETY ABORT: Target database '{cleaned}' must end with '_test' to protect non-test databases."
        )
    return cleaned


def build_safe_async_url(db_name: str) -> str:
    safe_db = assert_safe_test_db_name(db_name)
    url = f"postgresql+asyncpg://{PG_USER}:{PG_PASS}@{PG_HOST}:{PG_PORT}/{safe_db}"
    parsed = make_url(url)
    assert_safe_test_db_name(parsed.database or "")
    return url


def run_docker_psql(db_name: str, sql: str, *, allow_non_test_readonly: bool = False) -> str:
    if not allow_non_test_readonly:
        assert_safe_test_db_name(db_name)
    cmd = [
        "docker",
        "exec",
        DOCKER_CONTAINER,
        "psql",
        "-U",
        PG_USER,
        "-d",
        db_name,
        "-v",
        "ON_ERROR_STOP=1",
        "-tAc",
        sql,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"psql failed on {db_name}: {res.stderr.strip() or res.stdout.strip()}")
    return res.stdout.strip()


def run_alembic(db_name: str, args: list[str]) -> str:
    db_url = build_safe_async_url(db_name)
    env = os.environ.copy()
    env["DATABASE_URL"] = db_url
    python_exe = sys.executable
    cmd = [python_exe, "-m", "alembic", *args]
    res = subprocess.run(
        cmd,
        cwd=str(BACKEND_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"alembic {' '.join(args)} failed on {db_name}:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
        )
    return (res.stdout or "").strip()


def get_alembic_rev(db_name: str) -> str:
    out = run_alembic(db_name, ["current"])
    for line in out.splitlines():
        token = line.strip().split(" ", 1)[0]
        if token:
            return token
    return ""


async def seed_baseline_user_progress(db_url: str) -> dict[str, int]:
    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with session_factory() as session:
            user_id = uuid.uuid4()
            course_id = uuid.uuid4()
            unit_id = uuid.uuid4()
            lesson_id = uuid.uuid4()

            user = User(
                id=user_id,
                email=f"safety_{user_id.hex[:8]}@example.com",
                username=f"safety_{user_id.hex[:8]}",
                hashed_password="hashed_placeholder_password",
                display_name="Safety Rehearsal Learner",
                level="A2",
                total_xp=350,
                numeric_level=4,
                is_active=True,
                is_verified=True,
            )
            course = Course(
                id=course_id,
                title="Safety Rehearsal A2 Course",
                description="Baseline course fixture",
                language="en",
                level="A2",
                skill="grammar",
                is_published=True,
            )
            unit = Unit(
                id=unit_id,
                course_id=course_id,
                title="Unit 1",
                order_index=0,
            )
            lesson = Lesson(
                id=lesson_id,
                course_id=course_id,
                unit_id=unit_id,
                title="Lesson 1",
                order_index=0,
                lesson_type="lesson",
            )
            progress = UserProgress(
                user_id=user_id,
                course_id=course_id,
                lesson_id=lesson_id,
                status="completed",
                score=95,
                completed_at=datetime.now(UTC),
                time_spent_seconds=180,
                attempts=2,
            )
            game_session = GameSession(
                user_id=user_id,
                game_type="grammar_quiz",
                score=4,
                total_questions=4,
                correct_answers=4,
                xp_earned=40,
                cefr_level="A2",
                category="daily",
                duration_seconds=45,
                started_at=datetime.now(UTC),
                completed_at=datetime.now(UTC),
                xp_awarded=True,
                round_mode="new",
                round_completion_key=f"safety-round-{user_id.hex[:8]}",
                gems_awarded=5,
            )
            session.add_all([user, course])
            await session.flush()
            session.add(unit)
            await session.flush()
            session.add(lesson)
            await session.flush()
            session.add_all([progress, game_session])
            await session.flush()
            await session.execute(
                text(
                    """
                    INSERT INTO vocabulary_items (
                        id, word, definition, translation, pronunciation,
                        part_of_speech, difficulty_level, usage_frequency, tags,
                        created_at, updated_at
                    ) VALUES (
                        :id, :word, :definition, CAST(:translation AS json), :pronunciation,
                        CAST(:pos AS part_of_speech_enum), CAST(:cefr AS difficulty_level_enum),
                        0, CAST(:tags AS json), NOW(), NOW()
                    )
                    """
                ),
                {
                    "id": uuid.uuid4(),
                    "word": "milestone",
                    "definition": "An important stage or event in the development of something.",
                    "translation": json.dumps({"vi": "cột mốc quan trọng"}),
                    "pronunciation": "/ˈmaɪl.stoʊn/",
                    "pos": "noun",
                    "cefr": "B1",
                    "tags": json.dumps({"qa_status": "VERIFIED", "publication_status": "PUBLISHED"}),
                },
            )
            await session.commit()

        return await fetch_baseline_counts(db_url)
    finally:
        await engine.dispose()


async def fetch_baseline_counts(db_url: str) -> dict[str, int]:
    engine = create_async_engine(db_url, echo=False)
    try:
        async with engine.connect() as conn:
            users_cnt = (await conn.execute(select(func.count()).select_from(User))).scalar_one()
            prog_cnt = (await conn.execute(select(func.count()).select_from(UserProgress))).scalar_one()
            game_cnt = (await conn.execute(select(func.count()).select_from(GameSession))).scalar_one()
            vocab_cnt = (await conn.execute(select(func.count()).select_from(VocabularyItem))).scalar_one()
            xp_sum = (await conn.execute(select(func.coalesce(func.sum(User.total_xp), 0)))).scalar_one()
            return {
                "users": int(users_cnt),
                "user_progress": int(prog_cnt),
                "game_sessions": int(game_cnt),
                "vocabulary_items": int(vocab_cnt),
                "users_total_xp": int(xp_sum),
            }
    finally:
        await engine.dispose()


def _load_sample_import_batch() -> list[dict[str, Any]]:
    multiskill_path = BACKEND_ROOT / "app" / "data" / "cefr_multiskill_staging.json"
    batch: list[dict[str, Any]] = []
    if multiskill_path.exists():
        raw = json.loads(multiskill_path.read_text(encoding="utf-8"))
        for rec in (raw.get("records") or [])[:10]:
            skill = str(rec.get("skill") or "grammar").lower()
            cefr = str(rec.get("cefr_level") or "A1").upper()
            title = str(rec.get("title") or "Sample Item")
            prompt_en = str(rec.get("prompt") or rec.get("prompt_en") or "")
            slug = str(rec.get("id") or f"{skill}-{cefr.lower()}-{len(batch)}").lower()
            batch.append(
                {
                    "slug": slug,
                    "content_type": skill,
                    "skill": skill,
                    "cefr_level": cefr,
                    "topic": (rec.get("topic_tags") or ["general"])[0],
                    "title": title,
                    "prompt_en": prompt_en,
                    "prompt_vi": rec.get("explanation_vi"),
                    "payload": {
                        "options": rec.get("options"),
                        "correct_answer": rec.get("correct_answer"),
                        "explanation_vi": rec.get("explanation_vi"),
                    },
                    "source_attribution": rec.get("source_attribution") or {"primary_source": "CEFR Staging"},
                    "license_provenance": rec.get("license_provenance")
                    or {"license": "LexiLingo Original", "redistribution_safe": True},
                }
            )
    if not batch:
        batch = [
            {
                "slug": "safety-grammar-a1-1",
                "content_type": "grammar",
                "skill": "grammar",
                "cefr_level": "A1",
                "topic": "daily",
                "title": "To Be Verb",
                "prompt_en": "She ___ a helpful colleague at the office.",
                "prompt_vi": "Chủ ngữ số ít dùng 'is'.",
                "payload": {"options": ["is", "are", "am", "be"], "correct_answer": "is"},
                "source_attribution": {"primary_source": "CEFR Descriptors"},
                "license_provenance": {"license": "LexiLingo Original", "redistribution_safe": True},
            },
            {
                "slug": "safety-speaking-b1-1",
                "content_type": "speaking",
                "skill": "speaking",
                "cefr_level": "B1",
                "topic": "travel",
                "title": "Hotel Check-in",
                "prompt_en": "Ask politely whether an earlier check-in room is available today.",
                "prompt_vi": "Hỏi lịch sự xem có phòng nhận sớm hôm nay không.",
                "payload": {"sample_response": "Could I check in a little earlier if a room is ready?"},
                "source_attribution": {"primary_source": "CEFR Descriptors"},
                "license_provenance": {"license": "LexiLingo Original", "redistribution_safe": True},
            },
        ]
    return batch


async def run_idempotent_content_bank_import(db_url: str, batch: list[dict[str, Any]]) -> tuple[int, int]:
    """Insert staged batch idempotently (by slug) as NEEDS_REVIEW/DRAFT; return (created, total)."""
    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with session_factory() as session:
            existing_slugs = set(
                (await session.execute(select(ContentBankItem.slug))).scalars().all()
            )
            created = 0
            for item in batch:
                if item["slug"] in existing_slugs:
                    continue
                session.add(
                    ContentBankItem(
                        slug=item["slug"],
                        content_type=item["content_type"],
                        skill=item["skill"],
                        cefr_level=item["cefr_level"],
                        topic=item["topic"],
                        difficulty=1,
                        title=item["title"],
                        prompt_en=item["prompt_en"],
                        prompt_vi=item.get("prompt_vi"),
                        payload=dict(item.get("payload") or {}),
                        source_attribution=dict(item["source_attribution"]),
                        license_provenance=dict(item["license_provenance"]),
                        generation_origin="staged_import",
                        qa_status="NEEDS_REVIEW",
                        publication_status="DRAFT",
                        near_dup_hash=compute_near_dup_hash(
                            item["prompt_en"],
                            content_type=item["content_type"],
                        ),
                    )
                )
                existing_slugs.add(item["slug"])
                created += 1
            session.add(
                ContentBankAuditLog(
                    content_item_id=None,
                    actor_id=None,
                    action="import",
                    previous_status=None,
                    new_status="NEEDS_REVIEW/DRAFT",
                    details={"created": created, "batch_size": len(batch)},
                )
            )
            await session.commit()
            total_rows = (
                await session.execute(select(func.count()).select_from(ContentBankItem))
            ).scalar_one()
            return created, int(total_rows)
    finally:
        await engine.dispose()


async def verify_g1_schema_objects(db_url: str) -> tuple[list[str], int, list[str]]:
    engine = create_async_engine(db_url, echo=False)
    try:
        async with engine.connect() as conn:
            tables_raw = (
                await conn.execute(
                    text(
                        """
                        SELECT table_name
                        FROM information_schema.tables
                        WHERE table_schema = 'public'
                          AND table_name IN (
                            'content_bank_items',
                            'user_content_encounters',
                            'content_bank_audit_logs'
                          )
                        ORDER BY table_name
                        """
                    )
                )
            ).scalars().all()

            fk_count = (
                await conn.execute(
                    text(
                        """
                        SELECT count(*)
                        FROM information_schema.table_constraints
                        WHERE constraint_schema = 'public'
                          AND constraint_type = 'FOREIGN KEY'
                          AND table_name IN ('user_content_encounters', 'content_bank_audit_logs')
                        """
                    )
                )
            ).scalar_one()

            indexes = (
                await conn.execute(
                    text(
                        """
                        SELECT indexname
                        FROM pg_indexes
                        WHERE schemaname = 'public'
                          AND tablename IN (
                            'content_bank_items',
                            'user_content_encounters',
                            'content_bank_audit_logs'
                          )
                        ORDER BY indexname
                        """
                    )
                )
            ).scalars().all()
            return list(tables_raw), int(fk_count), list(indexes)
    finally:
        await engine.dispose()


def pg_dump_binary_utf8(db_name: str, out_path: Path) -> int:
    assert_safe_test_db_name(db_name)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        ["docker", "exec", DOCKER_CONTAINER, "pg_dump", "-U", PG_USER, "-d", db_name],
        capture_output=True,
        check=True,
    )
    out_path.write_bytes(res.stdout)
    header = out_path.read_bytes()[:64].decode("utf-8", errors="ignore")
    if "-- PostgreSQL database dump" not in header:
        raise RuntimeError(f"Unexpected pg_dump header in {out_path}: {header!r}")
    return len(res.stdout)


def pg_restore_into_scratch(backup_path: Path, restore_db: str) -> None:
    safe_restore = assert_safe_test_db_name(restore_db)
    run_docker_psql("postgres", f"DROP DATABASE IF EXISTS {safe_restore};", allow_non_test_readonly=True)
    run_docker_psql("postgres", f"CREATE DATABASE {safe_restore} OWNER {PG_USER};", allow_non_test_readonly=True)
    sql_bytes = backup_path.read_bytes()
    res = subprocess.run(
        [
            "docker",
            "exec",
            "-i",
            DOCKER_CONTAINER,
            "psql",
            "-U",
            PG_USER,
            "-d",
            safe_restore,
            "-v",
            "ON_ERROR_STOP=1",
        ],
        input=sql_bytes,
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Restore into {safe_restore} failed: {res.stderr.decode('utf-8', errors='ignore')}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Content Bank DB migration safety on lexilingo_test.")
    parser.add_argument("--db-name", default="lexilingo_test", help="Isolated *_test database name.")
    parser.add_argument(
        "--restore-db-name",
        default="lexilingo_restore_verify_test",
        help="Temporary *_test database for pg_dump restore verification.",
    )
    args = parser.parse_args()

    target_db = assert_safe_test_db_name(args.db_name)
    restore_db = assert_safe_test_db_name(args.restore_db_name)
    if restore_db == target_db:
        raise SystemExit("restore-db-name must differ from db-name")

    db_url = build_safe_async_url(target_db)
    backup_path = REPO_ROOT / ".tmp" / "lexilingo_test_backup.sql"

    print(f"[1/7] Resetting isolated '{target_db}' and building baseline '{BASELINE_REV}'...")
    run_docker_psql(target_db, "DROP SCHEMA IF EXISTS public CASCADE; CREATE SCHEMA public;")
    run_alembic(target_db, ["upgrade", BASELINE_REV])
    baseline_rev = get_alembic_rev(target_db)
    assert baseline_rev == BASELINE_REV, f"Expected {BASELINE_REV}, got {baseline_rev}"

    pre_counts = asyncio.run(seed_baseline_user_progress(db_url))
    print(f"      Baseline seeded at {baseline_rev}: {pre_counts}")

    print(f"[2/7] Creating binary UTF-8 pg_dump snapshot at '{backup_path}'...")
    backup_bytes = pg_dump_binary_utf8(target_db, backup_path)
    print(f"      Backup size: {backup_bytes} bytes")

    print(f"[3/7] Running alembic upgrade head -> '{TARGET_HEAD_REV}'...")
    run_alembic(target_db, ["upgrade", "head"])
    upgrade_rev = get_alembic_rev(target_db)
    assert upgrade_rev == TARGET_HEAD_REV, f"Expected {TARGET_HEAD_REV}, got {upgrade_rev}"

    print("[4/7] Verifying new tables, foreign keys, indexes, and 100% preserved baseline rows...")
    tables, fk_count, indexes = asyncio.run(verify_g1_schema_objects(db_url))
    assert tables == [
        "content_bank_audit_logs",
        "content_bank_items",
        "user_content_encounters",
    ], f"Missing tables: {tables}"
    assert fk_count >= 3, f"Expected >= 3 foreign keys, got {fk_count}"
    post_counts = asyncio.run(fetch_baseline_counts(db_url))
    assert post_counts == pre_counts, f"Row mismatch after upgrade: {post_counts} != {pre_counts}"
    print(f"      Verified tables={tables}, fks={fk_count}, indexes={len(indexes)}, counts={post_counts}")

    print("[5/7] Running idempotent staged import TWICE (0 duplicates on 2nd run)...")
    sample_batch = _load_sample_import_batch()
    run1_created, run1_total = asyncio.run(run_idempotent_content_bank_import(db_url, sample_batch))
    run2_created, run2_total = asyncio.run(run_idempotent_content_bank_import(db_url, sample_batch))
    assert run1_created == len(sample_batch), f"Run 1 created {run1_created} != {len(sample_batch)}"
    assert run2_created == 0, f"Run 2 created {run2_created} duplicate rows!"
    assert run2_total == run1_total
    print(f"      Run 1 created={run1_created}; Run 2 created={run2_created}; total={run2_total}")

    print(f"[6/7] Running rollback: alembic downgrade {BASELINE_REV}...")
    run_alembic(target_db, ["downgrade", BASELINE_REV])
    downgrade_rev = get_alembic_rev(target_db)
    assert downgrade_rev == BASELINE_REV, f"Expected {BASELINE_REV}, got {downgrade_rev}"
    tables_after_down, _, _ = asyncio.run(verify_g1_schema_objects(db_url))
    assert tables_after_down == [], f"Expected content bank tables dropped, found {tables_after_down}"
    post_down_counts = asyncio.run(fetch_baseline_counts(db_url))
    assert post_down_counts == pre_counts, f"Row mismatch after downgrade: {post_down_counts} != {pre_counts}"
    print(f"      Downgraded cleanly to {downgrade_rev}; baseline rows preserved: {post_down_counts}")

    print("[7/7] Re-upgrading to head AND verifying pg_dump restore cycle on scratch DB...")
    run_alembic(target_db, ["upgrade", "head"])
    reupgrade_rev = get_alembic_rev(target_db)
    assert reupgrade_rev == TARGET_HEAD_REV

    restore_url = build_safe_async_url(restore_db)
    try:
        pg_restore_into_scratch(backup_path, restore_db)
        restore_rev = get_alembic_rev(restore_db)
        assert restore_rev == BASELINE_REV, f"Restored DB rev mismatch: {restore_rev}"
        restore_counts = asyncio.run(fetch_baseline_counts(restore_url))
        assert restore_counts == pre_counts, f"Restored row mismatch: {restore_counts} != {pre_counts}"
        run_alembic(restore_db, ["upgrade", "head"])
        assert get_alembic_rev(restore_db) == TARGET_HEAD_REV
    finally:
        run_docker_psql(
            "postgres",
            f"DROP DATABASE IF EXISTS {restore_db};",
            allow_non_test_readonly=True,
        )

    live_rev = run_docker_psql(
        "lexilingo",
        "SELECT version_num FROM alembic_version;",
        allow_non_test_readonly=True,
    )

    report = VerificationReport(
        target_db=target_db,
        restore_db=restore_db,
        backup_path=str(backup_path),
        backup_bytes=backup_bytes,
        baseline_rev_after_seed=baseline_rev,
        upgrade_rev=upgrade_rev,
        tables_verified=tables,
        foreign_keys_verified=fk_count,
        indexes_verified=indexes,
        pre_upgrade_counts=pre_counts,
        post_upgrade_counts=post_counts,
        import_run1_created=run1_created,
        import_run2_created=run2_created,
        import_total_rows=run2_total,
        downgrade_rev=downgrade_rev,
        post_downgrade_counts=post_down_counts,
        reupgrade_rev=reupgrade_rev,
        restore_verify_rev=restore_rev,
        restore_verify_counts=restore_counts,
        live_db_untouched_rev=live_rev,
    )
    print(json.dumps(asdict(report), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
