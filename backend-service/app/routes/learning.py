"""
Learning Session Routes
Endpoints for lesson attempts and learning sessions (Start/Submit/Complete)
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from datetime import datetime, timedelta, timezone
from uuid import UUID

from app.core.database import get_db
from app.core.cache import build_cache_key, delete_cached, get_cached, set_cached
from app.core.config import settings
from app.core.dependencies import get_current_user
from app.services.learner_state import record_concept_observation
from app.services.roadmap_unlock_policy import evaluate_course_unlocks
from app.services.streak_service import record_daily_activity, update_user_streak
from app.models.user import User
from app.models.content import GrammarItem
from app.models.user_grammar_item import UserGrammarItem
from app.models.course import Course, Unit, Lesson
from app.models.progress import (
    UserProgress,
    UserCourseProgress,
    LessonAttempt,
    QuestionAttempt,
    Streak,
    DailyActivity,
    LessonCompletion
)
from app.schemas.progress import (
    LessonStartRequest,
    LessonStartResponse,
    AnswerSubmitRequest,
    AnswerSubmitResponse,
    LessonCompleteRequest,
    LessonCompleteResponse,
    CourseRoadmapResponse,
    UnitProgressRoadmap,
    LessonProgressItem,
)
from app.schemas.course import (
    GrammarTheoryResponse,
    LessonContentResponse,
    TheoryViewedResponse,
    Exercise,
    ExerciseOption,
)
from app.schemas.response import ApiResponse
from app.services import check_achievements_for_user
from app.services.game_explanation_service import build_lesson_exercise_explanation
from app.services.proficiency_service import ProficiencyService
from app.services.skill_attribution import attribute_exercises
from app.schemas.proficiency import ExerciseResult, ProficiencyLevel, SkillType
from app.routes.proficiency import record_exercise_results_for_user
from app.crud.progress import ProgressCRUD
from app.services.content_publication_policy import is_lesson_learner_visible
from app.services.level_service import (
    LevelService,
    calculate_numeric_level,
    check_numeric_level_up
)
from app.services.rank_service import (
    apply_rank_info_to_user,
    calculate_rank as calc_rank
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/learning", tags=["Learning Sessions"])


def _sanitize_lesson_context(value):
    if isinstance(value, dict):
        return {
            key: _sanitize_lesson_context(item)
            for key, item in value.items()
            if key not in {"correct_answer", "is_correct", "answer"}
        }
    if isinstance(value, list):
        return [_sanitize_lesson_context(item) for item in value]
    return value


def _parse_optional_uuid(raw_id) -> Optional[UUID]:
    if not raw_id:
        return None
    if isinstance(raw_id, UUID):
        return raw_id
    try:
        return UUID(str(raw_id))
    except (ValueError, TypeError):
        return None


async def _resolve_grammar_theory(
    db: AsyncSession,
    lesson: Lesson,
    exercises: List[Exercise],
) -> Optional[GrammarTheoryResponse]:
    """Build sanitized learner-facing grammar theory when linked or required."""
    raw_content = lesson.content if isinstance(lesson.content, dict) else {}
    sanitized = _sanitize_lesson_context(raw_content)

    grammar_item_id = _parse_optional_uuid(
        sanitized.get("grammar_item_id") or sanitized.get("grammar_id")
    )
    grammar_item: Optional[GrammarItem] = None
    if grammar_item_id is not None:
        item_res = await db.execute(
            select(GrammarItem).where(
                and_(
                    GrammarItem.id == grammar_item_id,
                    GrammarItem.is_active == True,
                )
            )
        )
        grammar_item = item_res.scalar_one_or_none()

    raw_theory = sanitized.get("theory")
    grammar_points = sanitized.get("grammar_points") or []
    if not isinstance(grammar_points, list):
        grammar_points = []

    linked_ids = [str(ex.id) for ex in exercises]

    if grammar_item is not None:
        raw_examples = grammar_item.examples if isinstance(grammar_item.examples, list) else []
        return GrammarTheoryResponse(
            grammar_item_id=grammar_item.id,
            version=grammar_item.updated_at.isoformat() if grammar_item.updated_at else None,
            title=grammar_item.title,
            level=grammar_item.level,
            topic=grammar_item.topic,
            summary=grammar_item.summary,
            explanation=grammar_item.content,
            examples=_sanitize_lesson_context(raw_examples),
            grammar_points=grammar_points,
            linked_exercise_ids=linked_ids,
        )

    if isinstance(raw_theory, dict):
        explanation = str(
            raw_theory.get("explanation")
            or raw_theory.get("content")
            or raw_theory.get("summary")
            or ""
        ).strip()
        examples = raw_theory.get("examples") or []
        if not isinstance(examples, list):
            examples = []
        if explanation or examples or grammar_points:
            return GrammarTheoryResponse(
                grammar_item_id=grammar_item_id,
                version=str(raw_theory.get("version") or (lesson.updated_at.isoformat() if lesson.updated_at else "")),
                title=str(raw_theory.get("title") or lesson.title),
                level=raw_theory.get("level") or sanitized.get("level"),
                topic=raw_theory.get("topic"),
                summary=raw_theory.get("summary") or lesson.description,
                explanation=explanation or (lesson.description or lesson.title),
                examples=examples,
                grammar_points=grammar_points,
                linked_exercise_ids=linked_ids,
            )

    if isinstance(raw_theory, str) and raw_theory.strip():
        return GrammarTheoryResponse(
            grammar_item_id=grammar_item_id,
            version=lesson.updated_at.isoformat() if lesson.updated_at else None,
            title=lesson.title,
            level=sanitized.get("level"),
            summary=lesson.description,
            explanation=raw_theory.strip(),
            examples=[],
            grammar_points=grammar_points,
            linked_exercise_ids=linked_ids,
        )

    if lesson.lesson_type == "grammar" and grammar_points:
        return GrammarTheoryResponse(
            grammar_item_id=grammar_item_id,
            version=lesson.updated_at.isoformat() if lesson.updated_at else None,
            title=lesson.title,
            level=sanitized.get("level"),
            summary=lesson.description,
            explanation=lesson.description or lesson.title,
            examples=[],
            grammar_points=grammar_points,
            linked_exercise_ids=linked_ids,
        )

    if lesson.lesson_type == "grammar":
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Grammar lesson content is missing theory",
        )

    return None


@router.post("/lessons/{lesson_id}/start", response_model=ApiResponse[LessonStartResponse])
async def start_lesson(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start a new lesson or resume existing attempt"""
    
    # Check if lesson exists
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Lesson is in draft/review and not published yet",
        )

    # Enforce shared roadmap unlock policy before resuming or creating an attempt.
    units_result = await db.execute(
        select(Unit)
        .options(selectinload(Unit.lessons))
        .where(Unit.course_id == lesson.course_id)
    )
    course_units = units_result.scalars().all()
    all_course_lesson_ids = [
        item.id for unit in course_units for item in (unit.lessons or [])
    ]
    completed_ids: set[UUID] = set()
    if all_course_lesson_ids:
        up_rows = await db.execute(
            select(UserProgress.lesson_id).where(
                and_(
                    UserProgress.user_id == current_user.id,
                    UserProgress.lesson_id.in_(all_course_lesson_ids),
                    UserProgress.status == "completed",
                )
            )
        )
        completed_ids.update(up_rows.scalars().all())
        lc_rows = await db.execute(
            select(LessonCompletion.lesson_id).where(
                and_(
                    LessonCompletion.user_id == current_user.id,
                    LessonCompletion.lesson_id.in_(all_course_lesson_ids),
                )
            )
        )
        completed_ids.update(lc_rows.scalars().all())

    unlock_decisions = evaluate_course_unlocks(
        course_units, completed_ids, playable_only=True
    )
    decision = unlock_decisions.get(lesson.id)
    if decision is not None and decision.is_locked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=decision.unlock_reason
            or "Lesson is locked. Complete previous lessons first.",
        )
    
    # Check for active attempt (not finished)
    result = await db.execute(
        select(LessonAttempt).where(
            and_(
                LessonAttempt.user_id == current_user.id,
                LessonAttempt.lesson_id == lesson_id,
                LessonAttempt.finished_at == None
            )
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        return ApiResponse(
            success=True,
            message="Resumed lesson",
            data=LessonStartResponse(
                attempt_id=existing.id,
                lesson_id=existing.lesson_id,
                started_at=existing.started_at,
                total_questions=existing.total_questions,
                lives_remaining=existing.lives_remaining,
                hints_available=max(
                    0,
                    3 + existing.bonus_hints - existing.hints_used,
                )
            )
        )
    
    # Determine total questions dynamically from lesson content or demo fallback
    total_questions = lesson.exercise_count
    if total_questions == 0:
        if settings.is_production:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "Lesson content is missing exercises",
            )
        total_questions = len(_generate_demo_exercises(lesson.title))

    # Create new attempt
    new_attempt = LessonAttempt(
        user_id=current_user.id,
        lesson_id=lesson_id,
        started_at=datetime.now(timezone.utc),
        total_questions=total_questions,
        lives_remaining=3,
        hints_used=0,
        bonus_hints=0,
        passed=False,
        score=0,
        xp_earned=0,
        time_spent_ms=0,
        correct_answers=0
    )
    
    db.add(new_attempt)
    await db.commit()
    await db.refresh(new_attempt)
    
    return ApiResponse(
        success=True,
        message="Lesson started",
        data=LessonStartResponse(
            attempt_id=new_attempt.id,
            lesson_id=new_attempt.lesson_id,
            started_at=new_attempt.started_at,
            total_questions=new_attempt.total_questions,
            lives_remaining=3,
            hints_available=3
        )
    )


@router.get("/lessons/{lesson_id}/content", response_model=ApiResponse[LessonContentResponse])
async def get_lesson_content(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get lesson content with exercises for learning session"""
    
    # Get lesson
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()
    
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Lesson is in draft/review and not published yet",
        )
    
    # Parse exercises from lesson.content (JSON field)
    # Never expose answer material (correct_answer, options[].is_correct,
    # explanation) in the pre-attempt learner content payload. Answers and
    # explanations are returned by POST /attempts/{attempt_id}/answer after
    # submission.
    exercises = []
    if lesson.content and isinstance(lesson.content, dict):
        raw_exercises = lesson.content.get('exercises', [])
        for idx, ex in enumerate(raw_exercises):
            # Parse options if present without leaking correctness flags
            options = None
            if 'options' in ex and ex['options']:
                options = [
                    ExerciseOption(
                        id=str(i),
                        text=opt if isinstance(opt, str) else opt.get('text', ''),
                        is_correct=None,
                    )
                    for i, opt in enumerate(ex['options'])
                ]
            
            exercises.append(Exercise(
                id=ex.get('id', str(idx + 1)),
                type=ex.get('type', 'multiple_choice'),
                ui_type=ex.get('ui_type'),
                phase=ex.get('phase'),
                question=ex.get('question', ''),
                options=options,
                correct_answer=None,
                explanation=None,
                hint=ex.get('hint'),
                audio_url=ex.get('audio_url'),
                image_url=ex.get('image_url'),
                difficulty=ex.get('difficulty', 1),
                points=ex.get('points', 10)
            ))
    
    # If no exercises in DB, generate default exercises for demo
    if not exercises:
        if settings.is_production:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "Lesson content is missing exercises",
            )
        demo_exercises = _generate_demo_exercises(lesson.title)
        exercises = [
            Exercise(
                id=ex.id,
                type=ex.type,
                ui_type=ex.ui_type,
                phase=ex.phase,
                question=ex.question,
                options=[
                    ExerciseOption(id=opt.id, text=opt.text, is_correct=None)
                    for opt in ex.options
                ] if ex.options else None,
                correct_answer=None,
                explanation=None,
                hint=ex.hint,
                audio_url=ex.audio_url,
                image_url=ex.image_url,
                difficulty=ex.difficulty,
                points=ex.points,
            )
            for ex in demo_exercises
        ]
    
    grammar_theory = await _resolve_grammar_theory(db, lesson, exercises)

    theory_viewed = False
    if grammar_theory is not None:
        cache_key = build_cache_key(
            "grammar_theory_viewed",
            user_id=str(current_user.id),
            lesson_id=str(lesson.id),
        )
        cached_view = await get_cached(cache_key)
        if cached_view:
            theory_viewed = True
        else:
            progress_row = await db.execute(
                select(UserProgress.status).where(
                    and_(
                        UserProgress.user_id == current_user.id,
                        UserProgress.lesson_id == lesson.id,
                    )
                )
            )
            if progress_row.scalar_one_or_none() == "completed":
                theory_viewed = True

    return ApiResponse(
        success=True,
        message="Lesson content retrieved",
        data=LessonContentResponse(
            id=lesson.id,
            title=lesson.title,
            description=lesson.description,
            outcome=lesson.outcome,
            lesson_type=lesson.lesson_type,
            order_index=lesson.order_index,
            xp_reward=lesson.xp_reward,
            pass_threshold=lesson.pass_threshold,
            estimated_minutes=lesson.estimated_minutes,
            total_exercises=len(exercises),
            exercises=exercises,
            grammar_theory=grammar_theory,
            theory_viewed=theory_viewed,
        )
    )


@router.post("/lessons/{lesson_id}/theory-viewed", response_model=ApiResponse[TheoryViewedResponse])
async def mark_lesson_theory_viewed(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record that the learner viewed a lesson's grammar theory without awarding XP or completing the lesson."""
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "This lesson is not published yet",
        )

    now = datetime.now(timezone.utc)
    cache_key = build_cache_key(
        "grammar_theory_viewed",
        user_id=str(current_user.id),
        lesson_id=str(lesson.id),
    )
    await set_cached(cache_key, {"viewed_at": now.isoformat()}, ttl=86400 * 30)

    # Ensure a UserProgress record exists as in_progress (never completed) so
    # theory viewing alone cannot complete the lesson or award XP.
    prog_res = await db.execute(
        select(UserProgress).where(
            and_(
                UserProgress.user_id == current_user.id,
                UserProgress.lesson_id == lesson.id,
            )
        )
    )
    progress = prog_res.scalar_one_or_none()
    dirty = False
    if progress is None:
        db.add(
            UserProgress(
                user_id=current_user.id,
                lesson_id=lesson.id,
                course_id=lesson.course_id,
                status="in_progress",
                score=0,
                attempts=0,
            )
        )
        dirty = True

    raw_content = lesson.content if isinstance(lesson.content, dict) else {}
    grammar_item_id = _parse_optional_uuid(
        raw_content.get("grammar_item_id") or raw_content.get("grammar_id")
    )
    if grammar_item_id is not None:
        ug_res = await db.execute(
            select(UserGrammarItem).where(
                and_(
                    UserGrammarItem.user_id == current_user.id,
                    UserGrammarItem.grammar_item_id == grammar_item_id,
                )
            )
        )
        if ug_res.scalar_one_or_none() is None:
            gi_exists = await db.execute(
                select(GrammarItem.id).where(GrammarItem.id == grammar_item_id)
            )
            if gi_exists.scalar_one_or_none() is not None:
                db.add(
                    UserGrammarItem(
                        user_id=current_user.id,
                        grammar_item_id=grammar_item_id,
                    )
                )
                dirty = True

    if dirty:
        await db.commit()

    return ApiResponse(
        success=True,
        message="Lesson theory marked as viewed",
        data=TheoryViewedResponse(
            lesson_id=lesson.id,
            theory_viewed=True,
            viewed_at=now,
        ),
    )


@router.get("/lessons/{lesson_id}/context")
async def get_lesson_context(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return real lesson context without answer material or demo fallback."""
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Lesson is in draft/review and not published yet",
        )

    raw_content = lesson.content if isinstance(lesson.content, dict) else {}
    content = _sanitize_lesson_context(raw_content)
    return ApiResponse(
        success=True,
        message="Lesson context retrieved",
        data={
            "id": str(lesson.id),
            "title": lesson.title,
            "description": lesson.description,
            "level": content.get("level"),
            "vocabulary": content.get("vocabulary", []),
            "grammar_points": content.get("grammar_points", []),
            "objectives": content.get("objectives", []),
            "content": content,
            "updated_at": lesson.updated_at.isoformat() if lesson.updated_at else None,
        },
    )


def _generate_demo_exercises(lesson_title: str) -> List[Exercise]:
    """Generate placeholder exercises when DB content is empty.
    Uses lesson title as seed to vary which set is shown per lesson.
    """
    title_hash = sum(ord(c) for c in lesson_title) % 5

    exercise_sets = [
        # Set 0: Grammar-focused
        [
            Exercise(
                id="1", type="multiple_choice", ui_type="multiple_choice",
                question="Choose the correct verb form: 'She ___ to work every day.'",
                options=[
                    ExerciseOption(id="0", text="go", is_correct=False),
                    ExerciseOption(id="1", text="goes", is_correct=True),
                    ExerciseOption(id="2", text="going", is_correct=False),
                    ExerciseOption(id="3", text="gone", is_correct=False),
                ],
                correct_answer="goes",
                explanation="Third-person singular (she/he/it) takes verb+s/es in simple present.",
                difficulty=1, points=10
            ),
            Exercise(
                id="2", type="true_false", ui_type="true_or_false",
                question="'They goes to school' is grammatically correct.",
                options=[ExerciseOption(id="0", text="True", is_correct=False), ExerciseOption(id="1", text="False", is_correct=True)],
                correct_answer="False",
                explanation="'They' is plural and takes the base verb 'go', not 'goes'.",
                difficulty=1, points=10
            ),
            Exercise(
                id="3", type="fill_blank", ui_type="fill_in_the_blank",
                question="Complete: 'I {blank} studying English right now.'",
                correct_answer="am",
                explanation="Present continuous with 'I' uses 'am + verb-ing'.",
                hint="First-person singular form of 'to be'.",
                difficulty=2, points=15
            ),
            Exercise(
                id="4", type="translate", ui_type="translation_choice",
                question="Choose the correct translation: 'Anh ấy là giáo viên.'",
                options=[
                    ExerciseOption(id="0", text="He is a teacher.", is_correct=True),
                    ExerciseOption(id="1", text="She is a teacher.", is_correct=False),
                    ExerciseOption(id="2", text="They are teachers.", is_correct=False),
                ],
                correct_answer="He is a teacher.",
                explanation="'Anh ấy' means 'He' in Vietnamese.",
                difficulty=1, points=10
            ),
            Exercise(
                id="5", type="fill_blank", ui_type="dialogue_completion",
                question="A: Are you a student? B: Yes, I {blank}.",
                correct_answer="am",
                explanation="Short affirmative answer to 'Are you…?' is 'Yes, I am.'",
                difficulty=1, points=10
            ),
        ],
        # Set 1: Vocabulary-focused
        [
            Exercise(
                id="1", type="multiple_choice", ui_type="vocabulary_flashcard",
                question="Learn the word: 'Persevere'",
                # Never a lone "Got it!": that grades itself correct and pays XP
                # for a tap.
                options=[
                    ExerciseOption(id="0", text="Kiên trì theo đuổi", is_correct=True),
                    ExerciseOption(id="1", text="Bỏ cuộc sớm", is_correct=False),
                    ExerciseOption(id="2", text="Nghỉ ngơi đầy đủ", is_correct=False),
                    ExerciseOption(id="3", text="Thay đổi kế hoạch", is_correct=False),
                ],
                correct_answer="Kiên trì theo đuổi",
                explanation="To persevere means to continue in spite of difficulty.",
                difficulty=1, points=10
            ),
            Exercise(
                id="2", type="matching", ui_type="match_word_to_meaning",
                question="Match the words with their meanings.",
                options=[
                    ExerciseOption(id="0", text="happy"),
                    ExerciseOption(id="1", text="sad"),
                    ExerciseOption(id="2", text="vui vẻ"),
                    ExerciseOption(id="3", text="buồn bã"),
                ],
                correct_answer="happy:vui vẻ, sad:buồn bã",
                explanation="Happy = vui vẻ, Sad = buồn bã in Vietnamese.",
                difficulty=1, points=10
            ),
            Exercise(
                id="3", type="fill_blank", ui_type="fill_in_the_blank",
                question="Complete: 'The {blank} of a word tells you its meaning.'",
                correct_answer="definition",
                explanation="A definition explains what a word means.",
                hint="This is what you find in a dictionary.",
                difficulty=2, points=15
            ),
            Exercise(
                id="4", type="true_false", ui_type="true_or_false",
                question="'Enormous' and 'huge' are synonyms.",
                options=[ExerciseOption(id="0", text="True", is_correct=True), ExerciseOption(id="1", text="False", is_correct=False)],
                correct_answer="True",
                explanation="Both 'enormous' and 'huge' mean very large in size.",
                difficulty=1, points=10
            ),
            Exercise(
                id="5", type="multiple_choice", ui_type="collocation_choice",
                question="Complete the phrase: '___ a decision'",
                options=[
                    ExerciseOption(id="0", text="make", is_correct=True),
                    ExerciseOption(id="1", text="do", is_correct=False),
                    ExerciseOption(id="2", text="take", is_correct=False),
                ],
                correct_answer="make",
                explanation="The correct collocation is 'make a decision'.",
                difficulty=2, points=15
            ),
        ],
        # Set 2: Listening / Pronunciation focused
        [
            Exercise(
                id="1", type="multiple_choice", ui_type="multiple_choice",
                question="Which word has a different vowel sound? 'cat / bat / care / hat'",
                options=[
                    ExerciseOption(id="0", text="cat", is_correct=False),
                    ExerciseOption(id="1", text="bat", is_correct=False),
                    ExerciseOption(id="2", text="care", is_correct=True),
                    ExerciseOption(id="3", text="hat", is_correct=False),
                ],
                correct_answer="care",
                explanation="'care' has the /eər/ sound; the others have the short /æ/ vowel sound.",
                difficulty=2, points=15
            ),
            Exercise(
                id="2", type="translate", ui_type="speaking_repeat",
                question="Repeat the sentence: 'Could you please speak more slowly?'",
                correct_answer="Could you please speak more slowly",
                explanation="Practice clear pronunciation of polite requests.",
                difficulty=2, points=15
            ),
            Exercise(
                id="3", type="fill_blank", ui_type="dictation",
                question="Listen and write: '{blank}'",
                correct_answer="Nice to meet you",
                explanation="A common phrase when meeting someone for the first time.",
                difficulty=1, points=10
            ),
            Exercise(
                id="4", type="true_false", ui_type="true_or_false",
                question="In English, the letter 'c' always sounds like /k/.",
                options=[ExerciseOption(id="0", text="True", is_correct=False), ExerciseOption(id="1", text="False", is_correct=True)],
                correct_answer="False",
                explanation="'c' can sound like /s/ (as in 'city') or /k/ (as in 'cat').",
                difficulty=2, points=15
            ),
            Exercise(
                id="5", type="translate", ui_type="pronunciation_practice",
                question="Practice pronouncing: 'I would like a cup of coffee, please.'",
                correct_answer="I would like a cup of coffee please",
                explanation="Focus on linking words naturally in natural speech.",
                difficulty=2, points=15
            ),
        ],
        # Set 3: Reading / Writing focused
        [
            Exercise(
                id="1", type="multiple_choice", ui_type="reading_comprehension",
                question="Read and answer: 'Anna wakes up at 7am. She has breakfast and then goes to work.' What does Anna do first after waking up?",
                options=[
                    ExerciseOption(id="0", text="Goes to work", is_correct=False),
                    ExerciseOption(id="1", text="Has breakfast", is_correct=True),
                    ExerciseOption(id="2", text="Takes a shower", is_correct=False),
                ],
                correct_answer="Has breakfast",
                explanation="The text states she has breakfast before going to work.",
                difficulty=1, points=10
            ),
            Exercise(
                id="2", type="fill_blank", ui_type="short_writing_answer",
                question="Write a sentence using the word 'however' to contrast two ideas.",
                correct_answer="However",
                explanation="'However' is used to introduce a contrast or opposing point.",
                hint="Start your sentence with 'However,'",
                difficulty=3, points=20
            ),
            Exercise(
                id="3", type="multiple_choice", ui_type="multiple_choice",
                question="Which linking word shows contrast?",
                options=[
                    ExerciseOption(id="0", text="therefore", is_correct=False),
                    ExerciseOption(id="1", text="furthermore", is_correct=False),
                    ExerciseOption(id="2", text="however", is_correct=True),
                    ExerciseOption(id="3", text="consequently", is_correct=False),
                ],
                correct_answer="however",
                explanation="'However' introduces a contrasting idea, unlike 'therefore' (result) or 'furthermore' (addition).",
                difficulty=2, points=15
            ),
            Exercise(
                id="4", type="fill_blank", ui_type="grammar_correction",
                question="Correct the error: 'He don't like coffee.' → '{blank}'",
                correct_answer="He doesn't like coffee",
                explanation="Third-person singular negative uses 'doesn't' (does not), not 'don't'.",
                difficulty=2, points=15
            ),
            Exercise(
                id="5", type="reorder", ui_type="arrange_the_sentence",
                question="Arrange: 'morning / every / reads / she / the / newspaper'",
                options=[
                    ExerciseOption(id="0", text="she"),
                    ExerciseOption(id="1", text="reads"),
                    ExerciseOption(id="2", text="the"),
                    ExerciseOption(id="3", text="newspaper"),
                    ExerciseOption(id="4", text="every"),
                    ExerciseOption(id="5", text="morning"),
                ],
                correct_answer="she reads the newspaper every morning",
                explanation="Standard word order: Subject + Verb + Object + Time.",
                difficulty=2, points=15
            ),
        ],
        # Set 4: Conversation / Communication focused
        [
            Exercise(
                id="1", type="fill_blank", ui_type="dialogue_completion",
                question="A: What do you do for a living? B: I {blank} as an engineer.",
                correct_answer="work",
                explanation="'Work as + profession' is the standard pattern for talking about your job.",
                difficulty=1, points=10
            ),
            Exercise(
                id="2", type="multiple_choice", ui_type="multiple_choice",
                question="Which response is most polite when someone thanks you?",
                options=[
                    ExerciseOption(id="0", text="Yeah, whatever.", is_correct=False),
                    ExerciseOption(id="1", text="You're welcome!", is_correct=True),
                    ExerciseOption(id="2", text="I know.", is_correct=False),
                    ExerciseOption(id="3", text="So what?", is_correct=False),
                ],
                correct_answer="You're welcome!",
                explanation="'You're welcome!' is the standard polite response to 'Thank you'.",
                difficulty=1, points=10
            ),
            Exercise(
                id="3", type="matching", ui_type="categorization",
                question="Categorize: formal vs informal greetings",
                options=[
                    ExerciseOption(id="0", text="Good morning"),
                    ExerciseOption(id="1", text="Hey!"),
                    ExerciseOption(id="2", text="Formal"),
                    ExerciseOption(id="3", text="Informal"),
                ],
                correct_answer="Good morning:Formal, Hey!:Informal",
                explanation="'Good morning' is formal; 'Hey!' is informal/casual.",
                difficulty=1, points=10
            ),
            Exercise(
                id="4", type="true_false", ui_type="true_or_false",
                question="'Could you help me?' is more polite than 'Help me!'",
                options=[ExerciseOption(id="0", text="True", is_correct=True), ExerciseOption(id="1", text="False", is_correct=False)],
                correct_answer="True",
                explanation="Using 'Could you…?' adds politeness and formality compared to a direct command.",
                difficulty=1, points=10
            ),
            Exercise(
                id="5", type="fill_blank", ui_type="fill_in_the_blank",
                question="Complete: 'I'm {blank} to hear that.' (expressing sympathy)",
                correct_answer="sorry",
                explanation="'I'm sorry to hear that' is a standard expression of sympathy.",
                hint="This word expresses regret or sympathy.",
                difficulty=1, points=10
            ),
        ],
    ]

    return exercise_sets[title_hash]


@router.post("/attempts/{attempt_id}/answer", response_model=ApiResponse[AnswerSubmitResponse])
async def submit_answer(
    attempt_id: UUID,
    request: AnswerSubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit answer for a question"""
    
    # Get attempt
    result = await db.execute(
        select(LessonAttempt).where(
            and_(
                LessonAttempt.id == attempt_id,
                LessonAttempt.user_id == current_user.id
            )
        )
    )
    attempt = result.scalar_one_or_none()
    
    if not attempt:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Attempt not found")
    if attempt.finished_at is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Lesson completed")
    
    # Get lesson to validate answer
    lesson_result = await db.execute(select(Lesson).where(Lesson.id == attempt.lesson_id))
    lesson = lesson_result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "This lesson is not published yet",
        )
    
    # Validate answer against lesson content
    is_correct, correct_answer, explanation, concept_id, matched_context = await _validate_answer_with_context(
        lesson=lesson,
        question_id=str(request.question_id),
        question_type=request.question_type.value,
        user_answer=request.user_answer
    )

    if concept_id:
        await _emit_concept_observation(
            db,
            user_id=current_user.id,
            concept_id=concept_id,
            is_correct=is_correct,
            question_format=request.question_type.value,
        )

    # Calculate XP based on correctness, hint usage, and time
    xp = 10 if is_correct else 0
    if request.hint_used:
        xp = max(0, xp - 3)
    # Bonus XP for fast answers (under 10 seconds)
    if is_correct and request.time_spent_ms < 10000:
        xp += 2
    
    # Record question attempt
    import json
    qa = QuestionAttempt(
        lesson_attempt_id=attempt_id,
        question_id=str(request.question_id),
        question_type=request.question_type.value,
        user_answer=json.dumps(request.user_answer) if isinstance(request.user_answer, dict) else str(request.user_answer),
        is_correct=is_correct,
        time_spent_ms=request.time_spent_ms,
        hint_used=request.hint_used,
        confidence_score=request.confidence_score
    )
    db.add(qa)
    
    # Update attempt
    if is_correct:
        attempt.correct_answers += 1
    else:
        attempt.lives_remaining = max(0, attempt.lives_remaining - 1)
    
    if request.hint_used:
        attempt.hints_used += 1
    
    attempt.score = int((attempt.correct_answers / attempt.total_questions) * 100)
    attempt.xp_earned += xp
    attempt.time_spent_ms += request.time_spent_ms
    
    await db.commit()
    await db.refresh(qa)
    
    lesson_level = "A1"
    if isinstance(lesson.content, dict) and lesson.content.get("level"):
        lesson_level = str(lesson.content["level"]).upper()
    explanation_detail = build_lesson_exercise_explanation(
        question=matched_context.get("question", str(request.question_id)),
        correct_answer=correct_answer if isinstance(correct_answer, str) else str(correct_answer or ""),
        options=matched_context.get("options"),
        raw_explanation=explanation,
        cefr_level=matched_context.get("cefr_level") or lesson_level,
        topic=matched_context.get("topic"),
        vietnamese_translation=matched_context.get("vietnamese_translation"),
        ipa=matched_context.get("ipa"),
        part_of_speech=matched_context.get("part_of_speech"),
    )

    return ApiResponse(
        success=True,
        message="Correct! Well done!" if is_correct else "Incorrect. Keep trying!",
        data=AnswerSubmitResponse(
            question_attempt_id=qa.id,
            is_correct=is_correct,
            correct_answer=correct_answer,
            explanation=explanation,
            explanation_detail=explanation_detail,
            xp_earned=xp,
            lives_remaining=attempt.lives_remaining,
            hints_remaining=max(
                0,
                3 + attempt.bonus_hints - attempt.hints_used,
            ),
            current_score=float(attempt.score)
        )
    )


async def _emit_concept_observation(
    db: AsyncSession,
    *,
    user_id: UUID,
    concept_id: str,
    is_correct: bool,
    question_format: str | None = None,
) -> None:
    """Feed a lesson-exercise answer into the unified learner_concept_state
    engine (same one vocabulary review uses — app/crud/vocabulary.py
    submit_review). Applied synchronously in this request's transaction so
    mastery is immediately queryable, not just eventually via the outbox
    worker. Best-effort: any failure here must never break answer submission."""
    try:
        # SAVEPOINT: a failure here must roll back only this observation,
        # not abort the outer transaction that still needs to persist the
        # QuestionAttempt/lesson-progress writes that follow in the caller.
        async with db.begin_nested():
            await record_concept_observation(
                db,
                user_id=user_id,
                concept_id=concept_id,
                outcome="correct" if is_correct else "incorrect",
                confidence=0.8,
                source="lesson_answer",
                question_format=question_format,
            )
    except Exception:
        logger.exception(
            "Failed to record concept observation for user=%s concept=%s",
            user_id,
            concept_id,
        )


async def _validate_answer(
    lesson: Optional[Lesson],
    question_id: str,
    question_type: str,
    user_answer: any
) -> tuple[bool, str, str, Optional[str]]:
    """
    Validate user answer against lesson content.
    Returns (is_correct, correct_answer, explanation, concept_id)
    """
    is_correct, correct_answer, explanation, concept_id, _ = await _validate_answer_with_context(
        lesson=lesson,
        question_id=question_id,
        question_type=question_type,
        user_answer=user_answer,
    )
    return is_correct, correct_answer, explanation, concept_id


async def _validate_answer_with_context(
    lesson: Optional[Lesson],
    question_id: str,
    question_type: str,
    user_answer: any
) -> tuple[bool, str, str, Optional[str], dict]:
    """Validate user answer and return matched exercise context for deep explanations."""
    correct_answer = ""
    explanation = "Keep practicing!"
    context: dict = {}

    if lesson and lesson.content and isinstance(lesson.content, dict):
        lesson_level = str(lesson.content.get("level") or "").strip().upper() or None
        exercises = lesson.content.get('exercises', [])
        for ex in exercises:
            if str(ex.get('id', '')) == question_id:
                correct_answer = str(ex.get('correct_answer', ''))
                explanation = ex.get('explanation', 'Check the correct answer and try again.')
                ui_type = ex.get("ui_type")
                is_correct = _answers_match(
                    user_answer,
                    correct_answer,
                    question_type,
                    ui_type,
                )
                concept_id = None if _is_free_form_writing(ui_type) else ex.get("concept_id")
                raw_opts = ex.get("options") or []
                opt_texts = [
                    str(o.get("text") if isinstance(o, dict) else o)
                    for o in raw_opts
                    if o is not None
                ]
                context = {
                    "question": str(ex.get("question") or ""),
                    "options": opt_texts,
                    "cefr_level": str(ex.get("cefr_level") or lesson_level or "A1"),
                    "topic": ex.get("topic"),
                    "vietnamese_translation": ex.get("vietnamese_translation"),
                    "ipa": ex.get("ipa"),
                    "part_of_speech": ex.get("part_of_speech"),
                }
                return is_correct, correct_answer, explanation, concept_id, context

    if lesson and not settings.is_production:
        demo_ex_list = _generate_demo_exercises(lesson.title)
        for demo_ex in demo_ex_list:
            if demo_ex.id == question_id:
                correct_answer = demo_ex.correct_answer
                explanation = demo_ex.explanation or "Check the correct answer and try again."
                is_correct = _answers_match(
                    user_answer,
                    correct_answer,
                    question_type,
                    demo_ex.ui_type,
                )
                opt_texts = [
                    str(getattr(o, "text", o))
                    for o in (demo_ex.options or [])
                ]
                context = {
                    "question": demo_ex.question or "",
                    "options": opt_texts,
                    "cefr_level": "A1",
                    "topic": getattr(demo_ex, "topic", None),
                }
                return is_correct, correct_answer, explanation, None, context

    is_correct = _normalize_answer(user_answer, question_type) == _normalize_answer(correct_answer, question_type)
    return is_correct, correct_answer, explanation, None, context


async def _find_next_lesson(db: AsyncSession, current_lesson: Lesson) -> Optional[UUID]:
    """Return the UUID of the next lesson after current_lesson.

    Checks same-unit lessons by order_index first, then falls back to the
    first lesson of the next unit (ordered by order_index).
    """
    unit_result = await db.execute(select(Unit).where(Unit.id == current_lesson.unit_id))
    unit = unit_result.scalar_one_or_none()
    if not unit:
        return None

    next_in_unit = await db.execute(
        select(Lesson)
        .where(
            and_(
                Lesson.unit_id == unit.id,
                Lesson.order_index > current_lesson.order_index,
            )
        )
        .order_by(Lesson.order_index)
        .limit(1)
    )
    nxt = next_in_unit.scalar_one_or_none()
    if nxt:
        return nxt.id

    next_unit = await db.execute(
        select(Unit)
        .where(
            and_(
                Unit.course_id == unit.course_id,
                Unit.order_index > unit.order_index,
            )
        )
        .order_by(Unit.order_index)
        .limit(1)
    )
    nu = next_unit.scalar_one_or_none()
    if not nu:
        return None

    first_in_next = await db.execute(
        select(Lesson)
        .where(Lesson.unit_id == nu.id)
        .order_by(Lesson.order_index)
        .limit(1)
    )
    first = first_in_next.scalar_one_or_none()
    return first.id if first else None


async def _skill_results_for_attempt(
    db: AsyncSession,
    *,
    attempt,
    lesson,
    course,
    lesson_skill: SkillType,
) -> List[ExerciseResult]:
    """One ExerciseResult per skill the learner actually exercised.

    A lesson mixes templates — an IELTS reading lesson carries writing tasks,
    a vocabulary lesson carries dictation — so crediting the whole attempt to
    `lesson.skill` measured the label instead of the work. Each answered
    exercise is attributed from its own `ui_type` (see
    `services/skill_attribution.py`); anything unattributable is left out.

    Falls back to the single aggregate result when the attempt recorded no
    per-question rows, which is what clients that only call /complete produce.
    """
    aggregate = ExerciseResult(
        exercise_type="lesson",
        skill=lesson_skill,
        difficulty_level=ProficiencyLevel(course.level),
        is_correct=attempt.passed,
        score=float(attempt.score),
        time_spent_seconds=attempt.time_spent_ms // 1000,
        lesson_id=str(attempt.lesson_id),
        course_id=str(lesson.course_id),
    )

    exercises = (
        lesson.content.get("exercises") if isinstance(lesson.content, dict) else None
    )
    if not exercises:
        return [aggregate]

    rows = await db.execute(
        select(QuestionAttempt).where(
            QuestionAttempt.lesson_attempt_id == attempt.id
        )
    )
    # Last answer wins: a retried question is stored as a second row.
    outcomes = {
        str(row.question_id): bool(row.is_correct)
        for row in sorted(rows.scalars().all(), key=lambda r: r.attempt_number)
    }
    if not outcomes:
        return [aggregate]

    by_skill = attribute_exercises(exercises, outcomes, lesson_skill=lesson_skill)
    if not by_skill:
        return [aggregate]

    seconds = attempt.time_spent_ms // 1000
    total_answered = sum(len(v) for v in by_skill.values()) or 1
    return [
        ExerciseResult(
            exercise_type="lesson",
            skill=skill,
            difficulty_level=ProficiencyLevel(course.level),
            is_correct=all(items),
            score=round(100.0 * sum(items) / len(items), 2),
            # Split the attempt's time across skills by how much of the work
            # each one carried, so a one-exercise skill cannot claim the lot.
            time_spent_seconds=int(seconds * len(items) / total_answered),
            lesson_id=str(attempt.lesson_id),
            course_id=str(lesson.course_id),
        )
        for skill, items in by_skill.items()
    ]


def _normalize_answer(answer: any, question_type: str) -> str:
    """Normalize answer for comparison"""
    if answer is None:
        return ""
    
    # Convert to string
    ans_str = str(answer).strip().lower()
    
    # Handle matching/categorization pairs normalization by sorting
    if question_type == 'matching' or (':' in ans_str and (',' in ans_str or len(ans_str.split(':')) > 2)):
        try:
            pairs = []
            for part in ans_str.split(','):
                if ':' in part:
                    k, v = part.split(':', 1)
                    pairs.append((k.strip(), v.strip()))
            pairs.sort()
            return ', '.join(f"{k}:{v}" for k, v in pairs)
        except Exception:
            pass

    # Remove punctuation for certain types
    if question_type in ['fill_blank', 'translate']:
        import re
        ans_str = re.sub(r'[^\w\s]', '', ans_str)
    
    # Handle boolean types
    if question_type == 'true_false':
        if ans_str in ['true', 'yes', '1', 'đúng']:
            return 'true'
        elif ans_str in ['false', 'no', '0', 'sai']:
            return 'false'
    
    return ans_str


# Exercises whose answer is the learner's own words. A model answer exists, but
# it is one acceptable phrasing out of many — "Cartels see soccer as a way to
# gain power." is a correct response to a prompt whose stored answer reads "The
# cartels want to use soccer to gain power", and no string comparison will ever
# agree. Dictation and translation are deliberately absent: those do have one
# right answer, so matching them exactly is correct.
_FREE_FORM_WRITING_UI_TYPES = {"short_writing_answer"}

# Shortest response worth treating as an attempt rather than a stray keypress.
_MIN_FREE_FORM_ANSWER_CHARS = 3


def _is_free_form_writing(ui_type: Optional[str]) -> bool:
    return str(ui_type or "").lower() in _FREE_FORM_WRITING_UI_TYPES


def _free_form_answer_is_substantive(user_answer: any) -> bool:
    """Whether the learner actually wrote something.

    This is all we can honestly assess for a free-form answer without a grader
    that understands meaning. It deliberately does not claim the answer is
    *right* — see _validate_answer, which withholds the concept evidence for
    these so a good answer we cannot grade never counts as a mistake.
    """
    return len(_normalize_answer(user_answer, "translate")) >= _MIN_FREE_FORM_ANSWER_CHARS


def _answers_match(
    user_answer: any,
    correct_answer: any,
    question_type: str,
    ui_type: Optional[str] = None,
) -> bool:
    if str(ui_type or "").lower() in {
        "speaking_repeat",
        "pronunciation_practice",
    }:
        return _speaking_answers_match(user_answer, correct_answer)

    if _is_free_form_writing(ui_type):
        # Marking these wrong would punish the learner for the grader's limits:
        # every non-verbatim answer scored 0, dragging down the lesson score,
        # the skill it credits and the spaced-repetition schedule at once.
        return _free_form_answer_is_substantive(user_answer)

    return _normalize_answer(user_answer, question_type) == _normalize_answer(
        correct_answer,
        question_type,
    )


def _speaking_answers_match(
    user_answer: any,
    correct_answer: any,
    approval_threshold: float = 0.85,
) -> bool:
    user_normalized = _normalize_answer(user_answer, "translate")
    correct_normalized = _normalize_answer(correct_answer, "translate")
    if not user_normalized or not correct_normalized:
        return False

    similarity = _text_similarity(user_normalized, correct_normalized)
    return similarity >= approval_threshold


def _text_similarity(first: str, second: str) -> float:
    if first == second:
        return 1.0 if first else 0.0
    if not first or not second:
        return 0.0

    previous = list(range(len(second) + 1))
    for first_index, first_character in enumerate(first):
        current = [first_index + 1]
        for second_index, second_character in enumerate(second):
            substitution_cost = 0 if first_character == second_character else 1
            current.append(
                min(
                    current[second_index] + 1,
                    previous[second_index + 1] + 1,
                    previous[second_index] + substitution_cost,
                )
            )
        previous = current

    longest_length = max(len(first), len(second))
    return (longest_length - previous[-1]) / longest_length


@router.post("/attempts/{attempt_id}/complete", response_model=ApiResponse[LessonCompleteResponse])
async def complete_lesson(
    attempt_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Complete lesson attempt"""
    
    result = await db.execute(
        select(LessonAttempt).where(
            and_(
                LessonAttempt.id == attempt_id,
                LessonAttempt.user_id == current_user.id
            )
        )
    )
    attempt = result.scalar_one_or_none()
    
    if not attempt:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Attempt not found")
    if attempt.finished_at is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Already completed")
    
    # Get lesson info for course_id
    result = await db.execute(select(Lesson).where(Lesson.id == attempt.lesson_id))
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    if not is_lesson_learner_visible(lesson):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "This lesson is not published yet",
        )
    
    # Complete
    attempt.finished_at = datetime.now(timezone.utc)
    pass_threshold = lesson.pass_threshold or 80.0
    attempt.passed = attempt.score >= pass_threshold
    
    # Stars
    if attempt.score >= 90:
        stars = 3
    elif attempt.score >= 80:
        stars = 2
    elif attempt.score >= 70:
        stars = 1
    else:
        stars = 0
    
    # Update UserProgress
    result = await db.execute(
        select(UserProgress).where(
            and_(
                UserProgress.user_id == current_user.id,
                UserProgress.lesson_id == attempt.lesson_id
            )
        )
    )
    progress = result.scalar_one_or_none()
    
    if not progress:
        progress = UserProgress(
            user_id=current_user.id,
            lesson_id=attempt.lesson_id,
            course_id=lesson.course_id,
            status="completed" if attempt.passed else "in_progress",
            score=attempt.score,
            completed_at=datetime.now(timezone.utc) if attempt.passed else None,
            time_spent_seconds=attempt.time_spent_ms // 1000,
            attempts=1
        )
        db.add(progress)
    else:
        if attempt.passed:
            progress.status = "completed"
            progress.completed_at = datetime.now(timezone.utc)
        progress.score = max(progress.score, attempt.score)
        progress.time_spent_seconds += attempt.time_spent_ms // 1000
        progress.attempts += 1
    
    # Update LessonCompletion (Phase 3 completion table)
    lesson_completion, xp_earned_first_time = await ProgressCRUD.mark_lesson_complete(
        db,
        str(current_user.id),
        str(attempt.lesson_id),
        float(attempt.score),
        pass_threshold,
        commit=False,
    )
    
    # Decide performance-based XP to award for first-time pass
    xp_to_award = 0
    if attempt.passed and xp_earned_first_time > 0:
        xp_to_award = attempt.xp_earned or lesson.xp_reward or 0
        
    # Recalculate and update course progress percentage
    new_progress = await ProgressCRUD.calculate_course_progress(
        db, str(current_user.id), str(lesson.course_id)
    )
    await ProgressCRUD.update_course_progress(
        db,
        str(current_user.id),
        str(lesson.course_id),
        new_progress,
        xp_to_award,
        commit=False,
    )
    
    # --- Update User.total_xp and level/rank services ---
    if xp_to_award > 0:
        old_xp = current_user.total_xp or 0
        new_xp = old_xp + xp_to_award
        current_user.total_xp = new_xp
        
        # Update numeric level
        new_numeric_level = calculate_numeric_level(new_xp)
        current_user.numeric_level = new_numeric_level
        
        # Check CEFR tier change
        tier_up, _ = LevelService.check_level_up(old_xp, new_xp)
        if tier_up:
            cefr_status = LevelService.calculate_level_status(new_xp)
            current_user.level = cefr_status.current_tier.code
        
        # Check numeric level up
        leveled, _, _ = check_numeric_level_up(old_xp, new_xp)
        
        # Check rank change
        new_rank_info = calc_rank(new_numeric_level, current_user.level)
        apply_rank_info_to_user(current_user, new_rank_info)
        
        # --- Update DailyActivity ---
        await record_daily_activity(
            db,
            current_user.id,
            xp_earned=xp_to_award,
            lessons_completed=1,
            study_time_minutes=attempt.time_spent_ms // 60_000,
        )
    elif attempt.passed:
        # Passed before, so no new XP — but the lesson was still played, and
        # both the completion count and the time at it are real.
        await record_daily_activity(
            db,
            current_user.id,
            lessons_completed=1,
            study_time_minutes=attempt.time_spent_ms // 60_000,
        )


    # Update streak
    await update_user_streak(db, current_user.id)
    
    # Check achievements after lesson completion
    unlocked_achievements = []
    try:
        unlocked_achievements = await check_achievements_for_user(
            db, current_user.id, "lesson_complete"
        )
        # Also check XP-based achievements
        xp_achievements = await check_achievements_for_user(
            db, current_user.id, "xp_earned"
        )
        unlocked_achievements.extend(xp_achievements)
        
        # Check for perfect score achievements
        if attempt.score == 100:
            perfect_achievements = await check_achievements_for_user(
                db, current_user.id, "quiz_complete"
            )
            unlocked_achievements.extend(perfect_achievements)
    except Exception as e:
        # Don't fail the lesson completion if achievement check fails
        logger.warning("Achievement check error: %s", e)
    
    await db.commit()

    # CEFR proficiency tracking: one aggregate ExerciseResult per completed
    # lesson. Best-effort — a failure here must not fail the lesson the
    # user just finished. complete_lesson's own "Already completed" guard
    # above (finished_at check) is the idempotency boundary: this only
    # runs once per attempt.
    try:
        course_result = await db.execute(
            select(Course).where(Course.id == lesson.course_id)
        )
        course = course_result.scalar_one_or_none()
        if course and course.level in {lvl.value for lvl in ProficiencyLevel}:
            lesson_skill = ProficiencyService.resolve_lesson_skill(
                lesson.skill, course.skill, course.tags
            )
            results = await _skill_results_for_attempt(
                db,
                attempt=attempt,
                lesson=lesson,
                course=course,
                lesson_skill=lesson_skill,
            )
            await record_exercise_results_for_user(
                db,
                current_user,
                results,
            )
    except Exception as e:
        logger.warning("Proficiency update error: %s", e)

    await delete_cached(build_cache_key("achievements_me", user_id=str(current_user.id)))
    await delete_cached(build_cache_key("wallet", user_id=str(current_user.id)))
    await delete_cached(build_cache_key("progress_me", user_id=str(current_user.id)))
    await delete_cached(build_cache_key("progress_xp", user_id=str(current_user.id)))
    await delete_cached(build_cache_key("progress_streak", user_id=str(current_user.id)))

    time_sec = attempt.time_spent_ms // 1000
    accuracy = (attempt.correct_answers / attempt.total_questions * 100) if attempt.total_questions > 0 else 0

    next_lesson_id = None
    if attempt.passed:
        next_lesson_id = await _find_next_lesson(db, lesson)

    return ApiResponse(
        success=True,
        message="Congratulations!" if attempt.passed else "Keep practicing!",
        data=LessonCompleteResponse(
            attempt_id=attempt.id,
            passed=attempt.passed,
            final_score=attempt.score,
            total_xp_earned=attempt.xp_earned,
            time_spent_seconds=time_sec,
            accuracy=accuracy,
            stars_earned=stars,
            next_lesson_unlocked=next_lesson_id,
            # check_achievements_for_user returns rich dicts (id, name, badge…)
            # but both this schema and the Flutter model expect bare ids. Passing
            # the dicts raised ValidationError, so completing a lesson 500'd for
            # any learner who actually unlocked something — the reward moment.
            achievements_unlocked=[a["id"] for a in unlocked_achievements],
            total_questions=attempt.total_questions,
            correct_answers=attempt.correct_answers,
            wrong_answers=attempt.total_questions - attempt.correct_answers,
            hints_used=attempt.hints_used
        )
    )


@router.get("/courses/{course_id}/roadmap", response_model=ApiResponse[CourseRoadmapResponse])
async def get_course_roadmap(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get course roadmap for UI visualization"""
    
    # Get course with units and lessons
    result = await db.execute(
        select(Course)
        .options(selectinload(Course.units).selectinload(Unit.lessons))
        .where(Course.id == course_id)
    )
    course = result.scalar_one_or_none()
    
    if not course:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    
    # Lessons whose content has no exercises are not playable (start/content
    # both reject them) — hide them so they can't dead-end the unlock chain.
    playable_lessons = {
        unit.id: sorted(
            (
                lesson
                for lesson in unit.lessons
                if lesson.exercise_count > 0 and is_lesson_learner_visible(lesson)
            ),
            key=lambda lesson: lesson.order_index,
        )
        for unit in course.units
    }

    # Get progress for all lessons
    lesson_ids = [
        lesson.id for lessons in playable_lessons.values() for lesson in lessons
    ]
    result = await db.execute(
        select(UserProgress).where(
            and_(
                UserProgress.user_id == current_user.id,
                UserProgress.lesson_id.in_(lesson_ids)
            )
        )
    )
    progress_map = {p.lesson_id: p for p in result.scalars().all()}
    completed_ids: set[UUID] = {
        lid for lid, p in progress_map.items() if p.status == "completed"
    }
    if lesson_ids:
        lc_result = await db.execute(
            select(LessonCompletion.lesson_id).where(
                and_(
                    LessonCompletion.user_id == current_user.id,
                    LessonCompletion.lesson_id.in_(lesson_ids),
                )
            )
        )
        completed_ids.update(lc_result.scalars().all())

    unlock_decisions = evaluate_course_unlocks(
        course.units, completed_ids, playable_only=True
    )
    
    # Get streak
    result = await db.execute(select(Streak).where(Streak.user_id == current_user.id))
    streak = result.scalar_one_or_none()
    current_streak = streak.current_streak if streak else 0

    # Get total XP earned for this course
    cp_result = await db.execute(
        select(UserCourseProgress).where(
            and_(
                UserCourseProgress.user_id == current_user.id,
                UserCourseProgress.course_id == course_id,
            )
        )
    )
    course_progress = cp_result.scalar_one_or_none()
    total_xp_earned = course_progress.total_xp_earned if course_progress else 0

    # Build roadmap
    units_roadmap = []
    completed_units = 0
    completed_lessons_count = 0

    sorted_units = [
        unit
        for unit in sorted(course.units, key=lambda unit: unit.order_index)
        if playable_lessons[unit.id]
    ]
    for unit_number, unit in enumerate(sorted_units, start=1):
        lessons_items = []
        unit_completed = 0

        sorted_lessons = playable_lessons[unit.id]
        for lesson_index, lesson in enumerate(sorted_lessons):
            progress = progress_map.get(lesson.id)
            decision = unlock_decisions.get(lesson.id)
            is_locked = decision.is_locked if decision is not None else False
            is_completed = lesson.id in completed_ids
            if is_completed:
                unit_completed += 1
                completed_lessons_count += 1

            is_current = not is_locked and not is_completed

            lesson_item = LessonProgressItem(
                lesson_id=lesson.id,
                lesson_number=lesson_index + 1,
                title=lesson.title,
                description=lesson.description,
                is_locked=is_locked,
                is_current=is_current,
                is_completed=is_completed,
                best_score=progress.score if progress else None,
                stars_earned=_calc_stars(progress.score) if progress and progress.score else 0,
                attempts_count=progress.attempts if progress else 0,
                completion_percentage=100.0 if is_completed else 0.0,
                icon_url=None,  # Lesson model doesn't have icon_url
                background_color="#4CAF50" if is_completed else "#9E9E9E" if is_locked else "#2196F3"
            )
            lessons_items.append(lesson_item)

        unit_comp = (
            unit_completed / len(sorted_lessons) * 100
            if sorted_lessons
            else 0
        )
        is_unit_current = any(l.is_current for l in lessons_items)

        if unit_comp >= 100:
            completed_units += 1

        unit_roadmap = UnitProgressRoadmap(
            unit_id=unit.id,
            unit_number=unit_number,
            title=unit.title,
            description=unit.description,
            total_lessons=len(sorted_lessons),
            completed_lessons=unit_completed,
            completion_percentage=unit_comp,
            is_current=is_unit_current,
            lessons=lessons_items,
            icon_url=unit.icon_url,
            background_color=unit.background_color or "#2196F3"
        )
        units_roadmap.append(unit_roadmap)
    
    total_lessons = len(lesson_ids)
    overall_comp = (completed_lessons_count / total_lessons * 100) if total_lessons > 0 else 0
    
    return ApiResponse(
        success=True,
        message="Roadmap retrieved",
        data=CourseRoadmapResponse(
            course_id=course.id,
            course_title=course.title,
            level=course.level,
            total_units=len(sorted_units),
            completed_units=completed_units,
            total_lessons=total_lessons,
            completed_lessons=completed_lessons_count,
            completion_percentage=overall_comp,
            total_xp_earned=total_xp_earned,
            current_streak=current_streak,
            units=units_roadmap
        )
    )


def _calc_stars(score: float) -> int:
    """Calculate stars"""
    if score >= 90:
        return 3
    elif score >= 80:
        return 2
    elif score >= 70:
        return 1
    return 0
