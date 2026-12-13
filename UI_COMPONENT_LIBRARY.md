# LexiLingo — Universe UI Component Library

**Location:** `flutter-app/lib/core/widgets/universe/`  
**Theme Extension:** `flutter-app/lib/core/theme/universe_theme.dart` (`UniverseTokens`)

Every component below is designed exclusively for LexiLingo ("Your English Universe"), reads adaptive Light/Dark tokens via `Theme.of(context).universe`, enforces minimum touch targets and WCAG contrast, and avoids fixed vertical overflow traps.

---

## 1. `UniverseTokens` (`ThemeExtension<UniverseTokens>`)
Provides semantic Universe surface, ink, border, and accent roles (`canvas`, `surface`, `surfaceAlt`, `heroSurface`, `borderSubtle`, `textPrimary`, `textSecondary`, `textMuted`, `teal`, `tealText`, `tealContainer`, `violet`, `violetContainer`, `amber`, `amberText`, `amberContainer`, `coral`, `coralContainer`), plus helper `context.universe`.

---

## 2. `UniverseCard` (`universe_card.dart`)
Primary architectural container replacing repetitive inline `Container(decoration: ...)` blocks.

- **Variants:**
  - `UniverseCardVariant.standard` — crisp `surface` fill + `1.5px` `borderSubtle`
  - `UniverseCardVariant.recessed` — `surfaceAlt` fill for nested sub-cards
  - `UniverseCardVariant.hero` — signature Deep Navy `heroSurface` anchor with optional orbital ring painting
  - `UniverseCardVariant.highlighted` — subtle accent border (`teal` / `violet` / `amber`) for active tasks or companion focus
- **Supports:** optional `onTap`, customizable `padding`, `borderRadius`, `clipBehavior`.

---

## 3. `OrbitStatPill` (`orbit_stat_pill.dart`)
Compact capsule telemetry indicator for `XP`, `Gems`, `Streak`, and `CEFR Level` with `FontFeature.tabularFigures()`.

- **Props:** `icon`, `value`, `label`, `accentColor`, `containerColor`, `textColor`, `onTap`, `compact`.
- **Accessibility:** Semantic label combining metric name and value; minimum `36px` height, expands cleanly without clipping on narrow mobile headers via `Wrap`.

---

## 4. `CosmicProgressRing` (`cosmic_progress_ring.dart`)
Custom-painted orbital ring (`CustomPainter`) displaying daily XP goal or course/level completion percentage.

- **Visual Signature:** Dual-arc observatory ring with subtle start/end orbital dot markers (no heavy neon blur), crisp centered tabular percentage or metric text.
- **Props:** `progress` (`0.0–1.0`), `size`, `strokeWidth`, `trackColor`, `progressColor`, `centerChild`.

---

## 5. `NebulaSectionHeader` (`nebula_section_header.dart`)
Consistent observatory section header with optional badge chip and trailing `"See All"` / action button.

- **Props:** `title`, `subtitle` (optional), `icon` (optional), `accentColor`, `actionLabel`, `onActionTap`.

---

## 6. `UniverseActionTile` (`universe_action_tile.dart`)
Cohesive quick-access module card replacing noisy neon color tiles.

- **Props:** `icon`, `label`, `subtitle` (optional), `accentColor`, `containerColor`, `onTap`.
- **Behavior:** Uses adaptive `16px` rounded container, `1.5px` subtle border, gentle ink ripple, and responsive height (never fixed small height that causes `RenderFlex` text overflow across translations).

---

## 7. `LexiCompanionPreviewCard` (`lexi_companion_preview_card.dart`)
Original custom-painted **Lexi Starlight Companion** preview card for Lexi Hub.

- **Data Grounding (100% Real State):** Derives stage name and orbital aura strictly from live `LevelProvider` + `StreakProvider` (`level`, `proficiencyLevel`, `streakDays`, `totalXP`):
  - Lv 1–4: *Starlight Spark*
  - Lv 5–11: *Orbit Explorer*
  - Lv 12–24: *Nebula Voyager*
  - Lv 25+: *Nova Mentor*
