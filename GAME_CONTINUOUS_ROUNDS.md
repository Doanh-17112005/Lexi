# LexiLingo — Continuous Game Rounds, Smart Rotation & Reward Integrity

**Updated:** 2026-11-25  
**Scope:** All 6 Mini-Games (`word_scramble`, `matching`, `spelling_bee`, `hangman`, `fill_blank`, `grammar_quiz`), Persistent Encounter History (`"Từ vựng đã từng chơi"`), Reward Idempotency, and Isolated DB Migration (`f1a2b3c4d5e6`).

---

## 1. Continuous Rounds Architecture (All 6 Games)

Every game endpoint under `backend-service/app/routes/games.py` and its corresponding Flutter screen in `flutter-app/lib/features/games/presentation/screens/` supports seamless continuous rounds without forcing the learner back to the Games Hub:
- **Strict Read-Only GET vs. POST Session Creation:** `GET /api/v1/games/*` returns read-only previews (`read_only=True`, `session_id=None`, `0` DB session writes), while `POST /api/v1/games/*` creates tracked persistent `GameSession` rounds (`GamesRepository` updated accordingly).
- **Expanded Game Question Banks:** `FILL_BLANK_BANK` expanded to **`120` items** (`20` per CEFR level `A1–C2`) and `GRAMMAR_QUIZ_BANK` expanded to **`120` items** (`20` per CEFR level `A1–C2` across `easy`/`medium`/`hard`).

### 1.1 Backend GET Query Contract
All 6 `GET /api/v1/games/*` round generators (`/word-scramble`, `/matching`, `/spelling-bee`, `/hangman`, `/fill-blank`, `/grammar-quiz`) accept:
- `mode`: `Literal["new", "replay", "review"] = "new"`
- `source_session_id`: `Optional[UUID] = None` (required/used to clone an exact round in `replay` or prioritize missed items in `review`)
- `word_ids`: `Optional[str] = None` (comma-separated IDs launched from `GameResultScreen` or `"Từ vựng đã từng chơi"`)
- `topic`: `Optional[str] = None` (canonicalized via `canonical_topic`)
- Game-specific parameters preserved: `level` (`A1`–`C2`), `count`, `variant` (`definition` | `synonym` | `vietnamese` on `/matching`), `difficulty` (`easy` | `medium` | `hard` on `/grammar-quiz`).

### 1.2 Response Pool Metadata
Every `GET /api/v1/games/*` response preserves existing keys and adds optional pool-awareness metadata (`GamePoolMetadata` in `game_entities.dart`):
- `round_mode`: `"new"` | `"replay"` | `"review"`
- `source_session_id`: source session UUID when `replay` or `review` originated from a prior round
- `eligible_pool_count`: total QA-eligible items matching the current CEFR/topic/variant filter
- `unseen_pool_count`: number of eligible items not yet encountered by `current_user`
- `pool_exhausted`: `bool` (`true` when the eligible pool is empty or all unseen items have been exhausted and recently seen items must be reused)
- `pool_notice`: honest Vietnamese/English notice displayed by `GamePoolNoticeBanner` when few unseen words remain, the pool is exhausted, or 100% of items were mastered in the prior round.
- `mix_breakdown`: `{"new": int, "review": int, "mastered": int}` reflecting the round's adaptive **60% new / 30% review / 10% mastered** composition (rendered by `GamePoolNoticeBanner` when `review` or `mastered` items are mixed in).

### 1.3 Flutter In-Flow Navigation (`GameResultScreen`)
`GameResultScreen` (`flutter-app/lib/features/games/presentation/screens/game_result_screen.dart`) uses `UniverseTokens` (`context.universe`) + `LexiIllustratedBanner` in Light & Dark modes and presents **5 direct in-flow actions** via `GameResultScreen.buildGameScreen(...)`:
1. **`"Chơi tiếp — Bộ từ mới"`** (`mode: "new"`): Fetches a fresh round preserving game type, CEFR level, topic, and `difficulty`/`variant`.
2. **`"Chơi lại round này"`** (`mode: "replay"`, `sourceSessionId`, `wordIds`): Replays the exact prior question/word set (with safe local clone fallback if offline) and resets client round state without awarding duplicate XP/Gems.
3. **`"Ôn từ trả lời sai"`** (`mode: "review"`, `sourceSessionId`, `wordIds`): Launches a focused review round on missed items; if the learner achieved 100% mastery (0 mistakes), the UI clearly displays the 100%-mastered message and offers reviewing the encountered words instead.
4. **`"Đổi chế độ"`**: Opens `showGameModeSwitcherSheet(...)` in-flow to switch CEFR level (`A1`–`C2`), grammar difficulty (`easy` / `medium` / `hard`), or matching variant and immediately launch a new round.
5. **`"Thoát về trò chơi"`**: Returns to `GamesHubScreen`.

