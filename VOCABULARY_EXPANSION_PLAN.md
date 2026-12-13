# LexiLingo — Vocabulary Expansion Plan & Editorial QA Pipeline

**Updated:** 2026-11-26  
**Project Goal Scale:** `7,000` Verified CEFR Vocabulary Entries (`TARGET_VERIFIED_VOCABULARY_COUNT = 7000`: `A1: 500, A2: 750, B1: 1,000, B2: 1,250, C1: 1,500, C2: 2,000` — explicitly labeled as project target)  
**Current Live `lexilingo` DB State:** Untouched (`15 vocabulary_items`: `14` learner-published, `1 QUARANTINED`/`BLOCKED` `ephemeralcefe`; `44 game_words`; `0 VERIFIED` CEFR seed items live).

---

## 1. Audited Baseline vs. Curated Staging Catalog

### 1.1 Historical Audit Baseline (`docs/VOCABULARY_FINAL_AUDIT.md`, `CEFR_VOCABULARY`)
Cross-check of the original `180` seeded CEFR items (`app/core/cefr_vocabulary_data.py`, `30` per level `A1`–`C2`) against Oxford 3000/5000 PDFs and Oxford sense pages recorded:
- **88 `CONFIRMED_SOURCE`** (evidence supports target sense & CEFR level)
- **66 `CONFLICT`** (Oxford vs. Cambridge/EVP level discrepancy across senses)
- **26 `BLOCKED`** (2 `C1` + 24 `C2` lacking direct CEFR sense confirmation)
- **QA & Publication State:** `180/180 AI_GENERATED + NEEDS_REVIEW`, **`0 VERIFIED`** (`source_reference=None`).

### 1.2 New Curated Staging Catalog (`backend-service/app/data/cefr_vocab_staging.json`, `cefr_vocab_quality_report.json` & Content Factory)
Built, triaged, enriched, and validated across **all six CEFR levels (A1–C2)** (`vocab_expansion_batches.py` + `vocab_expansion_batch2.py` + `vocab_expansion_a1_a2_factory.py` + `build_vocab_staging.py` + `content_factory_service.py` + `run_content_factory.py`):
- Reconciled all **`66` historical `CONFLICT` entries** via explicit Oxford vs. Cambridge CEFR sense-scope adjudication (`CONFLICT_RECONCILIATION` -> `0 CONFLICT`).
- Quarantined all **`26` unverified `BLOCKED` entries** into `quarantined_blocked` and replaced them with `26` attested C1/C2 headwords (`VERIFIED_REPLACEMENTS_26` -> `0 BLOCKED`).
- Expanded active staging with `+180` (`BATCH_EXPANSION_180`), `+120` (`BATCH_EXPANSION_120_V2`, `+20`/level A1–C2), and **`+200` priority A1/A2 factory batch** (`BATCH_A1_A2_PRIORITY_200`: `+100` A1 + `+100` A2), processed cleanly through the 10-stage Content Factory pipeline (`SOURCE` -> `LICENSE_CHECK` -> `NORMALIZE` -> `DEDUPLICATE` -> `CEFR_CLASSIFICATION` -> `ENRICH` -> `VALIDATE` -> `STAGING` -> `HUMAN_REVIEW` -> `PUBLISH`).
- **Total Validated Staging Records:** **`920`** (`0` rejected, `0` duplicates, `0` UTF-8 mojibake) + **`26` quarantined legacy `BLOCKED` items**
- **Default Governance State:** **`920/920` `qa_status=NEEDS_REVIEW`, `publication_status=DRAFT`** (`0` auto-promoted; `AI_GENERATED` status blocked by `is_vocabulary_item_learner_eligible` + `409 Conflict` publish gate unless explicitly confirmed)

| CEFR Level | Staged | `CONFIRMED_SOURCE` | `CONFLICT` | `BLOCKED` | `NEEDS_REVIEW` / `DRAFT` | Project Target |
|---|---:|---:|---:|---:|---:|---:|
| **A1** | 240 | 240 | 0 | 0 | 240 | 500 |
| **A2** | 230 | 230 | 0 | 0 | 230 | 750 |
| **B1** | 125 | 125 | 0 | 0 | 125 | 1,000 |
| **B2** | 110 | 110 | 0 | 0 | 110 | 1,250 |
| **C1** | 110 | 110 | 0 | 0 | 110 | 1,500 |
| **C2** | 105 | 105 | 0 | 0 | 105 | 2,000 |
| **Total** | **920** | **920** | **0** | **0** | **920** | **7,000** |

**Audit Breakdown:** **`920 CONFIRMED_SOURCE`**, **`0 CONFLICT`**, **`0 BLOCKED`** (`26` quarantined legacy `BLOCKED` items excluded from active staging).

