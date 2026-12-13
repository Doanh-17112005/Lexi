# LexiLingo — Live PostgreSQL Migration & Content Bank Publication Runbook

- **Updated:** 2026-11-26 (+07)
- **Live baseline revision (untouched):** `e9f1c3a7b204` (`add user_identities table`)
- **Intermediate revision:** `f1a2b3c4d5e6` (`add game encounter history and round integrity`)
- **Target Alembic head:** `g1b2c3d4e5f6` (`add unified content bank tables`)
- **Migration files:**
  - [f1a2b3c4d5e6_add_game_encounter_and_round_integrity.py](file:///D:/LexiLingo/LexiLingo/backend-service/alembic/versions/f1a2b3c4d5e6_add_game_encounter_and_round_integrity.py)
  - [g1b2c3d4e5f6_add_unified_content_bank.py](file:///D:/LexiLingo/LexiLingo/backend-service/alembic/versions/g1b2c3d4e5f6_add_unified_content_bank.py)
- **Safety rehearsal script:** [verify_db_migration_safety.py](file:///D:/LexiLingo/LexiLingo/backend-service/scripts/verify_db_migration_safety.py)
- **Safety invariant:** Live `lexilingo` remains untouched at `e9f1c3a7b204` until explicit owner approval during a maintenance window. All automated checks run strictly against `lexilingo_test` (with a hard abort if target DB is `lexilingo` or does not end with `_test`).

---

## 1. Preflight Checks (Read-Only)

1. Confirm Docker PostgreSQL container is healthy:
   ```powershell
   docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
   ```
2. Verify Alembic head and migration chain (`D:\LexiLingo\LexiLingo\backend-service`):
   ```powershell
   cd D:\LexiLingo\LexiLingo\backend-service
   .\venv\Scripts\python.exe -m alembic heads
   .\venv\Scripts\python.exe -m alembic history -r e9f1c3a7b204:head
   ```
   Expected head: `g1b2c3d4e5f6 (head)`.
3. Capture read-only baseline counts on live `lexilingo` before touching anything:
   ```powershell
   docker exec lexilingo-postgres psql -U lexilingo -d lexilingo -tAc "SELECT (SELECT version_num FROM alembic_version), (SELECT count(*) FROM users), (SELECT count(*) FROM user_progress), (SELECT count(*) FROM game_sessions), (SELECT count(*) FROM vocabulary_items), (SELECT count(*) FROM game_words);"
   ```

---

## 2. Live Backup (`pg_dump` Binary UTF-8)

> **Windows PowerShell rule:** Never redirect `pg_dump` with `>` (PowerShell emits UTF-16LE with BOM). Always capture raw stdout bytes directly.

```powershell
cd D:\LexiLingo\LexiLingo\backend-service
.\venv\Scripts\python.exe -c "
import pathlib, subprocess
out = pathlib.Path(r'..\.tmp\lexilingo_live_pre_g1b2c3d4e5f6.sql')
out.parent.mkdir(parents=True, exist_ok=True)
res = subprocess.run(['docker', 'exec', 'lexilingo-postgres', 'pg_dump', '-U', 'lexilingo', '-d', 'lexilingo'], capture_output=True, check=True)
out.write_bytes(res.stdout)
print('Backup bytes:', len(res.stdout), 'header:', res.stdout[:32])
"
```

Verify the output file is non-empty and begins with `-- PostgreSQL database dump`.

---

## 3. Isolated Rehearsal Gate (`lexilingo_test`)

Run the automated 7-step safety verifier before executing on live `lexilingo`:

```powershell
cd D:\LexiLingo\LexiLingo\backend-service
.\venv\Scripts\python.exe scripts/verify_db_migration_safety.py
```

The script refuses `lexilingo`, resets `lexilingo_test` to `f1a2b3c4d5e6` with sample `User` / `UserProgress` / `GameSession` / `VocabularyItem` rows, captures `.tmp/lexilingo_test_backup.sql`, upgrades to `g1b2c3d4e5f6`, verifies schema + row preservation + idempotent 2x staging import, downgrades cleanly back to `f1a2b3c4d5e6`, re-upgrades to `head`, and runs a `pg_dump` restore verification on `lexilingo_restore_verify_test`.

---

## 4. Owner-Approved Live Migration (`alembic upgrade head`)

Only after confirming Section 2 backup exists and Section 3 rehearsal passed:

```powershell
cd D:\LexiLingo\LexiLingo\backend-service
# Confirm .env DATABASE_URL targets lexilingo
.\venv\Scripts\python.exe -m alembic current
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe -m alembic current
```

Additive schema applied across `e9f1c3a7b204 -> f1a2b3c4d5e6 -> g1b2c3d4e5f6`:
- `f1a2b3c4d5e6`: `game_sessions` integrity columns + partial unique index `uq_game_sessions_user_round_completion_key`, `user_vocabulary_encounters`, `user_question_attempts`.
- `g1b2c3d4e5f6`: `content_bank_items`, `user_content_encounters`, `content_bank_audit_logs` (with schema/index inspector guards so upgrade & downgrade are idempotent).

---

## 5. Post-Upgrade Verification Queries (Read-Only)

```sql
SELECT version_num FROM alembic_version;

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name IN (
    'content_bank_items',
    'user_content_encounters',
    'content_bank_audit_logs',
    'user_vocabulary_encounters',
    'user_question_attempts'
  )
ORDER BY table_name;

SELECT indexname
FROM pg_indexes
WHERE schemaname = 'public'
  AND tablename IN ('content_bank_items', 'user_content_encounters', 'content_bank_audit_logs')
ORDER BY indexname;

SELECT
  (SELECT count(*) FROM users) AS users,
  (SELECT count(*) FROM user_progress) AS user_progress,
  (SELECT count(*) FROM game_sessions) AS game_sessions,
  (SELECT count(*) FROM vocabulary_items) AS vocabulary_items;
```

Confirm:
- `alembic_version = g1b2c3d4e5f6`
- All 3 Content Bank tables + 21 indexes exist
- All pre-existing `users`, `user_progress`, `game_sessions`, and `vocabulary_items` counts match Section 1 exactly.

---

## 6. Selective Content Bank Import, QA Approval & Honest Coverage Checks

All staged imports enter strictly as `qa_status='NEEDS_REVIEW'` and `publication_status='DRAFT'` — **no item is ever auto-published**.

1. **Dry-run preview before DB insert** (`POST /api/v1/admin/content-bank/bulk-import` with `{"items": [...], "dry_run": true}`):
   - Inspect `valid_count`, `duplicate_count`, `near_duplicate_count` (`compute_near_dup_hash` / Jaccard >= `0.85`), and `error_count` (license provenance, mojibake, placeholder text).
   - Confirm `created_count == 0` and audit entry `import_dry_run` is logged.
2. **Commit staged drafts** (`dry_run: false`):
   - Inserts valid non-duplicate records as `NEEDS_REVIEW` / `DRAFT` idempotently.
3. **Two-step human QA gate** (`POST /api/v1/admin/content-bank/items/{item_id}/review`):
   - Step A (`{"action": "approve", "review_notes": "..."}`): verifies complete, redistribution-safe provenance and promotes `qa_status` to `VERIFIED` (remains `DRAFT`).
   - Step B (`{"action": "publish", "review_notes": "..."}`): promotes `VERIFIED` item to `PUBLISHED` (`published_learner_accessible`). Unverified items return `HTTP 400`.
4. **Honest coverage verification** (`GET /api/v1/admin/content-bank/coverage`):
   - Confirm `staged_draft`, `verified`, and `published_learner_accessible` remain strictly separated across the `A1–C2 × 9 content_types` matrix.

---

## 7. Rollback Commands

### Option A — Alembic Downgrade

To roll back only `g1b2c3d4e5f6` back to `f1a2b3c4d5e6`:

```powershell
cd D:\LexiLingo\LexiLingo\backend-service
.\venv\Scripts\python.exe -m alembic downgrade f1a2b3c4d5e6
.\venv\Scripts\python.exe -m alembic current
```

To roll all the way back to the pre-sprint live revision `e9f1c3a7b204`:

```powershell
cd D:\LexiLingo\LexiLingo\backend-service
.\venv\Scripts\python.exe -m alembic downgrade e9f1c3a7b204
.\venv\Scripts\python.exe -m alembic current
```

### Option B — Full `pg_dump` Backup Restore

```powershell
# Stop backend processes before restoring
docker exec lexilingo-postgres psql -U lexilingo -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS lexilingo;"
docker exec lexilingo-postgres psql -U lexilingo -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE lexilingo OWNER lexilingo;"
# Pipe raw UTF-8 SQL dump back via Python subprocess (avoid PowerShell '<' encoding issues)
cd D:\LexiLingo\LexiLingo\backend-service
.\venv\Scripts\python.exe -c "
import pathlib, subprocess
sql = pathlib.Path(r'..\.tmp\lexilingo_live_pre_g1b2c3d4e5f6.sql').read_bytes()
subprocess.run(['docker', 'exec', '-i', 'lexilingo-postgres', 'psql', '-U', 'lexilingo', '-d', 'lexilingo', '-v', 'ON_ERROR_STOP=1'], input=sql, check=True)
"
```

---

## 8. Observed Isolated Rehearsal Results (`lexilingo_test`, 2026-11-26)

Executed via [verify_db_migration_safety.py](file:///D:/LexiLingo/LexiLingo/backend-service/scripts/verify_db_migration_safety.py):

| Step | Action / Check | Observed Result |
| :--- | :--- | :--- |
| Safety Guard | `--db-name lexilingo` | `SAFETY ABORT` (`exit 1`) |
| 1. Baseline | Reset `lexilingo_test`, upgrade to `f1a2b3c4d5e6`, seed baseline user/progress/game/vocab | `users=1, user_progress=1, game_sessions=1, vocabulary_items=1, users_total_xp=350` |
| 2. Backup | `pg_dump` to `.tmp/lexilingo_test_backup.sql` | `179,911` bytes, valid PostgreSQL dump header |
| 3. Upgrade | `alembic upgrade head` | Reached `g1b2c3d4e5f6` |
| 4. Verify | Check tables, FKs, indexes, baseline rows | `3` tables, `3` FKs, `21` indexes; baseline counts `1/1/1/1` (`xp=350`) 100% preserved |
| 5. Idempotent Import | Insert 10 staged records twice | Run 1 `created=10`; Run 2 `created=0` (`total=10`) |
| 6. Rollback | `alembic downgrade f1a2b3c4d5e6` | Reverted cleanly; 3 tables dropped; baseline counts `1/1/1/1` (`xp=350`) preserved |
| 7. Re-upgrade & Restore | Re-upgrade `lexilingo_test` -> `g1b2c3d4e5f6` + restore `.tmp/lexilingo_test_backup.sql` into `lexilingo_restore_verify_test` + upgrade to `head` | Restored at `f1a2b3c4d5e6` with `1/1/1/1` counts; upgraded to `g1b2c3d4e5f6`; scratch restore DB dropped |
| Live DB Check | Read-only `alembic_version` check on `lexilingo` | Untouched at `e9f1c3a7b204` |