All 6 screens (`WordScrambleScreen`, `MatchingGameScreen`, `SpellingBeeScreen`, `HangmanScreen`, `FillBlankScreen`, `GrammarQuizScreen`) accept optional named launch parameters (`mode`, `sourceSessionId`, `wordIds`, `level`, `topic`, plus `variant`/`difficulty`) and bypass stale `_resume` cache whenever `mode` is `replay`/`review` or `wordIds` is non-empty.

---

## 2. Smart Persistent Rotation Strategy (`game_rotation_service.py`)

`backend-service/app/services/game_rotation_service.py` enforces deterministic, non-duplicating word and question selection per user:

1. **Strict QA & Publication Gate (`load_eligible_word_pool` & `game_encounter_service.py`):**
   - Delegates `VocabularyItem` checks to `vocabulary_staging_service.is_vocabulary_item_learner_eligible(vocab)` and validates `GameWord` via `is_valid_game_word`.
   - Rejects `DRAFT`, `QUARANTINED`, `CONFLICT`, `BLOCKED`, numeric-only words, UTF-8 mojibake, and crawl/template placeholders (`"seeded from crawled"`, `"#n/a"`, `"tbd"`, `"todo"`).
   - Enforces strict CEFR level filtering (`strict_cefr=True`) and canonical topic matching.
2. **Adaptive 60/30/10 Rotation Priority (`select_words_for_round` & `select_questions_for_round`):**
   - **Adaptive Mix Buckets (`_compute_adaptive_mix_buckets`):** On `mode=new`, allocates approximately **60% unseen (`new`)**, **30% due/missed (`review` — SM-2 `UserVocabulary.next_review_date <= now`, `needs_review=True`, `incorrect_attempts > 0`)**, and **10% mastered (`known`)** items with flexible zero-duplicate backfill across remaining buckets when any bucket is sparse.
   - **Due / Missed (`mode=review`):** Prioritizes missed items from `source_session_id`, explicit `word_ids`, items with `last_result == "incorrect"` / `needs_review == True` / `knowledge_state == "unknown"`, and due SM-2 `UserVocabulary` items (`next_review_date <= now`).
   - **Pool Exhausted Fallback:** Recently seen items are reused only when unseen/older items are insufficient to fill `count`, setting `pool_exhausted = True` and an honest `pool_notice`.
3. **Zero Intra-Round Duplicates:** Candidate pools are deduplicated by normalized word/key before slice selection.

---

## 3. Replay vs. Review & Encounter History (`"Từ vựng đã từng chơi"`)

| Dimension | `mode=new` | `mode=replay` | `mode=review` |
|---|---|---|---|
| **Item Selection** | Unseen first -> oldest seen | Exact clone of `source_session_id` (or explicit `word_ids`) | Missed items from `source_session_id`, `word_ids`, wrong/unknown/SM-2 due |
| **Encounter / Attempt Log** | Recorded in `user_vocabulary_encounters` / `user_question_attempts` | Logged as non-farming attempt; `round_mode="replay"` | Recorded and updates mastery/correct/incorrect counters |
| **XP & Gems** | Eligible (`_compute_fair_game_gems` + XP) | **`xp_awarded = 0`, `gems_awarded = 0`**, `award_status = "replay_no_reward"` | Eligible (`_compute_fair_game_gems` + XP) |

