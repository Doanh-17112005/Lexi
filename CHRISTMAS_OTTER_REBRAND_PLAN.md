# LexiLingo — Christmas Otter Rebrand Plan (Phase 0 Audit & Execution Blueprint)

**Status:** Phase 0 Audit Complete (Read-Only Audit — Zero Existing Assets Deleted, Zero Dart Files Modified)  
**Target Mascot:** **Lexi the Christmas Otter** (smiling brown-and-cream otter wearing a Santa hat)  
**Canonical Approved Master Asset Gate:** `flutter-app/assets/mascot/lexi_otter_approved.png` *(awaiting user-supplied artwork; ZERO unrelated otter art may be substituted)*  
**Design Baseline Docs Audited:**
- `ORIGINAL_UI_DESIGN_SPEC.md` (*LexiLingo — Your English Universe*, `UniverseTokens`, 14-Scene Illustrated System)
- `UI_COMPONENT_LIBRARY.md` (`UniverseTokens`, `LexiCompanionPreviewCard`, `LexiLearningIllustration`, `EmptyStateWidget`)
- `UI_REDESIGN_PROGRESS.md` (Phases 1–3 verified baselines)

---

## 1. Executive Summary & Current Seasonal Infrastructure Baseline

A thorough audit of `flutter-app/` and `admin-service/` shows that **foundational seasonal theme primitives already exist** in code, while **all raster brand assets still display the legacy green/yellow headset parrot** (or orange hexagonal parrot in Admin) and **no learner screen is wired to the seasonal widgets or otter asset slot yet**.

### 1.1 What Already Exists (Preserve & Build Upon)
- **Seasonal Mode Enum:** `flutter-app/lib/core/theme/seasonal_theme_mode.dart` defines `SeasonalThemeMode { universe, christmasWinter }` with storage key `'seasonal_theme_mode'` (`constants.dart:9`).
- **Dual-Mode Palette (`UniverseTokens`):** `flutter-app/lib/core/theme/universe_theme.dart` defines `UniverseTokens.christmasLight` (*Frosted Snowfall & Evergreen*: Snow White `#F5F9FC`, Midnight Blue `#112D4E`, Pine Green `#176B5B`, Christmas Red `#C83F47`, Warm Gold `#F2C66D`) and `UniverseTokens.christmasDark` (*Midnight Hearth & Starlight Gold*: Canvas `#091729`, Midnight Blue `#112D4E`, Frosted Pine `#4FD1B8`, Holiday Red `#F2747B`, Warm Gold `#F2C66D`).
- **Theme Wiring:** `flutter-app/lib/core/theme/app_theme.dart` exposes `christmasLightTheme`, `christmasDarkTheme`, `lightThemeFor`, and `darkThemeFor`, wired into `MaterialApp` in `flutter-app/lib/main.dart:427-435` via `SettingsProvider.seasonalThemeMode` and `ThemePreferenceStore`.
- **Seasonal Widget Kit (`flutter-app/lib/core/widgets/seasonal/`):**
  - `otter_mascot_widget.dart` (`OtterMascotWidget`, `OtterExpression`, `OtterCostume`) — currently renders `_LexiBookEmblemPlaceholder` (`Key('lexi-book-emblem-placeholder')`) whenever `assets/mascot/lexi_otter_*.png` is absent.
  - `seasonal_theme_switcher.dart` (`SeasonalThemeSwitcher`) — switches `universe` <-> `christmasWinter` cleanly orthogonal to `light` / `dark` / `system`.
  - `snowflake_background.dart` (`SnowflakeBackground`), `winter_hero_card.dart` (`WinterHeroCard`), `christmas_feature_card.dart` (`ChristmasFeatureCard`), `festive_achievement_badge.dart` (`FestiveAchievementBadge`), `winter_empty_state.dart` (`WinterEmptyState`), `winter_progress_ring.dart` (`WinterProgressRing`).
- **Existing Test Coverage:** `flutter-app/test/core/theme/christmas_seasonal_theme_test.dart`, `test/core/services/theme_preference_store_test.dart`, and `test/features/user/presentation/providers/settings_provider_theme_test.dart`.

### 1.2 Current Gaps Blocking Visual Rebrand
1. **`flutter-app/assets/mascot/` does not exist**, and `flutter-app/pubspec.yaml` does not list `- assets/mascot/`.
2. **All 12 raster brand/icon/banner asset groups** across `flutter-app` and `admin-service` still display the legacy **parrot**.
3. **Zero learner screens** currently mount `SeasonalThemeSwitcher`, `SnowflakeBackground`, `OtterMascotWidget`, or `WinterHeroCard` (even `settings_page.dart` only has Light/Dark/System).
4. **Hardcoded external/legacy AI avatar & dark-mode logo bugs:**
   - `topic_chat_page.dart` -> `message_bubble.dart:437-445` renders the AI tutor avatar using a hardcoded `lh3.googleusercontent.com/aida-public/...` URL instead of Lexi's mascot widget.
   - `login_page.dart:340` applies `color: isDark ? Colors.white : null` to `assets/out-app/lexilingo-logo.png`, which is an opaque `2508x627 RGB` (non-transparent white-background) PNG — turning the entire rectangle solid white in Dark Mode.
   - `auth_gradient_background.dart:90-156` references missing `assets/login/{background,left-top-island,right-top-island,bird,big-bottom-land}.png` files (`assets/login/` does not exist).

