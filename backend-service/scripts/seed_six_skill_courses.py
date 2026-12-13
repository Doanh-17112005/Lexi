"""Idempotent upsert script integrating 6-skill CEFR staging into test courses.

Builds a 6-Skill Mastery Unit (`order_index=3`) for each CEFR course (`A1`–`C2`)
combining curated vocabulary (`cefr_vocab_staging.json`) and multi-skill staging
items (`cefr_multiskill_staging.json`) across:
  vocabulary, grammar, listening, reading, writing, speaking + unit checkpoint quiz.

Safety guarantees:
- Defaults strictly to `--target test --dry-run` (refuses non-`_test` DBs unless `--target local`).
- Every seeded lesson defaults to `qa_status='NEEDS_REVIEW'` & `publication_state='DRAFT'`
  so learners see explicit unavailable gating until editorial QA approval.
- `--approve-test-fixtures` is permitted ONLY on `*_test` databases for E2E verification.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import uuid
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, or_, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.database import Base
from app.models.course import Course, Lesson, Unit
from app.services.content_publication_policy import PUBLICATION_DRAFT, PUBLICATION_PUBLISHED, is_lesson_learner_visible
from app.services.vocabulary_staging_service import CEFR_LEVELS, DEFAULT_STAGING_CATALOG_PATH
from scripts.build_multiskill_staging import DEFAULT_MULTISKILL_STAGING_PATH
from scripts.seed_grammar_courses import _ensure_base_course, _ensure_general_category

_SIX_SKILL_NAMESPACE = uuid.UUID("a3f7d240-98a4-4f21-81a0-59d1431b6060")
_SKILLS_ORDER: tuple[str, ...] = (
    "vocabulary",
    "grammar",
    "listening",
    "reading",
    "writing",
    "speaking",
)


def _uuid(key: str) -> uuid.UUID:
    return uuid.uuid5(_SIX_SKILL_NAMESPACE, f"six_skill:{key}")


def _resolve_target_url(target: str) -> tuple[str, str]:
    if target == "test":
        env_test = os.getenv("TEST_DATABASE_URL")
        url = make_url(env_test) if env_test else make_url(settings.DATABASE_URL).set(database="lexilingo_test")
        db_name = url.database or ""
        if not db_name.endswith("_test"):
            raise RuntimeError(f"Refusing test seed on non-test database '{db_name}'")
        return url.render_as_string(hide_password=False), db_name

    if target == "local":
        url = make_url(settings.DATABASE_URL)
        return url.render_as_string(hide_password=False), (url.database or "")

    raise ValueError(f"Unsupported target: {target}")


def _build_vocab_exercises_for_level(
    level: str,
    vocab_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    level_items = [r for r in vocab_records if r.get("cefr_level") == level][:4]
    if len(level_items) < 4:
        raise ValueError(f"Expected at least 4 staged vocab records for {level}")

    other_meanings = [item["vietnamese_meaning"] for item in level_items]
    exercises: list[dict[str, Any]] = []
    for idx, item in enumerate(level_items):
        distractors = [m for i, m in enumerate(other_meanings) if i != idx][:3]
        options = [item["vietnamese_meaning"], *distractors]
        exercises.append(
            {
                "id": f"{level.lower()}_vocab_{idx + 1}",
                "type": "multiple_choice",
                "ui_type": "multiple_choice",
                "phase": "task_cycle",
                "skill": "vocabulary",
                "cefr_level": level,
                "topic": (item.get("topic_tags") or ["general"])[0],
                "ipa": item.get("ipa"),
                "part_of_speech": item.get("part_of_speech"),
                "vietnamese_translation": item.get("vietnamese_meaning"),
                "question": f"Chọn nghĩa tiếng Việt đúng cho từ '{item['word']}' ({item.get('ipa', '')}): {item['definition']}",
                "options": options,
                "correct_answer": item["vietnamese_meaning"],
                "explanation": (
                    f"{item['word']} ({item.get('part_of_speech', '')} {item.get('ipa', '')}): "
                    f"{item['vietnamese_meaning']}. Ví dụ: {item['examples_en'][0]} -> {item['examples_vi'][0]}. "
                    f"Mẹo: {item.get('memory_tip', '')}"
                ),
                "hint": f"Gợi ý từ loại: {item.get('part_of_speech', 'word')} | Collocation: {item['collocations'][0]}",
                "difficulty": 1 if level in {"A1", "A2"} else 2,
                "points": 10,
            }
        )
    return exercises


def _convert_multiskill_item_to_exercise(
    item: dict[str, Any],
    idx: int,
) -> dict[str, Any]:
    skill = item["skill"]
    level = item["cefr_level"]
    topic = (item.get("topic_tags") or ["general"])[0]
    exp_full = f"{item['explanation_vi']} Mẹo ghi nhớ: {item['memory_tip']}"

    if skill == "grammar":
        return {
            "id": f"{level.lower()}_grammar_{idx + 1}",
            "type": "multiple_choice",
            "ui_type": "multiple_choice",
            "phase": "language_focus",
            "skill": "grammar",
            "cefr_level": level,
            "topic": topic,
            "question": f"[{item['title']}] {item['prompt']}",
            "options": list(item["options"]),
            "correct_answer": item["correct_answer"],
            "explanation": exp_full,
            "hint": f"Cấu trúc trọng tâm: {item.get('target_structure', '')}",
            "difficulty": 1 if level in {"A1", "A2"} else 2,
            "points": 15,
        }

    if skill == "listening":
        return {
            "id": f"{level.lower()}_listening_{idx + 1}",
            "type": "multiple_choice",
            "ui_type": "listen_and_choose",
            "phase": "task_cycle",
            "skill": "listening",
            "cefr_level": level,
            "topic": topic,
            "question": f"Listen / Transcript ({item.get('focus_sound', '')}): \"{item['audio_transcript']}\"\n\n{item['prompt']}",
            "options": list(item["options"]),
            "correct_answer": item["correct_answer"],
            "explanation": exp_full,
            "hint": f"Chú ý trọng tâm nghe: {item.get('focus_sound', '')}",
            "difficulty": 1 if level in {"A1", "A2"} else 2,
            "points": 15,
        }

    if skill == "reading":
        return {
            "id": f"{level.lower()}_reading_{idx + 1}",
            "type": "multiple_choice",
            "ui_type": "reading_comprehension",
            "phase": "task_cycle",
            "skill": "reading",
            "cefr_level": level,
            "topic": topic,
            "question": f"Passage ({item['title']}):\n{item['passage']}\n\nQuestion: {item['prompt']}",
            "options": list(item["options"]),
            "correct_answer": item["correct_answer"],
            "explanation": exp_full,
            "hint": "Đọc câu hỏi trước rồi đối chiếu từ khóa chính trong đoạn văn.",
            "difficulty": 2,
            "points": 15,
        }

    if skill == "writing":
        return {
            "id": f"{level.lower()}_writing_{idx + 1}",
            "type": "fill_blank",
            "ui_type": "short_writing_answer",
            "phase": "task_cycle",
            "skill": "writing",
            "cefr_level": level,
            "topic": topic,
            "question": f"Writing ({item['title']}, target ~{item.get('word_count_target', 30)} words): {item['prompt']}",
            "correct_answer": item["sample_response"],
            "explanation": f"{exp_full} Bài mẫu tham khảo: {item['sample_response']}",
            "hint": f"Tiêu chí chấm: {'; '.join(item.get('rubric') or [])}",
            "difficulty": 2 if level in {"A1", "A2", "B1"} else 3,
            "points": 20,
        }

    # speaking
    return {
        "id": f"{level.lower()}_speaking_{idx + 1}",
        "type": "translate",
        "ui_type": "speaking_repeat",
        "phase": "task_cycle",
        "skill": "speaking",
        "cefr_level": level,
        "topic": topic,
        "question": f"Speaking ({item['title']}, ~{item.get('speaking_seconds', 30)}s): {item['prompt']}\n\nPractice saying: \"{item['sample_response']}\"",
        "correct_answer": item["sample_response"],
        "explanation": f"{exp_full} Mẫu nói tự nhiên: {item['sample_response']}",
        "hint": f"Cụm khóa nên dùng: {', '.join(item.get('key_phrases') or [])}",
        "difficulty": 2,
        "points": 20,
    }


def _build_unit_specs(
    vocab_records: list[dict[str, Any]],
    multiskill_records: list[dict[str, Any]],
    *,
    approve_test_fixtures: bool,
) -> list[dict[str, Any]]:
    meta = {
        "qa_status": "VERIFIED" if approve_test_fixtures else "NEEDS_REVIEW",
        "publication_state": PUBLICATION_PUBLISHED if approve_test_fixtures else PUBLICATION_DRAFT,
        "is_published": bool(approve_test_fixtures),
        "source": "six_skill_staging_factory",
    }

    units: list[dict[str, Any]] = []
    for level in CEFR_LEVELS:
        vocab_ex = _build_vocab_exercises_for_level(level, vocab_records)
        lessons: list[dict[str, Any]] = [
            {
                "slug": f"{level.lower()}-vocab",
                "title": f"{level} Vocabulary Studio",
                "description": f"Curated {level} core vocabulary practice with bilingual context and tips.",
                "outcome": f"Master key {level} words with IPA, collocations, and Vietnamese usage distinctions.",
                "order_index": 1,
                "lesson_type": "lesson",
                "skill": "vocabulary",
                "xp_reward": 40,
                "estimated_minutes": 8,
                "exercises": vocab_ex,
            }
        ]

        checkpoint_exercises: list[dict[str, Any]] = [dict(vocab_ex[0], id=f"{level.lower()}_quiz_vocabulary")]
        for order_idx, skill in enumerate(_SKILLS_ORDER[1:], start=2):
            skill_items = [
                r for r in multiskill_records if r.get("cefr_level") == level and r.get("skill") == skill
            ]
            if len(skill_items) < 2:
                raise ValueError(f"Expected >= 2 multi-skill items for {level}/{skill}")
            converted = [_convert_multiskill_item_to_exercise(it, idx) for idx, it in enumerate(skill_items)]
            lessons.append(
                {
                    "slug": f"{level.lower()}-{skill}",
                    "title": f"{level} {skill.title()} Workshop",
                    "description": f"Structured {level} {skill} training integrated from verified staging.",
                    "outcome": f"Apply {level} {skill} accuracy through guided exercises and Vietnamese feedback.",
                    "order_index": order_idx,
                    "lesson_type": "lesson",
                    "skill": skill,
                    "xp_reward": 45,
                    "estimated_minutes": 10,
                    "exercises": converted,
                }
            )
            checkpoint_exercises.append(dict(converted[0], id=f"{level.lower()}_quiz_{skill}"))

        lessons.append(
            {
                "slug": f"{level.lower()}-unit-quiz",
                "title": f"{level} Six-Skill Checkpoint Quiz",
                "description": f"End-of-unit proficiency check spanning all 6 {level} skills.",
                "outcome": f"Demonstrate balanced readiness across vocabulary, grammar, listening, reading, writing, and speaking at {level}.",
                "order_index": 7,
                "lesson_type": "quiz",
                "skill": "vocabulary",
                "xp_reward": 60,
                "estimated_minutes": 12,
                "exercises": checkpoint_exercises,
            }
        )

        for lesson in lessons:
            lesson["content"] = {
                "version": 2,
                "level": level,
                "skill": lesson["skill"],
                "metadata": dict(meta),
                "exercises": lesson["exercises"],
            }

        units.append(
            {
                "level": level,
                "unit_slug": f"unit-six-skill-{level.lower()}",
                "unit_title": f"Unit 3: {level} Six-Skill Practice",
                "unit_description": f"Integrated 6-skill {level} unit covering vocabulary, grammar, listening, reading, writing, speaking, and checkpoint quiz.",
                "order_index": 3,
                "background_color": "#2563EB",
                "lessons": lessons,
            }
        )
    return units


async def upsert_six_skill_courses(
    db: AsyncSession,
    *,
    approve_test_fixtures: bool = False,
) -> dict[str, Any]:
    vocab_payload = json.loads(DEFAULT_STAGING_CATALOG_PATH.read_text(encoding="utf-8"))
    multiskill_payload = json.loads(DEFAULT_MULTISKILL_STAGING_PATH.read_text(encoding="utf-8"))
    unit_specs = _build_unit_specs(
        vocab_payload["records"],
        multiskill_payload["records"],
        approve_test_fixtures=approve_test_fixtures,
    )

    stats: dict[str, dict[str, int]] = {
        "courses": {"created": 0, "updated": 0, "unchanged": 0},
        "units": {"created": 0, "updated": 0, "unchanged": 0},
        "lessons": {"created": 0, "updated": 0, "unchanged": 0},
    }

    category = await _ensure_general_category(db)

    for unit_spec in unit_specs:
        level = unit_spec["level"]
        course, _ = await _ensure_base_course(db, level, category.id, stats)

        unit_id = _uuid(unit_spec["unit_slug"])
        unit = await db.scalar(
            select(Unit).where(
                Unit.course_id == course.id,
                or_(Unit.id == unit_id, Unit.title == unit_spec["unit_title"]),
            )
        )
        if unit is None:
            unit = Unit(
                id=unit_id,
                course_id=course.id,
                title=unit_spec["unit_title"],
                description=unit_spec["unit_description"],
                order_index=unit_spec["order_index"],
                background_color=unit_spec["background_color"],
                total_lessons=len(unit_spec["lessons"]),
            )
            db.add(unit)
            await db.flush()
            stats["units"]["created"] += 1
        else:
            changed = False
            for field, value in (
                ("title", unit_spec["unit_title"]),
                ("description", unit_spec["unit_description"]),
                ("order_index", unit_spec["order_index"]),
                ("background_color", unit_spec["background_color"]),
                ("total_lessons", len(unit_spec["lessons"])),
            ):
                if getattr(unit, field) != value:
                    setattr(unit, field, value)
                    changed = True
            stats["units"]["updated" if changed else "unchanged"] += 1

        for l_spec in unit_spec["lessons"]:
            l_id = _uuid(l_spec["slug"])
            lesson = await db.scalar(
                select(Lesson).where(
                    Lesson.course_id == course.id,
                    or_(Lesson.id == l_id, (Lesson.unit_id == unit.id) & (Lesson.title == l_spec["title"])),
                )
            )
            if lesson is None:
                lesson = Lesson(
                    id=l_id,
                    course_id=course.id,
                    unit_id=unit.id,
                    title=l_spec["title"],
                    description=l_spec["description"],
                    outcome=l_spec["outcome"],
                    order_index=l_spec["order_index"],
                    pass_threshold=70,
                    estimated_minutes=l_spec["estimated_minutes"],
                    xp_reward=l_spec["xp_reward"],
                    lesson_type=l_spec["lesson_type"],
                    skill=l_spec["skill"],
                    content=l_spec["content"],
                )
                db.add(lesson)
                await db.flush()
                stats["lessons"]["created"] += 1
            else:
                changed = False
                for field, value in (
                    ("unit_id", unit.id),
                    ("title", l_spec["title"]),
                    ("description", l_spec["description"]),
                    ("outcome", l_spec["outcome"]),
                    ("order_index", l_spec["order_index"]),
                    ("pass_threshold", 70),
                    ("estimated_minutes", l_spec["estimated_minutes"]),
                    ("xp_reward", l_spec["xp_reward"]),
                    ("lesson_type", l_spec["lesson_type"]),
                    ("skill", l_spec["skill"]),
                    ("content", l_spec["content"]),
                ):
                    if getattr(lesson, field) != value:
                        setattr(lesson, field, value)
                        changed = True
                stats["lessons"]["updated" if changed else "unchanged"] += 1

        course_lessons = (await db.execute(select(Lesson).where(Lesson.course_id == course.id))).scalars().all()
        published_lessons = [item for item in course_lessons if is_lesson_learner_visible(item)]
        course.total_lessons = max(1, len(published_lessons))
        course.total_xp = sum(int(item.xp_reward or 0) for item in published_lessons) or course.total_xp

    stats["total_six_skill_lessons"] = sum(len(u["lessons"]) for u in unit_specs)
    stats["approve_test_fixtures"] = approve_test_fixtures
    return stats


async def _run_async(args: argparse.Namespace) -> dict[str, Any]:
    url, db_name = _resolve_target_url(args.target)
    if args.approve_test_fixtures and not db_name.endswith("_test"):
        raise RuntimeError("--approve-test-fixtures is allowed ONLY on *_test databases")

    engine = create_async_engine(url, echo=False, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as db:
        result = await upsert_six_skill_courses(
            db,
            approve_test_fixtures=args.approve_test_fixtures,
        )
        if args.apply:
            await db.commit()
        else:
            await db.rollback()
    await engine.dispose()
    result["mode"] = "APPLY" if args.apply else "DRY_RUN"
    result["database"] = db_name
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed 6-skill CEFR units into test/local course tables.")
    parser.add_argument("--target", choices=("test", "local"), default="test")
    parser.add_argument("--apply", action="store_true", help="Commit changes instead of dry-run rollback.")
    parser.add_argument("--approve-test-fixtures", action="store_true", help="Publish fixtures strictly in *_test DBs for E2E.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    summary = asyncio.run(_run_async(args))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
