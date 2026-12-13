"""
Games Models — English Games + XP System
Phase 3: English Games with XP accumulation

Models:
- GameWord: Word library per CEFR level for games
- GameSession: Track each game played
- XPTransaction: Audit trail for all XP awards
"""

import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import (
    String,
    Integer,
    Boolean,
    ForeignKey,
    Text,
    Float,
    Index,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.db_types import GUID, TZDateTime, PortableJSON


class GameWord(Base):
    """
    Word library for games (Word Scramble, Hangman, Spelling Bee, Matching).
    Pre-seeded per CEFR level and category.
    """

    __tablename__ = "game_words"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )

    word: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    hint: Mapped[str] = mapped_column(Text, nullable=True)  # Brief hint without giving away
    example_sentence: Mapped[str] = mapped_column(Text, nullable=True)
    ipa_pronunciation: Mapped[str] = mapped_column(String(200), nullable=True)

    cefr_level: Mapped[str] = mapped_column(String(2), nullable=False, index=True)  # A1–C2
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)   # food, animals, etc.

    # Synonyms/Vietnamese for matching game variations
    synonyms: Mapped[list] = mapped_column(PortableJSON, nullable=True)         # ["large", "vast"]
    vietnamese_translation: Mapped[str] = mapped_column(String(200), nullable=True)

    # Word difficulty metadata
    letter_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    xp_value: Mapped[int] = mapped_column(Integer, default=10)  # Base XP for this word

    created_at: Mapped[datetime] = mapped_column(TZDateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_game_words_level_category", "cefr_level", "category"),
    )

    def __repr__(self) -> str:
        return f"<GameWord {self.word} [{self.cefr_level}]>"


class GameSession(Base):
    """
    Record of each game played by a user.
    Used for anti-cheat validation, leaderboards, and progress tracking.
    """

    __tablename__ = "game_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    game_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # word_scramble | fill_blank | matching | spelling_bee | grammar_quiz | hangman

    # Score details
    score: Mapped[int] = mapped_column(Integer, default=0)            # Raw score (e.g. correct answers)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)  # Total possible
    correct_answers: Mapped[int] = mapped_column(Integer, default=0)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)

    # Session metadata
    cefr_level: Mapped[str] = mapped_column(String(2), nullable=True)  # Level played at
    category: Mapped[str] = mapped_column(String(50), nullable=True)   # Category chosen
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=True)  # Actual play time

    # Anti-cheat fields
    started_at: Mapped[datetime] = mapped_column(TZDateTime, nullable=True)
    completed_at: Mapped[datetime] = mapped_column(TZDateTime, nullable=True)
    xp_awarded: Mapped[bool] = mapped_column(Boolean, default=False)

    # Extra data (hints used, streak at time of game, etc.)
    session_data: Mapped[dict] = mapped_column(PortableJSON, nullable=True)

    # Continuous round & reward integrity columns (deferred so unmigrated DBs remain compatible)
    round_mode: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, deferred=True
    )
    source_session_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("game_sessions.id", ondelete="SET NULL"),
        nullable=True,
        deferred=True,
    )
    round_completion_key: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=True, deferred=True
    )
    gems_awarded: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, deferred=True
    )

    created_at: Mapped[datetime] = mapped_column(TZDateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_game_sessions_user_type", "user_id", "game_type"),
        Index("idx_game_sessions_created", "created_at"),
        Index("idx_game_sessions_source_session", "source_session_id"),
        Index(
            "uq_game_sessions_user_round_completion_key",
            "user_id",
            "round_completion_key",
            unique=True,
            postgresql_where=text("round_completion_key IS NOT NULL"),
            sqlite_where=text("round_completion_key IS NOT NULL"),
        ),
    )

    def __repr__(self) -> str:
        return f"<GameSession {self.game_type} user={self.user_id} xp={self.xp_earned}>"