### Persistent Encounter Tables & APIs
- **Vocabulary Games (`word_scramble`, `matching`, `spelling_bee`, `hangman`, `fill_blank`):** Tracked per `(user_id, item_id)` in `user_vocabulary_encounters` (`first_encountered_at`, `last_encountered_at`, `total_encounters`, `correct_attempts`, `incorrect_attempts`, `last_result`, `knowledge_state` in `unknown|learning|known`, `needs_review`), linked optionally to `game_word_id` and `vocabulary_id` **without overwriting** existing SM-2 `user_vocabulary` schedules.
- **Grammar Quiz (`grammar_quiz`):** Non-vocabulary grammar prompts are tracked separately in `user_question_attempts` keyed by `(session_id, question_key)` so grammar items do not pollute vocabulary lists.
- **Endpoints (`backend-service/app/routes/games.py`):**
  - `GET /api/v1/games/vocabulary-history` (`category=all|wrong|unknown|known|needs_review|recent`, `game_type`, `cefr_level`, `topic`, `search`, `sort=recent|most_missed|alpha`, `limit`, `offset`) -> `{items, total, limit, offset, counts_by_category}`
  - `GET /api/v1/games/vocabulary-history/{entry_id}`
  - `PATCH /api/v1/games/vocabulary-history/{entry_id}/state` (`{"knowledge_state": "known" | "unknown" | "learning"}`)
  - `POST /api/v1/games/vocabulary-history/{entry_id}/add-to-review` (creates SM-2 `UserVocabulary` row only if absent; preserves existing `ease_factor`, `interval`, `repetitions`, `next_review_date` when already enrolled)
- **Flutter UI (`PlayedVocabularyScreen` & `PlayedVocabularyDetailSheet`):**
  - Accessible from `GamesHubScreen` and `VocabLibraryPage` (`"Từ vựng đã từng chơi"`).
  - Supports all 9 filter categories (`Tất cả từ đã chơi`, `Từ trả lời sai`, `Từ chưa thuộc`, `Từ đã thuộc`, `Từ cần ôn lại`, `Từ mới gặp gần đây`, `Theo trò chơi`, `Theo cấp độ CEFR`, `Theo chủ đề`), search, sort (`Gần đây` / `Hay sai nhất` / `A-Z`), inline per-card pronunciation button (`played-vocab-speak-btn-*`), IPA phonetic font fallback, responsive 3/2/1-column grids (`1440x900`, `768x1024`, `390x844`), detail sheet with IPA + TTS + attempt stats + SM-2 badge, and multi-select **`"Chơi lại với bộ từ đã chọn"`**.

---

## 4. Reward Idempotency & Concurrency Integrity

Implemented in `POST /api/v1/games/sessions/{session_id}/complete` (`backend-service/app/routes/games.py`):
- **Row-Level Lock:** Acquires `SELECT ... FOR UPDATE` on `GameSession` inside the completion transaction.
- **Idempotency Key (`round_completion_key`):** Partial unique index `uq_game_sessions_user_round_completion_key` on `(user_id, round_completion_key) WHERE round_completion_key IS NOT NULL`. Duplicate or concurrent submissions (`asyncio.gather`) return `award_status = "already_awarded"` (or `409 Conflict` on cross-session key reuse) with **zero duplicate XPTransaction or Gem credit**.
- **Replay Guard:** Any session with `round_mode == "replay"` scores accuracy normally, records non-farming logs, and always returns `xp_awarded = 0`, `gems_awarded = 0`, `award_status = "replay_no_reward"`.
- **Fair Gems Calculation (`_compute_fair_game_gems`):**
  - `accuracy >= 100.0`: `3` gems (`2` for `hangman`)
  - `accuracy >= 80.0`: `2` gems
  - `accuracy >= 60.0`: `1` gem
  - `< 60.0` or `replay`: `0` gems
  - Credited atomically inside the same DB transaction via `WalletCRUD.add_gems(..., commit=False)` alongside `award_xp_transaction(..., commit=False)`.

---

## 5. Database Migration, Runtime Fallback & Rollback Strategy

