# LexiLingo — Original UI/UX Design Specification

**Design Concept:** *"LexiLingo — Your English Universe"*  
**Platform:** Flutter Web (`1440x900`, `768x1024`, `390x844`) + Mobile  
**Status:** Active Design System v1.2 (UniverseTokens + Lexi Galaxy + 14-Scene Illustrated Learning Universe)

---

## 1. Originality & Anti-Template Manifesto

LexiLingo's visual identity is built from the ground up around **observatory calm, orbital telemetry, and crisp tactile clarity**.

- **Zero Visual Borrowing:** No layouts, palettes, icon packs, illustrations, mascot styles, or micro-interaction patterns are copied from Forum Flash Study or generic gamified templates.
- **No Gradient Noise:** Surfaces rely on clean architectural depth—solid Deep Navy, Slate, or Crisp Observatory White paired with 1.5px tactile hairline borders and purposeful single-accent telemetry highlights.
- **Honest Data Presentation:** Every metric on screen reflects real backend/provider state (`HomeProvider`, `LevelProvider`, `StreakProvider`, `GamificationProvider`, `DailyChallengesProvider`, `ProficiencyProvider`, `NotificationProvider`). No synthetic XP/Gems counters, no mock courses, and no unverified progress claims.

---

## 2. Color Architecture (`UniverseTokens`)

Core brand anchors combine **Deep Navy** (focus & structure), **Cosmos Teal** (primary learning action), **Nebula Violet** (Lexi AI, Gems, & mastery), and **Solar Amber / Coral** (streaks, daily goals, and challenge energy).

### 2.1 Light Mode — *Daylight Observatory*

| Token | Hex | Role & WCAG Contrast Notes |
| --- | --- | --- |
| `canvas` | `#F4F7FB` | Primary atmospheric app background |
| `surface` | `#FFFFFF` | Primary card & panel fill |
| `surfaceAlt` | `#EBF1F8` | Recessed pill, progress track, nested sub-card |
| `surfaceElevated` | `#FFFFFF` | Interactive modal / elevated deck |
| `heroSurface` | `#0E1A33` | Deep Navy command-hero anchor (`#F8FAFC` text -> >14:1 contrast) |
| `heroSurfaceBorder` | `#233863` | Crisp orbital border on hero anchor |
| `borderSubtle` | `#D6E1EE` | Default 1.5px card outline |
| `borderStrong` | `#B8CBE0` | Active / focused border |
| `textPrimary` | `#0B1528` | Deep Navy primary ink (>15:1 on `#FFFFFF`) |
| `textSecondary` | `#3B4D68` | Body copy & descriptions (>7.5:1 on `#FFFFFF`) |
| `textMuted` | `#5D708C` | Captions & metadata (>=4.7:1 on `#FFFFFF`) |
| `teal` | `#0D9488` | Primary action button & active ring fill |
| `tealText` | `#0F766E` | Accessible teal text on light surfaces (>5.3:1 on `#FFFFFF`) |
| `tealContainer` | `#E6F7F5` | Tinted teal badge/chip background |
| `violet` | `#6D28D9` | Lexi AI tutor, Gems & companion highlight |
| `violetContainer` | `#F1EBFF` | Tinted violet badge background |
| `amber` | `#D97706` | Solar Gold for Streak & XP progress |
| `amberText` | `#B45309` | Accessible amber text on light surfaces (>4.9:1 on `#FFFFFF`) |
| `amberContainer` | `#FEF3C7` | Tinted amber chip fill |
| `coral` | `#EA580C` | Challenge / high-energy prompt accent |
| `coralContainer` | `#FFEDD5` | Tinted coral chip fill |

### 2.2 Dark Mode — *Deep Space Observatory*

| Token | Hex | Role & WCAG Contrast Notes |
| --- | --- | --- |
| `canvas` | `#080F1E` | Deep Space Navy canvas |
| `surface` | `#101A2F` | Primary card surface |
| `surfaceAlt` | `#172540` | Recessed pill & inner panel |
| `surfaceElevated` | `#1B2B4B` | Interactive elevated module |
| `heroSurface` | `#12203B` | Signature hero card with subtle radial starlight ring |
| `heroSurfaceBorder` | `#2B4474` | Hero outline |
| `borderSubtle` | `#24375C` | Crisp hairline card border |
| `borderStrong` | `#355182` | Interactive hover / focus border |
| `textPrimary` | `#F1F6FF` | Starlight primary ink (>14:1 on `#101A2F`) |
| `textSecondary` | `#B8C7E0` | Secondary body copy (>9:1 on `#101A2F`) |
| `textMuted` | `#8CA2C4` | Captions & secondary telemetry (>5.4:1 on `#101A2F`) |
| `teal` | `#2DD4BF` | Luminous Orbit Teal (paired with `#062925` dark ink on solid fills) |
| `tealText` | `#5EEAD4` | Accessible teal text on dark navy cards |
| `tealContainer` | `#10343B` | Tinted teal chip fill |
| `violet` | `#A78BFA` | Nebula Violet accent |
| `violetContainer` | `#251D4B` | Tinted violet chip fill |
| `amber` | `#FBBF24` | Solar Gold |
| `amberText` | `#FCD34D` | Accessible amber text on dark surfaces |
| `amberContainer` | `#35250E` | Tinted amber chip fill |
| `coral` | `#FB923C` | Warm Flare accent |
| `coralContainer` | `#3A1F12` | Tinted coral chip fill |

