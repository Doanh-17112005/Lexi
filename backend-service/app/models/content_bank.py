"""Unified Content Bank ORM Models for all CEFR A1-C2 learning types, encounters, and audit trails."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    ForeignKey,
    Index,
    Integer,
    Float,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.db_types import GUID, PortableJSON, TZDateTime


class ContentBankItem(Base):
    """Unified multi-skill learning content record (staged, reviewed, verified, published)."""

    __tablename__ = "content_bank_items"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    content_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    skill: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    sub_mode: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    cefr_level: Mapped[str] = mapped_column(String(2), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(64), nullable=False, index=True, default="general")
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    prompt_en: Mapped[str] = mapped_column(Text, nullable=False)
    prompt_vi: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ipa: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(PortableJSON, nullable=False, default=dict)
    source_attribution: Mapped[dict[str, Any]] = mapped_column(
        PortableJSON, nullable=False, default=dict
    )
    license_provenance: Mapped[dict[str, Any]] = mapped_column(
        PortableJSON, nullable=False, default=dict
    )
    generation_origin: Mapped[str] = mapped_column(
        String(40), nullable=False, default="editorial"
    )
    qa_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="NEEDS_REVIEW", index=True
    )
    publication_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="DRAFT", index=True
    )
    near_dup_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    reviewer_id: Mapped[Optional[uuid.UUID]] = mapped_column(GUID(), nullable=True)
    review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(TZDateTime, nullable=True)
    published_at: Mapped[Optional[datetime]] = mapped_column(TZDateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TZDateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        TZDateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        Index("ix_cb_type_cefr_pub", "content_type", "cefr_level", "publication_status"),
        Index("ix_cb_skill_cefr_topic", "skill", "cefr_level", "topic"),
        Index("ix_cb_qa_pub", "qa_status", "publication_status"),
    )

    def __repr__(self) -> str:
        return f"<ContentBankItem {self.slug} [{self.skill}/{self.cefr_level}] {self.publication_status}>"


class UserContentEncounter(Base):
    """Per-user adaptive encounter, mastery, and SRS review schedule for content_bank_items."""

    __tablename__ = "user_content_encounters"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content_item_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("content_bank_items.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill: Mapped[str] = mapped_column(String(32), nullable=False)
    cefr_level: Mapped[str] = mapped_column(String(2), nullable=False)
    seen_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    correct_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mastery_state: Mapped[str] = mapped_column(String(24), nullable=False, default="learning")
    last_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_seen_at: Mapped[datetime] = mapped_column(
        TZDateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    next_review_at: Mapped[Optional[datetime]] = mapped_column(TZDateTime, nullable=True)
    last_session_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    __table_args__ = (
        UniqueConstraint("user_id", "content_item_id", name="uq_user_content_encounter"),
        Index("ix_uce_user_skill_cefr_state", "user_id", "skill", "cefr_level", "mastery_state"),
    )


class ContentBankAuditLog(Base):
    """Immutable audit log of content bank imports, edits, reviews, and publication changes."""

    __tablename__ = "content_bank_audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    content_item_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("content_bank_items.id", ondelete="SET NULL"), nullable=True, index=True
    )
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(GUID(), nullable=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    previous_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    new_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(PortableJSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        TZDateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