- **CustomPainter Mascot:** Pure geometric origami-star / orbital-halo mascot drawn in code (`_LexiStarCompanionPainter`) — zero external image dependency, zero copyrighted mascot assets.
- **Primary Action:** `"Chat with Lexi"` button opening Lexi AI Assistant (`/lexi` or main Lexi tab).

---

## 8. Lexi Galaxy Components (`features/course/presentation/widgets/lexi_galaxy/`)

- **`lexi_galaxy_models.dart`:** `CefrWorldSpec` (`A1 Launch Station` .. `C2 Infinity Horizon`), `GalaxyWorldStatus`, `GalaxyWorldNode`, and `buildLexiGalaxyNodes` mapper binding real `CourseEntity`, `CourseDetailEntity`, and `CourseRoadmap` state with per-course detail/roadmap caching and zero synthetic locks.
- **`galaxy_planet_painter.dart`:** `GalaxyPlanetArtwork` (6 original vector celestial `CustomPainter` worlds wrapped in `CosmicProgressRing` with `MediaQuery.maybeDisableAnimationsOf` reduced-motion support) and `GalaxyConnectionPainter` (solid completed / dashed upcoming constellation arcs).
- **`galaxy_constellation_map.dart`:** `GalaxyConstellationMap` (Desktop/Tablet orbital constellation with `Semantics` + keyboard focus support) and `GalaxyMobilePathList` (Mobile vertical connected timeline with inline expandable inspector).
- **`galaxy_world_inspector.dart`:** `GalaxyWorldInspector` (CEFR world header, real XP/lessons/duration-when-positive chips, genuine completion milestone banner, Enroll/Roadmap/Details CTAs, expandable unit cards, and real lesson rows with `Start` / `Resume` / `Review` / `Locked` states plus informative empty/error states).
- **`lexi_galaxy_navigation.dart`:** `LexiGalaxyNavigation` decoupling `CourseDetailScreen`, `LearningRoadmapScreen`, and `LearningSessionScreen` navigation + post-completion synchronization.
- **`lexi_galaxy_view.dart`:** `LexiGalaxyView` combining the real gamification telemetry bar (`XP`, `Gems`, `Streak`, `Achievements`) with responsive Desktop/Tablet/Mobile layout switching.

---

## 9. Lexi Illustrated Learning Card System (`flutter-app/lib/core/widgets/illustrated/`)

**Barrel Export:** `package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart`  
**Files:**
- `lexi_learning_illustrations.dart`
- `lexi_illustrated_card.dart`
- `lexi_illustrated_widgets.dart`

Designed originally for LexiLingo ("Your English Universe") with flat/vector `CustomPainter` scenes, soft rounded forms, adaptive Light & Dark `UniverseTokens` palettes (`LexiSceneColorSpec.resolve`), `Semantics` accessibility, and zero `RenderFlex` overflows (`MainAxisSize.min`, no unbounded `Expanded` traps).

### 9.1 `LexiIllustrationSceneType` (14 Original Vector Scenes)
1. `grammarCefr` — Learner studying at a grammar cue board with S / V / O sentence blocks and tense chip (`teal` + `violet`)
2. `vocabTopic` — Learner surrounded by themed floating mini-cards (Health, Tech, Edu, Eco) (`teal` + `coral`)
3. `vocabCefr` — Learner holding a flashcard with floating A1–C2 level step chips (`violet` + `teal`)
4. `speaking` — Learner at a microphone with soundwave arcs and speech bubble (`coral` + `teal`)
5. `listening` — Learner with headphones, audio wave, and mini transcript card (`teal` + `violet`)
6. `flashcardsReview` — Flipping spaced-repetition deck with memory mastery stars
7. `booksLibrary` — Reader with open illustrated book, bookmark ribbon, and chapter cue
8. `gamesPractice` — Geometric puzzle blocks, streak trophy, and challenge card
9. `lexiAi` — Friendly geometric Lexi starlight AI mentor with conversation cue chips
10. `dailyPlanReview` — Checklist rocket planner with goal ring and daily streak star
11. `writingPractice` — Notebook, guided writing prompt cards, pen nib, and structured paragraph lines
12. `rewardsMomentum` — Celebratory trophy/starlight streak arc, collectible gem, and milestone ribbon
13. `placementOrbit` — 6-skill compass dial connecting listening/speaking/reading/writing/grammar/vocab CEFR tiers
14. `emptyOrbit` — Calm observatory telescope and floating friendly star/book prop for empty/onboarding states