**Distribution by Canonical Topic (multi-topic tags included):**
- `daily`: **409**
- `general`: **338**
- `business`: **292**
- `science`: **193**
- `technology`: **102**
- `travel`: **101**

---

## 2. Rich 18-Field Lexical Schema & Provenance Licensing

### 2.1 Required Lexical Fields (`vocabulary_staging_service.py`)
Every staging and Admin-created record is validated against all `18` `REQUIRED_LEXICAL_FIELDS`:
1. `word` (valid headword regex, no numeric/garbage tokens)
2. `lemma`
3. `inflections`
4. `part_of_speech` (`noun`, `verb`, `adjective`, `adverb`, `pronoun`, `preposition`, `conjunction`, `interjection`, `phrase`)
5. `cefr_level` (`A1`–`C2`)
6. `ipa`
7. `definition` (rejects placeholders like `"seeded from crawled"`, `"#n/a"`, `"tbd"`, `"todo"`, and circular definitions)
8. `vietnamese_meaning`
9. `senses` (structured `sense_id`, `cefr_level`, `definition`, `vietnamese_meaning`, `register`)
10. `examples_en`
11. `examples_vi`
12. `collocations`
13. `common_mistakes` (Vietnamese learner mistake, correction, `explanation_vi`)
14. `topic_tags`
15. `source_attribution` (`primary_source`, `audit_status`, `editorial_note`)
16. `license_provenance` (`license`, `redistribution_safe`, `copyright_status`)
17. `qa_status` (defaults to `NEEDS_REVIEW`)
18. `publication_status` (defaults to `DRAFT`)

**Zero Split-Head Schema Storage:** Rich lexical profiles live cleanly inside `VocabularyItem.translation` + `tags` (`PortableJSON`) via `vietnamese_meaning` and `lexical_profile` property accessors in `backend-service/app/models/vocabulary.py`, preserving full compatibility with live `:8000` PostgreSQL (`e9f1c3a7b204`) and keeping `f1a2b3c4d5e6` as the single linear Alembic head.

### 2.2 Source Licenses & Copyright Compliance
- **Original Authored Content:** All definitions, EN/VI example sentences, collocations, and Vietnamese-learner mistake notes in `cefr_vocab_staging.json` are original LexiLingo authored content (`redistribution_safe: true`).
- **CEFR Alignment Provenance:** Headword CEFR levels are cross-referenced against public CEFR-J / Oxford 3000 / Cambridge EVP descriptors **without copying copyrighted dictionary definitions or example corpora**.

---

## 3. Staging Pipeline Toward the 7,000-Word Project Goal

- **Validator & Importer CLI:** `backend-service/scripts/build_vocab_staging.py`
  - Deduplicates by `(word.casefold(), part_of_speech)`.
  - Detects UTF-8 mojibake (`_MOJIBAKE_MARKERS`), placeholders, missing IPA/examples/Vietnamese meaning, and unattributed entries.
  - Supports `--validate-only`, `--quality-report <path>` (`app/data/cefr_vocab_quality_report.json`), `--target test --dry-run` (rollback verified on `lexilingo_test`), `--target test --apply` (`920` rows applied cleanly and idempotently on `lexilingo_test`), and resumable batch execution via `scripts.run_content_factory` (`--batch-size`, `--checkpoint`, `--resume`) across A1–C2 toward the `7,000` project goal.
- **Learner & Game Isolation (`is_vocabulary_item_learner_eligible`):**
  - Enforced across `app/routes/vocabulary.py` (`get_word_of_day`, `get_vocabulary_item`, `add_to_collection`), `app/crud/vocabulary.py`, and `app/services/game_rotation_service.py` / `game_encounter_service.py`.
  - Automatically hides any `DRAFT`, `QUARANTINED`, `NEEDS_REVIEW`, `AI_GENERATED`, `CONFLICT`, `BLOCKED`, mojibake, or malformed entry from learner catalogs and mini-games.

---

## 4. React Admin Editorial QA Workflow & Publish Gate

Implemented in `backend-service/app/routes/vocabulary.py`, `admin-service/src/lib/adminApi.ts`, and `admin-service/src/pages/VocabularyPage.tsx`:

