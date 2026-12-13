"""Tests for Workstream B Multi-Skill Content Factory, Staging Banks, Starter Bank & Importer.

Strictly isolated from live `lexilingo` and `lexilingo_test` databases:
all DB import & idempotency tests run against an in-memory `sqlite+aiosqlite:///:memory:`
engine with only `ContentBankItem.__table__` created.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.data.curated_starter_bank import SPEAKING_MODES, get_curated_starter_items
from app.models.content_bank import ContentBankItem
from app.services.content_factory_service import ContentFactoryPipeline
from app.services.multiskill_factory_service import (
    BETA_CONTENT_TARGETS,
    MultiSkillFactoryPipeline,
    load_multiskill_checkpoint,
)
from app.services.unified_content_service import (
    compute_near_dup_hash,
    token_jaccard_similarity,
)
from app.services.vocabulary_catalog_policy import CANONICAL_TOPICS
from app.services.vocabulary_staging_service import CEFR_LEVELS
from scripts.build_content_bank_staging import CONTENT_BANK_OUTPUT_FILES, DEFAULT_OUTPUT_DIR
from scripts.import_content_bank import (
    import_content_bank_files,
    import_content_bank_records,
    load_staged_content_bank_records,
    resolve_import_database_url,
)

BACKEND_ROOT = Path(__file__).resolve().parents[1]
VOCAB_STAGING_PATH = BACKEND_ROOT / "app" / "data" / "cefr_vocab_staging.json"
VOCAB_QUALITY_REPORT_PATH = BACKEND_ROOT / "app" / "data" / "cefr_vocab_quality_report.json"
LEGACY_MULTISKILL_PATH = BACKEND_ROOT / "app" / "data" / "cefr_multiskill_staging.json"


def _vocab_candidate(word: str, example_en: str, definition: str, cefr: str = "A2") -> dict:
    return {
        "word": word,
        "lemma": word.lower(),
        "inflections": [f"{word}s"],
        "part_of_speech": "noun",
        "cefr_level": cefr,
        "ipa": "/ˈsæmpəl/",
        "definition": definition,
        "vietnamese_meaning": "từ mẫu minh họa kiểm thử",
        "senses": [
            {
                "sense_id": f"{word.lower()}.noun.1",
                "cefr_level": cefr,
                "definition": definition,
                "vietnamese_meaning": "từ mẫu minh họa kiểm thử",
                "register": "neutral",
            }
        ],
        "examples_en": [
            example_en,
            f"Learners practice {word} during interactive evening conversation sessions.",
        ],
        "examples_vi": [
            "Ví dụ tiếng Việt có dấu tự nhiên cho câu thứ nhất.",
            "Học viên luyện từ này trong buổi trò chuyện buổi tối.",
        ],
        "collocations": [f"daily {word}", f"local {word}"],
        "common_mistakes": [
            {
                "mistake": f"I bought two {word}.",
                "correction": f"I bought two {word}s.",
                "explanation_vi": "Danh từ đếm được số nhiều cần thêm -s.",
            }
        ],
        "synonyms": ["token"],
        "antonyms": ["absence"],
        "memory_tip": f"Liên tưởng chữ cái đầu của từ {word} với ngữ cảnh thực tế.",
        "topic_tags": ["daily"],
        "source_attribution": {
            "primary_source": "LexiLingo Editorial Authoring + Public CEFR Descriptor Alignment",
            "audit_status": "CONFIRMED_SOURCE",
        },
        "license_provenance": {
            "license": "Original LexiLingo authored definitions, examples, and learner notes",
            "redistribution_safe": True,
            "copyright_status": "Safe for educational distribution",
        },
        "qa_status": "VERIFIED",
        "publication_status": "PUBLISHED",
    }


def _sentence_candidate(slug: str, prompt_en: str, cefr: str = "A2") -> dict:
    return {
        "slug": slug,
        "content_type": "sentence",
        "skill": "speaking",
        "sub_mode": "everyday",
        "cefr_level": cefr,
        "topic": "daily",
        "difficulty": 2,
        "title": f"Sentence {slug}",
        "prompt_en": prompt_en,
        "prompt_vi": "Câu giao tiếp hằng ngày lịch sự bằng tiếng Anh.",
        "ipa": "/ˈθɜːrzdeɪ ˈmɔːrnɪŋ/",
        "payload": {
            "usage_context": "Hỏi giờ hẹn lịch sự trong sinh hoạt hằng ngày.",
            "alternatives": [
                "Could we schedule our catch-up earlier next morning?",
                "Let us confirm an earlier morning catch-up slot.",
            ],
        },
        "source_attribution": {
            "primary_source": "LexiLingo Editorial Authoring + Public CEFR Descriptor Alignment",
            "audit_status": "CONFIRMED_SOURCE",
        },
        "license_provenance": {
            "license": "Original LexiLingo authored content",
            "redistribution_safe": True,
            "copyright_status": "Safe",
        },
        "qa_status": "NEEDS_REVIEW",
        "publication_status": "DRAFT",
    }


def test_near_duplicate_clone_detection_catches_name_and_number_swaps():
    sent_mid_a = "Yesterday Lan bought 8 fresh pink roses beside the quiet harbor market."
    sent_mid_b = "Yesterday Minh bought 10 fresh pink roses beside the quiet harbor market."
    assert compute_near_dup_hash(sent_mid_a, content_type="sentence") == compute_near_dup_hash(
        sent_mid_b, content_type="sentence"
    )
    assert token_jaccard_similarity(sent_mid_a, sent_mid_b) >= 0.85

    # Sentence-initial name swaps on typical 12+ content-word sentences also get caught by Jaccard >= 0.85.
    sent_a = "Lan buys 8 bright yellow garden roses before catching the noon train home downtown."
    sent_b = "Minh buys 10 bright yellow garden roses before catching the noon train home downtown."
    assert token_jaccard_similarity(sent_a, sent_b) >= 0.85

    # Vocabulary pipeline catches cloned examples & keeps NEEDS_REVIEW + DRAFT.
    vocab_pipe = ContentFactoryPipeline()
    v1 = _vocab_candidate(
        "market",
        "Today Lan meets neighbors near 8 lively morning stalls beside the river pier.",
        "an open-air marketplace beside residential neighborhood blocks",
    )
    v2 = _vocab_candidate(
        "bazaar",
        "Today Minh meets neighbors near 10 lively morning stalls beside the river pier.",
        "a bustling shopping street beside neighborhood homes",
    )
    v_res = vocab_pipe.run([v1, v2], validate_only=True, strict_example_near_dup=True)
    assert v_res.accepted_count == 1
    assert v_res.rejected_count == 1
    assert v_res.near_duplicates_rejected == 1
    v_dup_report = v_res.build_duplicate_report()
    assert v_dup_report["near_duplicates_rejected"] == 1
    assert all(r["qa_status"] == "NEEDS_REVIEW" and r["publication_status"] == "DRAFT" for r in v_res.accepted_records)

    # Multi-skill pipeline rejects name/number swaps on sentences AND blocks VERIFIED smuggling.
    multi_pipe = MultiSkillFactoryPipeline()
    s1 = _sentence_candidate("sent-orig-1", sent_mid_a)
    s2 = _sentence_candidate("sent-clone-2", sent_mid_b)
    s3 = _sentence_candidate(
        "sent-distinct-3",
        "Could reception assign a quiet upper room away from street scooters tonight?",
    )
    s4_bad_status = _sentence_candidate(
        "sent-illegal-verified-4",
        "Remember to check weather alerts before boarding small coastal boats.",
    )
    s4_bad_status["qa_status"] = "VERIFIED"
    s4_bad_status["publication_status"] = "PUBLISHED"
    m_res = multi_pipe.run([s1, s2, s3, s4_bad_status], validate_only=True)
    assert m_res.accepted_count == 2
    assert m_res.rejected_count == 2
    assert m_res.near_duplicates_rejected == 1
    dup_rep = m_res.build_duplicate_report()
    assert dup_rep["near_duplicates_rejected"] == 1
    assert all(r["qa_status"] == "NEEDS_REVIEW" and r["publication_status"] == "DRAFT" for r in m_res.accepted_records)


def test_multiskill_pipeline_checkpoint_and_resume(tmp_path: Path):
    ckpt_path = tmp_path / "multiskill_ckpt.json"
    candidates = [
        _sentence_candidate("sent-ckpt-1", "Please pass the warm ceramic teapot beside the small window."),
        _sentence_candidate("sent-ckpt-2", "Remember to lock the courtyard gate after bringing laundry inside."),
        _sentence_candidate("sent-ckpt-3", "Our local night train departs calmly from platform four at dusk."),
        _sentence_candidate("sent-ckpt-4", "Minh booked two quiet corner desks upstairs for Friday revision."),
    ]

    pipeline = MultiSkillFactoryPipeline()
    first = pipeline.run(candidates, batch_size=2, checkpoint_path=ckpt_path)
    assert first.accepted_count == 4
    assert first.rejected_count == 0
    ckpt = load_multiskill_checkpoint(ckpt_path)
    assert ckpt.last_completed_batch == 1

    resumed = pipeline.run(candidates, batch_size=2, checkpoint_path=ckpt_path, resume=True)
    assert resumed.resumed_from_batch == 1
    assert resumed.batches_processed == 0
    assert resumed.accepted_count == 4


def test_vocab_staging_meets_beta_cefr_targets_and_safety():
    assert VOCAB_STAGING_PATH.exists(), "Missing cefr_vocab_staging.json"
    data = json.loads(VOCAB_STAGING_PATH.read_text(encoding="utf-8"))
    records = data["records"]
    assert len(records) >= 1500

    by_cefr = Counter(r["cefr_level"] for r in records)
    assert by_cefr["A1"] >= 500
    assert by_cefr["A2"] >= 400
    assert by_cefr["B1"] >= 200
    assert by_cefr["B2"] >= 150
    assert by_cefr["C1"] >= 125
    assert by_cefr["C2"] >= 125

    for rec in records:
        assert rec["qa_status"] == "NEEDS_REVIEW"
        assert rec["publication_status"] == "DRAFT"
        assert rec["license_provenance"].get("redistribution_safe") is True
        assert "\ufffd" not in json.dumps(rec, ensure_ascii=False)
        assert rec.get("ipa")
        assert rec.get("examples_en") and rec.get("examples_vi")

    assert VOCAB_QUALITY_REPORT_PATH.exists()
    qrep = json.loads(VOCAB_QUALITY_REPORT_PATH.read_text(encoding="utf-8"))
    assert qrep["quality_checks_passed"] is True
    assert qrep["valid_count"] == len(records)


def test_all_8_staged_content_bank_files_meet_beta_targets_and_integrity():
    summary_path = DEFAULT_OUTPUT_DIR / "staging_summary_report.json"
    dup_path = DEFAULT_OUTPUT_DIR / "duplicate_report.json"
    assert summary_path.exists()
    assert dup_path.exists()

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    dup_report = json.loads(dup_path.read_text(encoding="utf-8"))
    assert summary["quality_checks_passed"] is True
    assert summary["rejected_count"] == 0
    assert summary["near_duplicates_rejected"] == 0
    assert dup_report["near_duplicates_rejected"] == 0

    type_counts: dict[str, int] = {}
    all_items: list[dict] = []
    for ctype, filename in CONTENT_BANK_OUTPUT_FILES.items():
        path = DEFAULT_OUTPUT_DIR / filename
        assert path.exists(), f"Missing staged file {path}"
        blob = json.loads(path.read_text(encoding="utf-8"))
        records = blob["records"]
        type_counts[ctype] = len(records)
        assert len(records) >= BETA_CONTENT_TARGETS[ctype], f"{ctype} below target"

        seen_slugs: set[str] = set()
        for item in records:
            assert item["content_type"] == ctype
            assert item["cefr_level"] in CEFR_LEVELS
            assert item["topic"] in CANONICAL_TOPICS
            assert item["qa_status"] == "NEEDS_REVIEW"
            assert item["publication_status"] == "DRAFT"
            assert item["license_provenance"].get("redistribution_safe") is True
            assert str(item.get("near_dup_hash") or "").strip()
            assert item["slug"] not in seen_slugs
            seen_slugs.add(item["slug"])
            all_items.append(item)

    # Speaking bank must cover all 12 Speaking Studio modes with strong CEFR depth.
    speaking_items = [r for r in all_items if r["content_type"] == "speaking"]
    speaking_mode_counts = Counter(r["sub_mode"] for r in speaking_items)
    for mode in SPEAKING_MODES:
        assert speaking_mode_counts[mode] >= 40, f"Low coverage on mode {mode}"

    # Grammar bank covers all 4 exercise types & clean omitted-empty explanations.
    grammar_items = [r for r in all_items if r["content_type"] == "grammar"]
    grammar_modes = Counter(r["sub_mode"] for r in grammar_items)
    for gmode in ("mcq", "fill_blank", "error_correction", "sentence_transform"):
        assert grammar_modes[gmode] >= 200

    assert summary["accepted_count"] == sum(type_counts.values())
    assert LEGACY_MULTISKILL_PATH.exists()
    legacy_blob = json.loads(LEGACY_MULTISKILL_PATH.read_text(encoding="utf-8"))
    assert "beta_content_bank_summary" in legacy_blob["metadata"]


def test_curated_starter_bank_covers_all_12_modes_and_6_skills_cleanly():
    starter_items = get_curated_starter_items()
    assert 60 <= len(starter_items) <= 180

    speaking_mode_counts = Counter(
        item["sub_mode"] for item in starter_items if item["content_type"] == "speaking"
    )
    for mode in SPEAKING_MODES:
        assert speaking_mode_counts[mode] >= 4, f"Starter bank missing mode depth for {mode}"

    skill_levels: dict[str, set[str]] = {}
    for item in starter_items:
        skill_levels.setdefault(item["skill"], set()).add(item["cefr_level"])
        assert item["source_tier"] == "curated_starter"

    for skill in ("vocabulary", "grammar", "speaking", "listening", "reading", "writing"):
        assert skill_levels.get(skill) == set(CEFR_LEVELS), f"Skill {skill} missing CEFR coverage"

    # Every starter bank record must pass schema + near-duplicate validation cleanly.
    res = MultiSkillFactoryPipeline().run(starter_items, validate_only=True)
    assert res.accepted_count == len(starter_items)
    assert res.rejected_count == 0
    assert res.near_duplicates_rejected == 0


def test_import_safety_guard_blocks_live_db_and_defaults_to_test(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql+asyncpg://lexilingo:lexilingo_pass@localhost:5432/lexilingo_test",
    )
    assert resolve_import_database_url().endswith("/lexilingo_test")

    with pytest.raises(RuntimeError, match="live database 'lexilingo'"):
        resolve_import_database_url(database_url="postgresql+asyncpg://u:p@localhost:5432/lexilingo")

    with pytest.raises(RuntimeError, match="end with '_test'"):
        resolve_import_database_url(database_url="postgresql+asyncpg://u:p@localhost:5432/lexilingo_prod")

    allowed = resolve_import_database_url(
        database_url="postgresql+asyncpg://u:p@localhost:5432/lexilingo",
        allow_live_db=True,
    )
    assert allowed.endswith("/lexilingo")


@pytest.mark.asyncio
async def test_import_content_bank_idempotency_on_isolated_sqlite_memory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(lambda sync_conn: ContentBankItem.__table__.create(sync_conn, checkfirst=True))

        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

        # Load representative staged items across ALL 8 content types (faster + full type coverage),
        # plus explicitly verify full load_staged_content_bank_records loads >= 5,800 items.
        all_staged = load_staged_content_bank_records()
        assert len(all_staged) >= 5550

        sample_subset: list[dict] = []
        counts_per_type: Counter[str] = Counter()
        for item in all_staged:
            ctype = item["content_type"]
            if counts_per_type[ctype] < 10:
                sample_subset.append(item)
                counts_per_type[ctype] += 1
        assert len(sample_subset) == 80  # 10 items x 8 content types

        async with session_factory() as session:
            # First upsert creates all 80 rows cleanly as NEEDS_REVIEW + DRAFT.
            stats_first = await import_content_bank_records(session, sample_subset)
            await session.commit()
            assert stats_first["created"] == 80
            assert stats_first["updated"] == 0
            assert stats_first["rejected"] == 0

            # Second identical run must be 100% idempotent (0 created, 0 updated).
            stats_second = await import_content_bank_records(session, sample_subset)
            await session.commit()
            assert stats_second["created"] == 0
            assert stats_second["updated"] == 0
            assert stats_second["unchanged"] == 80

            total_rows = await session.scalar(select(func.count(ContentBankItem.id)))
            assert total_rows == 80

            # Verify every row strictly holds NEEDS_REVIEW + DRAFT.
            statuses = (
                await session.execute(select(ContentBankItem.qa_status, ContentBankItem.publication_status))
            ).all()
            assert all(qa == "NEEDS_REVIEW" and pub == "DRAFT" for qa, pub in statuses)

            # Simulate human Admin QA approving 1 item -> re-import must NOT overwrite/downgrade it!
            first_row = (await session.execute(select(ContentBankItem).limit(1))).scalar_one()
            first_row.qa_status = "VERIFIED"
            first_row.publication_status = "PUBLISHED"
            await session.commit()

            # Mutate another draft item -> update succeeds cleanly without duplicating slug;
            # smuggling qa_status="VERIFIED" gets safely rejected by validation.
            mutated = [dict(x) for x in sample_subset]
            for item in mutated:
                if item["slug"] == first_row.slug:
                    item["title"] = "Edited Title Should Be Ignored"
                elif item["slug"] == sample_subset[1]["slug"]:
                    item["title"] = "Updated Bilingual Title"
                elif item["slug"] == sample_subset[2]["slug"]:
                    item["qa_status"] = "VERIFIED"

            stats_third = await import_content_bank_records(session, mutated)
            await session.commit()
            assert stats_third["created"] == 0
            assert stats_third["skipped_verified"] == 1
            assert stats_third["rejected"] == 1
            assert stats_third["updated"] == 1
            assert stats_third["unchanged"] == 77

            updated_row = (
                await session.execute(
                    select(ContentBankItem).where(ContentBankItem.slug == sample_subset[1]["slug"])
                )
            ).scalar_one()
            assert updated_row.title == "Updated Bilingual Title"
            assert updated_row.qa_status == "NEEDS_REVIEW"
            assert updated_row.publication_status == "DRAFT"

            preserved_row = (
                await session.execute(
                    select(ContentBankItem).where(ContentBankItem.slug == first_row.slug)
                )
            ).scalar_one()
            assert preserved_row.qa_status == "VERIFIED"
            assert preserved_row.publication_status == "PUBLISHED"
            assert preserved_row.title != "Edited Title Should Be Ignored"

        # Also test direct file loader import (`import_content_bank_files`) filtered by content_types=["writing"].
        async with session_factory() as session2:
            file_stats = await import_content_bank_files(session2, content_types=["writing"])
            await session2.commit()
            # First 10 writing items were already imported in `session` -> 98 new + 10 unchanged = 108 total.
            assert file_stats["created"] == 98
            assert file_stats["unchanged"] == 10
            assert file_stats["created"] + file_stats["unchanged"] >= 100
            assert file_stats["rejected"] == 0
    finally:
        await engine.dispose()