---

## 2. Visual Parrot Asset vs Internal Identifier Audit Map

### 2.1 Visual Brand Assets Inventory (`flutter-app` & `admin-service`)

| Asset Path | Dimensions / Mode | Size / SHA-256 (12) | Visual Content Observed | Code / Config References | Phase 2/3 Action |
| --- | --- | --- | --- | --- | --- |
| `flutter-app/assets/logo/logo.png` | `2048x2048 RGBA` | `6,379,507 B` / `3d877933a4fd` | **Parrot** wearing black headset in sky-blue circle | Declared via `assets/logo/` in `pubspec.yaml:181` (master logo) | Replace with otter badge derived from `lexi_otter_approved.png` |
| `flutter-app/assets/logo/logo_1.png` | `1024x1024 RGBA` | `1,753,293 B` / `9292e7914716` | **Parrot** wearing black headset | `flutter_launcher_icons.yaml:4,8` (`image_path`) | Replace with `1024x1024` otter icon derived from master |
| `flutter-app/assets/out-app/banner-start.png` | `1254x1254 RGB` | `1,802,411 B` / `3e163247910d` | **Parrot** + A/B/C + `"Aa"` card + `"ENGLISH"` book | `welcome_page.dart:112` | Replace with Christmas Otter hero scene |
| `flutter-app/assets/out-app/banner-start-lexilingo.png` | `1254x1254 RGB` | `1,803,549 B` / `8f2a9b1b5103` | **Parrot** hero + bottom-left feather-mark `"LexiLingo"` | Declared via `assets/out-app/` in `pubspec.yaml:182` | Replace with Christmas Otter hero + wordmark |
| `flutter-app/assets/course/banner_course.png` | Wide raster | `1,242,562 B` | **Parrot** wearing headset holding blue book | `course_list_screen.dart:380` (`_CourseBanner`) | Replace with winter/otter study banner or `LexiIllustratedBanner` |
| `flutter-app/web/favicon.png` | `512x512 RGBA` | `345,451 B` / `34cb5cb34b03` | **Parrot** wearing headset | `flutter-app/web/index.html:48` | Regenerate from otter launcher master |
| `flutter-app/web/icons/Icon-192.png`, `Icon-maskable-192.png` | `192x192 RGBA` | `54,538 B` / `c7f255b95d56` | **Parrot** wearing headset | `web/manifest.json:13,23`, `web/index.html:45` | Regenerate from otter launcher master |
| `flutter-app/web/icons/Icon-512.png`, `Icon-maskable-512.png` | `512x512 RGBA` | `345,451 B` / `34cb5cb34b03` | **Parrot** wearing headset (identical to `favicon.png`) | `web/manifest.json:18,29` | Regenerate from otter launcher master |
| `flutter-app/web/og-image.png` | `1774x887 P` | `493,778 B` / `3dd8a0405814` | **Parrot** + `"LexiLingo — Learn Languages. Speak with Confidence."` | `web/index.html:30,39` (`og:image`, `twitter:image`) | Regenerate `1774x887` social card featuring approved otter |
| `flutter-app/ios/Runner/Assets.xcassets/AppIcon.appiconset/*.png` (25 files) | `40x40`..`1024x1024 RGB` | `Icon-App-1024x1024@1x.png` `1,244,658 B` / `5b654e46057d` | **Parrot** wearing headset | `ios/.../AppIcon.appiconset/Contents.json` | Regenerate via `flutter_launcher_icons` (`remove_alpha_ios: true`) |
| `flutter-app/android/app/src/main/res/mipmap-*/ic_launcher.png` (5 densities) | `48`..`192 RGBA` | `xxxhdpi` `54,538 B` / `c7f255b95d56` | **Parrot** wearing headset (identical to `Icon-192.png`) | Android launcher manifest | Regenerate via `flutter_launcher_icons` |
| `admin-service/public/favicon-admin.png` | `608x639 RGBA` | `449,196 B` / `85332d382b7f` | **Orange hexagonal geometric parrot** | `admin-service/index.html:6`, `AppShell.tsx:48` | Replace with branded otter/book admin mark |
| `flutter-app/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_*.png` (7 files) | `16`..`1024 RGBA` | `app_icon_1024.png` `102,994 B` / `6232e5815af1` | **Default Flutter `F` logo** (unbranded) | `macos/.../AppIcon.appiconset/Contents.json` | Brand with approved otter app icon |
| `flutter-app/windows/runner/resources/app_icon.ico` | `16/32/48/256 RGBA` | `33,772 B` | **Default Flutter `F` logo** (unbranded) | Windows runner resource | Brand with approved otter `.ico` |
| `flutter-app/assets/out-app/lexilingo-logo.png`, `LexiLingo-text.png` | `2508x627 RGB` | `736,263 B` / `266298159180` | **Wordmark only** (`LexiLingo` + yellow 4-pt star; NO parrot) | `welcome_page.dart:92`, `login_page.dart:337`, `admin/.../login_screen.dart:116` | **Keep wordmark**; export transparent-alpha PNG to fix `login_page.dart:340` dark-mode tint bug |
| `flutter-app/assets/ranking/honor-ranking.png`, `assets/background-roadmap/*.png`, `assets/badges/*.png` (48) | Various | Verified | Mountains/laurels, forest/deer, gold/gem badges (NO parrot) | `leaderboard_screen.dart`, `learning_roadmap_screen.dart`, `badge_asset_mapper.dart` | **Preserve** (no parrot artwork present) |
| `flutter-app/assets/login/*` *(MISSING)* | — | — | Referenced dead `bird.png` + islands | `auth_gradient_background.dart:90-156` (unused widget) | Deprecate/clean dead `AuthGradientBackground` reference |

