# LexiLingo — UI/UX Redesign Progress

**Concept:** *"LexiLingo — Your English Universe"*  
**Scope Completed:** Original Design System (`UniverseTokens`) + Reusable Universe & 14-Scene Illustrated Component Libraries + Lexi Hub + Lexi Galaxy + Full Learner Discovery, Gamification, Account, Auth, Assessment & AI Surfaces + Multi-Viewport Widget Verification

---

## Before vs. After Summary

### Before
- **Desktop (`1440x900`):** Stretched single-column vertical layout across the viewport, uneven 4+2 Quick Actions grid leaving 2 blank slots, and low above-the-fold hierarchy.
- **Tablet (`768x1024`):** Single-column layout with 4+2 Quick Actions gap.
- **Mobile (`390x844`):** Generic pastel/neon bordered boxes and bright cyan gradients causing contrast issues in Dark Mode (`DailyReviewCard` / `WordOfDayCard`).

### After ("LexiLingo — Your English Universe")
- **Desktop (`1440x900`):** Extended left `NavigationRail` + `1220px` Observatory Command Center featuring Top Telemetry Header (`XP`, `Gems`, `Streak`, Light/Dark theme switch, Notifications bell) and a 2-column Bento layout (`7:4`) with Deep Navy Active Course Hero, Today's Plan, symmetric 6-tile Quick Modules Dock + tool chips on the left, and Orbit Weekly Telemetry + Daily Goal Ring, custom-painted Lexi Starlight Companion preview, Daily Review, and Word of the Day flush-aligned on the right.
- **Tablet (`768x1024`):** Clean single-row header, full-width Observatory Hero, paired 2-column Bento row (`Orbit Telemetry` | `Lexi Companion`), balanced `3x2` Quick Modules grid, and adaptive stacked decks.
- **Mobile (`390x844`):** Compact wrapping header telemetry pills, Deep Navy Hero launchpad, vertical Observatory flow, balanced `3x2` Quick Modules grid, and zero horizontal clipping.
- **Light & Dark Modes:** Seamless toggle via header switch (`Daylight Observatory` `#F4F7FB` / `#0E1A33` hero vs. `Deep Space Observatory` `#080F1E` / `#101A2F` surfaces) with WCAG AA text and CTA contrast across all cards including `DailyReviewCard` and `WordOfDayCard`.

---

## Verification Evidence

1. **Static Analysis (`flutter analyze`):** `0` issues across all 13 modified/created targets (`universe_theme.dart`, `app_theme.dart`, `core/widgets/universe/*`, `home_page.dart`, `main_screen.dart`, `level_and_daily_goal_row.dart`, `featured_courses_section.dart`, `enrolled_courses_section.dart`, `today_plan_data.dart`, `lexi_hub/*`, `daily_review_card.dart`, `word_of_day_card.dart`, and `lexi_hub_dashboard_test.dart`).
2. **Widget & Layout Tests (`flutter test`):**
   - `test/features/home/presentation/pages/lexi_hub_dashboard_test.dart` + `test/features/home/today_plan_models_test.dart`: **10/10 tests passed** (covering Light/Dark `UniverseTokens`, `OrbitStatPill`, `CosmicProgressRing`, `LexiCompanionPreviewCard`, `1440x900` 2-col Bento, `768x1024` paired Bento, `390x844` mobile vertical flow + `/lexi` navigation, and `0` `RenderFlex` overflows).
   - `test/features/auth/guest_trial_flow_test.dart`: **3/3 tests passed** (no auth regression).
3. **Live Chrome E2E (`http://127.0.0.1:5174/`):**
   - Verified `1440x900`, `768x1024`, `390x844`, Light Mode, Dark Mode toggle, real Backend data (`E2E Audit`, `0 XP`, `97` gems, `1`-day streak, `A1 - English Foundations`, `collaborate` B2 Word of the Day), interactive `Ask Lexi` navigation (`200 OK` on `/api/v1/lexi/...`), `0` console errors, `0` failed HTTP requests (`50/50` requests succeeded), and `0` `RenderFlex` overflows.

---

## Next Planned Iterations (Subsequent Scope)
- **Phase 2 — Lexi Galaxy (`Courses` / `Roadmap`): DONE**
  - Replaced single-card-per-row vertical course clutter with an interactive 6-world CEFR constellation (`A1 Launch Station` .. `C2 Infinity Horizon`), original `CustomPainter` vector planets + reduced-motion support, connected orbital paths, and an expandable World & Learning Path Inspector wired to live `CourseProvider` & `LearningProvider` data plus gamification telemetry (`XP`, `Gems`, `Streak`, `Achievements`) and `Galaxy | List` switcher.
  - Verified with `flutter analyze` (`0` issues), `flutter test -j 1` (**18/18 passed** across `lexi_galaxy_test.dart`, `lexi_hub_dashboard_test.dart`, `today_plan_models_test.dart`, and `guest_trial_flow_test.dart`), and live Chrome E2E (`1440x900`, `768x1024`, `390x844`, Light & Dark modes, world switching with preserved `A1 · 100%` badge, `Galaxy <-> List` toggle, `0` failed HTTP requests, and `0` RenderFlex overflows).