---

## 3. Typography, Spacing & Elevation

- **Font Stack:** `Lexend` (with CJK fallback `NotoSansCJK`), enforcing crisp geometric readability across Latin and multilingual learning snippets.
- **Scale:**
  - *Observatory Hero Title:* `24px–28px`, weight `700/800`, tight tracking `-0.4`
  - *Section Heading:* `18px–20px`, weight `700`
  - *Card Title:* `15px–16px`, weight `700`
  - *Telemetry Stat Value:* `18px–22px`, weight `800`, `FontFeature.tabularFigures()`
  - *Body / Subtitle:* `13px–14px`, line height `1.4`
  - *Orbit Pill / Micro-label:* `11px–12px`, weight `600/700`
- **Spacing Scale:** `4 / 8 / 12 / 16 / 20 / 24 / 32` px.
- **Radii:**
  - Hero & Major Cards: `22px`
  - Nested Inner Wells / Action Tiles: `16px`
  - Stat Pills & CEFR Chips: `999px` (capsule)
- **Elevation Philosophy:** Tactile borders (`1.5px`) over heavy drop shadows; soft ambient shadow (`blur 18, alpha 0.06` light / `0.28` dark) reserved only for primary floating/hero cards.

---

## 4. Responsive Layout Breakpoints & Lexi Hub Composition

### 4.1 Breakpoints

- **Desktop Command Center (`width >= 1040px`, verified `1440x900`):**
  - Navigation Rail (`extended` at `>= 1100px`) on the left + centered `1240px` max-width observatory workspace.
  - **Two-Column Bento Grid** (`flex 7 : 4` with `24px` gutter):
    - **Left Primary Column:** Promo Banner (conditional) -> Continue Learning Observatory Hero -> Today's Mission & Daily Challenges -> Quick Explore Modules -> Recommended & Featured Courses.
    - **Right Telemetry Rail:** Orbit Weekly Pulse & Streak -> Daily Goal & Level Progress Ring -> Lexi Companion Preview Card -> Active Boosts -> Word of the Day & Daily Review Deck.
- **Tablet Balanced Grid (`640px <= width < 1040px`, verified `768x1024`):**
  - Full-width Personalized Header + Continue Learning Hero -> 2-column paired Bento row (**Orbit Pulse + Daily Goal** | **Lexi Companion Preview**) -> Today's Mission -> Word of Day & Daily Review side-by-side -> 3-to-4-column Quick Explore Modules -> Recommendations & Featured Courses.
- **Mobile Vertical Flow (`width < 640px`, verified `390x844`):**
  - Compact Command Header (with XP / Gems / Streak pill bar) -> Continue Learning Hero -> Today's Mission -> Orbit Streak & Daily Goal Row -> Lexi Companion Preview -> 3-column Quick Explore Grid -> Word of the Day & Daily Review -> Enrolled & Featured Courses.

---

## 5. Lexi Companion & Universe Roadmap (Phased Delivery)

### Phase 1 (Completed)
- **`UniverseTokens` ThemeExtension** integrated into `AppTheme.lightTheme` and `AppTheme.darkTheme` with zero breaking changes to legacy `AppColors` consumers.
- **Reusable Universe Component Library** under `lib/core/widgets/universe/`.
- **Working Lexi Hub Dashboard Prototype** (`HomePageNew` + responsive bento widgets) wired 100% to existing live Backend providers (`HomeProvider`, `LevelProvider`, `StreakProvider`, `GamificationProvider`, `DailyChallengesProvider`, `ProficiencyProvider`, `NotificationProvider`, `PromoBannerProvider`).

### Phase 2 — Lexi Galaxy (`Courses` / `Roadmap`) (Completed)
- Interactive 6-world CEFR constellation (`A1 Launch Station` .. `C2 Infinity Horizon`) with original `CustomPainter` planetary artwork, reduced-motion support, connected orbital paths, and live `CourseProvider` / `LearningProvider` World Inspector (`Galaxy | List` switcher).

