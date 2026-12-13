"""Unit tests for 7k vocabulary staging expansion and safe live import guards."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.apply_verified_live_import import resolve_target_dsn
from scripts.build_expanded_7k_staging import (
    DEFAULT_GAME_WORDS_OUT,
    DEFAULT_KG_CONTENT_OUT,
    DEFAULT_OUTPUT_7K,
)


def test_7k_vocab_staging_meets_target_and_preserves_unreviewed_tier():
    payload = json.loads(DEFAULT_OUTPUT_7K.read_text(encoding="utf-8"))
    records = payload["records"]
    assert len(records) >= 7000
    levels = {r["cefr_level"] for r in records}
    assert levels == {"A1", "A2", "B1", "B2", "C1", "C2"}

    # Strict QA rule: NO record in staging may pre-mark itself VERIFIED/PUBLISHED
    for rec in records:
        assert rec["qa_status"] == "NEEDS_REVIEW"
        assert rec["publication_status"] == "DRAFT"
        if rec.get("qa_tier") == "UNREVIEWED_STAGING":
            assert rec["audit_status"] == "UNREVIEWED"


def test_game_words_and_kg_staging_banks_non_empty_and_honest():
    gw = json.loads(DEFAULT_GAME_WORDS_OUT.read_text(encoding="utf-8"))
    assert len(gw["records"]) >= 1500
    for item in gw["records"]:
        assert item["word"].isalpha()
        assert item["cefr_level"] in {"A1", "A2", "B1", "B2", "C1", "C2"}

    kg = json.loads(DEFAULT_KG_CONTENT_OUT.read_text(encoding="utf-8"))
    assert len(kg["records"]) >= 1000
    for item in kg["records"]:
        assert item["qa_status"] == "NEEDS_REVIEW"
        assert item["publication_status"] == "DRAFT"


def test_apply_verified_live_import_refuses_live_without_explicit_flag():
    with pytest.raises(RuntimeError, match="allow-live-db"):
        resolve_target_dsn("lexilingo", allow_live_db=False)
    with pytest.raises(RuntimeError, match="production"):
        resolve_target_dsn("lexilingo_prod", allow_live_db=True)
