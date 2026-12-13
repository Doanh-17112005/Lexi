"""add unified content bank tables

Additive migration adding (idempotently / schema-guarded):
- content_bank_items
- user_content_encounters
- content_bank_audit_logs

Revision ID: g1b2c3d4e5f6
Revises: f1a2b3c4d5e6
Create Date: 2026-11-26
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import context, op
from sqlalchemy.exc import NoInspectionAvailable

from app.core.db_types import GUID, PortableJSON

revision: str = "g1b2c3d4e5f6"
down_revision: str | None = "f1a2b3c4d5e6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _safe_inspector() -> sa.Inspector | None:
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


def _index_names(table_name: str) -> set[str] | None:
    inspector = _safe_inspector()
    if inspector is None:
        return None
    if not inspector.has_table(table_name):
        return set()
    return {idx["name"] for idx in inspector.get_indexes(table_name)}


def _create_index_if_missing(
    index_name: str, table_name: str, columns: list[str], *, unique: bool = False
) -> None:
    existing = _index_names(table_name)
    if existing is None or index_name not in existing:
        op.create_index(index_name, table_name, columns, unique=unique)


def _drop_index_if_exists(index_name: str, table_name: str) -> None:
    existing = _index_names(table_name)
    if existing is None or index_name in existing:
        op.drop_index(index_name, table_name=table_name)


def upgrade() -> None:
    if _safe_inspector() is None or not _table_exists("content_bank_items"):
        op.create_table(
            "content_bank_items",
            sa.Column("id", GUID(), primary_key=True),
            sa.Column("slug", sa.String(160), nullable=False),
            sa.Column("content_type", sa.String(40), nullable=False),
            sa.Column("skill", sa.String(32), nullable=False),
            sa.Column("sub_mode", sa.String(64), nullable=True),
            sa.Column("cefr_level", sa.String(2), nullable=False),
            sa.Column("topic", sa.String(64), nullable=False, server_default="general"),
            sa.Column("difficulty", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("title", sa.String(255), nullable=False),
            sa.Column("prompt_en", sa.Text(), nullable=False),
            sa.Column("prompt_vi", sa.Text(), nullable=True),
            sa.Column("ipa", sa.String(255), nullable=True),
            sa.Column("payload", PortableJSON(), nullable=False),
            sa.Column("source_attribution", PortableJSON(), nullable=False),
            sa.Column("license_provenance", PortableJSON(), nullable=False),
            sa.Column("generation_origin", sa.String(40), nullable=False, server_default="editorial"),
            sa.Column("qa_status", sa.String(32), nullable=False, server_default="NEEDS_REVIEW"),
            sa.Column("publication_status", sa.String(32), nullable=False, server_default="DRAFT"),
            sa.Column("near_dup_hash", sa.String(64), nullable=False),
            sa.Column("reviewer_id", GUID(), nullable=True),
            sa.Column("review_notes", sa.Text(), nullable=True),
            sa.Column("reviewed_at", sa.DateTime(timezone=False), nullable=True),
            sa.Column("published_at", sa.DateTime(timezone=False), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=False), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=False), nullable=False, server_default=sa.func.now()),
        )

    for idx_name, cols, unique in (
        ("ix_content_bank_items_slug", ["slug"], True),
        ("ix_content_bank_items_content_type", ["content_type"], False),
        ("ix_content_bank_items_skill", ["skill"], False),
        ("ix_content_bank_items_sub_mode", ["sub_mode"], False),
        ("ix_content_bank_items_cefr_level", ["cefr_level"], False),
        ("ix_content_bank_items_topic", ["topic"], False),
        ("ix_content_bank_items_qa_status", ["qa_status"], False),
        ("ix_content_bank_items_publication_status", ["publication_status"], False),
        ("ix_content_bank_items_near_dup_hash", ["near_dup_hash"], False),
        ("ix_cb_type_cefr_pub", ["content_type", "cefr_level", "publication_status"], False),
        ("ix_cb_skill_cefr_topic", ["skill", "cefr_level", "topic"], False),
        ("ix_cb_qa_pub", ["qa_status", "publication_status"], False),
    ):
        _create_index_if_missing(idx_name, "content_bank_items", cols, unique=unique)

    if _safe_inspector() is None or not _table_exists("user_content_encounters"):
        op.create_table(
            "user_content_encounters",
            sa.Column("id", GUID(), primary_key=True),
            sa.Column("user_id", GUID(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column(
                "content_item_id",
                GUID(),
                sa.ForeignKey("content_bank_items.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("skill", sa.String(32), nullable=False),
            sa.Column("cefr_level", sa.String(2), nullable=False),
            sa.Column("seen_count", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("correct_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("wrong_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("mastery_state", sa.String(24), nullable=False, server_default="learning"),
            sa.Column("last_score", sa.Float(), nullable=True),
            sa.Column("last_seen_at", sa.DateTime(timezone=False), nullable=False, server_default=sa.func.now()),
            sa.Column("next_review_at", sa.DateTime(timezone=False), nullable=True),
            sa.Column("last_session_id", sa.String(128), nullable=True),
            sa.UniqueConstraint("user_id", "content_item_id", name="uq_user_content_encounter"),
        )

    for idx_name, cols in (
        ("ix_user_content_encounters_user_id", ["user_id"]),
        ("ix_user_content_encounters_content_item_id", ["content_item_id"]),
        ("ix_uce_user_skill_cefr_state", ["user_id", "skill", "cefr_level", "mastery_state"]),
    ):
        _create_index_if_missing(idx_name, "user_content_encounters", cols)

    if _safe_inspector() is None or not _table_exists("content_bank_audit_logs"):
        op.create_table(
            "content_bank_audit_logs",
            sa.Column("id", GUID(), primary_key=True),
            sa.Column(
                "content_item_id",
                GUID(),
                sa.ForeignKey("content_bank_items.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("actor_id", GUID(), nullable=True),
            sa.Column("action", sa.String(32), nullable=False),
            sa.Column("previous_status", sa.String(64), nullable=True),
            sa.Column("new_status", sa.String(64), nullable=True),
            sa.Column("details", PortableJSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=False), nullable=False, server_default=sa.func.now()),
        )

    for idx_name, cols in (
        ("ix_content_bank_audit_logs_content_item_id", ["content_item_id"]),
        ("ix_content_bank_audit_logs_action", ["action"]),
    ):
        _create_index_if_missing(idx_name, "content_bank_audit_logs", cols)


def downgrade() -> None:
    if _safe_inspector() is None or _table_exists("content_bank_audit_logs"):
        for idx_name in (
            "ix_content_bank_audit_logs_action",
            "ix_content_bank_audit_logs_content_item_id",
        ):
            _drop_index_if_exists(idx_name, "content_bank_audit_logs")
        op.drop_table("content_bank_audit_logs")

    if _safe_inspector() is None or _table_exists("user_content_encounters"):
        for idx_name in (
            "ix_uce_user_skill_cefr_state",
            "ix_user_content_encounters_content_item_id",
            "ix_user_content_encounters_user_id",
        ):
            _drop_index_if_exists(idx_name, "user_content_encounters")
        op.drop_table("user_content_encounters")

    if _safe_inspector() is None or _table_exists("content_bank_items"):
        for idx_name in (
            "ix_cb_qa_pub",
            "ix_cb_skill_cefr_topic",
            "ix_cb_type_cefr_pub",
            "ix_content_bank_items_near_dup_hash",
            "ix_content_bank_items_publication_status",
            "ix_content_bank_items_qa_status",
            "ix_content_bank_items_topic",
            "ix_content_bank_items_cefr_level",
            "ix_content_bank_items_sub_mode",
            "ix_content_bank_items_skill",
            "ix_content_bank_items_content_type",
            "ix_content_bank_items_slug",
        ):
            _drop_index_if_exists(idx_name, "content_bank_items")
        op.drop_table("content_bank_items")