### Phase 3 — Illustrated Learning Universe (Completed & Verified)
- **Original 14-Scene Vector Illustration System (`lib/core/widgets/illustrated/`):** `LexiIllustrationSceneType` (`grammarCefr`, `vocabTopic`, `vocabCefr`, `speaking`, `listening`, `flashcardsReview`, `booksLibrary`, `gamesPractice`, `lexiAi`, `dailyPlanReview`, `writingPractice`, `rewardsMomentum`, `placementOrbit`, `emptyOrbit`), `LexiLearningIllustration`, `LexiIllustratedCard`, and responsive `LexiIllustratedBanner` (`>=560px` horizontal -> `<560px` stacked, synced WCAG AA hover CTA contrast).
- **Shared Primitives Alignment:** `EmptyStateWidget` (`empty_state_widget.dart`) and `ShimmerContainer`/`Skeleton*` (`skeleton_loading.dart`) aligned to `UniverseTokens` and `LexiLearningIllustration`.
- **Full Learner Surface Rollout:**
  - **Lexi Hub Showcase:** `LexiHubIllustratedShowcase` (9 responsive cards inside `LexiHubBody`).
  - **Discovery & Practice:** `VocabLibraryPage`, `PracticeLabPage`, `GamesHubScreen`, `BookLibraryScreen`.
  - **Gamification, Progress & Account:** `MyProgressScreen`, `ProfilePage`, `AchievementsScreen`, `LeaderboardScreen`, `ShopScreen`, `PaywallScreen`.
  - **AI, Entry, Assessment & Auth:** `LexiChatPage`, `StorySelectionPage`, `MistakeNotebookPage`, `PlacementTestPage`, `LoginPage`, `RegisterPage`, `GuestTrialShellPage`.
- **Verification Completed:** `flutter analyze --no-pub` (27 items, 0 issues), `flutter test --no-pub -j 1` (14 suites, 67/67 passed), and live Chrome E2E on `http://127.0.0.1:5174/` (`1440x900`, `1280x800`, `768x1024`, `390x844`, Light & Dark modes, 0 RenderFlex overflows).

### Phase 4 — Christmas Winter Universe ("Winter Wonder Learning Universe") & Seasonal Switcher (Completed & Verified)
- **Additive Seasonal Token Mode (`SeasonalThemeMode { universe, christmasWinter }`):** Preserves Default `LexiLingo Universe` Light & Dark (`AppTheme.lightTheme` / `darkTheme`) and adds `AppTheme.christmasLightTheme` (`UniverseTokens.christmasLight`: Snow White `#F5F9FC` canvas, Midnight Blue `#112D4E` ink & hero surface, Pine Green `#176B5B` primary, Christmas Red `#C83F47`, Warm Gold `#F2C66D`) and `AppTheme.christmasDarkTheme` (`UniverseTokens.christmasDark`: Night Canvas `#091729`, Midnight Blue `#112D4E` surface, Frosted Pine `#4FD1B8` primary, Illuminated Red `#F2747B`, Warm Gold `#F2C66D`).
- **Tactile Border Contrast Compliance (`AppTactileTheme`):** Probed HSL lightness steps + neutral luminance midpoint ensure `FilledButton`, `ElevatedButton`, `OutlinedButton`, and `TactileSurface` resolve WCAG `>= 3:1` non-text contrast across all 4 theme combinations (`Default Light`, `Default Dark`, `Christmas Winter Light`, `Christmas Winter Dark`).
- **Persistent User Control & Reduced Motion:** Stored via `ThemePreferenceStore` / `SettingsProvider` (`seasonal_theme_mode` key), toggleable from `SettingsPage` (`SeasonalThemeSwitcher`) and `LexiHubHeader`, with subtle snowfall (`SnowflakeBackground`) respecting `MediaQuery.disableAnimations`.
- **Lexi Otter Mascot Integration Contract:** Dedicated `OtterMascotWidget` slots check bundled `AssetManifest` entries before rendering `assets/mascot/lexi_otter_*.png`, falling back cleanly to `_LexiBookEmblemPlaceholder` (0 HTTP 404 requests, zero unrelated otter art) until the user supplies `flutter-app/assets/mascot/lexi_otter_approved.png`.

### Phase 5+ (Future Enhancements)
- **Lexi Companion Evolution Persistence & Phase 2 Master Mascot Export:** Derive launcher/OG/banner PNGs once `flutter-app/assets/mascot/lexi_otter_approved.png` is supplied, and persist companion evolutions after explicit schema review.
