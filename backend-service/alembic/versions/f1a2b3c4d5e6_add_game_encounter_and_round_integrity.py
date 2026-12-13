"""add game encounter history and round integrity

Additive migration adding (idempotently / schema-guarded for pre-existing tables):
- user_vocabulary_encounters
- user_question_attempts
- nullable round_mode, source_session_id, round_completion_key, gems_awarded on game_sessions
- partial unique index uq_game_sessions_user_round_completion_key on (user_id, round_completion_key)

Revision ID: f1a2b3c4d5e6
Revises: e9f1c3a7b204
Create Date: 2026-11-24
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import context, op
from sqlalchemy.exc import NoInspectionAvailable

from app.core.db_types import GUID

revision: str = "f1a2b3c4d5e6"
down_revision: str | None = "e9f1c3a7b204"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _safe_inspector() -> sa.Inspector | None:
    """Return a live SQLAlchemy Inspector in online mode, or None in --sql offline mode."""
    if context.is_offline_mode():
        return None
    bind = op.get_bind()
    if bind is None:
        return None
    try:
        return sa.inspect(bind)
    except NoInspectionAvailable:
        return None


def _table_exists(table_name: str) -> bool:
    inspector = _safe_inspector()
    return True if inspector is None else inspector.has_table(table_name)


def _column_names(table_name: str) -> set[str] | None:
    inspector = _safe_inspector()
    if inspector is None:
        return None
    if not inspector.has_table(table_name):
        return set()
    return {col["name"] for col in inspector.get_columns(table_name)}


def _index_names(table_name: str) -> set[str] | None:
    inspector = _safe_inspector()
    if inspector is None:
        return None
    if not inspector.has_table(table_name):
        return set()
    return {idx["name"] for idx in inspector.get_indexes(table_name)}


def _create_index_if_missing(index_name: str, table_name: str, columns: list[str]) -> None:
    existing = _index_names(table_name)
    if existing is None or index_name not in existing:
        op.create_index(index_name, table_name, columns)


def _drop_index_if_exists(index_name: str, table_name: str) -> None:
    existing = _index_names(table_name)
    if existing is None or index_name in existing:
        op.drop_index(index_name, table_name=table_name)


def upgrade() -> None:
    existing_gs_cols = _column_names("game_sessions")
    gs_columns = [
        ("round_mode", sa.Column("round_mode", sa.String(20), nullable=True)),
        (
            "source_session_id",
            sa.Column(
                "source_session_id",
                GUID(),
                sa.ForeignKey("game_sessions.id", ondelete="SET NULL"),
                nullable=True,
            ),
        ),
        ("round_completion_key", sa.Column("round_completion_key", sa.String(128), nullable=True)),
        ("gems_awarded", sa.Column("gems_awarded", sa.Integer(), nullable=True)),
    ]
    for col_name, col_def in gs_columns:
        if existing_gs_cols is None or col_name not in existing_gs_cols:
            op.add_column("game_sessions", col_def)

    _create_index_if_missing(
        "idx_game_sessions_source_session",
        "game_sessions",
        ["source_session_id"],
    )
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS
            uq_game_sessions_user_round_completion_key
        ON game_sessions (user_id, round_completion_key)
        WHERE round_completion_key IS NOT NULL
        """
    )

    if _safe_inspector() is None or not _table_exists("user_vocabulary_encounters"):
        op.create_table(
            "user_vocabulary_encounters",
            sa.Column("id", GUID(), primary_key=True),
            sa.Column(
                "user_id",
                GUID(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("item_id", sa.String(100), nullable=False),
            sa.Column(
                "game_word_id",
                GUID(),
                sa.ForeignKey("game_words.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "vocabulary_id",
                GUID(),
                sa.ForeignKey("vocabulary_items.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("word", sa.String(150), nullable=False),
            sa.Column("cefr_level", sa.String(2), nullable=True),
            sa.Column("topic", sa.String(80), nullable=True),
            sa.Column("last_game_type", sa.String(50), nullable=True),
            sa.Column(
                "first_encountered_at",
                sa.DateTime(timezone=False),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "last_encountered_at",
                sa.DateTime(timezone=False),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("total_encounters", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("correct_attempts", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("incorrect_attempts", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("last_result", sa.String(20), nullable=False, server_default="correct"),
            sa.Column("knowledge_state", sa.String(20), nullable=False, server_default="learning"),
            sa.Column("needs_review", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=False),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=False),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint(
                "user_id",
                "item_id",
                name="uq_user_vocab_encounters_user_item",
            ),
        )

    uve_indexes = [
        ("ix_user_vocabulary_encounters_user_id", ["user_id"]),
        ("ix_user_vocabulary_encounters_game_word_id", ["game_word_id"]),
        ("ix_user_vocabulary_encounters_vocabulary_id", ["vocabulary_id"]),
        ("ix_user_vocab_encounters_user_last", ["user_id", "last_encountered_at"]),
        ("ix_user_vocab_encounters_user_state", ["user_id", "knowledge_state"]),
        ("ix_user_vocab_encounters_user_incorrect", ["user_id", "incorrect_attempts"]),
    ]
    for idx_name, cols in uve_indexes:
        _create_index_if_missing(idx_name, "user_vocabulary_encounters", cols)

    if _safe_inspector() is None or not _table_exists("user_question_attempts"):
        op.create_table(
            "user_question_attempts",
            sa.Column("id", GUID(), primary_key=True),
            sa.Column(
                "user_id",
                GUID(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "session_id",
                GUID(),
                sa.ForeignKey("game_sessions.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("game_type", sa.String(50), nullable=False),
            sa.Column("round_mode", sa.String(20), nullable=False, server_default="new"),
            sa.Column("question_key", sa.String(255), nullable=False),
            sa.Column("prompt_preview", sa.Text(), nullable=True),
            sa.Column("topic", sa.String(80), nullable=True),
            sa.Column("cefr_level", sa.String(2), nullable=True),
            sa.Column("difficulty_tier", sa.String(20), nullable=True),
            sa.Column("submitted_answer", sa.Text(), nullable=True),
            sa.Column("correct_answer", sa.Text(), nullable=True),
            sa.Column("is_correct", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("xp_awarded", sa.Integer(), nullable=False, server_default="0"),
            sa.Column(
                "attempted_at",
                sa.DateTime(timezone=False),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint(
                "session_id",
                "question_key",
                name="uq_user_question_attempts_session_key",
            ),
        )

    uqa_indexes = [
        ("ix_user_question_attempts_user_id", ["user_id"]),
        ("ix_user_question_attempts_session_id", ["session_id"]),
        ("ix_user_question_attempts_game_type", ["game_type"]),
        ("ix_user_question_attempts_user_game_key", ["user_id", "game_type", "question_key"]),
        ("ix_user_question_attempts_user_attempted", ["user_id", "attempted_at"]),
    ]
    for idx_name, cols in uqa_indexes:
        _create_index_if_missing(idx_name, "user_question_attempts", cols)


def downgrade() -> None:
    if _safe_inspector() is None or _table_exists("user_question_attempts"):
        for idx_name in (
            "ix_user_question_attempts_user_attempted",
            "ix_user_question_attempts_user_game_key",
            "ix_user_question_attempts_game_type",
            "ix_user_question_attempts_session_id",
            "ix_user_question_attempts_user_id",
        ):
            _drop_index_if_exists(idx_name, "user_question_attempts")
        op.drop_table("user_question_attempts")

    if _safe_inspector() is None or _table_exists("user_vocabulary_encounters"):
        for idx_name in (
            "ix_user_vocab_encounters_user_incorrect",
            "ix_user_vocab_encounters_user_state",
            "ix_user_vocab_encounters_user_last",
            "ix_user_vocab_encounters_vocabulary_id",
            "ix_user_vocab_encounters_game_word_id",
            "ix_user_vocab_encounters_user_id",
        ):
            _drop_index_if_exists(idx_name, "user_vocabulary_encounters")
        op.drop_table("user_vocabulary_encounters")

    op.execute("DROP INDEX IF EXISTS uq_game_sessions_user_round_completion_key")
    if _safe_inspector() is None or _table_exists("game_sessions"):
        _drop_index_if_exists("idx_game_sessions_source_session", "game_sessions")
        existing_gs_cols = _column_names("game_sessions")
        for col_name in ("gems_awarded", "round_completion_key", "source_session_id", "round_mode"):
            if existing_gs_cols is None or col_name in existing_gs_cols:
                op.drop_column("game_sessions", col_name)
