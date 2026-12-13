import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/played_vocabulary_repository.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/played_vocabulary_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/played_vocabulary_screen.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _PlayedVocabAssetLoader extends AssetLoader {
  const _PlayedVocabAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      const {};
}

class _FakePlayedVocabularyRepository implements PlayedVocabularyRepository {
  final List<PlayedVocabularyEntry> store;
  String? lastCategory;
  String? lastSort;
  String? lastSearch;
  String? lastGameType;
  String? lastCefr;
  String? lastTopic;
  int addToReviewCalls = 0;
  bool sm2PreservedOnAdd = false;

  _FakePlayedVocabularyRepository(List<PlayedVocabularyEntry> seed)
    : store = List<PlayedVocabularyEntry>.of(seed);

  @override
  Future<PlayedVocabularyPage> getVocabularyHistory({
    String category = 'all',
    String? gameType,
    String? cefrLevel,
    String? topic,
    String? search,
    String sort = 'recent',
    int limit = 20,
    int offset = 0,
  }) async {
    lastCategory = category;
    lastSort = sort;
    lastSearch = search;
    lastGameType = gameType;
    lastCefr = cefrLevel;
    lastTopic = topic;

    Iterable<PlayedVocabularyEntry> filtered = store;
    if (category == 'wrong') {
      filtered = filtered.where((e) => e.hasWrongAttempts);
    } else if (category == 'unknown') {
      filtered = filtered.where((e) => e.isUnknown);
    } else if (category == 'known') {
      filtered = filtered.where((e) => e.isKnown);
    } else if (category == 'needs_review') {
      filtered = filtered.where((e) => e.needsReview);
    } else if (category == 'recent') {
      filtered = filtered.where((e) => e.lastEncounteredAt != null);
    }

    if (gameType != null && gameType.isNotEmpty) {
      filtered = filtered.where(
        (e) => e.lastGameType == gameType || e.gameTypesPlayed.contains(gameType),
      );
    }
    if (cefrLevel != null && cefrLevel.isNotEmpty) {
      filtered = filtered.where((e) => e.cefrLevel == cefrLevel);
    }
    if (topic != null && topic.isNotEmpty) {
      filtered = filtered.where((e) => e.topics.contains(topic));
    }
    if (search != null && search.trim().isNotEmpty) {
      final q = search.trim().toLowerCase();
      filtered = filtered.where(
        (e) =>
            e.word.toLowerCase().contains(q) ||
            e.vietnameseTranslation.toLowerCase().contains(q),
      );
    }

    final list = filtered.toList();
    if (sort == 'most_missed') {
      list.sort((a, b) => b.incorrectAttempts.compareTo(a.incorrectAttempts));
    } else if (sort == 'alpha') {
      list.sort((a, b) => a.word.compareTo(b.word));
    } else {
      list.sort(
        (a, b) => (b.lastEncounteredAt ?? DateTime(2000)).compareTo(
          a.lastEncounteredAt ?? DateTime(2000),
        ),
      );
    }

    final counts = <String, int>{
      'all': store.length,
      'wrong': store.where((e) => e.hasWrongAttempts).length,
      'unknown': store.where((e) => e.isUnknown).length,
      'known': store.where((e) => e.isKnown).length,
      'needs_review': store.where((e) => e.needsReview).length,
      'recent': store.length,
    };

    return PlayedVocabularyPage(
      items: list.skip(offset).take(limit).toList(),
      total: list.length,
      countsByCategory: counts,
      availableTopics: const ['travel', 'business', 'daily'],
      availableCefrLevels: const ['A1', 'A2', 'B1', 'B2'],
      availableGameTypes: const ['word_scramble', 'matching', 'spelling_bee'],
    );
  }

  @override
  Future<PlayedVocabularyEntry?> getVocabularyEntryDetail(String entryId) async {
    return store.where((e) => e.entryId == entryId).firstOrNull;
  }

  @override
  Future<PlayedVocabularyEntry?> updateKnowledgeState(
    String entryId,
    String knowledgeState,
  ) async {
    final idx = store.indexWhere((e) => e.entryId == entryId);
    if (idx < 0) return null;
    final updated = store[idx].copyWith(
      knowledgeState: knowledgeState,
      needsReviewFlag: knowledgeState == 'unknown' ? true : false,
    );
    store[idx] = updated;
    return updated;
  }

