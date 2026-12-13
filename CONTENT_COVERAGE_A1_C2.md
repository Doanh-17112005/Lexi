# LEXILINGO — CONTENT COVERAGE & QUALITY GATE (A1–C2)

**Audit Date:** 2026-11-24  
**Scope:** Read-only PostgreSQL (`lexilingo`) + Live Learner API (`http://127.0.0.1:8000/api/v1`) parity audit & CEFR Content Quality Gate specification.  
**Safety Compliance:** Read-only audit — zero rows seeded, promoted, modified, or deleted in live `lexilingo`.

---

## 1. Live Database vs Learner Web UI Parity (`lexilingo`)

| Metric | PostgreSQL Live (`lexilingo`) | Learner Web / API Accessible | Notes |
|---|---:|---:|---|
| Courses (`courses`) | **6** | **6** | 1 published course per CEFR level `A1`–`C2` (`is_published=true`) |
| Units (`units`) | **6** | **6** | 1 unit per course (`total_lessons = 1` per course) |
| Lessons (`lessons`) | **6** | **6** | Legacy published (`content.metadata` absent -> classified `PUBLISHED`) |
| Lesson Exercises (`lessons.content.exercises`) | **12** | **12** | 6 `multiple_choice` + 6 `fill_blank`, `0` missing explanation |
| Standalone Skill Exercises (`Speaking` / `Listening` / `Reading` / `Writing`) inside `lessons.content` | **0** | **0** | Speaking/Listening/Reading/Writing live mainly in Placement Test & Practice modules |
| Grammar Rules (`grammar_items`) | **0** | **0** | Staged seed exists in `grammar_course_data.py` (pending editorial review) |
| Question Bank (`question_bank`) | **0** | **0** | Staged 36-item tier bank pending editorial review |
| Vocabulary Items (`vocabulary_items`) | **15** | **14** | 14 legacy `PUBLISHED` (`tags = null`); `1` `QUARANTINED` (`ephemeralcefe`, `BLOCKED`, A1) hidden from `/vocabulary/items` & `/word-of-day` |

---

## 2. CEFR Breakdown by Level (Read-Only Inventory)

| CEFR Level | Courses (DB / Pub) | Units | Lessons (DB / Pub / Draft) | Grammar Rules (`grammar_items`) | Lesson Exercises | Vocab Total | Vocab `PUBLISHED` | Vocab `DRAFT` / `NEEDS_REVIEW` | Vocab `VERIFIED` | Vocab `QUARANTINED` / `BLOCKED` | Missing Fields (IPA / VI / Examples / Static `audio_url`) | Ready for Real Study? |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **A1** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 3 | 2 | 0 | 0 | 1 (`ephemeralcefe`) | `1/1/1` (from `ephemeralcefe`), `audio_url`: 3/3 (TTS runtime fallback) | **Partial (Too Thin)** — 1 lesson + 2 words not enough for sustained A1 track |
| **A2** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 2 | 2 | 0 | 0 | 0 | `0 / 0 / 0`, `audio_url`: 2/2 (runtime TTS) | **Partial (Too Thin)** — needs full unit progression & A2 grammar/vocab |
| **B1** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 2 | 2 | 0 | 0 | 0 | `0 / 0 / 0`, `audio_url`: 2/2 (runtime TTS) | **Partial (Too Thin)** — lacks B1 grammar units, dialogues & reading tasks |
| **B2** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 2 | 2 | 0 | 0 | 0 | `0 / 0 / 0`, `audio_url`: 2/2 (runtime TTS) | **Partial (Too Thin)** — lacks B2 conditionals/passives lessons & vocabulary depth |
| **C1** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 4 | 4 | 0 | 0 | 0 | `0 / 0 / 0`, `audio_url`: 4/4 (runtime TTS) | **Partial (Too Thin)** — lacks academic reading/writing & C1 grammar items |
| **C2** | 1 / 1 | 1 | 1 / 1 / 0 | 0 | 2 (`1 MC, 1 FB`) | 2 | 2 | 0 | 0 | 0 | `0 / 0 / 0`, `audio_url`: 2/2 (runtime TTS) | **Partial (Too Thin)** — lacks advanced mastery corpus & C2 grammar items |
| **Total** | **6 / 6** | **6** | **6 / 6 / 0** | **0** | **12** | **15** | **14** | **0** | **0** | **1 (`BLOCKED`)** | `1 / 1 / 1` (quarantined row), `15/15` use runtime TTS | **Not Sufficient for Public Launch** (Private Beta OK only with curated expansion) |

### Key Distinction: DB Existence vs Learner UI Accessibility
- `ephemeralcefe` (A1, `BLOCKED`) exists in `vocabulary_items` (`15` DB rows), but `GET /api/v1/vocabulary/items` returns **`14`** rows (`ephemeralcefe` is filtered by `content_publication_policy.py` and rejected from `/vocabulary/items/{id}`, `/word-of-day`, `/collection`, `/collection/bulk`).
- Audio URLs (`audio_url`) are null on all 15 `vocabulary_items`, so Web pronunciation relies cleanly on AI Service TTS (`/api/v1/tts/synthesize`) with browser `speechSynthesis` fallback (`web_tts_helper`).