- **Phase 3 — Lexi Illustrated Learning Universe (14 Scenes + Full Screen Rollout): DONE (Widget, Static & Live Chrome E2E Verified)**
  - **Core Illustrated System & Shared Primitives (`lib/core/widgets/illustrated/`, `empty_state_widget.dart`, `skeleton_loading.dart`):**
    - Created `LexiIllustrationSceneType` (14 original scenes: `grammarCefr`, `vocabTopic`, `vocabCefr`, `speaking`, `listening`, `flashcardsReview`, `booksLibrary`, `gamesPractice`, `lexiAi`, `dailyPlanReview`, `writingPractice`, `rewardsMomentum`, `placementOrbit`, `emptyOrbit`), `LexiIllustrationCue`, `LexiSceneColorSpec`, `LexiLearningIllustration`, `LexiIllustratedCard`, and responsive `LexiIllustratedBanner`, exported via `lexi_illustrated_widgets.dart`.
    - Aligned `EmptyStateWidget` (with `emptyOrbit`/scene-matched `LexiLearningIllustration` and `UniverseTokens` styling) and `ShimmerContainer`/`Skeleton*` primitives to Light & Dark `UniverseTokens`.
  - **Lexi Hub Showcase (`lib/features/home/presentation/widgets/lexi_hub/lexi_hub_illustrated_showcase.dart`, `lexi_hub_body.dart`):**
    - Added 9 responsive `LexiIllustratedCard` destinations (3-col Desktop `>=960`, 2-col Tablet `600..959`, 1-col Mobile `<600`) wired to live `HomeProvider`/`LevelProvider`/`ProficiencyProvider` state and real learner routes.
  - **Discovery, Practice, Games & Reading (`vocab_library_page.dart`, `practice_lab_page.dart`, `games_hub_screen.dart`, `book_library_screen.dart`):**
    - Upgraded `VocabLibraryPage` with 3/2/1-col discovery cards (`vocabTopic`, `vocabCefr`, `flashcardsReview`), topic/CEFR sheets, and Quiz/Flashcard review launch.
    - Upgraded `PracticeLabPage` (`placementOrbit`, `writingPractice`, 3/2/1-col skill cards), `GamesHubScreen` (`grammarCefr`, `gamesPractice`), and `BookLibraryScreen` (`booksLibrary`, `emptyOrbit` reset card, plus `BookCard` saved-carousel height fix).
  - **Gamification, Progress & Account (`my_progress_screen.dart`, `profile_page.dart`, `achievements_screen.dart`, `leaderboard_screen.dart`, `shop_screen.dart`, `paywall_screen.dart`):**
    - Added `LexiIllustratedBanner` headers (`rewardsMomentum`, `dailyPlanReview`, `vocabCefr`, `gamesPractice`, `lexiAi`) grounded in live provider state without faking XP, Gems, streaks, or Beta payment status.
  - **AI, Entry, Assessment & Mistake Touchpoints (`lexi_chat_page.dart`, `story_selection_page.dart`, `mistake_notebook_page.dart`, `placement_test_page.dart`, `login_page.dart`, `register_page.dart`, `guest_trial_shell_page.dart`):**
    - Upgraded welcome/discovery/recovery/intro headers with `LexiIllustratedBanner`, `LexiIllustratedCard`, and `LexiLearningIllustration` (including `>=960px` two-pane `LoginPage`/`RegisterPage` layouts) while preserving Firebase/Google OAuth, guest SHA-256 grading, 6-skill placement logic, and mistake review loops.
  - **Phase 3 Verification Evidence (Post-Final Edit):**
    - **Static Analysis (`flutter analyze --no-pub` across 27 items):** `No issues found! (ran in 72.9s)`
    - **Whitespace Check (`git diff --check`):** exit `0` (clean)
    - **Sequential Widget & Regression Suites (`flutter test --no-pub -j 1`, 14 suites — 67/67 passed):**
      - `test/core/widgets/illustrated/lexi_illustrated_card_test.dart`: **10/10 passed**
      - `test/features/home/presentation/pages/lexi_hub_dashboard_test.dart`: **5/5 passed**
      - `test/features/vocabulary/presentation/pages/vocab_library_illustrated_test.dart`: **11/11 passed**
      - `test/features/practice/presentation/pages/practice_lab_illustrated_test.dart`: **9/9 passed**
      - `test/features/profile/presentation/pages/account_rewards_illustrated_test.dart`: **6/6 passed**
      - `test/features/lexi_chat/presentation/pages/entry_ai_illustrated_test.dart`: **6/6 passed**
      - `test/features/course/presentation/widgets/lexi_galaxy_test.dart`: **5/5 passed**
      - `test/features/auth/guest_trial_flow_test.dart`: **3/3 passed**
      - `test/features/home/today_plan_models_test.dart`: **6/6 passed**
      - `test/features/level/six_skill_placement_test.dart`: **1/1 passed**
      - `test/features/mistakes/mistake_review_loop_test.dart`: **1/1 passed**
      - `test/features/progress/presentation/screens/my_progress_screen_t05_t06_test.dart`: **1/1 passed**
      - `test/features/vocabulary/presentation/pages/vocab_library_topic_cards_test.dart`: **2/2 passed**
      - `test/features/chat/story_selection_search_field_test.dart`: **1/1 passed**
    - **Live Chrome E2E (`http://127.0.0.1:5174/`):** Verified read-only across `1440x900`, `1280x800`, `768x1024`, and `390x844` in Light & Dark modes (`0` RenderFlex overflows across Home Hub, `VocabLibraryPage`, `#/practice-lab`, `#/games`, `#/books`, `StorySelectionPage`, `LexiChatPage`, `ProfilePage`, `ShopScreen`, `#/premium`). Post-fix hover contrast re-verified for `_CardCtaAffordance` (Card 1 Light, Card 8 Light, Card 5 Dark) and `_HeaderIconButton` Dark Mode sun icon. Note external/backend-dependent media observed in local sandbox: 12 Gutenberg cover proxy requests on `#/books` and 3 Dicebear SVG avatar requests on Shop returned `status: 0`.
