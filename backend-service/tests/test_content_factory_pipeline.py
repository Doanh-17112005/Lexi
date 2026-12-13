"""Tests for the 10-stage Content Factory pipeline, checkpoint/resume, and QA gates."""

from __future__ import annotations

import copy
from pathlib import Path

from app.services.content_factory_service import (
    PIPELINE_STAGES,
    ContentFactoryPipeline,
    check_license_provenance,
    load_checkpoint,
)
from scripts.build_vocab_staging import build_raw_staging_candidates


def _sample_record(word: str = "beacon", cefr: str = "B1", pos: str = "noun") -> dict:
    return {
        "word": word,
        "lemma": word.lower(),
        "inflections": [f"{word}s"],
        "part_of_speech": pos,
        "cefr_level": cefr,
        "ipa": "/ˈbiː.kən/",
        "definition": "A visible guiding light or tower set high on coastal rocks.",
        "vietnamese_meaning": "ngọn hải đăng, tín hiệu dẫn đường",
        "senses": [
            {
                "sense_id": f"{word.lower()}.{pos}.1",
                "cefr_level": cefr,
                "definition": "A visible guiding light or tower set high on coastal rocks.",
                "vietnamese_meaning": "ngọn hải đăng, tín hiệu dẫn đường",
                "register": "neutral",
            }
        ],
        "examples_en": ["The bright harbor beacon guided night boats safely back home."],
        "examples_vi": ["Ngọn hải đăng sáng rực dẫn thuyền đêm về bến an toàn."],
        "collocations": ["guiding beacon", "coastal beacon", "beacon of hope"],
        "common_mistakes": [
            {
                "mistake": "Follow the bright bacon light.",
                "correction": "Follow the bright beacon light.",
                "explanation_vi": "Đừng nhầm 'beacon' (tín hiệu dẫn đường) với 'bacon' (thịt xông khói).",
            }
        ],
        "synonyms": ["lighthouse signal", "guiding lamp"],
        "antonyms": ["darkness"],
        "memory_tip": "Phân biệt kỹ chữ 'e': beacon (đèn hiệu) vs bacon (thịt xông khói).",
        "topic_tags": ["travel"],
        "source_attribution": {
            "primary_source": "CEFR-J / Oxford 5000 + LexiLingo Authoring",
            "audit_status": "CONFIRMED_SOURCE",
        },
        "license_provenance": {
            "license": "Original LexiLingo authored entry",
            "redistribution_safe": True,
            "copyright_status": "Safe",
        },
        "qa_status": "VERIFIED",
        "publication_status": "PUBLISHED",
    }


def test_content_factory_defines_ten_stages_and_rejects_unsafe_licenses():
    assert PIPELINE_STAGES == (
        "SOURCE",
        "LICENSE_CHECK",
        "NORMALIZE",
        "DEDUPLICATE",
        "CEFR_CLASSIFICATION",
        "ENRICH",
        "VALIDATE",
        "STAGING",
        "HUMAN_REVIEW",
        "PUBLISH",
    )

    bad_lic = _sample_record("copyrightedterm")
    bad_lic["license_provenance"] = {
        "license": "Proprietary dictionary extract",
        "redistribution_safe": False,
        "copyright_status": "all rights reserved",
    }
    ok, err = check_license_provenance(bad_lic)
    assert not ok
    assert err is not None


def test_content_factory_checkpoint_resume_dedup_and_no_auto_publish(tmp_path: Path):
    pipeline = ContentFactoryPipeline()
    ckpt_path = tmp_path / "factory_ckpt.json"

    r1 = _sample_record("lantern")
    r2 = copy.deepcopy(_sample_record("lantern"))  # duplicate key
    r3 = _sample_record("harbor", cefr="A2")
    r4 = _sample_record("unauthorized")
    r4["license_provenance"] = {"license": "Commercial copy", "redistribution_safe": False}
    r5 = _sample_record("meadow", cefr="A2")

    result = pipeline.run(
        [r1, r2, r3, r4, r5],
        existing_keys=[("existingword", "noun")],
        batch_size=2,
        checkpoint_path=ckpt_path,
    )
    assert result.accepted_count == 3
    assert result.rejected_count == 2
    assert all(rec["qa_status"] == "NEEDS_REVIEW" for rec in result.accepted_records)
    assert all(rec["publication_status"] == "DRAFT" for rec in result.accepted_records)

    ckpt = load_checkpoint(ckpt_path)
    assert ckpt.last_completed_batch == 2

    resumed = pipeline.run(
        [r1, r2, r3, r4, r5],
        batch_size=2,
        checkpoint_path=ckpt_path,
        resume=True,
    )
    assert resumed.resumed_from_batch == 2
    assert resumed.batches_processed == 0
    assert resumed.accepted_count == 3


def test_content_factory_validates_all_920_curated_candidates_cleanly():
    candidates = build_raw_staging_candidates()
    assert len(candidates) == 920

    result = ContentFactoryPipeline().run(
        candidates,
        batch_size=100,
        validate_only=True,
    )
    assert result.accepted_count == 920
    assert result.rejected_count == 0
    assert result.by_cefr == {
        "A1": 240,
        "A2": 230,
        "B1": 125,
        "B2": 110,
        "C1": 110,
        "C2": 105,
    }
    assert all(rec["qa_status"] == "NEEDS_REVIEW" for rec in result.accepted_records)
    assert all(rec["publication_status"] == "DRAFT" for rec in result.accepted_records)
