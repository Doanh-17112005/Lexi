"""Isolated SQLite in-memory tests for Admin Content Bank lifecycle & QA gates."""

from __future__ import annotations

import json
import uuid
from collections.abc import AsyncGenerator
from pathlib import Path
from types import SimpleNamespace

import pytest
import pytest_asyncio
from fastapi import FastAPI
from fastapi.routing import APIRoute
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.core.dependencies import get_current_admin, get_current_user
from app.models.content_bank import ContentBankAuditLog, ContentBankItem
from app.routes import admin_content_bank
from app.services.unified_content_service import (
    BETA_CONTENT_TARGETS,
    CONTENT_TYPES,
    LONG_TERM_CEFR_TARGETS,
)
from app.services.vocabulary_staging_service import CEFR_LEVELS

# Keep tests isolated from global PostgreSQL conftest fixtures by overriding
# db fixtures cleanly inside this module with sqlite+aiosqlite:///:memory:.


def _make_test_app() -> FastAPI:
    test_app = FastAPI()
    test_app.include_router(admin_content_bank.router, prefix="/api/v1")
    return test_app


@pytest_asyncio.fixture
async def sqlite_session_factory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        yield engine, session_factory
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def admin_client(sqlite_session_factory) -> AsyncGenerator[tuple[AsyncClient, async_sessionmaker[AsyncSession], uuid.UUID], None]:
    _engine, session_factory = sqlite_session_factory
    admin_id = uuid.uuid4()
    fake_admin = SimpleNamespace(
        id=admin_id,
        email="admin@lexilingo.local",
        username="admin_qa",
        is_active=True,
        role_level=2,
        role_slug="super_admin",
    )

    test_app = _make_test_app()

    async def _override_db():
        async with session_factory() as session:
            yield session

    async def _override_admin():
        return fake_admin

    test_app.dependency_overrides[get_db] = _override_db
    test_app.dependency_overrides[get_current_admin] = _override_admin
    test_app.dependency_overrides[get_current_user] = _override_admin

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        yield client, session_factory, admin_id


def _sample_item(
    *,
    slug: str | None = None,
    content_type: str = "grammar",
    skill: str | None = "grammar",
    cefr_level: str = "B1",
    topic: str = "daily",
    title: str = "First Conditional Practice",
    prompt_en: str = "If it rains tomorrow, we will stay inside and read.",
    prompt_vi: str = "Nếu trời mưa ngày mai, chúng ta sẽ ở trong nhà đọc sách.",
    valid_provenance: bool = True,
) -> dict:
    data: dict = {
        "content_type": content_type,
        "skill": skill,
        "cefr_level": cefr_level,
        "topic": topic,
        "difficulty": 2,
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "payload": {
            "options": ["will stay", "stayed", "staying", "stay"],
            "correct_answer": "will stay",
            "explanation_vi": "Câu điều kiện loại 1 dùng 'will + V-inf' ở mệnh đề chính.",
        },
        "source_attribution": (
            {"primary_source": "CEFR Can-Do Descriptors + LexiLingo Authoring"}
            if valid_provenance
            else {}
        ),
        "license_provenance": (
            {"license": "LexiLingo Original Content", "redistribution_safe": True}
            if valid_provenance
            else {}
        ),
    }
    if slug is not None:
        data["slug"] = slug
    return data


def _collect_route_deps(route: APIRoute) -> set:
    deps = set()
    pending = list(route.dependant.dependencies)
    while pending:
        dep = pending.pop()
        if dep.call is not None:
            deps.add(dep.call)
        pending.extend(dep.dependencies)
    return deps


@pytest.mark.asyncio
async def test_routes_enforce_admin_auth(sqlite_session_factory):
    for route in admin_content_bank.router.routes:
        if isinstance(route, APIRoute):
            assert get_current_admin in _collect_route_deps(route), (
                f"{route.path} must depend on get_current_admin"
            )

    _engine, session_factory = sqlite_session_factory
    learner = SimpleNamespace(
        id=uuid.uuid4(),
        email="learner@lexilingo.local",
        username="learner",
        is_active=True,
        role_level=0,
        role_slug="user",
    )

    test_app = _make_test_app()

    async def _override_db():
        async with session_factory() as session:
            yield session

    async def _override_learner():
        return learner

    test_app.dependency_overrides[get_db] = _override_db
    test_app.dependency_overrides[get_current_user] = _override_learner

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        res_items = await client.get("/api/v1/admin/content-bank/items")
        res_cov = await client.get("/api/v1/admin/content-bank/coverage")
        assert res_items.status_code == 403
        assert res_cov.status_code == 403