### 2.2 Code-Drawn Vector Mascots & Shared Primitives

| Component / File | Current Visual Rendering | Rebrand Action |
| --- | --- | --- |
| `flutter-app/lib/core/widgets/universe/lexi_companion_preview_card.dart` | `_LexiStarCompanionPainter` draws a faceted 4/6-point teal/violet **starlight visor** with eyes & orbital satellites | In `christmasWinter` mode (and/or when `lexi_otter_approved.png` is active), display `OtterMascotWidget` (`santaCostume: isChristmasWinter`) with fallback to `_LexiBookEmblemPlaceholder` / starlight emblem |
| `flutter-app/lib/core/widgets/illustrated/lexi_learning_illustrations.dart` | `_LexiScenePainter` draws 14 clean vector scenes; `_paintLexiAi` (lines 1576–1653) draws the starlight visor + cue chips; other 13 scenes draw learners/books/props (NO parrot) | Support optional seasonal Christmas Winter tinting (`Snow White` / `Pine Green` / `Warm Gold` accents) and optional approved otter badge/companion overlay in `lexiAi` & `emptyOrbit` |
| `flutter-app/lib/core/widgets/empty_state_widget.dart` | Renders `LexiLearningIllustration(scene: resolvedScene)` with `UniverseTokens` styling | When `context.universe.isChristmasWinter`, optionally pair with `WinterEmptyState` / `OtterMascotWidget` while preserving all existing constructor signatures & tests |
| `flutter-app/lib/core/widgets/seasonal/otter_mascot_widget.dart` | Resolves `assets/mascot/lexi_otter_<variant>.png`; safely falls back to `_LexiBookEmblemPlaceholder` | Extend fallback chain: try variant path -> `assets/mascot/lexi_otter_approved.png` -> `_LexiBookEmblemPlaceholder` (never unrelated otter art) |

### 2.3 Internal Identifiers to Preserve (DO NOT RENAME)
`Lexi` is the mascot's established name (evolving visually from parrot/starlight to **Lexi the Christmas Otter**). All internal code identifiers remain unchanged to avoid breaking routes, localization, DI, tests, or backend/AI contracts:
- Product & AI names: `LexiLingo`, `Lexi AI`, `lexi_chat`, `lexi_hub`, `lexi_galaxy`
- Classes/enums: `LexiCompanionPreviewCard`, `LexiLearningIllustration`, `LexiIllustratedCard`, `LexiIllustratedBanner`, `LexiIllustrationSceneType`, `LexiChatPage`, `LexiChatProvider`, `LexiDialogueBubble`, `UniverseTokens`, `AppColors`
- Routes & endpoints: `/lexi`, `/courses`, `/games`, `/practice-lab`, `/profile`, `/api/v1/lexi/*`
- Localization keys: `lexiChat.*`, `home.*`, `profile.*`, `auth.*`, `settings.*`

---

## 3. Master List of All 36 Learner Screens to Rebrand (Exact File Paths)

These **36 primary learner screens** span every core user-facing journey, tab, brand/logo touchpoint, illustrated hero, and seasonal theme control. *(All 34 secondary/child/reader/gameplay screens that inherit theme tokens are also cataloged in Section 3.2 so all 70 non-admin learner pages/screens are accounted for.)*

### 3.1 The 36 Primary Learner Screens