### 4.1 Admin Vocabulary QA Endpoints
- `GET /api/v1/vocabulary/admin/staging-summary` (progress toward `7,000` verified project goal, `cefr_targets`, `cefr_progress`, `by_verification_status`, CEFR/QA/audit breakdowns)
- `GET /api/v1/vocabulary/admin/staging-catalog` (inspect curated staging JSON catalog)
- `GET /api/v1/vocabulary/admin/items` (filter by `qa_status`, `publication_status`, `audit_status`, `incomplete_only`)
- `POST /api/v1/vocabulary/admin/items` (creates strictly as `NEEDS_REVIEW` + `DRAFT`, never auto-publishes)
- `PUT /api/v1/vocabulary/admin/{vocab_id}`
- `POST /api/v1/vocabulary/admin/{vocab_id}/qa-review`:
  - **`approve`**: Runs `check_publish_gate`; returns **`409 Conflict`** if entry is malformed, `AI_GENERATED` without `confirm_ai_review=true`, missing `source_attribution`/`license_provenance`, flagged `BLOCKED`, or has an unresolved `CONFLICT`. Promotes to `VERIFIED` + `PUBLISHED` only when all blockers are cleared, and invalidates public Redis caches.
  - **`request_changes`**: Moves back to `DRAFT` / `NEEDS_REVIEW` with reviewer notes.
  - **`quarantine`**: Marks `QUARANTINED` / `BLOCKED` and removes from learner visibility (`404` on `/vocabulary/items/{id}`).
- `DELETE /api/v1/vocabulary/admin/{vocab_id}`

### 4.2 Admin Web UI (`VocabularyPage.tsx`)
- Staging summary cards tracking dynamic verified progress toward `7,000` (`target_verified_count`) and per-CEFR pills (`A1: 240/500`, `A2: 230/750` .. `C2: 105/2,000`).
- DB vs. Staging Catalog view switcher.
- Filter controls (`qa_status`, `publication_status`, `audit_status`, `incomplete_only`) and warning badges on `CONFLICT`, `BLOCKED`, and incomplete rows.
- Full Lexical Detail & QA Review modal exposing `lemma`, `inflections`, `senses`, EN/VI examples, `collocations`, `common_mistakes`, `source_attribution`, `license_provenance`, and explicit `Approve` / `Request Changes` / `Quarantine` actions.

---

## 5. Live DB Approval Gate & Verified QA Counts

- **Staging Validation & Quality Report (`python -m scripts.build_vocab_staging --build-catalog --validate-only --quality-report app/data/cefr_vocab_quality_report.json`):** `total_raw=920, valid_count=920, rejected_count=0`, `quarantined_blocked_count=26`, `CONFIRMED_SOURCE=920, CONFLICT=0, BLOCKED=0`, `target_verified_count=7000`.
- **Content Factory Pipeline (`python -m scripts.run_content_factory --batch-size 100`):** `10` batches processed, `accepted_count=920, rejected_count=0`; `--resume` verified `resumed_from_batch=9, batches_processed=0, accepted_count=920`.
- **Multi-Skill CEFR Staging (`python -m scripts.build_multiskill_staging` -> `app/data/cefr_multiskill_staging.json`):** `120` curated exercises (`24` each for `grammar`, `listening`, `reading`, `writing`, `speaking` × `4` items/cell across `A1–C2`, all `NEEDS_REVIEW`/`DRAFT`).
- **Isolated Test Apply (`--target test --apply` on `lexilingo_test`):** Run 1 `created=920, total_rows_after_flush=921` -> Run 2 `created=0, updated=0, unchanged=920` (idempotent).
- **Backend Full Pytest Suite (`lexilingo_test`):** **`1926 passed, 2 skipped`** (`0` failures — includes `test_content_factory_pipeline.py`, `test_six_skill_learning_system.py`, `test_vocabulary_crud_quality.py`, `test_deep_explanations_and_continuous_games.py`, `test_vocabulary_routes.py`, `test_cefr_vocabulary_seed.py`, `test_vocabulary_catalog_policy.py`, `test_content_publication_gate.py`, `test_multiskill_staging.py`).
- **Admin Service Verification:** `pnpm test -- --run` -> **`13 test files / 68 tests passed`**; `pnpm run build:check` -> exit `0` (`2.40s`); `pnpm audit --prod --json` -> **`0` vulnerabilities** (`150` prod deps).
- **Admin Live Chrome Verification (`http://127.0.0.1:5173/admin/vocabulary`, read-only `a9498626`):** Summary rendered `14 / 15` Published (`Mục tiêu: 7,000 (0.2%)`), **`920 hợp lệ`** (`920 Confirmed • 0 Conflict • 0 Blocked`), CEFR pills `A1: 240/500`, `A2: 230/750`, `B1: 125/1,000`, `B2: 110/1,250`, `C1: 110/1,500`, `C2: 105/2,000` (`0` console/network errors).
- **Pending Live DB Approval:** Live `lexilingo` remains untouched (`15 vocabulary_items`, `0` staged/seeded rows inserted). Follow [LIVE_DB_MIGRATION_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/LIVE_DB_MIGRATION_RUNBOOK.md) during an approved maintenance window.