@pytest.mark.asyncio
async def test_crud_preview_and_strict_qa_publish_gate(admin_client):
    client, session_factory, admin_id = admin_client

    # Unsafe license must be rejected cleanly
    bad_license = _sample_item(slug="bad-license-1")
    bad_license["license_provenance"] = {
        "license": "Commercial textbook scan",
        "redistribution_safe": False,
        "copyright_status": "all rights reserved",
    }
    res_bad = await client.post("/api/v1/admin/content-bank/items", json=bad_license)
    assert res_bad.status_code == 422

    # Create draft without provenance -> stays NEEDS_REVIEW / DRAFT
    draft_no_prov = _sample_item(slug="draft-no-prov-1", valid_provenance=False)
    res_create = await client.post("/api/v1/admin/content-bank/items", json=draft_no_prov)
    assert res_create.status_code == 201
    created = res_create.json()
    item_id = created["id"]
    assert created["qa_status"] == "NEEDS_REVIEW"
    assert created["publication_status"] == "DRAFT"

    # Strict Gate 1: Publish while NEEDS_REVIEW must return HTTP 400
    res_pub_early = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "publish", "review_notes": "Attempt premature publish"},
    )
    assert res_pub_early.status_code == 400
    assert "VERIFIED" in res_pub_early.json()["detail"]

    # Strict Gate 2: Approve while provenance is incomplete must return HTTP 400
    res_approve_incomplete = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "approve"},
    )
    assert res_approve_incomplete.status_code == 400
    assert "provenance" in res_approve_incomplete.json()["detail"].lower()

    # Edit item to add valid provenance and improved prompt
    res_edit = await client.put(
        f"/api/v1/admin/content-bank/items/{item_id}",
        json={
            "title": "First Conditional Practice (Updated)",
            "source_attribution": {"primary_source": "Oxford CEFR Descriptors + LexiLingo"},
            "license_provenance": {"license": "CC-BY-4.0 / LexiLingo Original", "redistribution_safe": True},
        },
    )
    assert res_edit.status_code == 200
    assert res_edit.json()["title"] == "First Conditional Practice (Updated)"

    # Preview before publish
    res_preview_draft = await client.get(f"/api/v1/admin/content-bank/items/{item_id}/preview")
    assert res_preview_draft.status_code == 200
    preview_draft = res_preview_draft.json()
    assert preview_draft["learner_visible"] is False
    assert preview_draft["provenance"]["provenance_complete"] is True
    assert preview_draft["learner_card"]["correct_answer"] == "will stay"

    # Two-step QA: Approve -> VERIFIED / DRAFT
    res_approve = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "approve", "review_notes": "Verified bilingual notes"},
    )
    assert res_approve.status_code == 200
    approved = res_approve.json()
    assert approved["qa_status"] == "VERIFIED"
    assert approved["publication_status"] == "DRAFT"
    assert approved["reviewer_id"] == str(admin_id)

    # Publish -> VERIFIED / PUBLISHED
    res_publish = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "publish", "review_notes": "Ready for B1 learners"},
    )
    assert res_publish.status_code == 200
    published = res_publish.json()
    assert published["qa_status"] == "VERIFIED"
    assert published["publication_status"] == "PUBLISHED"
    assert published["published_at"] is not None

    # Preview after publish
    res_preview_live = await client.get(f"/api/v1/admin/content-bank/items/{item_id}/preview")
    assert res_preview_live.status_code == 200
    assert res_preview_live.json()["learner_visible"] is True

    # Filter list by published status & search
    res_list = await client.get(
        "/api/v1/admin/content-bank/items",
        params={"search": "Conditional", "cefr_level": "B1", "publication_status": "PUBLISHED"},
    )
    assert res_list.status_code == 200
    assert res_list.json()["total"] == 1

    # Unpublish -> VERIFIED / DRAFT
    res_unpub = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "unpublish", "review_notes": "Temporarily pulled"},
    )
    assert res_unpub.status_code == 200
    assert res_unpub.json()["qa_status"] == "VERIFIED"
    assert res_unpub.json()["publication_status"] == "DRAFT"

    # Reject -> REJECTED / DRAFT
    res_reject = await client.post(
        f"/api/v1/admin/content-bank/items/{item_id}/review",
        json={"action": "reject", "review_notes": "Needs native audio"},
    )
    assert res_reject.status_code == 200
    assert res_reject.json()["qa_status"] == "REJECTED"
    assert res_reject.json()["publication_status"] == "DRAFT"

    # Audit history recorded all transitions
    res_audit = await client.get("/api/v1/admin/content-bank/audit-history", params={"limit": 20})
    assert res_audit.status_code == 200
    actions = [entry["action"] for entry in res_audit.json()["items"]]
    for expected_action in ("create", "update", "approve", "publish", "unpublish", "reject"):
        assert expected_action in actions