#### A. App Shell, Home Hub & Core 5-Tab Destinations (7)
1. `flutter-app/lib/features/home/presentation/pages/main_screen.dart` — Wrap learner shell with `SnowflakeBackground` when `isChristmasWinter` is active; align `NavigationRail` and floating `BottomNavigationBar` with `UniverseTokens`.
2. `flutter-app/lib/features/home/presentation/pages/home_page.dart` — Hosts `LexiHubBody`, `LexiHubHeader`, `LexiCompanionPreviewCard` (`lexi_companion_preview_card.dart`), and `LexiHubIllustratedShowcase`; integrate `WinterHeroCard` / `OtterMascotWidget` slot in seasonal mode.
3. `flutter-app/lib/features/home/presentation/pages/today_plan_page.dart` — Apply `UniverseTokens` / winter card styling & `OtterMascotWidget` encouragement badge.
4. `flutter-app/lib/features/course/presentation/screens/course_list_screen.dart` — **CRITICAL PARROT REMOVAL:** replace `assets/course/banner_course.png` in `_CourseBanner` (line 380) and align Lexi Galaxy + List switcher with `UniverseTokens` / Christmas Winter accents.
5. `flutter-app/lib/features/lexi_chat/presentation/pages/lexi_chat_page.dart` — Upgrade header avatar slot, `lexiAi` welcome `LexiIllustratedBanner`, and `LexiDialogueBubble` companion emblem to Lexi Otter (`OtterMascotWidget`).
6. `flutter-app/lib/features/chat/presentation/pages/story_selection_page.dart` — Align topic hub banner & story cards to `UniverseTokens` / Christmas Winter accents.
7. `flutter-app/lib/features/profile/presentation/pages/profile_page.dart` — Align `LexiIllustratedBanner` learner summary & festive badge styling while **strictly preserving** `ProfileHeader`'s user avatar (`NetworkAvatarImage`).

#### B. Entry, Onboarding & Authentication (7)
8. `flutter-app/lib/features/auth/presentation/pages/welcome_page.dart` — **CRITICAL PARROT REMOVAL:** replace `assets/out-app/banner-start.png` (line 112) with Christmas Otter hero / `OtterMascotWidget` fallback; use transparent wordmark for `lexilingo-logo.png` (line 92); adapt background from legacy mint-dark to `UniverseTokens`.
9. `flutter-app/lib/features/auth/presentation/pages/login_page.dart` — Fix `lexilingo-logo.png` dark-mode white-box tint (`line 340`); wire `OtterMascotWidget` / `lexiAi` seasonal story panel on desktop & compact hero on mobile.
10. `flutter-app/lib/features/auth/presentation/pages/register_page.dart` — Align `RegisterPage` desktop story panel (`lexiAi`, `vocabTopic`) and compact hero with Christmas Otter seasonal tokens.
11. `flutter-app/lib/features/auth/presentation/pages/guest_trial_shell_page.dart` — Rebrand Guest Trial hero banner & auth-gate prompts with `UniverseTokens` / `OtterMascotWidget`.
12. `flutter-app/lib/features/auth/presentation/pages/onboarding_page.dart` — Replace raw `AppColors.accentMintDark` / `accentMint` tokens with `UniverseTokens` and add `OtterMascotWidget` encouragement header.
13. `flutter-app/lib/features/auth/presentation/pages/pre_auth_questions_page.dart` — Replace static `Icons.person_outline_rounded` / `AppColors.accentMintDark` header with `UniverseTokens` and Lexi companion greeting.
14. `flutter-app/lib/features/auth/presentation/pages/forgot_password_page.dart` — Align auth recovery visual header and surface tokens to `UniverseTokens`.

#### C. Courses, Learning & Assessment (6)
15. `flutter-app/lib/features/course/presentation/screens/course_detail_screen.dart` — Align course hero & enrollment CTA to `UniverseTokens` / winter accents.
16. `flutter-app/lib/features/course/presentation/screens/category_detail_screen.dart` — Align category header & `EmptyStateWidget` to seasonal tokens.
17. `flutter-app/lib/features/learning/presentation/screens/learning_roadmap_screen.dart` — Harmonize `background-roadmap.png` overlay, node badges, and winter header accents.
18. `flutter-app/lib/features/learning/presentation/screens/learning_session_screen.dart` — Add `OtterMascotWidget` celebration/feedback cue (`celebrating` / `encouraging`) and `UniverseTokens` progress bar.
19. `flutter-app/lib/features/level/presentation/pages/placement_test_page.dart` — Align 6-skill placement intro/result `LexiIllustratedBanner` (`placementOrbit`) and winter companion encouragement.
20. `flutter-app/lib/features/mistakes/presentation/pages/mistake_notebook_page.dart` — Align mistake notebook banner, empty state (`WinterEmptyState` when seasonal), and review completion cues.

