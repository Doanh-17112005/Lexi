import 'dart:convert';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/features/books/domain/entities/book_entities.dart';
import 'package:lexilingo_app/features/books/presentation/providers/book_provider.dart';
import 'package:lexilingo_app/features/books/presentation/screens/book_library_screen.dart';
import 'package:lexilingo_app/features/books/presentation/widgets/book_card.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/games_hub_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_card.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/streak_indicator.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/xp_progress_bar.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/practice/presentation/pages/practice_lab_page.dart';
import 'package:lexilingo_app/features/progress/domain/entities/daily_challenge_entity.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/daily_challenges_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LocalJsonAssetLoader extends AssetLoader {
  const _LocalJsonAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async {
    final file = File('$path/${locale.languageCode}.json');
    if (!file.existsSync()) return {};
    return jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  }
}

class _StubProficiencyProvider extends ChangeNotifier
    implements ProficiencyProvider {
  _StubProficiencyProvider({
    this.stubLevel = 'B1',
    this.stubWeakest = const [],
  });

  final String stubLevel;
  final List<SkillScore> stubWeakest;

  @override
  String get levelCode => stubLevel;

  @override
  List<SkillScore> get weakestSkills => stubWeakest;

  @override
  bool get isLoading => false;

  @override
  Future<void> loadProfile() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubGamesProvider extends ChangeNotifier implements GamesProvider {
  String stubLevel = 'B1';

  @override
  bool get isLoading => false;

  @override
  String? get error => null;

  @override
  String get selectedLevel => stubLevel;

  @override
  String get selectedGrammarDifficulty => 'hard';

  @override
  void setLevel(String level) {
    stubLevel = level;
    notifyListeners();
  }

  @override
  XPProfile? get xpProfile => const XPProfile(
        userId: 'user-1',
        totalXp: 420,
        numericLevel: 4,
        levelProgressPercent: 60,
        xpForNextLevel: 200,
        currentXpInLevel: 120,
        dailyXpToday: 40,
        dailyCapRemaining: 460,
        streakDays: 5,
      );

  @override
  int get streakDays => 5;

  @override
  int get dailyXpToday => 40;

  @override
  int get dailyCapRemaining => 460;

  @override
  List<LeaderboardUser> get leaderboard => const [];

  @override
  Future<void> loadXPProfile() async {}

  @override
  Future<void> loadLeaderboard() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubDailyChallengesProvider extends ChangeNotifier
    implements DailyChallengesProvider {
  @override
  bool get isLoading => false;

  @override
  List<DailyChallengeEntity> get challenges => [
        DailyChallengeEntity(
          id: 'ch-1',
          title: 'Grammar Sprint',
          description: 'Complete 1 Grammar Quiz round today.',
          icon: 'quiz',
          category: 'grammar',
          target: 1,
          current: 0,
          xpReward: 40,
          isCompleted: false,
          expiresAt: DateTime(2026, 12, 1),
        ),
      ];

  @override
  int get completedCount => 1;

  @override
  int get totalChallenges => 2;

  @override
  bool isRewardClaimed(String challengeId) => false;

  @override
  Future<void> loadChallenges({bool forceRefresh = false}) async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubBookProvider extends ChangeNotifier implements BookProvider {
  _StubBookProvider({
    required this.books,
    this.saved = const [],
  });

  final List<Book> books;
  final List<Book> saved;
  String? _topic;

  @override
  bool get isLoading => false;

  @override
  bool get isSearching => false;

  @override
  String? get error => null;

  @override
  String? get selectedTopic => _topic;

  @override
  String? get selectedCefrLevel => null;

  @override
  List<Book> get recommendedBooks => books;

  @override
  List<Book> get savedBooks => saved;

  @override
  List<Book> get searchResults => const [];

  @override
  List<Book> booksForLevel(String level) {
    return books
        .where((b) => b.cefrLevel == level)
        .where((b) => _topic == null || b.topic == _topic)
        .toList();
  }

  @override
  bool isLoadingMoreForLevel(String level) => false;

  @override
  void setTopicFilter(String? topic) {
    _topic = topic;
    notifyListeners();
  }

  @override
  Future<void> loadRecommendedBooks({String? cefrLevel}) async {}

  @override
  Future<void> loadSavedBooks() async {}

  @override
  Future<void> openBook(Book book) async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

Widget _wrapWithLocaleAndTheme({
  required Widget child,
  required bool darkMode,
  Map<String, WidgetBuilder> routes = const {},
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('en'), Locale('vi')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('en'),
    startLocale: const Locale('en'),
    assetLoader: const _LocalJsonAssetLoader(),
    child: Builder(
      builder: (locContext) {
        return MaterialApp(
          locale: locContext.locale,
          supportedLocales: locContext.supportedLocales,
          localizationsDelegates: locContext.localizationDelegates,
          theme: AppTheme.lightTheme,
          darkTheme: AppTheme.darkTheme,
          themeMode: darkMode ? ThemeMode.dark : ThemeMode.light,
          routes: routes,
          home: child,
        );
      },
    ),
  );
}

void _setViewport(WidgetTester tester, Size size) {
  tester.view.devicePixelRatio = 1.0;
  tester.view.physicalSize = size;
  addTearDown(tester.view.resetDevicePixelRatio);
  addTearDown(tester.view.resetPhysicalSize);
}

List<SkillScore> _weakestSkillsFixture() => const [
      SkillScore(
        skill: SkillType.speaking,
        score: 28,
        confidence: 0.75,
        estimatedLevel: 'A2',
        accuracy: 0.56,
        trend: 'stable',
        exercisesCompleted: 8,
      ),
      SkillScore(
        skill: SkillType.listening,
        score: 34,
        confidence: 0.70,
        estimatedLevel: 'A2',
        accuracy: 0.62,
        trend: 'stable',
        exercisesCompleted: 10,
      ),
    ];

Future<void> _pumpPracticeLab(
  WidgetTester tester, {
  required Size viewportSize,
  bool darkMode = false,
}) async {
  _setViewport(tester, viewportSize);

  await tester.pumpWidget(
    ChangeNotifierProvider<ProficiencyProvider>.value(
      value: _StubProficiencyProvider(
        stubLevel: 'B1',
        stubWeakest: _weakestSkillsFixture(),
      ),
      child: _wrapWithLocaleAndTheme(
        darkMode: darkMode,
        routes: {
          '/vocabulary/review': (_) => const Scaffold(body: Text('Vocab Route')),
          '/podcast': (_) => const Scaffold(body: Text('Podcast Route')),
          '/news': (_) => const Scaffold(body: Text('News Route')),
          '/games': (_) => const Scaffold(body: Text('Games Route')),
          '/lexi': (_) => const Scaffold(body: Text('Lexi Route')),
          '/mistake-notebook': (_) =>
              const Scaffold(body: Text('Mistakes Route')),
        },
        child: const PracticeLabPage(),
      ),
    ),
  );

  await tester.pump();
  await tester.pump(const Duration(milliseconds: 100));
}

Future<void> _pumpGamesHub(
  WidgetTester tester, {
  required Size viewportSize,
  bool darkMode = false,
}) async {
  _setViewport(tester, viewportSize);

  await tester.pumpWidget(
    MultiProvider(
      providers: [
        ChangeNotifierProvider<GamesProvider>.value(
          value: _StubGamesProvider(),
        ),
        ChangeNotifierProvider<DailyChallengesProvider>.value(
          value: _StubDailyChallengesProvider(),
        ),
      ],
      child: _wrapWithLocaleAndTheme(
        darkMode: darkMode,
        child: const GamesHubScreen(),
      ),
    ),
  );

  await tester.pump();
  await tester.pump(const Duration(milliseconds: 700));
}

Future<void> _pumpBookLibrary(
  WidgetTester tester, {
  required Size viewportSize,
  bool darkMode = false,
  _StubBookProvider? provider,
}) async {
  _setViewport(tester, viewportSize);

  final stubProvider = provider ??
      _StubBookProvider(
        books: const [
          Book(
            id: 'b1',
            title: 'Alice in Wonderland',
            author: 'Lewis Carroll',
            cefrLevel: 'A1',
            topic: 'Fantasy',
          ),
          Book(
            id: 'b2',
            title: 'Sherlock Holmes',
            author: 'Arthur Conan Doyle',
            cefrLevel: 'B1',
            topic: 'Mystery',
          ),
        ],
        saved: const [
          Book(
            id: 'b1',
            title: 'Alice in Wonderland',
            author: 'Lewis Carroll',
            cefrLevel: 'A1',
            topic: 'Fantasy',
          ),
        ],
      );

  await tester.pumpWidget(
    ChangeNotifierProvider<BookProvider>.value(
      value: stubProvider,
      child: _wrapWithLocaleAndTheme(
        darkMode: darkMode,
        child: const BookLibraryScreen(),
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

  group('PracticeLabPage illustrated discovery', () {
    testWidgets('Desktop 1440x900 Light renders 3-col skill grid & 0 overflows', (
      tester,
    ) async {
      await _pumpPracticeLab(tester, viewportSize: const Size(1440, 900));

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedBanner), findsNWidgets(2));
      expect(find.text('CEFR B1'), findsOneWidget);
      expect(find.text('Focus'), findsWidgets);

      // Scroll to reveal the All skill labs 3-column grid.
      await tester.scrollUntilVisible(
        find.text('All skill labs'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);

      // First 3 cards of All skill labs sit on a single 3-column row.
      final vocabRect = tester.getRect(
        find.widgetWithText(LexiIllustratedCard, 'Vocabulary').last,
      );
      final speakingRect = tester.getRect(
        find.widgetWithText(LexiIllustratedCard, 'Speaking').last,
      );
      final listeningRect = tester.getRect(
        find.widgetWithText(LexiIllustratedCard, 'Listening').last,
      );
      expect(vocabRect.top, equals(speakingRect.top));
      expect(speakingRect.top, equals(listeningRect.top));
      expect(vocabRect.left, lessThan(speakingRect.left));
      expect(speakingRect.left, lessThan(listeningRect.left));
    });

    testWidgets('Tablet 768x1024 Dark renders 2-col layout with 0 overflows', (
      tester,
    ) async {
      await _pumpPracticeLab(
        tester,
        viewportSize: const Size(768, 1024),
        darkMode: true,
      );

      expect(tester.takeException(), isNull);
      await tester.scrollUntilVisible(
        find.text('Recommended practice'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);

      final rec0 = tester.getRect(find.byType(LexiIllustratedCard).at(0));
      final rec1 = tester.getRect(find.byType(LexiIllustratedCard).at(1));
      expect(rec0.top, equals(rec1.top));
      expect(rec0.left, lessThan(rec1.left));
    });

    testWidgets('Mobile 390x844 stacks 1-col and navigates on skill card tap', (
      tester,
    ) async {
      await _pumpPracticeLab(tester, viewportSize: const Size(390, 844));

      expect(tester.takeException(), isNull);
      await tester.scrollUntilVisible(
        find.text('Listen'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);

      final cards = find.byType(LexiIllustratedCard);
      expect(cards, findsAtLeastNWidgets(2));
      final rec0 = tester.getRect(cards.at(0));
      final rec1 = tester.getRect(cards.at(1));
      expect(rec0.bottom, lessThanOrEqualTo(rec1.top));

      await tester.ensureVisible(find.text('Listen').first);
      await tester.tap(find.text('Listen').first);
      await tester.pumpAndSettle();
      expect(find.text('Podcast Route'), findsOneWidget);
    });
  });

  group('GamesHubScreen illustrated showcase', () {
    testWidgets('Desktop 1440x900 Light keeps XP, 6 games & 2 illustrated cards', (
      tester,
    ) async {
      await _pumpGamesHub(tester, viewportSize: const Size(1440, 900));

      expect(tester.takeException(), isNull);
      expect(find.text('Grammar by CEFR & Challenge'), findsOneWidget);
      expect(find.text('6 Mini-Games & Daily Challenge'), findsOneWidget);
      expect(find.byType(XPProgressBar), findsOneWidget);
      expect(find.byType(StreakIndicator), findsOneWidget);
      expect(find.byType(GameCard), findsNWidgets(6));
      expect(find.text('Hard'), findsWidgets);

      final grammarRect = tester.getRect(find.byType(LexiIllustratedCard).at(0));
      final arenaRect = tester.getRect(find.byType(LexiIllustratedCard).at(1));
      expect(grammarRect.top, equals(arenaRect.top));
      expect(grammarRect.left, lessThan(arenaRect.left));
    });

    testWidgets('Tablet 768x1024 Dark renders cleanly with 0 overflows', (
      tester,
    ) async {
      await _pumpGamesHub(
        tester,
        viewportSize: const Size(768, 1024),
        darkMode: true,
      );

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedCard), findsNWidgets(2));
    });

    testWidgets('Mobile 390x844 stacks illustrated cards vertically', (
      tester,
    ) async {
      await _pumpGamesHub(tester, viewportSize: const Size(390, 844));

      expect(tester.takeException(), isNull);
      final grammarRect = tester.getRect(find.byType(LexiIllustratedCard).at(0));
      final arenaRect = tester.getRect(find.byType(LexiIllustratedCard).at(1));
      expect(grammarRect.bottom, lessThanOrEqualTo(arenaRect.top));
    });
  });

  group('BookLibraryScreen illustrated showcase', () {
    testWidgets('Desktop 1440x900 Light shows real catalog metrics & filters', (
      tester,
    ) async {
      await _pumpBookLibrary(tester, viewportSize: const Size(1440, 900));

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.text('Graded Reading Library'), findsOneWidget);
      expect(find.text('2 books'), findsOneWidget);
      expect(find.text('A1–B1'), findsWidgets);
      expect(find.text('1 saved'), findsWidgets);
      expect(find.byType(BookCard), findsWidgets);

      // Selecting an empty topic renders emptyOrbit reset card without errors.
      await tester.ensureVisible(find.text('Poetry'));
      await tester.tap(find.text('Poetry'));
      await tester.pumpAndSettle();
      expect(find.text('No books loaded for Poetry'), findsOneWidget);

      await tester.tap(find.text('Show all genres'));
      await tester.pumpAndSettle();
      expect(find.text('No books loaded for Poetry'), findsNothing);
    });

    testWidgets('Tablet 768x1024 Dark renders cleanly with 0 overflows', (
      tester,
    ) async {
      await _pumpBookLibrary(
        tester,
        viewportSize: const Size(768, 1024),
        darkMode: true,
      );

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
    });

    testWidgets('Mobile 390x844 Light renders cleanly with 0 overflows', (
      tester,
    ) async {
      await _pumpBookLibrary(tester, viewportSize: const Size(390, 844));

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
    });
  });
}