@pytest.mark.asyncio
async def test_bulk_import_dry_run_dedup_near_dup_and_idempotency(admin_client):
    client, session_factory, _admin_id = admin_client

    # Seed one item first so bulk import checks DB duplicates and near-duplicates too
    existing_payload = _sample_item(
        slug="sent-a2-market-base",
        content_type="sentence",
        skill="vocabulary",
        cefr_level="A2",
        title="Market Apples Sentence",
        prompt_en="Yesterday Anna bought 3 fresh apples at the morning market.",
    )
    res_seed = await client.post("/api/v1/admin/content-bank/items", json=existing_payload)
    assert res_seed.status_code == 201

    batch = [
        # 0: valid unique speaking item
        _sample_item(
            slug="spk-b1-interview-intro",
            content_type="speaking",
            skill="speaking",
            cefr_level="B1",
            title="Job Interview Self Intro",
            prompt_en="Tell me clearly about a challenging software engineering project you completed with your team last quarter.",
        ),
        # 1: exact slug duplicate against DB
        _sample_item(
            slug="sent-a2-market-base",
            content_type="sentence",
            skill="vocabulary",
            cefr_level="A2",
            title="Duplicate Slug Item",
            prompt_en="Completely different unique sentence about trains in Hanoi.",
        ),
        # 2: near-duplicate against DB (mid-sentence proper name & digit swapped -> identical near_dup_hash)
        _sample_item(
            slug="sent-a2-market-clone",
            content_type="sentence",
            skill="vocabulary",
            cefr_level="A2",
            title="Market Apples Clone",
            prompt_en="Yesterday Minh bought 5 fresh apples at the morning market.",
        ),
        # 3: near-duplicate via token Jaccard >= 0.85 against item #0 in same batch
        _sample_item(
            slug="spk-b1-interview-intro-clone",
            content_type="speaking",
            skill="speaking",
            cefr_level="B1",
            title="Job Interview Intro Variant",
            prompt_en="Tell me clearly about a challenging software engineering project you finished with your team last quarter.",
        ),
        # 4: missing provenance error
        _sample_item(
            slug="writ-b2-missing-prov",
            content_type="writing",
            skill="writing",
            cefr_level="B2",
            title="Opinion Essay Prompt",
            prompt_en="Discuss whether remote study helps university students manage time better.",
            valid_provenance=False,
        ),
    ]

    # Dry-run MUST NOT insert any ContentBankItem rows, but logs import_dry_run
    res_dry = await client.post(
        "/api/v1/admin/content-bank/bulk-import",
        json={"items": batch, "dry_run": True},
    )
    assert res_dry.status_code == 200
    dry_data = res_dry.json()
    assert dry_data["dry_run"] is True
    assert dry_data["valid_count"] == 1
    assert dry_data["created_count"] == 0
    assert dry_data["duplicate_count"] == 1
    assert dry_data["near_duplicate_count"] == 2
    assert dry_data["error_count"] == 1

    async with session_factory() as session:
        count_after_dry = len((await session.execute(select(ContentBankItem))).scalars().all())
        assert count_after_dry == 1  # only the seeded item
        dry_logs = (
            await session.execute(
                select(ContentBankAuditLog).where(ContentBankAuditLog.action == "import_dry_run")
            )
        ).scalars().all()
        assert len(dry_logs) == 1

    # Commit run (dry_run=False) inserts only the 1 valid item as NEEDS_REVIEW / DRAFT
    res_commit = await client.post(
        "/api/v1/admin/content-bank/bulk-import",
        json={"items": batch, "dry_run": False},
    )
    assert res_commit.status_code == 200
    commit_data = res_commit.json()
    assert commit_data["dry_run"] is False
    assert commit_data["valid_count"] == 1
    assert commit_data["created_count"] == 1

    # Second commit run is idempotent -> 0 new rows created
    res_second = await client.post(
        "/api/v1/admin/content-bank/bulk-import",
        json={"items": batch, "dry_run": False},
    )
    assert res_second.status_code == 200
    assert res_second.json()["created_count"] == 0
    assert res_second.json()["duplicate_count"] >= 2

    async with session_factory() as session:
        items = (await session.execute(select(ContentBankItem))).scalars().all()
        assert len(items) == 2
        for it in items:
            assert it.qa_status == "NEEDS_REVIEW"
            assert it.publication_status == "DRAFT"

    # Multipart JSON upload dry-run check
    upload_bytes = json.dumps([
        _sample_item(
            slug="read-c1-corpus-1",
            content_type="reading",
            skill="reading",
            cefr_level="C1",
            title="Corpus Linguistics",
            prompt_en="Modern corpus linguistics grounds usage notes in observed speaker frequency.",
        )
    ]).encode("utf-8")
    res_upload = await client.post(
        "/api/v1/admin/content-bank/bulk-import",
        files={"file": ("batch.json", upload_bytes, "application/json")},
        data={"dry_run": "true"},
    )
    assert res_upload.status_code == 200
    assert res_upload.json()["valid_count"] == 1
    assert res_upload.json()["created_count"] == 0