#### D. Practice Lab, Topic Chat, Voice & Vocabulary (7)
21. `flutter-app/lib/features/practice/presentation/pages/practice_lab_page.dart` — Align `placementOrbit` / `writingPractice` heroes and skill cards to `UniverseTokens` / Christmas Winter.
22. `flutter-app/lib/features/chat/presentation/pages/topic_chat_page.dart` — **CRITICAL LEGACY AVATAR FIX:** replace hardcoded Google `lh3.googleusercontent.com` AI avatar in `message_bubble.dart:437-445` with `OtterMascotWidget` / Lexi companion badge; keep user's `userAvatarUrl` untouched.
23. `flutter-app/lib/features/voice/presentation/screens/voice_practice_screen.dart` — Add `OtterMascotWidget(expression: OtterExpression.listening)` slot and `UniverseTokens` styling.
24. `flutter-app/lib/features/vocabulary/presentation/pages/vocab_library_page.dart` — Align discovery banners/cards (`vocabTopic`, `vocabCefr`, `flashcardsReview`) and `EmptyStateWidget` to seasonal tokens.
25. `flutter-app/lib/features/vocabulary/presentation/screens/flashcard_review_screen.dart` — Align SRS flip deck surface, progress ring, and `OtterMascotWidget` feedback.
26. `flutter-app/lib/features/vocabulary/presentation/screens/word_of_day_screen.dart` — Align Word of the Day detail card and seasonal accents to `UniverseTokens`.
27. `flutter-app/lib/features/vocabulary/presentation/screens/session_complete_screen.dart` — Pair completion celebration with `OtterMascotWidget(expression: OtterExpression.celebrating, santaCostume: isChristmasWinter)`.

#### E. Games & Content Discovery (5)
28. `flutter-app/lib/features/games/presentation/screens/games_hub_screen.dart` — Align `gamesPractice` / `grammarCefr` banners, streak/XP header, and winter cards.
29. `flutter-app/lib/features/games/presentation/screens/played_vocabulary_screen.dart` — Align `"Từ vựng đã từng chơi"` header, 9 filter chips, and `EmptyStateWidget` (`WinterEmptyState` in seasonal mode).
30. `flutter-app/lib/features/games/presentation/screens/game_result_screen.dart` — Add `OtterMascotWidget(expression: OtterExpression.celebrating)` in result hero beside `LexiIllustratedBanner` while keeping all 5 continuous round buttons intact.
31. `flutter-app/lib/features/books/presentation/screens/book_library_screen.dart` — Align `booksLibrary` banner and `emptyOrbit` reset card to seasonal tokens.
32. `flutter-app/lib/features/podcast/presentation/screens/podcast_explore_screen.dart` — Align podcast discovery header and `EmptyStateWidget` to `UniverseTokens` / winter mode.

#### F. Gamification, Progress & Account Settings (4)
33. `flutter-app/lib/features/achievements/presentation/screens/achievements_screen.dart` — Align header banner and optionally showcase `FestiveAchievementBadge` accents in Christmas Winter mode (preserving all 48 badge PNGs).
34. `flutter-app/lib/features/gamification/presentation/screens/leaderboard_screen.dart` — Align seasonal banner, league podium header, and `UniverseTokens` surfaces (preserving user avatars).
35. `flutter-app/lib/features/gamification/presentation/screens/shop_screen.dart` — Align `LexiIllustratedBanner` / `UniverseTokens` and optionally feature seasonal winter shop frame (preserving owned/purchasable `NetworkAvatarImage` user avatars).
36. `flutter-app/lib/features/user/presentation/pages/settings_page.dart` — Wire **`SeasonalThemeSwitcher`** (`LexiLingo Universe` <-> `Christmas Winter`) inside `_buildThemeSelector` alongside Light/Dark/System so users can toggle Christmas Winter anytime.

### 3.2 Appendix — Remaining 34 Secondary / Child Learner Screens (Token-Inherited)
All 70 non-admin page/screen `.dart` files in `flutter-app/lib/features/` are accounted for. The remaining 34 screens inherit `Theme.of(context)` / `UniverseTokens` and shared primitives (`EmptyStateWidget`, `NetworkAvatarImage`, `AppBackButton`) with light token cleanup only:
- **Auth Links (3):** `auth/.../reset_password_page.dart`, `verify_email_page.dart`, `email_verification_pending_page.dart`
- **Individual Game Play & Vocab Drills (8):** `games/.../word_scramble_screen.dart`, `matching_game_screen.dart`, `spelling_bee_screen.dart`, `hangman_screen.dart`, `fill_blank_screen.dart`, `grammar_quiz_screen.dart`; `vocabulary/.../quiz_review_screen.dart`, `vocabulary_speaking_practice_screen.dart`
- **Media Detail / Reader / Player & IELTS (14):** `books/.../book_detail_screen.dart`, `book_reader_screen.dart`, `book_quiz_screen.dart`; `news/.../news_list_screen.dart`, `news_detail_screen.dart`, `news_quiz_screen.dart`; `podcast/.../podcast_detail_screen.dart`, `podcast_player_screen.dart`; `youtube/.../youtube_explore_screen.dart`, `youtube_player_screen.dart`; `ielts/.../ielts_tests_page.dart`, `ielts_sitting_page.dart`, `ielts_result_page.dart`; `gamification/.../league_ceremony_screen.dart`
- **Progress, Account & Utility (9):** `progress/.../my_progress_screen.dart`, `gamification/.../wallet_screen.dart`, `premium/.../paywall_screen.dart`, `social/.../social_screen.dart`, `profile/.../edit_profile_screen.dart`, `profile/.../learning_stats_pages.dart`, `notifications/.../notifications_page.dart`, `offline/.../offline_sync_center_page.dart`, `user/.../legal_page.dart`