### 9.2 Floating Cue Chips (`LexiIllustrationCue` & `LexiCueTone`)
- **`LexiCueTone`:** `teal`, `violet`, `amber`, `coral`, `neutral`
- **`LexiIllustrationCue`:** `{required String label, IconData? icon, LexiCueTone tone = LexiCueTone.neutral, Alignment alignment = Alignment.topRight}`

### 9.3 `LexiLearningIllustration`
- **Props:** `scene`, `cues`, `showDefaultCues = true`, `accentColor`, `backgroundColor`, `borderRadius = BorderRadius.all(Radius.circular(16))`, `height`, `semanticLabel`.

### 9.4 `LexiIllustratedCard`
- **Layout:** Top `LexiLearningIllustration` stage (`illustrationAspectRatio = 16 / 10` or explicit `illustrationHeight`) + optional eyebrow badge pill (`badgeLabel`, `badgeIcon`), bounded `title` (`titleMaxLines = 2`), bounded `description` (`descriptionMaxLines = 3`), optional real `metricLabel` + `metricIcon` footer chip, and interactive hover/focus CTA affordance (`ctaLabel = 'Explore'`, `showCtaArrow = true`, `onTap`).
- **Grid Safety:** Uses `MainAxisSize.min` so it composes cleanly in Desktop 3-col / 2-col grids, Tablet 2-col grids, and Mobile 1-col vertical stacks.

### 9.5 `LexiIllustratedBanner`
- **Layout:** Responsive wide horizontal hero banner (`constraints.maxWidth >= 560` places text + `metrics` `Wrap` + optional `trailing` beside the `illustrationWidth x illustrationHeight` stage, optionally `illustrationOnLeading`) that automatically collapses into a clean vertical card below `560px` (`390x844` Mobile).
- **Props:** `scene`, `title`, `description`, `badgeLabel`, `badgeIcon`, `metricLabel`, `metricIcon`, `metrics = const []`, `ctaLabel`, `showCtaArrow = true`, `cues`, `showDefaultCues = true`, `accentColor`, `onTap`, `trailing`, `illustrationWidth = 228`, `illustrationHeight = 148`, `illustrationOnLeading = false`, `titleMaxLines = 2`, `descriptionMaxLines = 3`, `borderRadius = 22`, `compact = false`, `semanticLabel`.

---

## 10. Universe-Aligned Shared Primitives (`flutter-app/lib/core/widgets/`)

- **`empty_state_widget.dart` (`EmptyStateWidget`):** Preserves all existing constructors and factories (`courses`, `searchResults`, `vocabulary`, etc.), adds optional `scene` (`LexiIllustrationSceneType?`, defaulting to `emptyOrbit`) and `showCues`, and renders `LexiLearningIllustration` with `UniverseTokens` ink/surface styling and contrast-safe `FilledButton`.
- **`skeleton_loading.dart`:** Preserves all existing public signatures (`ShimmerContainer`, `SkeletonBox`, `SkeletonText`, `SkeletonCircle`, `SkeletonCard`, `SkeletonVocabCard`, `SkeletonHomeSection`, `SkeletonRoadmapNode`, `SkeletonProgressStats`) and aligns shimmer base/highlight colors to `UniverseTokens.surface`, `surfaceAlt`, and `borderStrong`.

---

## 11. Screen-Level Illustrated Integrations