---

## 3. Content Quality Gate Rules

### A. Vocabulary QA Gate (`VocabularyItem`)
Every candidate item must pass before promotion from `NEEDS_REVIEW` (`DRAFT`) to `VERIFIED` (`PUBLISHED`):
1. **Word / lemma** & **CEFR level** (`A1`–`C2` matching sense-level CEFR, not headword blanket).
2. **Part of speech** (`noun`, `verb`, `adjective`, `adverb`, etc.) aligned with the definition and example.
3. **IPA transcription** (`pronunciation`), checked against Cambridge / Oxford Learner's Dictionaries.
4. **English definition** (`definition`) clear, level-appropriate, and free of circular definitions.
5. **Vietnamese translation** (`translation.vi`) accurate to the target sense.
6. **Natural English example + Vietnamese example translation** matching the target sense and CEFR complexity.
7. **Source attribution & license compliance**: record `source_reference` (no unverified AI-only claims; no copyrighted textbook scraping; cite dictionary sense check / CEFR descriptor).
8. **Publication state (`content_publication_policy.py`)**:
   - `AI_GENERATED + NEEDS_REVIEW` -> **`DRAFT`** (hidden from Learner endpoints).
   - `CONFLICT` / `BLOCKED` -> **`QUARANTINED`** (hidden from Learners AND blocked from Admin `VERIFIED` promotion until resolved).
   - `VERIFIED` (+ valid `source_reference`) or untouched legacy pre-QA rows -> **`PUBLISHED`**.

### B. Grammar QA Gate (`GrammarItem` + Grammar `Lesson` + `QuestionItem`)
1. Accurate grammar rule & level-appropriate CEFR scope.
2. Clear Vietnamese explanation (`explanation_vi`) with correct UTF-8 diacritics (zero mojibake).
3. Explicit **correct vs incorrect examples** illustrating common learner mistakes.
4. Unambiguous exercises (`multiple_choice`, `fill_blank`, etc.) with either a single unique correct answer (strict prompt constraints like tense/verb cues) or explicit accepted answer variants (`accepted_answers`).
5. Per-question post-answer explanation (`explanation`) returned only after submission (`POST /attempts/{id}/answer`).
6. Credible reference verification (British Council LearnEnglish, Cambridge Grammar / English Profile, Oxford Learner's Grammar, CEFR Companion Volume) prior to changing `NEEDS_REVIEW` -> `VERIFIED`.

---

## 4. Prioritized Missing Content Backlog

| Priority | Gap | Current Staging / Source Availability | Recommended Authoritative Sources | Action Required Before Publish |
|---|---|---|---|---|
| **P0** | Grammar rules & multi-lesson progression (`0` `grammar_items`, only `1` lesson/course live) | `seed_grammar_courses.py`: 12 grammar items, +6 units, +12 lessons, +36 question-bank items (`100% AI_GENERATED + NEEDS_REVIEW`) | British Council LearnEnglish Grammar, Cambridge English Grammar in Use / English Profile, CEFR Companion | Approve staged `--target local --apply` (stays `DRAFT`/hidden until human editor adds `source_reference` and promotes to `VERIFIED`) |
| **P0** | Core CEFR Vocabulary depth (`14` published words live across A1–C2) | `seed_cefr_vocabulary.py --only-confirmed-source`: **88** Oxford/Cambridge sense-confirmed items (`82` new + `6` overlaps) still `NEEDS_REVIEW`; `66 CONFLICT` + `26 BLOCKED` quarantined | Oxford 3000/5000 PDF, Oxford Learner's Dictionaries, Cambridge Dictionary, English Vocabulary Profile (EVP) | Review & approve `--only-confirmed-source` import; resolve `6` live overlap words so `happy`/`family` remain `PUBLISHED`; resolve or drop `66 CONFLICT` + `26 BLOCKED` |
| **P1** | Clean/remove non-curriculum test artifact `ephemeralcefe` | `ephemeralcefe` already quarantined (`BLOCKED`) in live DB | Manual DB/Admin cleanup (only with approval) | Delete or archive `ephemeralcefe` via Admin UI during maintenance window |
| **P1** | In-lesson **Listening, Speaking, Reading, Writing** exercises (`0` inside `lessons.content`) | Placement Test + separate Voice/Books modules exist, but unit lessons only have `MC`/`FB` | CEFR A1–C2 Can-Do descriptors, British Council Skills | Author at least 1 Listening + 1 Reading/Speaking/Writing task per Unit across A1–B2 for Private Beta expansion |
| **P2** | Static pronunciation `audio_url` assets on `VocabularyItem` | Runtime TTS (`:8001/api/v1/tts/synthesize` + browser `speechSynthesis` fallback) active | Recorded or licensed TTS audio pipeline (e.g. Piper/Cloud TTS CDN cache) | Pre-generate/cache verified word audio URLs to reduce runtime AI Service TTS load |