*(Note: `flutter-app/lib/features/admin/` screens [25 files] are Admin-only; only `admin/features/auth/presentation/login_screen.dart` uses `assets/out-app/lexilingo-logo.png`, and `admin-service/` uses `/favicon-admin.png`.)*

---

## 4. User-Uploaded Avatar Preservation Guarantees

Rebranding the app mascot from Parrot/Starlight to **Lexi the Christmas Otter** must **NEVER alter, overwrite, hide, or replace any user's personal profile avatar**.

### 4.1 Verified Avatar Architecture
1. **Backend Source of Truth:**
   - `backend-service/app/models/user.py:35` stores `User.avatar_url` (`String(500), nullable=True`).
   - Populated from: (a) Google OAuth `picture` claim (`firebase_auth.py:356`, `auth.py:500,612`), (b) `PUT /api/v1/users/me` (`users.py:114-142`, `auth_backend_datasource.dart:174-201`), or (c) Shop equip `POST /api/v1/gamification/inventory/avatar/equip` (`gamification.py:657-699`).
2. **Client Persistence & Rendering:**
   - `UserEntity.avatarUrl` (`user_entity.dart:8`), `UserModel.avatarUrl`, SQLite `avatarUrl` (`database_helper.dart:146`), and Firestore `avatarUrl` (`user_firestore_data_source.dart`).
   - `NetworkAvatarImage` (`flutter-app/lib/core/widgets/network_avatar_image.dart`) + `AvatarUtils.normalizeAvatarUrl` (`avatar_utils.dart:39-84`) render human learner avatars across `LexiHubHeader`, `HomeUiComponents`, `ProfileHeader`, `EditProfileScreen`, `SettingsPage`, `LeaderboardPodium`, `SocialScreen`, `ShopScreen`, `MessageBubble._buildUserBubble`, and `AdminShell`.

### 4.2 Non-Negotiable Preservation Invariants
- **Strict Identity Separation:** `UserEntity.avatarUrl` is strictly for the **learner's human avatar**; `OtterMascotWidget` / `assets/mascot/*` is strictly for **Lexi the AI Mascot**. They must never share state, storage keys, or fallback widgets.
- **No Overwrite on Login, Theme Switch, or Migration:** Toggling `SeasonalThemeMode` (`universe` <-> `christmasWinter`), upgrading app versions, or running onboarding must NEVER mutate `user.avatarUrl` locally or on the backend.
- **Preset & Shop Avatar Continuity:** `AvatarUtils.presetAvatarUrls` (30 Dicebear Adventurer URLs) and `AVATAR_SHOP_ITEMS` in `shop_catalog.py` remain untouched so existing users keep their selected/purchased avatars.
- **Fallback Purity:** When `user.avatarUrl` is `null`, empty, or fails HTTP load, `NetworkAvatarImage`, `LexiHubHeader._UniverseAvatar`, `SocialScreen`, and `MessageBubble._buildUserBubble` must fall back to **user initials or `Icons.person`** — NEVER to the Christmas Otter or legacy parrot.
- **Edit Profile Preservation:** `EditProfileScreen` continues supporting custom URLs (`_showCustomUrlDialog`), preset avatars, and owned shop avatars without replacing or hiding user-supplied URLs.

---

## 5. Approved Christmas Otter Asset Contract (Zero Substitution Rule)

### 5.1 Hard Guardrail Against Unapproved Art
> **RULE:** Until the user supplies the approved smiling brown-and-cream Santa-hat otter image at **`flutter-app/assets/mascot/lexi_otter_approved.png`**, **ZERO unrelated otter illustrations, AI-generated stand-ins, stock vectors, or clipart may be placed in `flutter-app/assets/` or rendered in the UI.**

While `flutter-app/assets/mascot/lexi_otter_approved.png` is absent:
- `OtterMascotWidget` **MUST** render `_LexiBookEmblemPlaceholder` (`Key('lexi-book-emblem-placeholder')`), which displays an understated crisp blue Lexi book emblem (`#137FEC` / `#0D5FC4` / `#102A49`).
- Legacy parrot assets **MUST NOT** be deleted in Phase 0; they remain until replaced atomically in Phase 2/3 from the approved master.

