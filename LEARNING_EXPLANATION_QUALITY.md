# LexiLingo — Deep Explanation Architecture & Pedagogical Quality

**Updated:** 2026-11-25  
**Scope:** Backend Deep Explanation Engine (`game_explanation_service.py`, `game_scoring_service.py`), Zero Pre-Submit Leak Policy (`routes/games.py`), and Flutter Post-Submit Explanation UX (`game_answer_explanation.dart`, `deep_explanation_sheet.dart`, `vietnamese_explanation_helper.dart`).

---

## 1. Zero Pre-Submit Answer & Explanation Leak Policy

Learners must never see the correct answer or explanation before submitting their attempt:
- **Pre-Submit GET Stripping (`backend-service/app/routes/games.py`):**
  - `GET /api/v1/games/fill-blank` and `GET /api/v1/games/grammar-quiz` **omit** `correct_answer`, `explanation`, `explanation_detail`, and `grammar_tip` from returned question payloads.
  - `GET /api/v1/games/sessions/{session_id}` strips `correct_answer`, `explanation`, `explanation_detail`, and `grammar_tip` from all unanswered items while `session.status != "completed"`.
- **Flutter Defensive Handling:** `FillBlankQuestion`, `GrammarQuizQuestion`, and all 6 game screens treat pre-submit `correctAnswer` as safely optional/empty and only render explanation cards after calling `POST /api/v1/games/sessions/{session_id}/answers/{item_id}` (or using completed session review data).
- **Verified Legacy Alignment:** Updated the 4 legacy assertions in `backend-service/tests/test_games_routes.py` (`TestFillBlank`, `TestGrammarQuiz`) to assert **zero** pre-submit leakage on GET and verify answers/explanations strictly via `POST /games/sessions/{id}/answers/{item_id}`.

---

## 2. 9-Point CEFR-Adaptive Deep Vietnamese Explanation Architecture

`backend-service/app/services/game_explanation_service.py` (`build_choice_explanation`, `build_vocabulary_explanation`, `build_matching_explanation`, `build_lesson_exercise_explanation`) and `backend-service/app/routes/learning.py` (`POST /learning/attempts/{id}/answer` returning additive `explanation_detail`) generate a CEFR-adaptive (`foundational` A1–A2, `intermediate` B1–B2, `advanced` C1–C2) backward-compatible explanation object returned only post-submit.

### 2.1 Legacy Compatibility Keys (Preserved)
- `summary`
- `rule`
- `example`
- `option_explanations`

### 2.2 Rich 12+ Pedagogical Vietnamese-First Sections
| # | API Field | Pedagogical Purpose |
|---|---|---|
| 1 | `correct_answer` | Exact canonical correct answer |
| 2 | `complete_sentence` | Full sentence with the blank filled / target word in context |
| 3 | `vietnamese_translation` | Natural Vietnamese meaning of the sentence or word |
| 4 | `grammar_rule` | Concise Vietnamese grammar or lexical usage rule |
| 5 | `step_by_step` (`list[str]`) | Numbered Vietnamese reasoning steps (`Bước 1`, `Bước 2`, ...) |
| 6 | `why_correct` | Clear Vietnamese justification of why the answer fits the context |
| 7 | `option_analysis` (`dict[str, str]`) | Distractor-by-distractor breakdown explaining why wrong choices fail |
| 8 | `additional_examples` (`list[{en, vi}]`) | Contextual bilingual EN/VI usage examples (zero mechanical boilerplate) |
| 9 | `common_mistakes` (`list[str]`) | Frequent Vietnamese learner pitfalls for the rule or spelling |
| 10 | `related_patterns` (`list[str]`) | Related grammar structures, synonyms, or collocations |
| 11 | `memory_tip` | Quick Vietnamese mnemonic / retention cue adapted to CEFR level |
| 12 | `ipa`, `part_of_speech`, `cefr_level`, `explanation_depth` | Word pronunciation, word class, and CEFR depth (`foundational` \| `intermediate` \| `advanced`) |
| 13 | `cefr_note` & `review_recommendation` | CEFR level context (`A1`–`C2` via `CEFR_NOTES`) & next review guidance |

Additional metadata fields included in the same payload:
- `accepted_answers` (`list[str]`): Normalized valid alternatives for multi-answer evaluation.
- `source_type`: `"verified_authored"` or `"ai_generated"`.

---

## 3. Authored vs. AI Provenance Transparency Badge

Every explanation explicitly declares `source_type` (`"verified_authored"` vs `"ai_generated"`):
- Rendered in `GameAnswerExplanationCard` (`game_answer_explanation.dart`) and `DeepExplanationSheet` (`deep_explanation_sheet.dart`) via `VietnameseExplanationHelper.sourceBadgeLabel(...)`.
- **`verified_authored`:** Displayed with `Icons.verified_outlined` and `UniverseTokens` teal accent (`u.tealText` / `u.surface`), indicating reviewed curated explanations.
- **`ai_generated`:** Displayed with `Icons.auto_awesome_rounded` and `UniverseTokens` amber accent (`u.amberText` / `u.amberContainer`), transparently signaling AI-generated explanations without misrepresenting them as human-verified.