@pytest.mark.asyncio
async def test_duplicates_and_honest_coverage_matrix(admin_client, tmp_path: Path, monkeypatch):
    client, _session_factory, _admin_id = admin_client

    # Isolate staging directory to a controlled temp directory so test counts are exact
    fake_data_dir = tmp_path / "data"
    fake_cb_dir = fake_data_dir / "content_bank"
    fake_cb_dir.mkdir(parents=True)
    dup_report = fake_cb_dir / "duplicate_report.json"
    dup_report.write_text(
        json.dumps({"near_duplicates": [{"slug_a": "a1", "slug_b": "a2", "similarity": 0.91}]}),
        encoding="utf-8",
    )
    (fake_cb_dir / "speaking_staging.json").write_text(
        json.dumps(
            {
                "records": [
                    _sample_item(
                        slug="staged-spk-a1-1",
                        content_type="speaking",
                        skill="speaking",
                        cefr_level="A1",
                        title="Staged Speaking A1",
                        prompt_en="Introduce your hometown and favorite morning food in three sentences.",
                    )
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(admin_content_bank, "_DATA_DIR", fake_data_dir)
    monkeypatch.setattr(admin_content_bank, "_CONTENT_BANK_DATA_DIR", fake_cb_dir)
    monkeypatch.setattr(admin_content_bank, "_DUPLICATE_REPORT_PATH", dup_report)

    # Create two DB items with identical near_dup_hash to trigger DB collision detection
    r1 = await client.post(
        "/api/v1/admin/content-bank/items",
        json=_sample_item(
            slug="dup-vocab-1",
            content_type="vocabulary",
            skill="vocabulary",
            cefr_level="A1",
            title="Morning Walk 1",
            prompt_en="Every morning Lan walks 15 minutes to the library near campus.",
        ),
    )
    r2 = await client.post(
        "/api/v1/admin/content-bank/items",
        json=_sample_item(
            slug="dup-vocab-2",
            content_type="vocabulary",
            skill="vocabulary",
            cefr_level="A1",
            title="Morning Walk 2",
            prompt_en="Every morning Minh walks 20 minutes to the library near campus.",
        ),
    )
    assert r1.status_code == 201 and r2.status_code == 201
    item1_id = r1.json()["id"]

    res_dup = await client.get("/api/v1/admin/content-bank/duplicates")
    assert res_dup.status_code == 200
    dup_data = res_dup.json()
    assert dup_data["total_db_collisions"] == 1
    assert dup_data["total_report_entries"] == 1
    assert dup_data["report_file_present"] is True

    # Coverage BEFORE approval/publish: staged_draft=2 (DB), verified=0, published_learner_accessible=0!
    cov_before = (await client.get("/api/v1/admin/content-bank/coverage")).json()
    assert cov_before["db_content_bank_migrated"] is True
    assert set(cov_before["cefr_levels"]) == set(CEFR_LEVELS)
    assert set(cov_before["content_types"]) == set(CONTENT_TYPES)

    a1_vocab_before = cov_before["matrix"]["A1"]["vocabulary"]
    assert a1_vocab_before["staged_draft"] == 2
    assert a1_vocab_before["verified"] == 0
    assert a1_vocab_before["published_learner_accessible"] == 0

    # Disk staging speaking item shows in staged_draft ONLY, NEVER published_learner_accessible
    a1_spk_before = cov_before["matrix"]["A1"]["speaking"]
    assert a1_spk_before["staged_draft"] == 1
    assert a1_spk_before["published_learner_accessible"] == 0
    assert cov_before["totals_by_content_type"]["vocabulary"]["beta_target"] == BETA_CONTENT_TARGETS["vocabulary"]
    assert (
        cov_before["totals_by_content_type"]["vocabulary"]["long_term_target"]
        == sum(LONG_TERM_CEFR_TARGETS[lvl]["vocabulary"] for lvl in CEFR_LEVELS)
    )

    # Approve item 1 (still DRAFT) -> verified=1, published_learner_accessible STILL 0
    assert (
        await client.post(f"/api/v1/admin/content-bank/items/{item1_id}/review", json={"action": "approve"})
    ).status_code == 200
    cov_approved = (await client.get("/api/v1/admin/content-bank/coverage")).json()
    assert cov_approved["matrix"]["A1"]["vocabulary"]["verified"] == 1
    assert cov_approved["matrix"]["A1"]["vocabulary"]["published_learner_accessible"] == 0

    # Publish item 1 -> published_learner_accessible becomes 1
    assert (
        await client.post(f"/api/v1/admin/content-bank/items/{item1_id}/review", json={"action": "publish"})
    ).status_code == 200
    cov_published = (await client.get("/api/v1/admin/content-bank/coverage")).json()
    a1_vocab_pub = cov_published["matrix"]["A1"]["vocabulary"]
    assert a1_vocab_pub["verified"] == 1
    assert a1_vocab_pub["published_learner_accessible"] == 1
    assert a1_vocab_pub["staged_draft"] == 1  # item 2 remains DRAFT
    assert a1_vocab_pub["beta_gap"] == max(0, a1_vocab_pub["beta_target"] - 1)


@pytest.mark.asyncio
async def test_unmigrated_db_does_not_crash_500(sqlite_session_factory, tmp_path: Path, monkeypatch):
    engine, session_factory = sqlite_session_factory
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS content_bank_audit_logs"))
        await conn.execute(text("DROP TABLE IF EXISTS user_content_encounters"))
        await conn.execute(text("DROP TABLE IF EXISTS content_bank_items"))

    # Empty data dir so test doesn't depend on repo files
    monkeypatch.setattr(admin_content_bank, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(admin_content_bank, "_CONTENT_BANK_DATA_DIR", tmp_path / "content_bank")
    monkeypatch.setattr(admin_content_bank, "_DUPLICATE_REPORT_PATH", tmp_path / "content_bank" / "duplicate_report.json")

    test_app = _make_test_app()
    fake_admin = SimpleNamespace(id=uuid.uuid4(), role_level=2, is_active=True)

    async def _override_db():
        async with session_factory() as session:
            yield session

    test_app.dependency_overrides[get_db] = _override_db
    test_app.dependency_overrides[get_current_admin] = lambda: fake_admin

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        res_cov = await client.get("/api/v1/admin/content-bank/coverage")
        assert res_cov.status_code == 200
        cov = res_cov.json()
        assert cov["db_content_bank_migrated"] is False
        assert cov["totals"]["published_learner_accessible"] == 0

        res_items = await client.get("/api/v1/admin/content-bank/items")
        assert res_items.status_code == 200
        assert res_items.json()["db_content_bank_migrated"] is False
        assert res_items.json()["items"] == []

        res_audit = await client.get("/api/v1/admin/content-bank/audit-history")
        assert res_audit.status_code == 200
        assert res_audit.json()["db_content_bank_migrated"] is False

        res_dup = await client.get("/api/v1/admin/content-bank/duplicates")
        assert res_dup.status_code == 200
        assert res_dup.json()["db_content_bank_migrated"] is False