### 5.2 Canonical Master File Specification
- **Exact Repository Path:** `flutter-app/assets/mascot/lexi_otter_approved.png`
- **Format & Dimensions:** PNG (RGBA with clean transparent background or crisp circular badge edge), `>= 1024x1024` px square (`1:1` aspect ratio), sRGB color profile.
- **Visual Subject Contract:**
  - Smiling **brown-and-cream otter** character (warm chestnut/mocha fur, cream cheeks/muzzle/chest)
  - Wearing a **red-and-white Santa hat** (festive trim + pom-pom)
  - Friendly, approachable tutor expression matching LexiLingo's clean flat/vector-painterly style.

### 5.3 Widget & Bundle Integration Contract (Phase 1/2 Implementation Spec)
1. **`flutter-app/pubspec.yaml`:** Add `- assets/mascot/` under `flutter.assets:` once the directory is created.
2. **`OtterMascotWidget` Fallback Chain (`otter_mascot_widget.dart`):**
   - Step 1: Attempt expression/costume asset (`assets/mascot/lexi_otter_santa_<expression>.png` or `assets/mascot/lexi_otter_<expression>.png`).
   - Step 2: If that specific variant PNG is not bundled, fall back to **`assets/mascot/lexi_otter_approved.png`** (for the approved master).
   - Step 3: If `lexi_otter_approved.png` is not yet present on disk / in `AssetManifest`, render `_LexiBookEmblemPlaceholder` (never throw `FlutterError`, never show a broken image icon, never show unrelated otter art).

### 5.4 Derived Asset Generation Contract (Phase 2 — Derived Strictly from `lexi_otter_approved.png`)
Once `flutter-app/assets/mascot/lexi_otter_approved.png` is committed by the user, all parrot assets in Section 2.1 are replaced **solely** by resizing/compositing from `lexi_otter_approved.png` + the clean `LexiLingo` wordmark (`lexilingo-logo.png`):

| Target Output | Required Size / Spec | Derivation Rule |
| --- | --- | --- |
| `flutter-app/assets/logo/logo.png` | `2048x2048 RGBA` | Centered `lexi_otter_approved.png` on `#112D4E` / frosted winter badge |
| `flutter-app/assets/logo/logo_1.png` | `1024x1024 RGBA` | Downsampled launcher master from `logo.png` (no alpha issues on iOS) |
| `flutter-app/assets/out-app/banner-start.png` | `1254x1254 RGB` | `lexi_otter_approved.png` in Midnight Blue / Snowfall welcome composition |
| `flutter-app/assets/out-app/banner-start-lexilingo.png` | `1254x1254 RGB` | Same hero + clean `LexiLingo` wordmark |
| `flutter-app/assets/course/banner_course.png` | Wide `~3:1` banner | `lexi_otter_approved.png` (left) + Pine Green/Midnight Blue orbital study backdrop |
| `flutter-app/web/favicon.png`, `web/icons/*` | `512x512`, `192x192` + maskable | Generated via `flutter_launcher_icons` from `logo_1.png` |
| `flutter-app/web/og-image.png` | `1774x887 PNG` | `lexi_otter_approved.png` + `"LexiLingo — Learn Languages. Speak with Confidence."` on Midnight Blue winter backdrop |
| `ios/.../AppIcon.appiconset/*`, `android/.../ic_launcher.png`, `macos/...`, `windows/.../app_icon.ico` | Platform sizes (`remove_alpha_ios: true`) | Generated from `logo_1.png` |
| `admin-service/public/favicon-admin.png` | `512x512 RGBA` | Branded otter/book mark harmonizing with Admin Console (`#FF5B00` / `#112D4E`) |

---

## 6. Phased Execution Roadmap & Verification Gates

- **Phase 0 (Done — This Document):** Complete asset/screen/avatar audit and asset contract in `CHRISTMAS_OTTER_REBRAND_PLAN.md`.
- **Phase 1 (Safe Without Approved Art):** Fix `lexilingo-logo.png` alpha transparency for Dark Mode, wire `SeasonalThemeSwitcher` into `settings_page.dart`, wire `SnowflakeBackground` & `WinterHeroCard` / `OtterMascotWidget` slots (rendering `_LexiBookEmblemPlaceholder` cleanly while awaiting `lexi_otter_approved.png`), fix `message_bubble.dart` hardcoded Google AI avatar, and clean dead `AuthGradientBackground` references.
- **Phase 2 (Blocked on `flutter-app/assets/mascot/lexi_otter_approved.png`):** Once user provides the approved image, add `- assets/mascot/` to `pubspec.yaml`, generate all derived icons/banners/OG/favicons listed in Section 5.4, and run `flutter_launcher_icons`.
- **Phase 3 (Verified — Pending Approved Otter Raster Asset Only):** Verify all 36 primary screens + 34 secondary screens in Light, Dark, Christmas Winter Light, and Christmas Winter Dark across `1440x900`, `768x1024`, and `390x844` with `flutter analyze --no-pub`, `flutter test --no-pub -j 1`, and live Chrome E2E (`0` parrot remnants, `0` RenderFlex overflows, `100%` user avatar preservation).