- **Vocabulary Studio & Echo Lab:** Dedicated deep-focus study workbench refinements (subsequent iteration).
- **Phase 4 — Christmas Winter Universe & Lexi Otter Mascot Architecture: DONE (UI/Themes/Tests/Chrome E2E Verified; Pending User-Supplied `lexi_otter_approved.png` for Binary Icons)**
  - **Dual-Theme Seasonal Engine & Switcher:** Implemented `SeasonalThemeMode { universe, christmasWinter }`, `UniverseTokens.christmasLight` / `christmasDark` (`#112D4E` Midnight Blue, `#176B5B`/`#4FD1B8` Pine, `#C83F47`/`#F2747B` Christmas Red, `#F2C66D` Warm Gold, `#F5F9FC` Snow White, `#091729` Night Canvas), `AppTheme.christmasLightTheme` / `christmasDarkTheme`, persistent `ThemePreferenceStore` / `SettingsProvider`, `SeasonalThemeSwitcher` in `SettingsPage`, and header toggle (`Key('lexi-hub-seasonal-toggle')`).
  - **36 Primary & 34 Secondary Learner Screens + Zero Parrot UI Remnants:** Rolled out `isChristmasWinter`-gated winter cards, `SnowflakeBackground`, `OtterMascotWidget`, `WinterHeroCard`, `ChristmasFeatureCard`, `WinterProgressRing`, `WinterEmptyState`, and `FestiveAchievementBadge`. Replaced legacy parrot `banner-start.png` (`welcome_page.dart`), `banner_course.png` (`course_list_screen.dart`), dead `bird.png` (`auth_gradient_background.dart`), and hardcoded external AI avatars (`onboarding_page.dart`, `message_bubble.dart`) while preserving all learner human avatars (`User.avatar_url`, `NetworkAvatarImage`).
  - **Chrome E2E Bug Fixes & Clean Re-Verification (`2026-11-25`):**
    1. Fixed `AppTactileTheme._contrastingBorder` so `christmasDarkTheme` buttons/cards resolve `>= 3:1` tactile borders cleanly (`0` `ArgumentError` / `0` grey `ErrorWidget` boxes).
    2. Guarded `OtterMascotWidget` with cached `AssetManifest.loadFromAssetBundle` lookup (`0` HTTP 404 requests to `/assets/assets/mascot/*.png` while `lexi_otter_approved.png` awaits user supply).
    3. Registered `'/settings'` route + `onUnknownRoute` in `main.dart` (`0` `Null check operator` errors on direct `#/settings` navigation).
  - **Post-Fix Verification Counts (Final Quality Gate):**
    - `flutter analyze --no-pub lib`: `No issues found! (ran in 63.2s)`.
    - `flutter test --no-pub -j 1` (18 active suites covering themes, IPA fallback, desktop Settings layout, seasonal widgets, illustrated cards, games, learning session & deep explanations, Lexi Galaxy, and vocab library): **`178/178 passed` (`0` failed)**. Pre-existing `test/core/navigation/learner_surface_inventory_test.dart` remains stale on `docs/ui/learner-tactile-style-inventory.json` (`1206 < 1414`).
    - `flutter build web --no-pub --release`: `Built build\web` (`99.7s`, exit `0`).
    - **Live Chrome E2E After Visual Polish (`http://127.0.0.1:5174/`, `a9498626`):** Verified centered `SettingsPage` at `1440x900` (`ConstrainedBox(maxWidth: 880)` fixing full-width desktop stretch), crisp Word of the Day IPA `/ɑːˈtɪk.jə.lət/` (`fontFamilyFallback` fixing `□` tofu glyph), Default Universe, Christmas Winter Light, and Christmas Winter Dark across `1440x900`, `768x1024`, and `390x844`, plus `#/games` (`PlayedVocabularyScreen`, `Word Scramble`, `Grammar Quiz` `Mẹo ghi nhớ`): **`0` console errors, `0` failed HTTP requests, `0` mascot 404s, `0` overflows**.
