"""Request and response schemas for persisted game sessions and vocabulary history."""

from typing import Any, Literal

from pydantic import BaseModel, Field


class GameAnswerSubmission(BaseModel):
    id: str = Field(..., min_length=1, max_length=100)
    answer: str = Field(default="", max_length=500)


class GameAnswerProgressRequest(BaseModel):
    answer: str = Field(default="", max_length=500)


class GameAnswerProgressResponse(BaseModel):
    session_id: str
    item_id: str
    answer: str
    is_correct: bool
    correct_answer: str
    explanation: dict[str, Any] = Field(default_factory=dict)
    already_submitted: bool = False


class GameSessionProgressResponse(BaseModel):
    session_id: str
    game_type: str
    cefr_level: str | None = None
    round_mode: str = "new"
    source_session_id: str | None = None
    status: str
    content: dict[str, Any] = Field(default_factory=dict)
    answers: list[GameAnswerProgressResponse] = Field(default_factory=list)


class GameSessionCompleteRequest(BaseModel):
    answers: list[GameAnswerSubmission] = Field(default_factory=list)
    client_duration_seconds: int | None = Field(default=None, ge=0, le=86400)
    hints_used: int = Field(default=0, ge=0, le=20)
    round_completion_key: str | None = Field(default=None, min_length=1, max_length=128)


class GameSessionCompleteResponse(BaseModel):
    session_id: str
    game_type: str
    correct_count: int
    total_count: int
    raw_xp: int
    penalties: int
    base_xp: int
    xp_awarded: int
    gems_awarded: int = 0
    accuracy: float = 0.0
    round_mode: str = "new"
    award_status: str
    duration_seconds: int
    xp_result: dict[str, Any] | None = None
    encountered_words: list[dict[str, Any]] = Field(default_factory=list)
    review_words: list[dict[str, Any]] = Field(default_factory=list)


class VocabularyHistoryStateUpdateRequest(BaseModel):
    knowledge_state: Literal["known", "unknown", "learning"]


class VocabularyHistoryEncounterStats(BaseModel):
    first_encountered_at: str
    last_encountered_at: str
    total_encounters: int
    correct_attempts: int
    incorrect_attempts: int
    last_result: str


class VocabularyHistoryItemResponse(BaseModel):
    entry_id: str
    id: str
    item_id: str
    game_word_id: str | None = None
    vocabulary_id: str | None = None
    word: str
    ipa: str | None = None
    ipa_pronunciation: str | None = None
    part_of_speech: str | None = None
    pos: str | None = None
    cefr_level: str | None = None
    definition: str
    vietnamese_translation: str | None = None
    examples: list[dict[str, str]] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    last_game_type: str | None = None
    first_encountered_at: str
    last_encountered_at: str
    total_encounters: int
    correct_attempts: int
    incorrect_attempts: int
    last_result: str
    knowledge_state: Literal["unknown", "learning", "known"]
    needs_review: bool = False
    in_review_queue: bool = False
    sm2_status: str | None = None
    next_review_at: str | None = None
    encounter_stats: VocabularyHistoryEncounterStats


class VocabularyHistoryListResponse(BaseModel):
    items: list[VocabularyHistoryItemResponse] = Field(default_factory=list)
    total: int = 0
    limit: int = 50
    offset: int = 0
    counts_by_category: dict[str, int] = Field(default_factory=dict)


class VocabularyHistoryAddToReviewResponse(BaseModel):
    entry: VocabularyHistoryItemResponse
    added: bool
    already_in_review: bool
    sm2_preserved: bool
    sm2_status: str | None = None
    next_review_at: str | None = None