  @override
  Future<AddToReviewResult> addToReview(String entryId) async {
    addToReviewCalls++;
    final idx = store.indexWhere((e) => e.entryId == entryId);
    final current = store[idx];
    final hadSchedule = current.inReviewQueue;
    sm2PreservedOnAdd = hadSchedule;
    final updated = current.copyWith(
      inReviewQueue: true,
      sm2Status: current.sm2Status ?? 'learning',
      nextReviewAt: current.nextReviewAt ?? DateTime.utc(2026, 12, 1),
      needsReviewFlag: true,
    );
    store[idx] = updated;
    return AddToReviewResult(
      entryId: entryId,
      added: !hadSchedule,
      alreadyInReview: hadSchedule,
      preservedExistingSchedule: hadSchedule,
      sm2Status: updated.sm2Status,
      nextReviewAt: updated.nextReviewAt,
      updatedEntry: updated,
    );
  }
}

List<PlayedVocabularyEntry> _sampleEntries() => [
  PlayedVocabularyEntry(
    entryId: 'enc-1',
    gameWordId: 'gw-1',
    vocabularyId: 'vocab-1',
    word: 'journey',
    ipa: '/ˈdʒɜː.ni/',
    partOfSpeech: 'noun',
    cefrLevel: 'A2',
    definition: 'An act of travelling from one place to another.',
    vietnameseTranslation: 'chuyến đi',
    examples: const [
      PlayedVocabularyExample(
        en: 'The train journey took three hours.',
        vi: 'Chuyến đi tàu hỏa mất ba tiếng đồng hồ.',
      ),
    ],
    topics: const ['travel'],
    knowledgeState: 'unknown',
    lastResult: 'incorrect',
    totalEncounters: 4,
    correctAttempts: 1,
    incorrectAttempts: 3,
    firstEncounteredAt: DateTime.utc(2026, 11, 20, 8, 0),
    lastEncounteredAt: DateTime.utc(2026, 11, 24, 10, 0),
    lastGameType: 'word_scramble',
    gameTypesPlayed: const ['word_scramble', 'spelling_bee'],
    sm2Status: 'reviewing',
    nextReviewAt: DateTime.utc(2026, 11, 30, 9, 0),
    inReviewQueue: true,
    needsReviewFlag: true,
  ),
  PlayedVocabularyEntry(
    entryId: 'enc-2',
    gameWordId: 'gw-2',
    word: 'achieve',
    ipa: '/əˈtʃiːv/',
    partOfSpeech: 'verb',
    cefrLevel: 'B1',
    definition: 'To successfully reach a goal through effort.',
    vietnameseTranslation: 'đạt được',
    examples: const [
      PlayedVocabularyExample(
        en: 'She worked hard to achieve her goal.',
        vi: 'Cô ấy làm việc chăm chỉ để đạt được mục tiêu.',
      ),
    ],
    topics: const ['business'],
    knowledgeState: 'known',
    lastResult: 'correct',
    totalEncounters: 5,
    correctAttempts: 5,
    incorrectAttempts: 0,
    firstEncounteredAt: DateTime.utc(2026, 11, 18, 9, 0),
    lastEncounteredAt: DateTime.utc(2026, 11, 23, 14, 0),
    lastGameType: 'matching',
    gameTypesPlayed: const ['matching'],
    inReviewQueue: false,
  ),
];

ThemeData _testTheme(Brightness brightness) {
  final isDark = brightness == Brightness.dark;
  return (isDark ? ThemeData.dark(useMaterial3: true) : ThemeData.light(useMaterial3: true))
      .copyWith(
        extensions: [
          isDark ? UniverseTokens.dark : UniverseTokens.light,
        ],
      );
}

