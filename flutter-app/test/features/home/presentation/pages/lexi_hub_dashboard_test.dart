import 'dart:convert';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/user/presentation/pages/settings_page.dart';
import 'package:lexilingo_app/features/auth/domain/entities/user_entity.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/inventory_item.dart';
import 'package:lexilingo_app/features/gamification/presentation/providers/gamification_provider.dart';
import 'package:lexilingo_app/features/home/data/models/promo_banner.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/home/presentation/providers/promo_banner_provider.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_body.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_hero_card.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_illustrated_showcase.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_orbit_telemetry_card.dart';
import 'package:lexilingo_app/features/level/domain/entities/level_entity.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/level_provider.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/notifications/presentation/providers/notification_provider.dart';
import 'package:lexilingo_app/features/progress/domain/entities/daily_challenge_entity.dart';
import 'package:lexilingo_app/features/progress/domain/entities/streak_entity.dart';
import 'package:lexilingo_app/features/progress/domain/entities/weekly_progress_entity.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/daily_challenges_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _StubHomeProvider extends ChangeNotifier implements HomeProvider {
  _StubHomeProvider({
    this.enrolled = const [],
    this.featured = const [],
  });

  final List<CourseEntity> enrolled;
  final List<CourseEntity> featured;

  @override
  List<CourseEntity> get enrolledCourses => enrolled;

  @override
  List<CourseEntity> get featuredCourses => featured;

  @override
  String get userName => 'Alex Nguyen';

  @override
  int get totalXP => 240;

  @override
  int get streakDays => 3;

  @override
  int get dailyXP => 30;

  @override
  int get dailyGoalXP => 50;

  @override
  double get dailyProgressPercentage => 0.6;

  @override
  bool get isLoading => false;

  @override
  bool get isLoadingWordOfDay => false;

  @override
  VocabularyItemEntity? get wordOfDay => null;

  @override
  String? get errorMessage => null;

  @override
  WeeklyProgressEntity get weeklyProgress => WeeklyProgressEntity(
    weekProgress: List.generate(
      7,
      (i) => DailyProgressEntity(
        day: ['M', 'T', 'W', 'T', 'F', 'S', 'S'][i],
        date: DateTime(2026, 11, 18 + i),
        xpEarned: i < 3 ? 25 : 0,
        lessonsCompleted: i < 3 ? 1 : 0,
        studyTimeMinutes: i < 3 ? 10 : 0,
        vocabularyReviewed: i < 3 ? 2 : 0,
        goalMet: false,
        isToday: i == 2,
      ),
    ),
    totalXP: 75,
    totalLessons: 3,
    totalStudyTime: 30,
    daysActive: 3,
    currentStreak: 3,
    longestStreak: 7,
    weekGoalProgress: 0.4,
  );

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubAuthProvider extends ChangeNotifier implements AuthProvider {
  @override
  UserEntity? get currentUser => UserEntity(
    id: 'user-1',
    username: 'alex',
    email: 'alex@lexilingo.test',
    displayName: 'Alex Nguyen',
    createdAt: DateTime(2026, 1, 1),
  );

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubLevelProvider extends ChangeNotifier implements LevelProvider {
  @override
  LevelStatus get levelStatus => const LevelStatus(
    currentTier: LevelTier(
      code: 'B1',
      name: 'Intermediate',
      minXP: 0,
      maxXP: 500,
      colorHex: '#0D9488',
      iconIdentifier: 'star',
    ),
    totalXP: 240,
    xpInCurrentLevel: 40,
    xpToNextLevel: 120,
    progressPercentage: 0.33,
  );

  @override
  int get displayLevel => 6;

  @override
  String get proficiencyLevel => 'B1';

  @override
  String get rankName => 'Silver';

  @override
  int get displayXpInLevel => 40;

  @override
  int get displayXpForNextLevel => 120;

  @override
  double get displayLevelProgress => 0.33;

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubStreakProvider extends ChangeNotifier implements StreakProvider {
  @override
  StreakEntity? get streak => const StreakEntity(
    currentStreak: 3,
    longestStreak: 7,
    totalDaysActive: 14,
    freezeCount: 1,
    isActiveToday: true,
    streakAtRisk: false,
    weeklyActivity: [true, true, true, false, false, false, false],
  );

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubGamificationProvider extends ChangeNotifier
    implements GamificationProvider {
  @override
  int get gems => 120;

  @override
  List<InventoryItemEntity> get activeBoosts => const [];

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubNotificationProvider extends ChangeNotifier
    implements NotificationProvider {
  @override
  int get unreadCount => 2;

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubDailyChallengesProvider extends ChangeNotifier
    implements DailyChallengesProvider {
  @override
  Future<void> loadChallenges({bool forceRefresh = false}) async {}

  @override
  List<DailyChallengeEntity> get challenges => const [];

  @override
  bool get isLoading => false;

  @override
  int get totalChallenges => 0;

  @override
  int get completedCount => 0;

  @override
  bool get allCompleted => false;

  @override
  String? get errorMessage => null;

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubProficiencyProvider extends ChangeNotifier
    implements ProficiencyProvider {
  @override
  List<SkillScore> get weakestSkills => const [];

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubPromoBannerProvider extends ChangeNotifier
    implements PromoBannerProvider {
  @override
  PromoBanner? get visibleBanner => null;

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubSettingsProvider extends ChangeNotifier implements SettingsProvider {
  _StubSettingsProvider({
    SeasonalThemeMode initialSeasonal = SeasonalThemeMode.universe,
    String initialTheme = 'light',
  }) : _seasonalThemeMode = initialSeasonal,
       _theme = initialTheme;

  SeasonalThemeMode _seasonalThemeMode;
  String _theme;

  @override
  int get dailyGoalXP => 50;

  @override
  String get theme => _theme;

  @override
  SeasonalThemeMode get seasonalThemeMode => _seasonalThemeMode;

  @override
  bool get isChristmasWinter => _seasonalThemeMode.isChristmasWinter;

  bool _snowEffectsEnabled = true;
  bool _seasonalAnimationsEnabled = true;
  bool _seasonalMusicEnabled = false;

  @override
  bool get snowEffectsEnabled => _snowEffectsEnabled;

  @override
  bool get seasonalAnimationsEnabled => _seasonalAnimationsEnabled;

  @override
  bool get seasonalMusicEnabled => _seasonalMusicEnabled;

  @override
  Future<void> setSnowEffectsEnabled(bool enabled) async {
    _snowEffectsEnabled = enabled;
    notifyListeners();
  }

  @override
  Future<void> setSeasonalAnimationsEnabled(bool enabled) async {
    _seasonalAnimationsEnabled = enabled;
    notifyListeners();
  }

  @override
  Future<void> setSeasonalMusicEnabled(bool enabled) async {
    _seasonalMusicEnabled = enabled;
    notifyListeners();
  }

  @override
  bool get isLoading => false;

  @override
  bool get notificationEnabled => true;

  @override
  String get notificationTime => '09:00';

  @override
  bool get soundEnabled => true;

  @override
  bool get pushReminderEnabled => true;

  @override
  bool get emailReminderEnabled => false;

  @override
  int get emailCadenceDays => 7;

  @override
  int get reminderMinDueCount => 1;

  @override
  Future<void> loadSettings(String userId, [BuildContext? context]) async {}

  @override
  Future<void> updateTheme(String theme) async {
    _theme = theme;
    notifyListeners();
  }

  @override
  Future<void> setSeasonalThemeMode(SeasonalThemeMode mode) async {
    _seasonalThemeMode = mode;
    notifyListeners();
  }

  @override
  Future<void> toggleSeasonalTheme() async {
    _seasonalThemeMode = isChristmasWinter
        ? SeasonalThemeMode.universe
        : SeasonalThemeMode.christmasWinter;
    notifyListeners();
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

CourseEntity _sampleCourse({required String id, double? progress}) {
  return CourseEntity(
    id: id,
    title: 'A1 - English Foundations',
    description: 'Essential grammar and daily expressions.',
    language: 'en',
    level: 'A1',
    tags: const ['grammar', 'foundations'],
    totalLessons: 6,
    totalXp: 150,
    estimatedDuration: 45,
    isPublished: true,
    createdAt: DateTime(2026, 1, 1),
    updatedAt: DateTime(2026, 1, 1),
    isEnrolled: progress != null,
    userProgress: progress,
  );
}

class _LocalJsonAssetLoader extends AssetLoader {
  const _LocalJsonAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async {
    final file = File('$path/${locale.languageCode}.json');
    if (!file.existsSync()) return {};
    return jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  }
}

Future<void> _pumpLexiHub(
  WidgetTester tester, {
  required Size viewportSize,
  bool darkMode = false,
  SeasonalThemeMode seasonalMode = SeasonalThemeMode.universe,
  _StubSettingsProvider? settingsProvider,
  NavigatorObserver? navigatorObserver,
}) async {
  tester.view.devicePixelRatio = 1.0;
  tester.view.physicalSize = viewportSize;
  addTearDown(tester.view.resetDevicePixelRatio);
  addTearDown(tester.view.resetPhysicalSize);

  final course = _sampleCourse(id: 'course-a1', progress: 40);
  final effectiveSettings =
      settingsProvider ?? _StubSettingsProvider(initialSeasonal: seasonalMode);

  await tester.pumpWidget(
    EasyLocalization(
      supportedLocales: const [Locale('en'), Locale('vi')],
      path: 'assets/i18n',
      fallbackLocale: const Locale('en'),
      startLocale: const Locale('en'),
      assetLoader: const _LocalJsonAssetLoader(),
      child: Builder(
        builder: (locContext) {
          return MultiProvider(
            providers: [
              ChangeNotifierProvider<HomeProvider>.value(
                value: _StubHomeProvider(
                  enrolled: [course],
                  featured: [course],
                ),
              ),
              ChangeNotifierProvider<AuthProvider>.value(
                value: _StubAuthProvider(),
              ),
              ChangeNotifierProvider<LevelProvider>.value(
                value: _StubLevelProvider(),
              ),
              ChangeNotifierProvider<StreakProvider>.value(
                value: _StubStreakProvider(),
              ),
              ChangeNotifierProvider<GamificationProvider>.value(
                value: _StubGamificationProvider(),
              ),
              ChangeNotifierProvider<NotificationProvider>.value(
                value: _StubNotificationProvider(),
              ),
              ChangeNotifierProvider<DailyChallengesProvider>.value(
                value: _StubDailyChallengesProvider(),
              ),
              ChangeNotifierProvider<ProficiencyProvider>.value(
                value: _StubProficiencyProvider(),
              ),
              ChangeNotifierProvider<PromoBannerProvider>.value(
                value: _StubPromoBannerProvider(),
              ),
              ChangeNotifierProvider<SettingsProvider>.value(
                value: effectiveSettings,
              ),
            ],
            child: Consumer<SettingsProvider>(
              builder: (context, settings, _) {
                return MaterialApp(
                  locale: locContext.locale,
                  supportedLocales: locContext.supportedLocales,
                  localizationsDelegates: locContext.localizationDelegates,
                  theme: AppTheme.lightThemeFor(settings.seasonalThemeMode),
                  darkTheme: AppTheme.darkThemeFor(settings.seasonalThemeMode),
                  themeMode: darkMode ? ThemeMode.dark : ThemeMode.light,
              navigatorObservers: [
                if (navigatorObserver != null) navigatorObserver,
              ],
              routes: {
                '/lexi': (_) => const Scaffold(body: Text('Lexi AI Route')),
                '/courses': (_) => const Scaffold(body: Text('Courses Route')),
                '/vocabulary/review': (_) => const Scaffold(body: Text('Vocab')),
                '/podcast': (_) => const Scaffold(body: Text('Podcast')),
                '/youtube': (_) => const Scaffold(body: Text('YouTube')),
                '/news': (_) => const Scaffold(body: Text('News')),
                '/games': (_) => const Scaffold(body: Text('Games')),
                '/books': (_) => const Scaffold(body: Text('Books')),
                '/practice-lab': (_) => const Scaffold(body: Text('Practice')),
                '/mistake-notebook': (_) =>
                    const Scaffold(body: Text('Mistakes')),
                '/profile': (_) => const Scaffold(body: Text('Profile')),
                '/today-plan': (_) => const Scaffold(body: Text('Today Plan')),
              },
                  home: const Scaffold(
                    body: SingleChildScrollView(child: LexiHubBody()),
                  ),
                );
              },
            ),
          );
        },
      ),
    ),
  );

  await tester.pump();
  await tester.pump(const Duration(milliseconds: 100));
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  group('UniverseTokens & reusable components', () {
    testWidgets('registers UniverseTokens on lightTheme and darkTheme', (
      tester,
    ) async {
      expect(
        AppTheme.lightTheme.extension<UniverseTokens>(),
        equals(UniverseTokens.light),
      );
      expect(
        AppTheme.darkTheme.extension<UniverseTokens>(),
        equals(UniverseTokens.dark),
      );

      var tapped = false;
      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.darkTheme,
          home: Scaffold(
            body: Column(
              children: [
                const OrbitStatPill(
                  icon: Icons.bolt_rounded,
                  value: '240',
                  label: 'XP',
                  accentColor: Color(0xFFFBBF24),
                ),
                const CosmicProgressRing(progress: 0.65),
                LexiCompanionPreviewCard(
                  level: 6,
                  cefrLevel: 'B1',
                  streakDays: 3,
                  totalXP: 240,
                  stageTitle: 'Orbit Explorer',
                  statusLine: '240 XP earned',
                  ctaLabel: 'Ask Lexi',
                  onChatTap: () => tapped = true,
                ),
              ],
            ),
          ),
        ),
      );

      expect(find.text('240'), findsOneWidget);
      expect(find.text('Orbit Explorer'), findsOneWidget);
      await tester.tap(find.text('Ask Lexi'));
      expect(tapped, isTrue);
      expect(tester.takeException(), isNull);
    });
  });

  group('LexiHubBody responsive viewports', () {
    testWidgets('Desktop 1440x900 renders 2-column Bento grid with 0 overflow', (
      tester,
    ) async {
      await _pumpLexiHub(tester, viewportSize: const Size(1440, 900));

      expect(tester.takeException(), isNull);
      expect(find.text('Alex Nguyen'), findsOneWidget);
      expect(find.text('A1 - English Foundations'), findsWidgets);
      expect(find.text('40%'), findsWidgets);
      expect(find.text('120'), findsOneWidget);
      expect(find.text('240'), findsOneWidget);

      final heroRect = tester.getRect(find.byType(LexiHubHeroCard));
      final orbitRect = tester.getRect(find.byType(LexiHubOrbitTelemetryCard));
      expect(heroRect.left, lessThan(orbitRect.left));

      // LexiHubIllustratedShowcase renders 3-column grid on Desktop.
      expect(find.byType(LexiHubIllustratedShowcase), findsOneWidget);
      expect(find.text('1 courses'), findsOneWidget);
      expect(find.text('Current: B1'), findsOneWidget);

      final grammarCard = find.byKey(
        const ValueKey('showcase-card-grammar-cefr'),
      );
      final vocabTopicCard = find.byKey(
        const ValueKey('showcase-card-vocab-topic'),
      );
      final vocabCefrCard = find.byKey(
        const ValueKey('showcase-card-vocab-cefr'),
      );
      final speakingCard = find.byKey(
        const ValueKey('showcase-card-speaking'),
      );
      expect(grammarCard, findsOneWidget);
      expect(vocabTopicCard, findsOneWidget);
      expect(vocabCefrCard, findsOneWidget);
      expect(speakingCard, findsOneWidget);

      final grammarRect = tester.getRect(grammarCard);
      final vocabTopicRect = tester.getRect(vocabTopicCard);
      final vocabCefrRect = tester.getRect(vocabCefrCard);
      final speakingRect = tester.getRect(speakingCard);

      expect(grammarRect.top, equals(vocabTopicRect.top));
      expect(vocabTopicRect.top, equals(vocabCefrRect.top));
      expect(grammarRect.left, lessThan(vocabTopicRect.left));
      expect(vocabTopicRect.left, lessThan(vocabCefrRect.left));
      expect(speakingRect.top, greaterThanOrEqualTo(grammarRect.bottom));
    });

    testWidgets('Tablet 768x1024 renders paired Bento row cleanly', (
      tester,
    ) async {
      await _pumpLexiHub(
        tester,
        viewportSize: const Size(768, 1024),
        darkMode: true,
      );

      expect(tester.takeException(), isNull);
      final orbitRect = tester.getRect(find.byType(LexiHubOrbitTelemetryCard));
      final companionRect = tester.getRect(
        find.byType(LexiCompanionPreviewCard),
      );
      expect(orbitRect.left, lessThan(companionRect.left));

      // LexiHubIllustratedShowcase renders 2-column grid on Tablet.
      expect(find.byType(LexiHubIllustratedShowcase), findsOneWidget);
      final grammarRect = tester.getRect(
        find.byKey(const ValueKey('showcase-card-grammar-cefr')),
      );
      final vocabTopicRect = tester.getRect(
        find.byKey(const ValueKey('showcase-card-vocab-topic')),
      );
      final vocabCefrRect = tester.getRect(
        find.byKey(const ValueKey('showcase-card-vocab-cefr')),
      );
      expect(grammarRect.top, equals(vocabTopicRect.top));
      expect(grammarRect.left, lessThan(vocabTopicRect.left));
      expect(vocabCefrRect.top, greaterThanOrEqualTo(grammarRect.bottom));
    });

    testWidgets('Mobile 390x844 stacks cleanly and navigates to /lexi', (
      tester,
    ) async {
      await _pumpLexiHub(tester, viewportSize: const Size(390, 844));

      expect(tester.takeException(), isNull);
      final heroRect = tester.getRect(find.byType(LexiHubHeroCard));
      final orbitRect = tester.getRect(find.byType(LexiHubOrbitTelemetryCard));
      expect(heroRect.bottom, lessThanOrEqualTo(orbitRect.top));

      // LexiHubIllustratedShowcase stacks 1-column vertically on Mobile.
      expect(find.byType(LexiHubIllustratedShowcase), findsOneWidget);
      final grammarRect = tester.getRect(
        find.byKey(const ValueKey('showcase-card-grammar-cefr')),
      );
      final vocabTopicRect = tester.getRect(
        find.byKey(const ValueKey('showcase-card-vocab-topic')),
      );
      expect(vocabTopicRect.top, greaterThanOrEqualTo(grammarRect.bottom));
      expect((grammarRect.left - vocabTopicRect.left).abs(), lessThan(1.0));

      final askButtons = find.byIcon(Icons.auto_awesome_rounded);
      expect(askButtons, findsWidgets);
      await tester.tap(askButtons.first);
      await tester.pumpAndSettle();
      expect(find.text('Lexi AI Route'), findsOneWidget);
    });

    testWidgets('Showcase cards cover all 9 destinations and navigate cleanly', (
      tester,
    ) async {
      await _pumpLexiHub(tester, viewportSize: const Size(1440, 900));

      for (final keyId in const [
        'showcase-card-grammar-cefr',
        'showcase-card-vocab-topic',
        'showcase-card-vocab-cefr',
        'showcase-card-speaking',
        'showcase-card-listening',
        'showcase-card-flashcards',
        'showcase-card-books',
        'showcase-card-games',
        'showcase-card-lexi-ai',
      ]) {
        expect(find.byKey(ValueKey(keyId)), findsOneWidget);
      }

      final gamesCard = find.byKey(const ValueKey('showcase-card-games'));
      await tester.ensureVisible(gamesCard);
      await tester.pumpAndSettle();
      await tester.tap(gamesCard);
      await tester.pumpAndSettle();
      expect(find.text('Games'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  });

  group('Christmas Winter seasonal toggle & responsive parity', () {
    testWidgets(
      'LexiHubHeader seasonal toggle switches Universe <-> Winter cleanly at 1440x900, 768x1024, and 390x844 with 0 overflows',
      (tester) async {
        final settings = _StubSettingsProvider();

        // Desktop Light -> toggle to Christmas Winter
        await _pumpLexiHub(
          tester,
          viewportSize: const Size(1440, 900),
          settingsProvider: settings,
        );
        expect(find.text('Universe'), findsOneWidget);
        expect(find.byType(WinterHeroCard), findsNothing);

        await tester.tap(find.byKey(const Key('lexi-hub-seasonal-toggle')));
        await tester.pumpAndSettle();

        expect(settings.isChristmasWinter, isTrue);
        expect(find.text('Winter'), findsOneWidget);
        expect(find.byType(WinterHeroCard), findsOneWidget);
        expect(find.byType(WinterProgressRing), findsWidgets);
        expect(tester.takeException(), isNull);

        // Tablet Dark in Christmas Winter
        await _pumpLexiHub(
          tester,
          viewportSize: const Size(768, 1024),
          darkMode: true,
          settingsProvider: settings,
        );
        expect(find.byType(WinterHeroCard), findsOneWidget);
        expect(find.byType(WinterProgressRing), findsWidgets);
        expect(tester.takeException(), isNull);

        // Mobile Light in Christmas Winter -> toggle back to Universe
        await _pumpLexiHub(
          tester,
          viewportSize: const Size(390, 844),
          settingsProvider: settings,
        );
        expect(find.byType(WinterHeroCard), findsOneWidget);
        await tester.tap(find.byKey(const Key('lexi-hub-seasonal-toggle')));
        await tester.pumpAndSettle();
        expect(settings.isChristmasWinter, isFalse);
        expect(find.byType(WinterHeroCard), findsNothing);
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'SettingsPage mounts SeasonalThemeSwitcher alongside Light/Dark/System without overflow',
      (tester) async {
        tester.view.devicePixelRatio = 1.0;
        tester.view.physicalSize = const Size(390, 844);
        addTearDown(tester.view.resetDevicePixelRatio);
        addTearDown(tester.view.resetPhysicalSize);

        final settings = _StubSettingsProvider();

        await tester.pumpWidget(
          EasyLocalization(
            supportedLocales: const [Locale('en'), Locale('vi')],
            path: 'assets/i18n',
            fallbackLocale: const Locale('en'),
            startLocale: const Locale('en'),
            assetLoader: const _LocalJsonAssetLoader(),
            child: Builder(
              builder: (locContext) {
                return MultiProvider(
                  providers: [
                    ChangeNotifierProvider<AuthProvider>.value(
                      value: _StubAuthProvider(),
                    ),
                    ChangeNotifierProvider<SettingsProvider>.value(
                      value: settings,
                    ),
                  ],
                  child: Consumer<SettingsProvider>(
                    builder: (context, s, _) => MaterialApp(
                      locale: locContext.locale,
                      supportedLocales: locContext.supportedLocales,
                      localizationsDelegates: locContext.localizationDelegates,
                      theme: AppTheme.lightThemeFor(s.seasonalThemeMode),
                      darkTheme: AppTheme.darkThemeFor(s.seasonalThemeMode),
                      home: const SettingsPage(),
                    ),
                  ),
                );
              },
            ),
          ),
        );
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 250));

        final switcherFinder = find.byType(SeasonalThemeSwitcher);
        await tester.scrollUntilVisible(switcherFinder, 250);
        await tester.pumpAndSettle();

        expect(find.byKey(const Key('settings-theme-light')), findsOneWidget);
        expect(find.byKey(const Key('settings-theme-dark')), findsOneWidget);
        expect(find.byKey(const Key('settings-theme-system')), findsOneWidget);
        expect(switcherFinder, findsOneWidget);

        await tester.tap(
          find.byKey(const Key('seasonal-option-christmas-winter')),
        );
        await tester.pumpAndSettle();
        expect(settings.seasonalThemeMode, SeasonalThemeMode.christmasWinter);

        await tester.tap(find.byKey(const Key('seasonal-option-universe')));
        await tester.pumpAndSettle();
        expect(settings.seasonalThemeMode, SeasonalThemeMode.universe);
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'named /settings route via LearnerRoute.builder mounts SettingsPage cleanly without null-check errors',
      (tester) async {
        final settings = _StubSettingsProvider();
        final routes = <String, WidgetBuilder>{
          '/settings': LearnerRoute.builder((context) => const SettingsPage()),
        };

        await tester.pumpWidget(
          EasyLocalization(
            supportedLocales: const [Locale('en'), Locale('vi')],
            path: 'assets/i18n',
            fallbackLocale: const Locale('en'),
            startLocale: const Locale('en'),
            assetLoader: const _LocalJsonAssetLoader(),
            child: Builder(
              builder: (locContext) {
                return MultiProvider(
                  providers: [
                    ChangeNotifierProvider<AuthProvider>.value(
                      value: _StubAuthProvider(),
                    ),
                    ChangeNotifierProvider<SettingsProvider>.value(
                      value: settings,
                    ),
                  ],
                  child: MaterialApp(
                    locale: locContext.locale,
                    supportedLocales: locContext.supportedLocales,
                    localizationsDelegates: locContext.localizationDelegates,
                    theme: AppTheme.lightThemeFor(settings.seasonalThemeMode),
                    darkTheme: AppTheme.darkThemeFor(
                      settings.seasonalThemeMode,
                    ),
                    initialRoute: '/settings',
                    routes: routes,
                    onUnknownRoute: (routeSettings) => MaterialPageRoute<void>(
                      settings: routeSettings,
                      builder: (_) => const Scaffold(body: Text('Fallback')),
                    ),
                  ),
                );
              },
            ),
          ),
        );
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 250));

        expect(find.byType(SettingsPage), findsOneWidget);
        expect(tester.takeException(), isNull);
      },
    );
  });
}