---

## 4. Multi-Valid Answer Normalization & Matching

`backend-service/app/services/game_scoring_service.py` provides:
- `normalize_game_answer(value)`: Case-folds, trims leading/trailing whitespace, collapses internal spaces, and normalizes punctuation/contraction spacing.
- `accepted_answers_for_item(item)`: Combines the primary `answer` with `accepted_answers`, `explanation.accepted_answers`, and contraction aliases (`_CONTRACTION_ALIASES` in `game_explanation_service.py`, e.g., `"haven't seen"` <-> `"have not seen"`, `"hasn't gone"` <-> `"has not gone"`, `"can't"` <-> `"cannot"` / `"can not"`).
- `is_answer_correct(submitted, item)`: Evaluates normalized equality against `[answer] + accepted_answers`.
- **Verified Example:** Submitting `"  HAS NOT GONE  "` against expected `"hasn't gone"` is graded correct in `test_deep_explanations_and_continuous_games.py`.

---

## 5. Flutter Post-Submit Learning UX (`game_answer_explanation.dart`)

Designed with `UniverseTokens` (`context.universe`) for Light & Dark modes:
1. **Immediate Feedback Header:** Correct/Incorrect status (`Semantics(liveRegion: true)`), provenance badge, concise Vietnamese summary, user's selected answer (when incorrect), canonical `correct_answer`, and `complete_sentence` + `vietnamese_translation`.
2. **Progressive Disclosure Triggers:**
   - **`"Giải thích kỹ hơn"`:** Expands the 12-section deep pedagogical breakdown inline, with an `"Mở rộng"` (`Full view`) trigger opening `DeepExplanationSheet`.
   - **`"Xem thêm ví dụ"`:** Expands bilingual EN/VI `additional_examples`.
3. **Active Study Actions:**
   - **`"Lưu vào sổ tay"`:** Persists the item to `MistakeNotebookRepository` cleanly without crashing offline.
   - **`"Ôn lại câu này"`:** Flags the question/word for focused review.
4. **Zero Auto-Next & Course/News Coverage:** All 6 game screens, `QuizWidget`, `LessonContentWidget`, `premium_exercise_widgets._ExplanationCard`, `LearningSessionScreen` (manual Back / Review toggle / Next), and `NewsQuizScreen` render `GameAnswerExplanationCard` with explicit user-controlled navigation and **zero auto-advance**.
5. **Zero-Boilerplate Sentence Translations (`GAME_SENTENCE_VI_EXPANSION`):** Every expanded Fill-Blank (`120` items) and Grammar Quiz (`120` items) prompt is paired with natural Vietnamese translation via `_SENTENCE_VI_MAP` + `GAME_SENTENCE_VI_EXPANSION` (`app/data/game_bank_expansions.py`), preventing template boilerplate (`"Câu hoàn chỉnh..."` / placeholder strings).

---

## 6. Verification Evidence

- **Backend (`tests/test_explanation_quality_audit.py`, `tests/test_deep_explanations_and_continuous_games.py`, `tests/test_games_routes.py`, `tests/test_learning_routes.py` inside full `1913 passed, 2 skipped` suite):**
  - Verified 0 pre-submit leak on `GET /fill-blank`, `GET /grammar-quiz`, and `GET /sessions/{id}` (`in_progress`) while `POST /fill-blank` / `POST /grammar-quiz` create persisted sessions and `GET` returns `read_only=True, session_id=None`.
  - Verified zero mechanical boilerplate, full 12+ pedagogical explanation keys post-submit, `memory_tip`, `ipa`, `part_of_speech`, `explanation_depth` (`foundational` A1 vs `advanced` C2), non-boilerplate `additional_examples`, `POST /learning/attempts/{id}/answer` `explanation_detail`, and multi-valid normalized answer matching.
- **Flutter (`test/features/games/deep_explanation_continuous_rounds_test.dart`, `test/features/games/gameplay_five_rounds_e2e_test.dart`, `test/features/learning/presentation/lesson_deep_explanation_test.dart` inside full `1054/1054` suite):**
  - `flutter analyze --no-pub lib`: `0` issues.
  - Verified expandable pedagogical sections (`Mẹo ghi nhớ`, `IPA`, `Từ loại`, `Phân tích các lựa chọn`), `DeepExplanationSheet` modal, 5 continuous rounds without pre-submit leak or auto-next, and zero `RenderFlex` overflow across `1440x900`, `768x1024`, and `390x844` (Light & Dark).
- **Chrome E2E (`a9498626`, read-only):** Grammar Quiz post-submit `"Giải thích kỹ hơn"` expands `"Phân tích chuyên sâu"` + `"Mẹo ghi nhớ"`, zero auto-next, `0` console/network errors; full 4-theme × 3-viewport release bundle verification passed (`0` console/HTTP errors).
