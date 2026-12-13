"""Tests for CEFR A1-C2 multi-skill staging catalog and expanded game banks."""

from __future__ import annotations

import json
import re

from app.routes.games import (
    FILL_BLANK_BANK,
    GRAMMAR_DIFFICULTY_TIERS,
    GRAMMAR_QUIZ_BANK,
)
from app.services.vocabulary_staging_service import (
    CANONICAL_TOPICS,
    CEFR_LEVELS,
    _has_mojibake,
)
from scripts.build_multiskill_staging import (
    DEFAULT_MULTISKILL_STAGING_PATH,
    MULTISKILL_SKILLS,
    build_multiskill_catalog_payload,
)

_VI_ACCENT_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)


def test_expanded_fill_blank_and_grammar_quiz_banks_cover_all_cefr_levels() -> None:
    """Fill-Blank and Grammar-Quiz each reach >= 120 items (>= 20 per CEFR level)."""
    fill_total = sum(len(FILL_BLANK_BANK[lvl]) for lvl in CEFR_LEVELS)
    grammar_total = sum(len(GRAMMAR_QUIZ_BANK[lvl]) for lvl in CEFR_LEVELS)
    assert fill_total >= 120
    assert grammar_total >= 120

    seen_fb: set[tuple[str, str]] = set()
    seen_gq: set[tuple[str, str]] = set()
    for lvl in CEFR_LEVELS:
        assert len(FILL_BLANK_BANK[lvl]) >= 20
        assert len(GRAMMAR_QUIZ_BANK[lvl]) >= 20
        for row in FILL_BLANK_BANK[lvl]:
            key = (lvl, row["sentence"].strip().casefold())
            assert key not in seen_fb, f"Duplicate fill-blank prompt: {key}"
            seen_fb.add(key)
            assert row["correct_answer"] in row["options"]
            assert len(row["options"]) == 4

        tiers = set()
        for row in GRAMMAR_QUIZ_BANK[lvl]:
            key = (lvl, row["question"].strip().casefold())
            assert key not in seen_gq, f"Duplicate grammar-quiz prompt: {key}"
            seen_gq.add(key)
            assert row["correct_answer"] in row["options"]
            assert len(row["options"]) == 4
            assert row.get("difficulty_tier") in GRAMMAR_DIFFICULTY_TIERS
            tiers.add(row["difficulty_tier"])
        assert tiers == {"easy", "medium", "hard"}


def test_multiskill_staging_covers_all_5_skills_and_6_cefr_levels() -> None:
    """Multi-skill catalog holds >= 120 valid NEEDS_REVIEW/DRAFT items across 5 skills x A1-C2."""
    payload = build_multiskill_catalog_payload()
    assert DEFAULT_MULTISKILL_STAGING_PATH.exists(), "Run scripts.build_multiskill_staging to generate JSON"
    disk_data = json.loads(DEFAULT_MULTISKILL_STAGING_PATH.read_text(encoding="utf-8"))

    for source_data in (payload, disk_data):
        records = source_data["records"]
        assert len(records) >= 120
        matrix = source_data["metadata"]["skill_cefr_matrix"]
        for skill in MULTISKILL_SKILLS:
            for lvl in CEFR_LEVELS:
                assert matrix[skill][lvl] >= 4

        seen_ids: set[str] = set()
        for item in records:
            assert item["id"] not in seen_ids
            seen_ids.add(item["id"])
            assert item["qa_status"] == "NEEDS_REVIEW"
            assert item["publication_status"] == "DRAFT"
            assert item["audit_status"] == "CONFIRMED_SOURCE"
            assert item["topic_tags"] and all(t in CANONICAL_TOPICS for t in item["topic_tags"])
            assert not _has_mojibake(item)
            assert _VI_ACCENT_RE.search(item["explanation_vi"])
            assert _VI_ACCENT_RE.search(item["memory_tip"])
