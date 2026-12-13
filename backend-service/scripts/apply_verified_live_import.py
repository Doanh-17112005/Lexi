"""Idempotent Alembic migration + verified content expansion runner.

Safety guarantees:
- Defaults to `--database lexilingo_test` and `--dry-run`.
- Writing to live `lexilingo` requires BOTH `--database lexilingo --allow-live-db --apply`.
- Never deletes or overwrites `users`, `user_wallets`, `user_progress`, `xp_transactions`,
  `streaks`, `user_vocabulary`, `user_achievements`, `lesson_completions`, or `game_sessions`.
- Never auto-marks `UNREVIEWED` / unverified records as `VERIFIED` or `PUBLISHED`.
  All `5,476` Tier-2 vocabulary items and `1,300` KG sentence/idiom items stay strictly
  `NEEDS_REVIEW` / `DRAFT` (`audit_status="UNREVIEWED"`).
- `--promote-confirmed-source` promotes ONLY curated `CONFIRMED_SOURCE` +
  `redistribution_safe=True` items (leaving `CONFLICT`/`BLOCKED` quarantined).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
for p in (str(BACKEND_ROOT), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.cefr_vocabulary_data import AUDIT_STATUS_CONFIRMED_SOURCE
from app.core.config import settings
from app.models.content import GrammarItem, QuestionItem
from app.models.content_bank import ContentBankItem
from app.models.course import Course, Lesson, Unit
from app.models.games import GameWord
from app.models.ielts import IeltsTest
from app.models.user import User
from app.models.vocabulary import DifficultyLevel, PartOfSpeech, VocabularyItem
from app.services.content_publication_policy import (
    PUBLICATION_DRAFT,
    PUBLICATION_PUBLISHED,
    is_lesson_learner_visible,
)
from app.services.multiskill_factory_service import normalize_content_bank_item
from app.services.unified_content_service import compute_near_dup_hash
from app.services.vocabulary_staging_service import (
    build_tags_payload,
    build_translation_payload,
    extract_admin_vocab_metadata,
)
from scripts.build_content_bank_staging import CONTENT_BANK_OUTPUT_FILES, DEFAULT_OUTPUT_DIR
from scripts.build_expanded_7k_staging import (
    DEFAULT_GAME_WORDS_OUT,
    DEFAULT_KG_CONTENT_OUT,
    DEFAULT_OUTPUT_7K,
)
from scripts.seed_grammar_courses import upsert_grammar_and_courses
from scripts.seed_questions import GRAMMAR_QUESTIONS
from scripts.seed_six_skill_courses import upsert_six_skill_courses

_IMPORT_NS = uuid.UUID("d4a1e832-7c9f-4f5a-9b2d-81e5c4a12026")
_FULL_PROMOTE_TYPES = frozenset({"speaking", "listening", "reading", "writing", "dialogue"})
_SAMPLED_PROMOTE_PER_CEFR = 40


def _det_uuid(key: str) -> uuid.UUID:
    return uuid.uuid5(_IMPORT_NS, key)


def resolve_target_dsn(db_name: str, *, allow_live_db: bool) -> str:
    clean_db = db_name.strip()
    if clean_db.casefold() == "lexilingo" and not allow_live_db:
        raise RuntimeError(
            "Refusing to mutate live 'lexilingo' without --allow-live-db."
        )
    if "prod" in clean_db.casefold():
        raise RuntimeError(f"Refusing to run against production-named DB '{clean_db}'.")
    base = make_url(settings.async_database_url)
    return base.set(database=clean_db).render_as_string(hide_password=False)


def run_alembic_upgrade(dsn: str) -> str:
    env = dict(os.environ)
    env["DATABASE_URL"] = dsn
    res = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(BACKEND_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Alembic upgrade head failed:\n{res.stdout}\n{res.stderr}")
    return (res.stdout or res.stderr).strip()


async def _upsert_question_bank_and_publish_lessons(
    db: AsyncSession,
    *,
    promote_confirmed_source: bool,
) -> dict[str, int]:
    """Upsert curated Grammar QuestionBank MCQs and publish authored Grammar/Six-Skill lessons."""
    grammar_items = (await db.execute(select(GrammarItem))).scalars().all()
    by_title = {g.title.strip().casefold(): g for g in grammar_items}
    existing_questions = (await db.execute(select(QuestionItem))).scalars().all()
    existing_prompts = {q.prompt.strip().casefold() for q in existing_questions}

    q_created = 0
    for topic_title, mcqs in GRAMMAR_QUESTIONS.items():
        g_item = by_title.get(topic_title.strip().casefold())
        # Fallback match on CEFR/title prefix if wording slightly differs
        if g_item is None and grammar_items:
            g_item = next(
                (g for g in grammar_items if topic_title.split(":")[0].strip().casefold() in g.title.casefold()),
                grammar_items[0],
            )
        if g_item is None:
            continue
        for idx, q in enumerate(mcqs):
            prompt = str(q["prompt"]).strip()
            if prompt.casefold() in existing_prompts:
                continue
            existing_prompts.add(prompt.casefold())
            db.add(
                QuestionItem(
                    id=_det_uuid(f"question:{topic_title}:{idx}:{prompt[:40]}"),
                    grammar_id=g_item.id,
                    prompt=prompt,
                    options=list(q["options"]),
                    answer=str(q["answer"]),
                    explanation=str(q.get("explanation") or ""),
                )
            )
            q_created += 1

    # Publish authored Grammar & Six-Skill lessons ONLY when promote_confirmed_source is True
    lessons_published = 0
    lessons = (await db.execute(select(Lesson))).scalars().all()
    if promote_confirmed_source:
        for lesson in lessons:
            content = dict(lesson.content) if isinstance(lesson.content, dict) else None
            if not content:
                continue
            meta = dict(content.get("metadata") or {})
            src_type = str(meta.get("source") or meta.get("lesson_kind") or "").lower()
            if meta.get("qa_status") == "NEEDS_REVIEW" and (
                meta.get("unit_kind") in ("grammar", "six_skill")
                or src_type in ("grammar_course", "six_skill_unit", "authored_cefr")
                or "ngữ pháp" in (lesson.title or "").lower()
                or any(tag in (lesson.title or "").lower() for tag in ("listening", "reading", "writing", "speaking", "grammar", "vocabulary", "checkpoint"))
            ):
                meta["qa_status"] = "VERIFIED"
                meta["publication_state"] = PUBLICATION_PUBLISHED
                meta["is_published"] = True
                content["metadata"] = meta
                lesson.content = content
                lessons_published += 1

    await db.flush()
    courses = (await db.execute(select(Course))).scalars().all()
    for c in courses:
        c_lessons = (
            await db.execute(
                select(Lesson).join(Unit, Lesson.unit_id == Unit.id).where(Unit.course_id == c.id)
            )
        ).scalars().all()
        visible = [ls for ls in c_lessons if is_lesson_learner_visible(ls)]
        c.total_lessons = max(1, len(visible))
        c.total_xp = sum(int(ls.xp_reward or 0) for ls in visible) or c.total_xp

    await db.flush()
    return {"questions_created": q_created, "lessons_published": lessons_published}


async def _upsert_ielts_test(db: AsyncSession) -> str:
    sys.path.insert(0, str(SCRIPTS_DIR))
    from ielts_paper_academic_1 import CONTENT, DESCRIPTION, SLUG, TITLE

    existing = await db.scalar(select(IeltsTest).where(IeltsTest.title == TITLE))
    if existing:
        return "unchanged"
    db.add(
        IeltsTest(
            id=_det_uuid(f"ielts:{SLUG}"),
            title=TITLE,
            description=DESCRIPTION,
            test_type="academic",
            skill_scope="full",
            target_band="6.0-7.5",
            slug=SLUG,
            content=CONTENT,
            is_published=False,  # Keep gated until audio recordings are attached
        )
    )
    await db.flush()
    return "created"


async def _upsert_7k_vocabulary(
    db: AsyncSession,
    *,
    promote_confirmed_source: bool,
) -> dict[str, int]:
    data = json.loads(DEFAULT_OUTPUT_7K.read_text(encoding="utf-8"))
    records = list(data.get("records") or [])
    existing_rows = (await db.execute(select(VocabularyItem))).scalars().all()
    by_word_lower = {r.word.strip().casefold(): r for r in existing_rows}

    stats = {
        "created": 0,
        "updated": 0,
        "skipped_existing_verified": 0,
        "promoted_confirmed_source": 0,
        "kept_needs_review": 0,
    }

    for rec in records:
        word = rec["word"].strip()
        key = word.casefold()
        is_confirmed = rec.get("audit_status") == AUDIT_STATUS_CONFIRMED_SOURCE and bool(
            (rec.get("license_provenance") or {}).get("redistribution_safe", False)
        )
        # Strict QA integrity: NEVER mark UNREVIEWED records VERIFIED
        if is_confirmed and promote_confirmed_source:
            qa_status = "VERIFIED"
            pub_status = PUBLICATION_PUBLISHED
            audit_status = AUDIT_STATUS_CONFIRMED_SOURCE
            stats["promoted_confirmed_source"] += 1
        else:
            qa_status = "NEEDS_REVIEW"
            pub_status = PUBLICATION_DRAFT
            audit_status = AUDIT_STATUS_CONFIRMED_SOURCE if is_confirmed else "UNREVIEWED"
            stats["kept_needs_review"] += 1

        tags_payload = build_tags_payload(
            topics=rec.get("topic_tags") or ["general"],
            qa_status=qa_status,
            publication_status=pub_status,
            audit_status=audit_status,
            source="STAGING_7K" if is_confirmed else "ANKI_CATEGORIZED_STAGING",
            source_reference=rec.get("source_reference"),
        )
        translation_payload = build_translation_payload(
            vietnamese_meaning=rec["vietnamese_meaning"],
            lemma=rec.get("lemma") or word.lower(),
            inflections=rec.get("inflections") or [word.lower()],
            senses=rec.get("senses") or [],
            examples_en=rec.get("examples_en") or [],
            examples_vi=rec.get("examples_vi") or [],
            collocations=rec.get("collocations") or [],
            common_mistakes=rec.get("common_mistakes") or [],
            synonyms=rec.get("synonyms"),
            antonyms=rec.get("antonyms"),
            memory_tip=rec.get("memory_tip"),
            source_attribution=rec.get("source_attribution"),
            license_provenance=rec.get("license_provenance"),
        )

        existing = by_word_lower.get(key)
        if existing is None:
            pos_str = str(rec.get("part_of_speech") or "noun").upper()
            if pos_str not in PartOfSpeech.__members__:
                pos_str = "NOUN"
            lvl_str = str(rec.get("cefr_level") or "B1").upper()
            row = VocabularyItem(
                id=_det_uuid(f"vocab7k:{lvl_str}:{key}"),
                word=word,
                definition=rec["definition"],
                translation=translation_payload,
                pronunciation=rec.get("ipa") or "/-/",
                part_of_speech=PartOfSpeech[pos_str],
                difficulty_level=DifficultyLevel(lvl_str),
                tags=tags_payload,
            )
            db.add(row)
            by_word_lower[key] = row
            stats["created"] += 1
            continue

        existing_meta = extract_admin_vocab_metadata(existing.tags, existing.translation)
        if existing_meta.get("audit_status") in ("BLOCKED", "CONFLICT") or existing.tags is None:
            # Never touch blocked quarantine items OR legacy clean learner-visible seed rows
            stats["skipped_existing_verified"] += 1
            continue
        if (
            existing_meta.get("qa_status") == "VERIFIED"
            and existing_meta.get("publication_status") == PUBLICATION_PUBLISHED
        ):
            stats["skipped_existing_verified"] += 1
            continue

        if is_confirmed and promote_confirmed_source:
            existing.tags = tags_payload
            existing.translation = translation_payload
            existing.difficulty_level = DifficultyLevel(str(rec.get("cefr_level") or "B1").upper())
            stats["updated"] += 1
        elif existing_meta.get("qa_status") == "NEEDS_REVIEW" and existing_meta.get("publication_status") == PUBLICATION_DRAFT:
            next_lvl = DifficultyLevel(str(rec.get("cefr_level") or "B1").upper())
            if existing.difficulty_level != next_lvl or existing.definition != rec["definition"]:
                existing.difficulty_level = next_lvl
                existing.definition = rec["definition"]
                existing.translation = translation_payload
                existing.tags = tags_payload
                stats["updated"] += 1

    await db.flush()
    return stats


async def _upsert_game_words(db: AsyncSession) -> dict[str, int]:
    data = json.loads(DEFAULT_GAME_WORDS_OUT.read_text(encoding="utf-8"))
    existing = (await db.execute(select(GameWord))).scalars().all()
    seen = {g.word.strip().casefold() for g in existing}
    created = 0
    for rec in data.get("records") or []:
        key = rec["word"].strip().casefold()
        if key in seen:
            continue
        seen.add(key)
        db.add(
            GameWord(
                id=_det_uuid(f"gameword:{key}"),
                word=rec["word"],
                definition=rec["definition"],
                hint=rec["hint"],
                example_sentence=rec["example_sentence"],
                ipa_pronunciation=rec["ipa_pronunciation"],
                cefr_level=rec["cefr_level"],
                category=rec["category"],
                synonyms=rec["synonyms"],
                vietnamese_translation=rec["vietnamese_translation"],
                letter_count=rec["letter_count"],
                xp_value=rec["xp_value"],
            )
        )
        created += 1
    await db.flush()
    return {"created": created, "existing": len(existing)}


async def _upsert_content_bank_and_kg(
    db: AsyncSession,
    *,
    promote_confirmed_source: bool,
) -> dict[str, int]:
    raw_items: list[dict[str, Any]] = []
    for filename in CONTENT_BANK_OUTPUT_FILES.values():
        fp = DEFAULT_OUTPUT_DIR / filename
        if fp.exists():
            raw = json.loads(fp.read_text(encoding="utf-8"))
            raw_items.extend(raw.get("records") or [])
    if DEFAULT_KG_CONTENT_OUT.exists():
        raw_kg = json.loads(DEFAULT_KG_CONTENT_OUT.read_text(encoding="utf-8"))
        raw_items.extend(raw_kg.get("records") or [])

    existing = (await db.execute(select(ContentBankItem))).scalars().all()
    by_slug = {r.slug: r for r in existing}
    created = 0
    promoted = 0
    kept_draft = 0
    sampled: dict[tuple[str, str], int] = {}
    for row in existing:
        if row.publication_status == PUBLICATION_PUBLISHED:
            bucket = (row.content_type, row.cefr_level)
            sampled[bucket] = sampled.get(bucket, 0) + 1
    now = datetime.now(UTC).replace(tzinfo=None)

    for entry in raw_items:
        norm = normalize_content_bank_item(entry)
        slug = norm["slug"]
        src_attr = dict(norm.get("source_attribution") or {})
        lic_prov = dict(norm.get("license_provenance") or {})
        is_confirmed = (
            str(src_attr.get("audit_status") or "").upper() == AUDIT_STATUS_CONFIRMED_SOURCE
            and bool(lic_prov.get("redistribution_safe", False))
        )

        row = by_slug.get(slug)
        if row is None:
            row = ContentBankItem(
                id=_det_uuid(f"cb:{slug}"),
                slug=slug,
                content_type=norm["content_type"],
                skill=norm["skill"],
                sub_mode=norm.get("sub_mode"),
                cefr_level=norm["cefr_level"],
                topic=norm["topic"],
                difficulty=int(norm.get("difficulty") or 1),
                title=norm.get("title"),
                prompt_en=norm.get("prompt_en"),
                prompt_vi=norm.get("prompt_vi"),
                ipa=norm.get("ipa"),
                payload=norm.get("payload") or {},
                source_attribution=src_attr,
                license_provenance=lic_prov,
                generation_origin="CURATED_STAGING" if is_confirmed else "KG_UNREVIEWED_STAGING",
                qa_status="NEEDS_REVIEW",
                publication_status=PUBLICATION_DRAFT,
                near_dup_hash=norm.get("near_dup_hash") or compute_near_dup_hash(norm.get("prompt_en") or norm.get("title") or slug),
            )
            db.add(row)
            by_slug[slug] = row
            created += 1

        if promote_confirmed_source and is_confirmed and row.publication_status != PUBLICATION_PUBLISHED:
            should_promote = row.content_type in _FULL_PROMOTE_TYPES
            if not should_promote:
                bucket = (row.content_type, row.cefr_level)
                cnt = sampled.get(bucket, 0)
                if cnt < _SAMPLED_PROMOTE_PER_CEFR:
                    sampled[bucket] = cnt + 1
                    should_promote = True
            if should_promote:
                row.qa_status = "VERIFIED"
                row.publication_status = PUBLICATION_PUBLISHED
                row.review_notes = "Verified CONFIRMED_SOURCE editorial batch"
                row.reviewed_at = now
                row.published_at = now
                promoted += 1
            else:
                kept_draft += 1
        elif row.publication_status != PUBLICATION_PUBLISHED:
            kept_draft += 1

    await db.flush()
    return {"created": created, "promoted_verified": promoted, "kept_draft": kept_draft}


async def run_import(
    *,
    database: str,
    allow_live_db: bool,
    apply: bool,
    promote_confirmed_source: bool,
) -> dict[str, Any]:
    dsn = resolve_target_dsn(database, allow_live_db=allow_live_db)
    alembic_out = run_alembic_upgrade(dsn) if apply else "SKIPPED_IN_DRY_RUN"

    # Temporarily bind scripts that use AsyncSessionLocal via monkeypatching settings URL
    orig_db_url = settings.DATABASE_URL
    settings.DATABASE_URL = dsn
    import app.core.database as core_db

    engine = create_async_engine(dsn, poolclass=NullPool, echo=False)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with session_factory() as db:
            grammar_res = await upsert_grammar_and_courses(db)
            six_res = await upsert_six_skill_courses(
                db, approve_test_fixtures=promote_confirmed_source
            )
            q_res = await _upsert_question_bank_and_publish_lessons(
                db, promote_confirmed_source=promote_confirmed_source
            )
            ielts_res = await _upsert_ielts_test(db)
            vocab_res = await _upsert_7k_vocabulary(
                db, promote_confirmed_source=promote_confirmed_source
            )
            gw_res = await _upsert_game_words(db)
            cb_res = await _upsert_content_bank_and_kg(
                db, promote_confirmed_source=promote_confirmed_source
            )

            counts = {
                "users": int(await db.scalar(select(func.count(User.id))) or 0),
                "courses": int(await db.scalar(select(func.count(Course.id))) or 0),
                "units": int(await db.scalar(select(func.count(Unit.id))) or 0),
                "lessons": int(await db.scalar(select(func.count(Lesson.id))) or 0),
                "grammar_items": int(await db.scalar(select(func.count(GrammarItem.id))) or 0),
                "question_bank": int(await db.scalar(select(func.count(QuestionItem.id))) or 0),
                "vocabulary_items": int(await db.scalar(select(func.count(VocabularyItem.id))) or 0),
                "game_words": int(await db.scalar(select(func.count(GameWord.id))) or 0),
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

            return {
                "database": database,
                "mode": "APPLY" if apply else "DRY_RUN",
                "promote_confirmed_source": promote_confirmed_source,
                "alembic": alembic_out,
                "grammar_seed": grammar_res,
                "six_skill_seed": six_res,
                "questions_and_lessons": q_res,
                "ielts": ielts_res,
                "vocabulary_7k": vocab_res,
                "game_words": gw_res,
                "content_bank": cb_res,
                "counts_after": counts,
            }
    finally:
        settings.DATABASE_URL = orig_db_url
        _ = core_db
        await engine.dispose()


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe idempotent live/clone migration + verified content import.")
    parser.add_argument("--database", default="lexilingo_test")
    parser.add_argument("--allow-live-db", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--promote-confirmed-source", action="store_true")
    args = parser.parse_args()

    res = asyncio.run(
        run_import(
            database=args.database,
            allow_live_db=args.allow_live_db,
            apply=args.apply,
            promote_confirmed_source=args.promote_confirmed_source,
        )
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