- **Lexi Hub Showcase (`lib/features/home/presentation/widgets/lexi_hub/lexi_hub_illustrated_showcase.dart` & `lexi_hub_body.dart`):** `LexiHubIllustratedShowcase` renders 9 responsive `LexiIllustratedCard` destinations (3-col Desktop `>=960px`, 2-col Tablet `600..959px`, 1-col Mobile `<600px`) backed by real `HomeProvider`, `LevelProvider`, and `ProficiencyProvider` state and real routes (`/courses`, `VocabLibraryPage`, `/practice-lab`, `/podcast`, `/vocabulary/review`, `/books`, `/games`, `/lexi`).
- **Vocabulary Discovery (`lib/features/vocabulary/presentation/pages/vocab_library_page.dart`):** Responsive 3-col / 2-col + banner / 1-col discovery section (`vocabTopic`, `vocabCefr`, `flashcardsReview`) wired to real `VocabProvider` state, topic/CEFR filter sheets, and Quiz/Flashcard review launch.
- **Practice, Games & Reading (`practice_lab_page.dart`, `games_hub_screen.dart`, `book_library_screen.dart`):** `LexiIllustratedBanner` heroes (`placementOrbit`, `writingPractice`, `booksLibrary`) + responsive 3/2/1-col `LexiIllustratedCard` skill & game discovery cards (`speaking`, `listening`, `grammarCefr`, `flashcardsReview`, `gamesPractice`, `emptyOrbit`) preserving `ProficiencyProvider` weakest-skill focus, `PremiumGate`/`_hasPremium`, `GamesProvider`, and `BookProvider`.
- **Gamification, Progress & Account (`my_progress_screen.dart`, `profile_page.dart`, `achievements_screen.dart`, `leaderboard_screen.dart`, `shop_screen.dart`, `paywall_screen.dart`):** `LexiIllustratedBanner` headers (`rewardsMomentum`, `dailyPlanReview`, `vocabCefr`, `gamesPractice`, `lexiAi`) grounded strictly in live provider metrics (`ProgressProvider`, `AuthProvider`, `ProficiencyProvider`, `LevelProvider`, `GamificationProvider`, `AchievementProvider`, `EntitlementService`).
- **AI, Entry, Assessment & Mistake Surfaces (`lexi_chat_page.dart`, `story_selection_page.dart`, `mistake_notebook_page.dart`, `placement_test_page.dart`, `login_page.dart`, `register_page.dart`, `guest_trial_shell_page.dart`):** Responsive `LexiIllustratedBanner`, `LexiIllustratedCard`, and `LexiLearningIllustration` integrations (`lexiAi`, `speaking`, `listening`, `writingPractice`, `dailyPlanReview`, `placementOrbit`, `emptyOrbit`, `vocabTopic`, `vocabCefr`, `grammarCefr`) with two-pane `>=960px` Auth layouts and preserved OAuth, SHA-256 guest trial, 6-skill rubric, and mistake review loops.

---

## 12. Seasonal & Christmas Winter Component Library (`flutter-app/lib/core/widgets/seasonal/`)

Exported cleanly for opt-in seasonal screens via `SeasonalThemeMode`:
- **`SeasonalThemeSwitcher` (`seasonal_theme_switcher.dart`):** Interactive dual-option picker (`LexiLingo Universe` vs `Christmas Winter`) mounted in `SettingsPage` (`/#/settings` or Profile gear), plus compact header pill `Key('lexi-hub-seasonal-toggle')` in `LexiHubHeader`.
- **`SnowflakeBackground` (`snowflake_background.dart`):** Subtle frost/snowfall backdrop overlay rendered when `UniverseTokens.isChristmasWinter` is true; automatically pauses motion when `MediaQuery.disableAnimations` is true.
- **`WinterHeroCard` (`winter_hero_card.dart`):** Midnight Blue (`#112D4E`) seasonal hero card with Warm Gold/Pine/Red festive cues and accessible CTA styling.
- **`ChristmasFeatureCard` (`christmas_feature_card.dart`):** Illustrated winter-framed card wrapper for hub, games, shop, and study surfaces.
- **`WinterProgressRing` (`winter_progress_ring.dart`):** Frosted pine/gold circular progress ring honoring high-contrast Dark & Light tokens.
- **`WinterEmptyState` & `FestiveAchievementBadge`:** Seasonal wrappers preserving `EmptyStateWidget` factories and existing 48 DB / 44 achievement badge PNG contracts.
- **`OtterMascotWidget` (`otter_mascot_widget.dart`):** Mascot expression & Santa-costume slot with `AssetManifest.loadFromAssetBundle(bundle)` verification (`Expando<Future<AssetManifest?>>`) that renders `_LexiBookEmblemPlaceholder` cleanly (`0` HTTP 404 requests) whenever `assets/mascot/lexi_otter_approved.png` is not yet bundled.