class XPTransaction(Base):
    """
    Immutable audit log of all XP awards across all sources.
    Used for leaderboards, history view, and anti-cheat.
    """

    __tablename__ = "xp_transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    amount: Mapped[int] = mapped_column(Integer, nullable=False)  # XP awarded (after multipliers)
    base_amount: Mapped[int] = mapped_column(Integer, nullable=False)  # Raw XP before multipliers
    multiplier: Mapped[float] = mapped_column(Float, default=1.0)     # Streak multiplier applied

    # Source tracking
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # game | news | youtube | podcast | book | lesson | daily_challenge
    source_id: Mapped[str] = mapped_column(String(100), nullable=True)  # e.g. game session UUID
    source_detail: Mapped[str] = mapped_column(String(100), nullable=True)  # e.g. "word_scramble"

    # How long the activity took, as the client reported it. Null for sources
    # that have no duration (a quiz answer, a claimed reward). This is what
    # minute-based quests count — "watch 20 minutes of video" needs the minutes
    # somewhere durable, and this row is already written once per activity and
    # deduped on (user_id, source, source_id).
    #
    # Unverified for content sources, so treat it as a claim, not a measurement:
    # a single award contributes at most MAX_STUDY_MINUTES_PER_AWARD to any
    # total derived from it.
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=True)

    # Level snapshot at time of award
    level_before: Mapped[int] = mapped_column(Integer, nullable=True)
    level_after: Mapped[int] = mapped_column(Integer, nullable=True)
    leveled_up: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(TZDateTime, default=lambda: datetime.now(timezone.utc), index=True)

    __table_args__ = (
        Index("idx_xp_transactions_user_created", "user_id", "created_at"),
        Index("idx_xp_transactions_source", "source"),
        Index(
            "uq_xp_transactions_user_source_ref",
            "user_id",
            "source",
            "source_id",
            unique=True,
            postgresql_where=text("source_id IS NOT NULL"),
            sqlite_where=text("source_id IS NOT NULL"),
        ),
    )

    def __repr__(self) -> str:
        return f"<XPTransaction {self.source} +{self.amount} user={self.user_id}>"


class UserVocabularyEncounter(Base):
    """
    Persistent per-(user, vocabulary item) encounter history across games.
    Drives smart rotation (unseen -> oldest -> review) and Played Vocabulary UI
    without overwriting SM-2/FSRS UserVocabulary schedules.
    """

    __tablename__ = "user_vocabulary_encounters"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id: Mapped[str] = mapped_column(String(100), nullable=False)
    game_word_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("game_words.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    vocabulary_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("vocabulary_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    word: Mapped[str] = mapped_column(String(150), nullable=False)
    cefr_level: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    topic: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    last_game_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    first_encountered_at: Mapped[datetime] = mapped_column(
        TZDateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    last_encountered_at: Mapped[datetime] = mapped_column(
        TZDateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    total_encounters: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    correct_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    incorrect_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_result: Mapped[str] = mapped_column(
        String(20), default="correct", nullable=False
    )  # correct | incorrect | skipped
    knowledge_state: Mapped[str] = mapped_column(
        String(20), default="learning", nullable=False
    )  # unknown | learning | known
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        TZDateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        TZDateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "item_id",
            name="uq_user_vocab_encounters_user_item",
        ),
        Index(
            "ix_user_vocab_encounters_user_last",
            "user_id",
            "last_encountered_at",
        ),
        Index(
            "ix_user_vocab_encounters_user_state",
            "user_id",
            "knowledge_state",
        ),
        Index(
            "ix_user_vocab_encounters_user_incorrect",
            "user_id",
            "incorrect_attempts",
        ),
    )

    def __repr__(self) -> str:
        return f"<UserVocabularyEncounter {self.word} user={self.user_id} state={self.knowledge_state}>"


class UserQuestionAttempt(Base):
    """
    Persistent per-question attempt log for non-vocabulary games (grammar_quiz,
    fill_blank) and non-farming replay audit trails.
    """

    __tablename__ = "user_question_attempts"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("game_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    game_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    round_mode: Mapped[str] = mapped_column(
        String(20), default="new", nullable=False
    )
    question_key: Mapped[str] = mapped_column(String(255), nullable=False)
    prompt_preview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    topic: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    cefr_level: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    difficulty_tier: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    submitted_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    correct_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    xp_awarded: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attempted_at: Mapped[datetime] = mapped_column(
        TZDateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "question_key",
            name="uq_user_question_attempts_session_key",
        ),
        Index(
            "ix_user_question_attempts_user_game_key",
            "user_id",
            "game_type",
            "question_key",
        ),
        Index(
            "ix_user_question_attempts_user_attempted",
            "user_id",
            "attempted_at",
        ),
    )

    def __repr__(self) -> str:
        return f"<UserQuestionAttempt {self.game_type} correct={self.is_correct} user={self.user_id}>"
