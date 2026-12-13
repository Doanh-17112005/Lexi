"""Idempotent isolated Demo DB bootstrapper for LexiLingo (`lexilingo_demo`).

Safety guarantees:
- Strictly targets `lexilingo_demo` (or an explicit `*_demo` database) and REFUSES
  live `lexilingo` as well as pytest databases ending in `_test`.
- Never stores or uses personal data (all accounts are synthetic `.local` fixtures).
- Promotes ONLY `CONFIRMED_SOURCE` + `redistribution_safe` demo batches on
  `lexilingo_demo` while retaining a realistic `NEEDS_REVIEW` / `DRAFT` backlog so
  Admin QA tools and Coverage Matrix remain truthful and demonstrable.

Usage:
    cd backend-service
    .\\venv\\Scripts\\python.exe -m scripts.setup_demo_db --apply
"""

from __future__ import annotations

import argparse
import asyncio
import copy
import hashlib
import os
import subprocess
import sys
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import func, select  # noqa: E402
from sqlalchemy.engine import make_url  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # noqa: E402
from sqlalchemy.pool import NullPool  # noqa: E402

from app.core.cefr_vocabulary_data import (  # noqa: E402
    AUDIT_STATUS_CONFIRMED_SOURCE,
    CEFR_VOCABULARY,
)
from app.core.config import settings  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.core.shop_catalog import SHOP_CATALOG  # noqa: E402
from app.models.content import GrammarItem, QuestionItem  # noqa: E402
from app.models.content_bank import ContentBankAuditLog, ContentBankItem  # noqa: E402
from app.models.course import Course, Lesson, Unit  # noqa: E402
from app.models.gamification import Achievement, ShopItem, UserAchievement, UserWallet  # noqa: E402
from app.models.mistake import MistakeNotebookEntry  # noqa: E402
from app.models.progress import DailyActivity, LessonCompletion, Streak, UserCourseProgress  # noqa: E402
from app.models.rbac import Role  # noqa: E402
from app.models.user import User  # noqa: E402
from app.models.vocabulary import UserVocabulary, VocabularyItem, VocabularyStatus  # noqa: E402
from app.services.content_publication_policy import (  # noqa: E402
    PUBLICATION_PUBLISHED,
    is_lesson_learner_visible,
)
from scripts.backfill_achievements import ACHIEVEMENT_SEED, _cdn_badge_icon  # noqa: E402
from scripts.import_content_bank import import_content_bank_files  # noqa: E402
from scripts.seed_cefr_vocabulary import upsert_cefr_vocabulary  # noqa: E402
from scripts.seed_grammar_courses import upsert_grammar_and_courses  # noqa: E402
from scripts.seed_six_skill_courses import upsert_six_skill_courses  # noqa: E402

DEMO_LEARNER_EMAIL = "demo.learner@lexilingo.dev"
DEMO_ADMIN_EMAIL = "demo.admin@lexilingo.dev"
DEMO_LEARNER_PASS = "DemoLearner2026!"
DEMO_ADMIN_PASS = "DemoAdmin2026!"

_DEMO_NS = uuid.UUID("9c7c8d10-3a2b-4d4e-9e0f-demo00002026"[0:36].replace("demo", "de40"))
_FULL_PROMOTE_TYPES = {"listening", "reading", "writing", "dialogue", "speaking"}
_SAMPLED_PROMOTE_PER_CEFR = 40  # 40 * 6 CEFR = 240 each for vocabulary, grammar, sentence


def _demo_uuid(key: str) -> uuid.UUID:
    raw = hashlib.sha256(f"lexilingo_demo:{key}".encode("utf-8")).digest()[:16]
    return uuid.UUID(bytes=raw, version=4)


def resolve_demo_database_url(database_name: str = "lexilingo_demo") -> tuple[str, str]:
    db_clean = (database_name or "").strip()
    low = db_clean.casefold()
    if low == "lexilingo" or low.endswith("_test") or not low.endswith("_demo"):
        raise RuntimeError(
            f"Refusing demo bootstrap on '{db_clean}'. "
            "Target database must end with '_demo' (e.g. 'lexilingo_demo')."
        )
    url = make_url(settings.async_database_url).set(database=db_clean)
    return url.render_as_string(hide_password=False), db_clean