### 5.1 Additive Linear Migration (`f1a2b3c4d5e6`)
- **File:** [f1a2b3c4d5e6_add_game_encounter_and_round_integrity.py](file:///D:/LexiLingo/LexiLingo/backend-service/alembic/versions/f1a2b3c4d5e6_add_game_encounter_and_round_integrity.py)
- **Revises:** `e9f1c3a7b204` (single linear Alembic head, schema-guarded via SQLAlchemy inspector so both fresh DBs and live clones with pre-existing empty encounter/attempt tables upgrade & downgrade cleanly)
- **Schema Changes:**
  - Adds nullable columns to `game_sessions`: `round_mode`, `source_session_id` (FK -> `game_sessions.id` `ON DELETE SET NULL`), `round_completion_key`, `gems_awarded`, index `idx_game_sessions_source_session`, and partial unique index `uq_game_sessions_user_round_completion_key`.
  - Creates `user_vocabulary_encounters` with `uq_user_vocab_encounters_user_item` and 6 lookup indexes (when absent).
  - Creates `user_question_attempts` with `uq_user_question_attempts_session_key` and 5 lookup indexes (when absent).
- **Live Runtime Compatibility Fallback:** `detect_game_schema_capabilities` + `_create_game_session_safe` + SQLAlchemy savepoint checks keep live `:8000` returning `200 OK` on all 6 game routes even before `f1a2b3c4d5e6` is applied to live `lexilingo`.

### 5.2 Live DB Approval Gate, Backup, Rehearsal & Rollback Procedure
Live PostgreSQL `lexilingo` was **NOT** migrated during development (`alembic = e9f1c3a7b204`, `vocabulary_items = 15`, `game_words = 44`, `users = 34`, `game_sessions = 67`, `user_vocabulary_encounters = 0`, `user_question_attempts = 0`). The complete 8-section runbook and full scratch rehearsal (`lexilingo_rehearsal_test`: binary `pg_dump` `1,280,115` bytes -> restore -> `upgrade head` -> staging x2 -> `downgrade e9f1c3a7b204` -> clean re-upgrade -> scratch drop) are documented in [LIVE_DB_MIGRATION_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/LIVE_DB_MIGRATION_RUNBOOK.md).

---

## 6. Verified Consecutive-Round & Regression Evidence

All verification ran post-final edit against isolated `lexilingo_test` and `lexilingo_rehearsal_test` (with live `lexilingo` untouched):
- **Alembic Rehearsal (`lexilingo_rehearsal_test`):** Live-clone `upgrade head` -> `f1a2b3c4d5e6` (`4` cols + `15` indexes verified, row preservation `15|44|34|67`) -> staging x2 (`0` auto-promoted) -> `downgrade e9f1c3a7b204` -> clean re-upgrade `head` -> `DROP DATABASE` (exit `0`).
- **Backend Full Pytest (`lexilingo_test`):** **`1913 passed, 2 skipped in 230.98s`** (`0` failures; `2` POSIX-only container tests skipped on Windows in `test_entrypoint_bootstrap.py`), including:
  - `tests/test_gameplay_e2e_five_rounds.py` (**`4 passed in 24.09s`**): 5 continuous rounds across all 6 mini-games, 0 duplicates, 0 pre-submit leak, 60/30/10 adaptive mix + sparse backfill, `/vocabulary-history`, `round_completion_key` idempotency (`409` cross-session reuse), `replay_no_reward` (`0` XP/Gems), mid-round recovery, and `0` `game_sessions` created on `GET`.
  - `tests/test_deep_explanations_and_continuous_games.py`, `tests/test_games_routes.py`, `tests/test_grammar_tiers_routes.py`, `tests/test_multiskill_staging.py`, `tests/test_explanation_quality_audit.py`.
- **Flutter Analysis, Full Test Suite & Web Release Build:**
  - `flutter analyze --no-pub lib` -> `No issues found! (ran in 200.4s)`.
  - **`1054/1054 passed`** (`0` failed, `0` skipped), including `test/features/games/gameplay_five_rounds_e2e_test.dart` (`2/2` over 5 continuous in-flow rounds + replay zero-reward + `PlayedVocabularyScreen` sync + Retry recovery), `deep_explanation_continuous_rounds_test.dart`, and `played_vocabulary_screen_test.dart`.
  - `flutter build web --no-pub --release` -> `√ Built build\web` (`155.09 MB`).
- **Live Chrome Read-Only E2E (`:5174` & `:5173`, `a9498626`):** Verified 4 themes × 3 viewports cleanly (`0` console/HTTP/mascot-404 errors, `0` overflows) and re-queried live `lexilingo` confirming `game_sessions=67` unchanged.