Widget _wrapApp({
  required Widget home,
  Brightness brightness = Brightness.light,
  Size viewport = const Size(1280, 900),
  Locale locale = const Locale('vi'),
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: locale,
    useOnlyLangCode: true,
    assetLoader: const _PlayedVocabAssetLoader(),
    child: Builder(
      builder: (context) => MediaQuery(
        data: MediaQueryData(size: viewport),
        child: MaterialApp(
          locale: context.locale,
          supportedLocales: context.supportedLocales,
          localizationsDelegates: context.localizationDelegates,
          theme: _testTheme(Brightness.light),
          darkTheme: _testTheme(Brightness.dark),
          themeMode: brightness == Brightness.dark
              ? ThemeMode.dark
              : ThemeMode.light,
          home: home,
        ),
      ),
    ),
  );
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  group('PlayedVocabularyScreen — 9 categories, search/sort, detail sheet & replay', () {
    testWidgets('renders all 9 categories, search, sort, and sub-facet filters', (tester) async {
      tester.view.physicalSize = const Size(1280, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final repo = _FakePlayedVocabularyRepository(_sampleEntries());
      final provider = PlayedVocabularyProvider(repository: repo);

      await tester.pumpWidget(
        _wrapApp(
          home: PlayedVocabularyScreen(provider: provider),
        ),
      );
      await tester.pumpAndSettle();

      // Title & all 9 category chips rendered
      expect(find.text('Từ vựng đã từng chơi'), findsOneWidget);
      for (final cat in PlayedVocabularyCategory.values) {
        expect(find.byKey(ValueKey('played-vocab-cat-${cat.name}')), findsOneWidget);
      }

      // Both sample cards visible initially
      expect(find.byKey(const ValueKey('played-vocab-card-gw-1')), findsOneWidget);
      expect(find.byKey(const ValueKey('played-vocab-card-gw-2')), findsOneWidget);

      // Filter by "Từ trả lời sai" (wrong) -> only journey (gw-1)
      await tester.tap(find.byKey(const ValueKey('played-vocab-cat-wrong')));
      await tester.pumpAndSettle();
      expect(repo.lastCategory, 'wrong');
      expect(find.byKey(const ValueKey('played-vocab-card-gw-1')), findsOneWidget);
      expect(find.byKey(const ValueKey('played-vocab-card-gw-2')), findsNothing);

      // Filter by "Theo cấp độ CEFR" -> B1 -> only achieve (gw-2)
      await tester.tap(find.byKey(const ValueKey('played-vocab-cat-byCefr')));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('played-vocab-cefr-B1')));
      await tester.pumpAndSettle();
      expect(repo.lastCefr, 'B1');
      expect(find.byKey(const ValueKey('played-vocab-card-gw-2')), findsOneWidget);

      // Reset to All (clears sub-facets), then Search + Sort
      await tester.tap(find.byKey(const ValueKey('played-vocab-cat-all')));
      await tester.pumpAndSettle();

      await tester.enterText(
        find.byKey(const ValueKey('played-vocab-search-field')),
        'chuyến đi',
      );
      await tester.testTextInput.receiveAction(TextInputAction.done);
      await tester.pump(const Duration(milliseconds: 350));
      await tester.pumpAndSettle();
      expect(repo.lastSearch, 'chuyến đi');
      expect(find.byKey(const ValueKey('played-vocab-card-gw-1')), findsOneWidget);
      expect(find.byKey(const ValueKey('played-vocab-card-gw-2')), findsNothing);

      // Sort dropdown -> Hay sai nhất
      await tester.tap(find.byKey(const ValueKey('played-vocab-sort-dropdown')));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Hay sai nhất').last);
      await tester.pumpAndSettle();
      expect(repo.lastSort, 'most_missed');
    });

    testWidgets(
      'detail sheet displays IPA/TTS/history/SM-2, toggles Known/Unknown, preserves SM-2 on Add-to-Review, and launches game',
      (tester) async {
        tester.view.physicalSize = const Size(1024, 900);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);

        final repo = _FakePlayedVocabularyRepository(_sampleEntries());
        final provider = PlayedVocabularyProvider(repository: repo);
        String? spokenWord;
        GameType? launchedGame;
        List<String>? launchedWordIds;

        await tester.pumpWidget(
          _wrapApp(
            home: PlayedVocabularyScreen(
              provider: provider,
              onSpeak: (text) async => spokenWord = text,
              onLaunchGame: (ctx, game, wordIds, {mode = 'replay', level, topic}) {
                launchedGame = game;
                launchedWordIds = wordIds;
              },
            ),
          ),
        );
        await tester.pumpAndSettle();

        // Tap first card ("journey") to open detail sheet/dialog
        await tester.tap(find.byKey(const ValueKey('played-vocab-card-gw-1')));
        await tester.pumpAndSettle();

        expect(find.text('/ˈdʒɜː.ni/'), findsWidgets);
        expect(find.text('Lịch sử gặp & làm bài'), findsOneWidget);
        expect(find.byKey(const ValueKey('played-vocab-sm2-badge')), findsOneWidget);

        // TTS button
        await tester.tap(find.byKey(const ValueKey('played-vocab-detail-tts-btn')));
        await tester.pumpAndSettle();
        expect(spokenWord, 'journey');

        // Toggle Known/Unknown
        await tester.tap(find.byKey(const ValueKey('played-vocab-toggle-known-btn')));
        await tester.pumpAndSettle();
        expect(repo.store.first.knowledgeState, 'known');

        // Add to Review -> preserves existing SM-2 schedule
        await tester.ensureVisible(
          find.byKey(const ValueKey('played-vocab-add-review-btn')),
        );
        await tester.tap(find.byKey(const ValueKey('played-vocab-add-review-btn')));
        await tester.pumpAndSettle();
        expect(repo.addToReviewCalls, 1);
        expect(repo.sm2PreservedOnAdd, isTrue);

        // Practice in game
        await tester.ensureVisible(
          find.byKey(const ValueKey('played-vocab-practice-game-btn')),
        );
        await tester.tap(find.byKey(const ValueKey('played-vocab-practice-game-btn')));
        await tester.pumpAndSettle();
        await tester.tap(find.text('Word Scramble').last);
        await tester.pumpAndSettle();
        expect(launchedGame, GameType.wordScramble);
        expect(launchedWordIds, ['gw-1']);
      },
    );

    testWidgets('selection mode launches replay with selected word IDs', (tester) async {
      tester.view.physicalSize = const Size(1280, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final repo = _FakePlayedVocabularyRepository(_sampleEntries());
      final provider = PlayedVocabularyProvider(repository: repo);
      String? launchedMode;
      List<String>? launchedIds;

      await tester.pumpWidget(
        _wrapApp(
          home: PlayedVocabularyScreen(
            provider: provider,
            onLaunchGame: (ctx, game, wordIds, {mode = 'replay', level, topic}) {
              launchedMode = mode;
              launchedIds = wordIds;
            },
          ),
        ),
      );
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const ValueKey('played-vocab-selection-toggle')));
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const ValueKey('played-vocab-card-gw-1')));
      await tester.tap(find.byKey(const ValueKey('played-vocab-card-gw-2')));
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const ValueKey('played-vocab-replay-selected-btn')));
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const ValueKey('played-vocab-pick-game-matching')));
      await tester.pumpAndSettle();

      expect(launchedMode, 'replay');
      expect(launchedIds, ['gw-1', 'gw-2']);
    });

    testWidgets('renders empty state cleanly when no words encountered', (tester) async {
      final repo = _FakePlayedVocabularyRepository(const []);
      final provider = PlayedVocabularyProvider(repository: repo);

      await tester.pumpWidget(
        _wrapApp(home: PlayedVocabularyScreen(provider: provider)),
      );
      await tester.pumpAndSettle();

      expect(find.text('Chưa có từ vựng đã từng chơi'), findsOneWidget);
    });

    for (final entry in [
      (name: 'Desktop 1440x900', size: const Size(1440, 900)),
      (name: 'Tablet 768x1024', size: const Size(768, 1024)),
      (name: 'Mobile 390x844', size: const Size(390, 844)),
    ]) {
      for (final brightness in [Brightness.light, Brightness.dark]) {
        testWidgets(
          'zero overflow on ${entry.name} (${brightness.name})',
          (tester) async {
            tester.view.physicalSize = entry.size;
            tester.view.devicePixelRatio = 1.0;
            addTearDown(tester.view.resetPhysicalSize);
            addTearDown(tester.view.resetDevicePixelRatio);

            final errors = <FlutterErrorDetails>[];
            final prevOnError = FlutterError.onError;
            FlutterError.onError = (details) => errors.add(details);
            addTearDown(() => FlutterError.onError = prevOnError);

            final repo = _FakePlayedVocabularyRepository(_sampleEntries());
            final provider = PlayedVocabularyProvider(repository: repo);

            await tester.pumpWidget(
              _wrapApp(
                viewport: entry.size,
                brightness: brightness,
                home: PlayedVocabularyScreen(provider: provider),
              ),
            );
            await tester.pumpAndSettle();

            expect(
              errors.where((e) => e.toString().contains('RenderFlex overflowed')),
              isEmpty,
            );
          },
        );
      }
    }

    testWidgets('shows inline pronunciation speak button per vocabulary card', (
      tester,
    ) async {
      final repo = _FakePlayedVocabularyRepository(_sampleEntries());
      final provider = PlayedVocabularyProvider(repository: repo);

      await tester.pumpWidget(
        _wrapApp(home: PlayedVocabularyScreen(provider: provider)),
      );
      await tester.pumpAndSettle();

      expect(
        find.byKey(const ValueKey('played-vocab-speak-btn-gw-1')),
        findsOneWidget,
      );
    });
  });
}