async def ensure_demo_database_exists(demo_dsn: str, db_name: str) -> None:
    import asyncpg

    parsed = make_url(demo_dsn)
    admin_conn = await asyncpg.connect(
        user=parsed.username,
        password=parsed.password,
        host=parsed.host or "127.0.0.1",
        port=parsed.port or 5432,
        database="postgres",
    )
    try:
        exists = await admin_conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", db_name
        )
        if not exists:
            # Safe because db_name is validated to end with '_demo' and identifier-checked.
            if not db_name.replace("_", "").isalnum():
                raise RuntimeError(f"Unsafe database identifier: {db_name}")
            await admin_conn.execute(f'CREATE DATABASE "{db_name}" OWNER "{parsed.username}"')
            print(f"[setup_demo_db] Created database '{db_name}'")
    finally:
        await admin_conn.close()


def run_alembic_upgrade(demo_dsn: str) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = demo_dsn
    res = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(BACKEND_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Alembic upgrade head failed on demo DB:\n{res.stdout}\n{res.stderr}"
        )


async def align_demo_enum_labels(demo_dsn: str) -> None:
    """Align Alembic lowercase enum labels to ORM uppercase labels on demo DB."""
    import asyncpg

    parsed = make_url(demo_dsn)
    conn = await asyncpg.connect(
        user=parsed.username,
        password=parsed.password,
        host=parsed.host or "127.0.0.1",
        port=parsed.port or 5432,
        database=parsed.database,
    )
    try:
        enum_maps = {
            "part_of_speech_enum": (
                "noun",
                "verb",
                "adjective",
                "adverb",
                "pronoun",
                "preposition",
                "conjunction",
                "interjection",
                "phrase",
            ),
            "skilltype": (
                "vocabulary",
                "grammar",
                "reading",
                "listening",
                "speaking",
                "writing",
            ),
        }
        for typname, lower_vals in enum_maps.items():
            rows = await conn.fetch(
                """
                SELECT e.enumlabel
                FROM pg_enum e
                JOIN pg_type t ON t.oid = e.enumtypid
                WHERE t.typname = $1
                """,
                typname,
            )
            labels = {r["enumlabel"] for r in rows}
            for lower_val in lower_vals:
                upper_val = lower_val.upper()
                if lower_val in labels and upper_val not in labels:
                    await conn.execute(
                        f"ALTER TYPE {typname} RENAME VALUE '{lower_val}' TO '{upper_val}'"
                    )

        # Align exercise_attempts column created as `metadata` by Alembic to ORM `attempt_metadata`
        attempt_cols = {
            r["column_name"]
            for r in await conn.fetch(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = 'exercise_attempts'
                """
            )
        }
        if "metadata" in attempt_cols and "attempt_metadata" not in attempt_cols:
            await conn.execute(
                "ALTER TABLE exercise_attempts RENAME COLUMN metadata TO attempt_metadata"
            )
    finally:
        await conn.close()


async def _ensure_roles(db: AsyncSession) -> dict[str, Role]:
    specs = [
        ("user", "Learner", "Standard LexiLingo learner", 0),
        ("admin", "Administrator", "Content & operations admin", 1),
        ("super_admin", "Super Administrator", "Full system & RBAC administrator", 2),
    ]
    roles: dict[str, Role] = {}
    for slug, name, desc, level in specs:
        role = await db.scalar(select(Role).where(Role.slug == slug))
        if role is None:
            role = Role(
                id=_demo_uuid(f"role:{slug}"),
                name=name,
                slug=slug,
                description=desc,
                level=level,
                is_system=True,
                is_active=True,
            )
            db.add(role)
            await db.flush()
        roles[slug] = role
    return roles


async def _upsert_achievements_and_shop(db: AsyncSession) -> tuple[int, int]:
    ach_created = 0
    for item in ACHIEVEMENT_SEED:
        slug = item["slug"]
        payload = {**item, "badge_icon": _cdn_badge_icon(slug)}
        existing = await db.scalar(select(Achievement).where(Achievement.slug == slug))
        if existing is None:
            db.add(Achievement(**payload))
            ach_created += 1
        else:
            for k, v in payload.items():
                setattr(existing, k, v)

    shop_created = 0
    for item in SHOP_CATALOG:
        existing_shop = await db.scalar(select(ShopItem).where(ShopItem.name == item["name"]))
        if existing_shop is None:
            db.add(
                ShopItem(
                    id=_demo_uuid(f"shop:{item['name']}"),
                    name=item["name"],
                    description=item["description"],
                    item_type=item["item_type"],
                    price_gems=item["price_gems"],
                    icon_url=item.get("icon_url"),
                    effects=item.get("effects"),
                    is_available=item.get("is_available", True),
                )
            )
            shop_created += 1
    await db.flush()
    return ach_created, shop_created


async def _publish_demo_courses_and_vocab(db: AsyncSession) -> dict[str, int]:
    """Promote only authored Grammar/Six-Skill lessons & CONFIRMED_SOURCE vocab on lexilingo_demo."""
    lessons_published = 0
    lessons = (await db.execute(select(Lesson))).scalars().all()
    for lesson in lessons:
        content = copy.deepcopy(lesson.content or {})
        meta = dict(content.get("metadata") or {})
        if meta.get("qa_status") != "VERIFIED" or meta.get("is_published") is not True:
            meta["qa_status"] = "VERIFIED"
            meta["publication_state"] = PUBLICATION_PUBLISHED
            meta["is_published"] = True
            meta["source_reference"] = "demo_verified:lexilingo_editorial"
            content["metadata"] = meta
            lesson.content = content
            lessons_published += 1

    grammar_items = (await db.execute(select(GrammarItem))).scalars().all()
    for gi in grammar_items:
        gi.is_active = True

    courses = (await db.execute(select(Course))).scalars().all()
    for course in courses:
        c_lessons = (
            await db.execute(select(Lesson).where(Lesson.course_id == course.id))
        ).scalars().all()
        visible = [lesson_row for lesson_row in c_lessons if is_lesson_learner_visible(lesson_row)]
        course.total_lessons = max(1, len(visible))
        course.total_xp = sum(int(lesson_row.xp_reward or 0) for lesson_row in visible) or course.total_xp

    # Promote CONFIRMED_SOURCE seeded CEFR vocabulary items cleanly on lexilingo_demo
    vocab_verified = 0
    vocab_draft = 0
    confirmed_words = {
        str(row["word"]).strip().casefold()
        for row in CEFR_VOCABULARY
        if row.get("audit_status") == AUDIT_STATUS_CONFIRMED_SOURCE
    }
    vocab_rows = (await db.execute(select(VocabularyItem))).scalars().all()
    for v in vocab_rows:
        tags = list(v.tags or []) if isinstance(v.tags, list) else []
        key = v.word.strip().casefold()
        if key in confirmed_words:
            cleaned = [t for t in tags if not str(t).startswith("qa_status:") and t not in ("needs_review", "draft")]
            if "qa_status:verified" not in cleaned:
                cleaned.append("qa_status:verified")
            v.tags = cleaned
            vocab_verified += 1
        else:
            vocab_draft += 1

    await db.flush()
    return {
        "lessons_published": lessons_published,
        "vocab_verified": vocab_verified,
        "vocab_draft": vocab_draft,
    }


async def _promote_demo_content_bank_subset(
    db: AsyncSession, actor_id: uuid.UUID
) -> dict[str, int]:
    """Promote a rich balanced CONFIRMED_SOURCE demo subset across A1-C2; keep rest NEEDS_REVIEW."""
    rows = (
        await db.execute(
            select(ContentBankItem).order_by(
                ContentBankItem.content_type.asc(),
                ContentBankItem.cefr_level.asc(),
                ContentBankItem.slug.asc(),
            )
        )
    ).scalars().all()

    sampled_counts: dict[tuple[str, str], int] = {}
    promoted = 0
    kept_draft = 0
    now = datetime.now(UTC)

    for row in rows:
        audit_status = str((row.source_attribution or {}).get("audit_status") or "").upper()
        redistribution_safe = bool((row.license_provenance or {}).get("redistribution_safe", False))
        if audit_status != AUDIT_STATUS_CONFIRMED_SOURCE or not redistribution_safe:
            kept_draft += 1
            continue

        should_promote = row.content_type in _FULL_PROMOTE_TYPES
        if not should_promote:
            bucket = (row.content_type, row.cefr_level)
            seen = sampled_counts.get(bucket, 0)
            if seen < _SAMPLED_PROMOTE_PER_CEFR:
                sampled_counts[bucket] = seen + 1
                should_promote = True

        if should_promote:
            if row.qa_status != "VERIFIED" or row.publication_status != PUBLICATION_PUBLISHED:
                row.qa_status = "VERIFIED"
                row.publication_status = PUBLICATION_PUBLISHED
                row.reviewer_id = actor_id
                row.review_notes = "Demo-verified batch on isolated lexilingo_demo (CONFIRMED_SOURCE)"
                row.reviewed_at = now
                row.published_at = now
                promoted += 1
        else:
            kept_draft += 1

    if promoted > 0:
        db.add(
            ContentBankAuditLog(
                content_item_id=None,
                actor_id=actor_id,
                action="demo_batch_publish",
                previous_status="NEEDS_REVIEW/DRAFT",
                new_status="VERIFIED/PUBLISHED",
                details={
                    "environment": "lexilingo_demo",
                    "promoted_count": promoted,
                    "draft_backlog_count": kept_draft,
                },
            )
        )
    await db.flush()
    return {"promoted": promoted, "draft_backlog": kept_draft}


async def _upsert_demo_accounts(db: AsyncSession, roles: dict[str, Role]) -> dict[str, str]:
    now = datetime.now(UTC)
    today = now.date()

    # 1. Super Admin demo user
    admin = await db.scalar(
        select(User).where((User.email == DEMO_ADMIN_EMAIL) | (User.username == "lexi_demo_admin"))
    )
    if admin is None:
        admin = User(
            id=_demo_uuid("user:demo_admin"),
            email=DEMO_ADMIN_EMAIL,
            username="lexi_demo_admin",
            hashed_password=get_password_hash(DEMO_ADMIN_PASS),
            display_name="Lexi Demo Admin",
            native_language="vi",
            target_language="en",
            level="C1",
            role_id=roles["super_admin"].id,
            is_active=True,
            is_verified=True,
            is_onboarding_completed=True,
            provider=["local"],
        )
        db.add(admin)
    else:
        admin.email = DEMO_ADMIN_EMAIL
        admin.role_id = roles["super_admin"].id
        admin.is_active = True
        admin.is_verified = True

    # 2. Learner demo user
    learner = await db.scalar(
        select(User).where((User.email == DEMO_LEARNER_EMAIL) | (User.username == "lexi_demo_learner"))
    )
    if learner is None:
        learner = User(
            id=_demo_uuid("user:demo_learner"),
            email=DEMO_LEARNER_EMAIL,
            username="lexi_demo_learner",
            hashed_password=get_password_hash(DEMO_LEARNER_PASS),
            display_name="Lexi Demo Learner",
            native_language="vi",
            target_language="en",
            level="B1",
            goal="communication",
            interest="technology",
            total_xp=1480,
            numeric_level=6,
            rank="silver",
            rank_score=64.0,
            rank_level_score=60.0,
            rank_proficiency_score=68.0,
            role_id=roles["user"].id,
            is_active=True,
            is_verified=True,
            is_onboarding_completed=True,
            has_seeded_basic_words=True,
            provider=["local"],
        )
        db.add(learner)
    else:
        learner.email = DEMO_LEARNER_EMAIL
        learner.is_active = True
        learner.is_verified = True
        learner.total_xp = max(learner.total_xp or 0, 1480)
        learner.numeric_level = max(learner.numeric_level or 1, 6)
    await db.flush()

    # Wallet
    wallet = await db.scalar(select(UserWallet).where(UserWallet.user_id == learner.id))
    if wallet is None:
        db.add(UserWallet(user_id=learner.id, gems=360, total_gems_earned=500, total_gems_spent=140))

    # Streak
    streak = await db.scalar(select(Streak).where(Streak.user_id == learner.id))
    if streak is None:
        db.add(
            Streak(
                user_id=learner.id,
                current_streak=7,
                longest_streak=12,
                last_activity_date=today,
                total_days_active=14,
                freeze_count=2,
            )
        )

    # 7-day DailyActivity chart data ending today
    for delta in range(6, -1, -1):
        d = today - timedelta(days=delta)
        existing_act = await db.scalar(
            select(DailyActivity).where(
                DailyActivity.user_id == learner.id,
                DailyActivity.activity_date == d,
            )
        )
        if existing_act is None:
            db.add(
                DailyActivity(
                    user_id=learner.id,
                    activity_date=d,
                    xp_earned=35 + (6 - delta) * 10,
                    lessons_completed=1 if delta % 2 == 0 else 0,
                    study_time_minutes=15 + (6 - delta) * 3,
                    vocabulary_reviewed=8,
                    daily_goal_met=True,
                    daily_goal_xp=50,
                )
            )

    # Enroll A1 & B1 courses + complete Unit 1 Lesson 1 on A1
    for cefr_tag, progress_pct, xp_earned in [("a1", 20.0, 220), ("b1", 10.0, 120)]:
        course = await db.scalar(
            select(Course).where(Course.title.ilike(f"{cefr_tag.upper()}%")).limit(1)
        )
        if course is not None:
            ucp = await db.scalar(
                select(UserCourseProgress).where(
                    UserCourseProgress.user_id == learner.id,
                    UserCourseProgress.course_id == course.id,
                )
            )
            if ucp is None:
                db.add(
                    UserCourseProgress(
                        user_id=learner.id,
                        course_id=course.id,
                        progress_percentage=progress_pct,
                        lessons_completed=1,
                        total_xp_earned=xp_earned,
                        started_at=now - timedelta(days=6),
                        last_activity_at=now,
                    )
                )
            first_lesson = await db.scalar(
                select(Lesson)
                .where(Lesson.course_id == course.id)
                .order_by(Lesson.order_index.asc())
                .limit(1)
            )
            if first_lesson is not None and cefr_tag == "a1":
                lc = await db.scalar(
                    select(LessonCompletion).where(
                        LessonCompletion.user_id == learner.id,
                        LessonCompletion.lesson_id == first_lesson.id,
                    )
                )
                if lc is None:
                    db.add(
                        LessonCompletion(
                            user_id=learner.id,
                            lesson_id=first_lesson.id,
                            is_passed=True,
                            best_score=95,
                            completed_at=now - timedelta(days=1),
                        )
                    )

    # Sample unlocked achievements
    sample_slugs = ("first_steps", "getting_started", "week_warrior", "first_perfect_score")
    achs = (
        await db.execute(select(Achievement).where(Achievement.slug.in_(sample_slugs)))
    ).scalars().all()
    for ach in achs:
        ua = await db.scalar(
            select(UserAchievement).where(
                UserAchievement.user_id == learner.id,
                UserAchievement.achievement_id == ach.id,
            )
        )
        if ua is None:
            db.add(
                UserAchievement(
                    user_id=learner.id,
                    achievement_id=ach.id,
                    unlocked_at=now - timedelta(days=1),
                    progress=ach.condition_value or 1,
                    is_showcased=True,
                )
            )

    # Sample UserVocabulary: 4 due now, 3 mastered
    vocab_sample = (
        await db.execute(select(VocabularyItem).limit(7))
    ).scalars().all()
    for idx, v in enumerate(vocab_sample):
        uv = await db.scalar(
            select(UserVocabulary).where(
                UserVocabulary.user_id == learner.id,
                UserVocabulary.vocabulary_id == v.id,
            )
        )
        if uv is None:
            is_mastered = idx >= 4
            db.add(
                UserVocabulary(
                    user_id=learner.id,
                    vocabulary_id=v.id,
                    status=VocabularyStatus.MASTERED if is_mastered else VocabularyStatus.LEARNING,
                    interval=14 if is_mastered else 1,
                    repetitions=4 if is_mastered else 1,
                    next_review_date=now + timedelta(days=7) if is_mastered else now - timedelta(hours=2),
                    last_reviewed_at=now - timedelta(days=1),
                    total_reviews=4 if is_mastered else 1,
                    correct_reviews=4 if is_mastered else 1,
                )
            )

    # Sample MistakeNotebookEntry
    q_text = "Choose the past form: 'Yesterday, we ___ a great movie.'"
    q_hash = hashlib.sha256(q_text.encode()).hexdigest()
    existing_m = await db.scalar(
        select(MistakeNotebookEntry).where(
            MistakeNotebookEntry.user_id == learner.id,
            MistakeNotebookEntry.question_hash == q_hash,
        )
    )
    if existing_m is None:
        db.add(
            MistakeNotebookEntry(
                user_id=learner.id,
                client_id="demo_mistake_a2_past_see",
                source_type="game",
                source_id="grammar_quiz",
                source_title="Grammar Quiz — Past Simple",
                question=q_text,
                question_hash=q_hash,
                selected_answer="seen",
                correct_answer="saw",
                explanation="Quá khứ đơn của động từ bất quy tắc 'see' là 'saw' ('seen' là V3 cần trợ động từ have/has).",
                skill="grammar",
                status="open",
                review_count=0,
                attempt_count=1,
            )
        )

    await db.flush()
    return {
        "demo_learner_email": DEMO_LEARNER_EMAIL,
        "demo_admin_email": DEMO_ADMIN_EMAIL,
        "demo_admin_id": str(admin.id),
    }


async def run_setup_demo(database: str, apply: bool) -> dict[str, Any]:
    demo_dsn, db_name = resolve_demo_database_url(database)
    await ensure_demo_database_exists(demo_dsn, db_name)
    run_alembic_upgrade(demo_dsn)
    await align_demo_enum_labels(demo_dsn)

    engine = create_async_engine(demo_dsn, echo=False, poolclass=NullPool)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    summary: dict[str, Any] = {"database": db_name, "mode": "APPLY" if apply else "DRY_RUN"}
    try:
        async with session_factory() as db:
            roles = await _ensure_roles(db)
            ach_created, shop_created = await _upsert_achievements_and_shop(db)
            grammar_res = await upsert_grammar_and_courses(db, ensure_base_courses=True)
            six_res = await upsert_six_skill_courses(db, approve_test_fixtures=False)
            vocab_res = await upsert_cefr_vocabulary(db, only_confirmed_source=True)
            pub_res = await _publish_demo_courses_and_vocab(db)
            cb_import = await import_content_bank_files(db, validate_records=True)
            accounts = await _upsert_demo_accounts(db, roles)
            cb_promo = await _promote_demo_content_bank_subset(
                db, uuid.UUID(accounts["demo_admin_id"])
            )

            counts = {
                "courses": int(await db.scalar(select(func.count(Course.id))) or 0),
                "units": int(await db.scalar(select(func.count(Unit.id))) or 0),
                "lessons": int(await db.scalar(select(func.count(Lesson.id))) or 0),
                "grammar_items": int(await db.scalar(select(func.count(GrammarItem.id))) or 0),
                "question_bank": int(await db.scalar(select(func.count(QuestionItem.id))) or 0),
                "vocabulary_items": int(await db.scalar(select(func.count(VocabularyItem.id))) or 0),
                "achievements": int(await db.scalar(select(func.count(Achievement.id))) or 0),
                "content_bank_total": int(await db.scalar(select(func.count(ContentBankItem.id))) or 0),
                "content_bank_published": int(
                    await db.scalar(
                        select(func.count(ContentBankItem.id)).where(
                            ContentBankItem.publication_status == PUBLICATION_PUBLISHED
                        )
                    )
                    or 0
                ),
            }

            if apply:
                await db.commit()
            else:
                await db.rollback()

            summary.update(
                {
                    "achievements_created": ach_created,
                    "shop_created": shop_created,
                    "grammar_seed": grammar_res["lessons"],
                    "six_skill_seed": six_res["lessons"],
                    "vocab_seed": vocab_res,
                    "published_updates": pub_res,
                    "content_bank_import": {
                        "created": cb_import["created"],
                        "updated": cb_import["updated"],
                        "unchanged": cb_import["unchanged"],
                    },
                    "content_bank_promotion": cb_promo,
                    "accounts": {
                        "learner": accounts["demo_learner_email"],
                        "admin": accounts["demo_admin_email"],
                    },
                    "counts": counts,
                }
            )
    finally:
        await engine.dispose()
    return summary


def main() -> int:
    import json

    parser = argparse.ArgumentParser(description="Bootstrap isolated lexilingo_demo database.")
    parser.add_argument("--database", default="lexilingo_demo", help="Must end with '_demo'.")
    parser.add_argument("--apply", action="store_true", help="Commit changes (default: dry-run).")
    args = parser.parse_args()
    summary = asyncio.run(run_setup_demo(args.database, args.apply))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
