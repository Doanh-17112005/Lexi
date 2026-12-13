"""Pydantic schemas for Weekly AI Recap & 5-question targeted Quick Quiz."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


ComparisonSource = Literal[
    "snapshot_7d",
    "daily_stats_prev_7d",
    "initial_baseline",
    "baseline_same",
]


class WeeklySkillDelta(BaseModel):
    skill: str
    label_vi: str
    current_score: float = Field(ge=0.0, le=100.0)
    previous_score: float = Field(ge=0.0, le=100.0)
    delta: float
    comparison_source: ComparisonSource = "baseline_same"


class WeeklyMostImprovedSkill(BaseModel):
    skill: str
    label_vi: str
    current_score: float = Field(ge=0.0, le=100.0)
    previous_score: float = Field(ge=0.0, le=100.0)
    delta: float
    has_history: bool
    comparison_source: ComparisonSource
    summary_vi: str


class WeeklyErrorItem(BaseModel):
    error_key: str
    title_vi: str
    count: int = Field(ge=1)
    sample_mistake: str
    quick_tip_vi: str
    mistake_ids: list[str] = Field(default_factory=list)
    from_current_week: bool = True


class WeeklyCompactStats(BaseModel):
    weekly_xp: int = Field(ge=0)
    streak_days: int = Field(ge=0)
    words_reviewed: int = Field(ge=0)
    active_days: int = Field(ge=0, le=7)


class WeeklyRecapResponse(BaseModel):
    iso_week: str
    period_start: str
    period_end: str
    has_enough_data: bool
    skills: list[WeeklySkillDelta] = Field(default_factory=list)
    most_improved_skill: WeeklyMostImprovedSkill
    top_errors: list[WeeklyErrorItem] = Field(default_factory=list)
    empty_errors_message_vi: str = ""
    weekly_stats: WeeklyCompactStats


class WeeklyQuickQuizRequest(BaseModel):
    error_keys: list[str] = Field(default_factory=list, max_length=3)
    mistake_ids: list[str] = Field(default_factory=list, max_length=20)
    cefr_level: str | None = Field(default=None, max_length=8)


class WeeklyQuickQuizQuestionOut(BaseModel):
    question_id: str
    index: int = Field(ge=1, le=5)
    error_key: str
    error_title_vi: str
    question_type: Literal["multiple_choice", "fill_blank"]
    prompt: str
    options: list[str] = Field(default_factory=list)
    hint_vi: str | None = None


class WeeklyQuickQuizResponse(BaseModel):
    quiz_session_id: str
    error_keys: list[str] = Field(default_factory=list)
    total_questions: int = Field(ge=5, le=5)
    questions: list[WeeklyQuickQuizQuestionOut]


class WeeklyQuickQuizAnswerIn(BaseModel):
    question_id: str = Field(..., min_length=1, max_length=128)
    answer: str = Field(default="", max_length=1000)

    @field_validator("answer")
    @classmethod
    def _strip_answer(cls, value: str) -> str:
        return value.strip()


class WeeklyQuickQuizSubmitRequest(BaseModel):
    quiz_session_id: str = Field(..., min_length=1, max_length=128)
    answers: list[WeeklyQuickQuizAnswerIn] = Field(default_factory=list)
    duration_seconds: int = Field(default=60, ge=0, le=3600)


class WeeklyQuickQuizResultItem(BaseModel):
    question_id: str
    index: int
    error_key: str
    error_title_vi: str
    prompt: str
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation_vi: str
    quick_rule_vi: str


class WeeklyQuickQuizSubmitResponse(BaseModel):
    quiz_session_id: str
    correct_count: int = Field(ge=0, le=5)
    total_questions: int = Field(ge=5, le=5)
    score_percent: float = Field(ge=0.0, le=100.0)
    xp_awarded: int = Field(ge=0)
    already_completed: bool = False
    resolved_mistake_count: int = Field(ge=0)
    lowered_priority_count: int = Field(ge=0)
    results: list[WeeklyQuickQuizResultItem] = Field(default_factory=list)
    summary_vi: str