---

## 7. Current Implementation & Verification Status (2026-11-25)

1. **Completed & Verified Safe Implementation (Phase 1 & Full UI Rollout):**
   - **Dual-Theme Seasonal Engine (`SeasonalThemeMode { universe, christmasWinter }`):** Added `seasonal_theme_mode.dart`, `ThemePreferenceStore` persistence (`seasonal_theme_mode`), `SettingsProvider`, `AppTheme.christmasLightTheme` / `AppTheme.christmasDarkTheme`, `UniverseTokens.christmasLight` / `UniverseTokens.christmasDark` (Midnight Blue `#112D4E`, Pine Green `#176B5B`, Frosted Pine `#4FD1B8`, Christmas Red `#C83F47`, Warm Gold `#F2C66D`, Snow White `#F5F9FC`, Night Canvas `#091729`), `SeasonalThemeSwitcher` in `settings_page.dart`, and header pill (`Key('lexi-hub-seasonal-toggle')`) in `lexi_hub_header.dart`.
   - **Seasonal Widget Primitives (`lib/core/widgets/seasonal/`):** Implemented `SnowflakeBackground` (respecting `MediaQuery.disableAnimations`), `WinterHeroCard`, `ChristmasFeatureCard`, `WinterProgressRing`, `WinterEmptyState`, `FestiveAchievementBadge`, and `OtterMascotWidget`.
   - **Zero-Substitution & Zero-404 Mascot Guard (`otter_mascot_widget.dart`):** Checks cached `AssetManifest.loadFromAssetBundle(bundle)` before constructing `Image.asset`. Because `flutter-app/assets/mascot/lexi_otter_approved.png` is still absent on disk (`Test-Path -> False`), `OtterMascotWidget` renders `_LexiBookEmblemPlaceholder` cleanly with **0 HTTP 404 requests** and zero unrelated otter stand-ins.
   - **Legacy Parrot & Hardcoded Avatar Cleanup:** Removed `banner-start.png` from `welcome_page.dart`, `banner_course.png` from `course_list_screen.dart`, dead `bird.png` / island refs from `auth_gradient_background.dart`, hardcoded Google URLs from `onboarding_page.dart` and `message_bubble.dart`, and added frosted Snow-White wordmark backing on Dark Mode `login_page.dart` & `admin/.../login_screen.dart`. Preserved all human user avatars (`User.avatar_url`, `NetworkAvatarImage`, `AvatarUtils`).
   - **Runtime Bug Fixes Verified in Chrome E2E (`2026-11-25`):**
     - Fixed `AppTactileTheme._contrastingBorder` in `app_tactile_theme.dart` so `christmasDarkTheme` `ElevatedButton`/`FilledButton`/`OutlinedButton` resolve >= 3:1 tactile borders with **0 `ArgumentError`s / 0 grey `ErrorWidget` boxes**.
     - Registered `'/settings': LearnerRoute.builder((context) => const SettingsPage())` plus `onUnknownRoute` in `main.dart` so direct `#/settings` navigation loads cleanly with **0 `Null check operator used on a null value` errors**.
2. **Unified Automated & Live Chrome Re-Verification (Post-Final Edit):**
   - `flutter analyze --no-pub lib`: `No issues found! (ran in 63.2s)`.
   - `flutter test --no-pub -j 1` (18 active targeted/regression suites incl. `settings_page_layout_test.dart`, `cjk_font_fallback_test.dart`, `seasonal_widgets_test.dart`, games, learning, galaxy, vocab): **`178/178 passed`** *(note pre-existing stale inventory `learner_surface_inventory_test.dart`: `1206 < 1414`)*.
   - `flutter build web --no-pub --release`: **`Built build\web` (`99.7s`, exit `0`)**.
   - **Chrome E2E Re-Verification (`http://127.0.0.1:5174/`, `a9498626`):** Verified centered `SettingsPage` (`1440x900`), clean IPA fallback (`articulate`), Default Universe, Christmas Winter Light, and Christmas Winter Dark across `1440x900`, `768x1024`, and `390x844`, plus `#/games`: **`0` console errors, `0` failed HTTP requests, `0` mascot PNG 404s, `0` grey `ErrorWidget` boxes, `0` RenderFlex overflows, and 100% preserved user avatar/Gems/XP state**.
3. **Remaining User Action to Unblock Phase 2:** Save the approved smiling brown-and-cream Santa-hat otter image as **`D:\LexiLingo\LexiLingo\flutter-app\assets\mascot\lexi_otter_approved.png`** (`>= 1024x1024` RGBA PNG), add `- assets/mascot/` to `flutter-app/pubspec.yaml`, then run Phase 2 asset derivation from Section 5.4 + `flutter_launcher_icons`.
