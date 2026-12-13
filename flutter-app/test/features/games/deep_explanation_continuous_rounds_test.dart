import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/games_repository.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/grammar_quiz_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/inventory_item.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/leaderboard_entry.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/shop_item.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/starter_reward.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/wallet.dart';
import 'package:lexilingo_app/features/gamification/domain/repositories/gamification_repository.dart';
import 'package:lexilingo_app/features/gamification/presentation/providers/gamification_provider.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/progress/domain/entities/streak_entity.dart';
import 'package:lexilingo_app/features/progress/domain/repositories/progress_repository.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

// ── Fakes & Fixtures ─────────────────────────────────────────────────────────

const _viAssetMap = <String, dynamic>{
  'games': {
    'answerCorrect': 'Chính xác!',
    'answerIncorrect': 'Chưa chính xác',
    'yourAnswer': 'Đáp án của bạn',
    'correctAnswer': 'Đáp án đúng',
    'deepExplainButton': 'Giải thích kỹ hơn',
    'moreExamplesButton': 'Xem thêm ví dụ',
    'saveToNotebook': 'Lưu vào sổ tay',
    'savedToNotebook': 'Đã lưu sổ tay',
    'reviewThisItem': 'Ôn lại câu này',
    'flaggedForReview': 'Đã đánh dấu ôn',
    'rule': 'Quy tắc',
    'choiceAnalysis': 'Phân tích các lựa chọn',
    'example': 'Ví dụ bổ sung',
    'resultTitle': '{game} — Kết quả',
    'previousQuestion': 'Quay lại',
    'nextQuestion': 'Tiếp theo',
    'finishGame': 'Hoàn thành',
  },
  'gameResult': {
    'accuracyLabel': 'Độ chính xác',
    'correctLabel': 'Đúng / Sai',
    'scoreLabel': 'Điểm',
    'durationLabel': 'Thời gian',
    'levelLabel': 'Cấp độ',
    'xpEarnedLabel': 'XP nhận được',
    'totalXpLabel': 'Tổng XP',
    'dailyXpLabel': 'XP hôm nay',
    'streakLabel': 'Chuỗi ngày',
    'playNextNewSet': 'Chơi tiếp — Bộ từ mới',
    'replayThisRound': 'Chơi lại round này',
    'reviewMistakesButton': 'Ôn từ trả lời sai',
    'changeModeButton': 'Đổi chế độ',
    'backToGamesButton': 'Thoát về trò chơi',
  },
};

class _ViTestAssetLoader extends AssetLoader {
  const _ViTestAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _viAssetMap;
}

GameExplanation _sampleDeepExplanation({
  String sourceType = 'verified_authored',
}) => GameExplanation(
  summary: 'Dùng "has lived" vì hành động bắt đầu từ 2019 và kéo dài đến hiện tại.',
  rule: 'Thì Hiện tại hoàn thành: S + have/has + V3/-ed với "since + mốc thời gian".',
  example: 'She has lived in Hue since 2019.',
  correctAnswer: 'has lived',
  completeSentence: 'She has lived in Hue since 2019.',
  vietnameseTranslation: 'Cô ấy đã sống ở Huế từ năm 2019.',
  grammarRule:
      'Với dấu hiệu "since + mốc thời gian", dùng thì Hiện tại hoàn thành để nối quá khứ với hiện tại.',
  stepByStep: const [
    'Bước 1: Xác định dấu hiệu thời gian "since 2019".',
    'Bước 2: Chủ ngữ "She" là ngôi thứ 3 số ít nên dùng trợ động từ "has".',
    'Bước 3: Kết hợp V3 "lived" -> "has lived".',
  ],
  whyCorrect: '"has lived" phù hợp chủ ngữ số ít "She" và mốc "since 2019".',
  optionAnalysis: const {
    'has lived': 'Đúng — hiện tại hoàn thành với chủ ngữ số ít.',
    'lived': 'Sai — quá khứ đơn diễn tả hành động đã chấm dứt hoàn toàn.',
    'is living': 'Sai — hiện tại tiếp diễn không đi với mốc "since 2019".',
    'lives': 'Sai — hiện tại đơn chỉ thói quen chung, không nhấn mạnh kéo dài.',
  },
  additionalExamples: const [
    GameExampleItem(
      en: 'We have studied English since grade six.',
      vi: 'Chúng tôi đã học tiếng Anh từ lớp sáu.',
    ),
    GameExampleItem(
      en: 'He has worked here for five years.',
      vi: 'Anh ấy đã làm việc ở đây được năm năm.',
    ),
  ],
  commonMistakes: const [
    'Dùng Quá khứ đơn "lived" khi thấy năm 2019 mà quên chữ "since".',
  ],
  relatedPatterns: const [
    'since + mốc thời gian vs for + khoảng thời gian',
    'have/has + V3/-ed',
  ],
  cefrNote: 'Cấp độ B1: phân biệt Hiện tại hoàn thành và Quá khứ đơn.',
  memoryTip: 'Thấy "since + mốc thời gian" -> nghĩ ngay tới have/has + V3.',
  ipa: '/hæz lɪvd/',
  partOfSpeech: 'verb phrase',
  cefrLevel: 'B1',
  explanationDepth: 'intermediate',
  reviewRecommendation: 'Ôn lại cặp giới từ since/for trong 3 phút.',
  acceptedAnswers: const ['has lived', "'s lived"],
  sourceType: sourceType,
);

class _FakeGamesRepository extends GamesRepository {
  int startCalls = 0;
  String? lastMode;
  String? lastLevel;
  String? lastDifficulty;

  @override
  Future<GrammarQuizGame> startGrammarQuizRound({
    String level = 'B1',
    String? topic,
    String? difficulty,
    int count = 10,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
  }) async {
    startCalls++;
    lastMode = mode;
    lastLevel = level;
    lastDifficulty = difficulty;
    return GrammarQuizGame(
      sessionId: 'sess-gq-$startCalls',
      cefrLevel: level,
      topic: topic ?? 'present_perfect',
      difficultyTier: difficulty ?? 'medium',
      timerSecondsPerQuestion: 30,
      totalXp: 30,
      questions: const [
        GrammarQuizQuestion(
          id: '1',
          question: 'She ___ in Hue since 2019.',
          options: ['has lived', 'lived', 'is living', 'lives'],
          correctAnswer: '', // Zero pre-submit leak
          explanation: '',
          topic: 'present_perfect',
          cefrLevel: 'B1',
        ),
        GrammarQuizQuestion(
          id: '2',
          question: 'By the time we arrived, the train ___.',
          options: ['had left', 'has left', 'leaves', 'will leave'],
          correctAnswer: '',
          explanation: '',
          topic: 'past_perfect',
          cefrLevel: 'B1',
        ),
      ],
      roundMode: 'new',
      eligiblePoolCount: 12,
      unseenPoolCount: 8,
      poolExhausted: false,
    );
  }

  @override
  Future<GameAnswerFeedback> saveGameAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    final isFirst = itemId == '1';
    final correct = isFirst ? 'has lived' : 'had left';
    return GameAnswerFeedback(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
      isCorrect: answer == correct,
      correctAnswer: correct,
      explanation: _sampleDeepExplanation(),
      alreadySubmitted: false,
    );
  }

  @override
  Future<XPAwardResult> completeGameRound({
    required String sessionId,
    required List<Map<String, String>> answers,
    int? clientDurationSeconds,
    int hintsUsed = 0,
    String? roundCompletionKey,
  }) async {
    return const XPAwardResult(
      xpAwarded: 30,
      baseXp: 30,
      newTotalXp: 230,
      oldLevel: 2,
      newLevel: 2,
      gemsAwarded: 2,
      roundMode: 'new',
      awardStatus: 'awarded',
      message: '+30 XP',
    );
  }
}

class _FakeGamificationRepository implements GamificationRepository {
  @override
  Future<List<InventoryItemEntity>> getInventory() async => [];
  @override
  Future<Map<String, dynamic>?> useItem(String inventoryId) async => null;
  @override
  Future<WalletEntity> getWallet() async => throw UnimplementedError();
  @override
  Future<List<WalletTransactionEntity>> getTransactions({int limit = 50}) async => [];
  @override
  Future<StarterRewardEntity?> getPendingStarterReward() async => null;
  @override
  Future<bool> acknowledgeStarterReward() async => false;
  @override
  Future<List<ShopItemEntity>> getShopItems() async => [];
  @override
  Future<bool> purchaseItem(String itemId, {int quantity = 1}) async => false;
  @override
  Future<String?> equipAvatar(String inventoryId) async => null;
  @override
  Future<LeaderboardEntity> getLeaderboard(String league) async =>
      throw UnimplementedError();
  @override
  Future<LeagueStatusEntity> getLeagueStatus() async =>
      throw UnimplementedError();
}

class _FakeProgressRepository implements ProgressRepository {
  @override
  Future<Either<Failure, StreakUpdateResult>> updateStreak() async =>
      const Right(
        StreakUpdateResult(
          currentStreak: 3,
          longestStreak: 5,
          totalDaysActive: 10,
          freezeCount: 1,
          streakIncreased: false,
          streakSaved: false,
        ),
      );

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

ThemeData _testTheme(Brightness brightness) {
  final isDark = brightness == Brightness.dark;
  return (isDark ? ThemeData.dark(useMaterial3: true) : ThemeData.light(useMaterial3: true))
      .copyWith(
        extensions: [
          isDark ? UniverseTokens.dark : UniverseTokens.light,
        ],
      );
}

Widget _wrapTestApp({
  required Widget home,
  Brightness brightness = Brightness.light,
  Size viewport = const Size(390, 844),
  GamesProvider? gamesProvider,
}) {
  final gp =
      gamesProvider ??
      GamesProvider(
        repository: _FakeGamesRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _ViTestAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<GamesProvider>.value(value: gp),
        ChangeNotifierProvider<GamificationProvider>(
          create: (_) => GamificationProvider(repository: _FakeGamificationRepository()),
        ),
        ChangeNotifierProvider<StreakProvider>(
          create: (_) => StreakProvider(repository: _FakeProgressRepository()),
        ),
      ],
      child: Builder(
        builder: (context) => MediaQuery(
          data: MediaQueryData(size: viewport),
          child: MaterialApp(
            locale: context.locale,
            supportedLocales: context.supportedLocales,
            localizationsDelegates: context.localizationDelegates,
            theme: _testTheme(Brightness.light),
            darkTheme: _testTheme(Brightness.dark),
            themeMode: brightness == Brightness.dark ? ThemeMode.dark : ThemeMode.light,
            home: home,
          ),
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

  group('Phase 1 — Deep Explanation Card (12 sections + actions + provenance)', () {
    testWidgets(
      'expands 12 pedagogical sections, toggles examples, and triggers Save/Review hooks',
      (tester) async {
        var savedCalled = false;
        var reviewCalled = false;

        await tester.pumpWidget(
          _wrapTestApp(
            home: Scaffold(
              body: SingleChildScrollView(
                child: GameAnswerExplanationCard(
                  isCorrect: false,
                  selectedAnswer: 'lived',
                  correctAnswer: 'has lived',
                  questionPrompt: 'She ___ in Hue since 2019.',
                  explanation: _sampleDeepExplanation(sourceType: 'verified_authored'),
                  onSaveToNotebook: () => savedCalled = true,
                  onToggleReviewFlag: () => reviewCalled = true,
                ),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();

        // Concise summary & provenance badge visible immediately
        expect(find.textContaining('Biên soạn chuẩn'), findsOneWidget);
        expect(find.textContaining('Đáp án đúng: has lived'), findsOneWidget);
        expect(find.text('Cô ấy đã sống ở Huế từ năm 2019.'), findsOneWidget);

        // Save to notebook & review item actions
        await tester.tap(find.text('Lưu vào sổ tay'));
        await tester.pump();
        expect(savedCalled, isTrue);
        expect(find.text('Đã lưu sổ tay'), findsOneWidget);

        await tester.tap(find.text('Ôn lại câu này'));
        await tester.pump();
        expect(reviewCalled, isTrue);
        expect(find.text('Đã đánh dấu ôn'), findsOneWidget);

        // Toggle "Xem thêm ví dụ"
        await tester.tap(find.text('Xem thêm ví dụ'));
        await tester.pumpAndSettle();
        expect(find.textContaining('We have studied English since grade six.'), findsOneWidget);
        expect(find.textContaining('He has worked here for five years.'), findsOneWidget);

        // Expand "Giải thích kỹ hơn" -> all pedagogical sections visible
        await tester.tap(find.text('Giải thích kỹ hơn'));
        await tester.pumpAndSettle();
        expect(find.text('/hæz lɪvd/'), findsOneWidget);
        expect(find.text('verb phrase'), findsOneWidget);
        expect(find.text('CEFR B1'), findsOneWidget);
        expect(find.text('Phân tích chuyên sâu'), findsOneWidget);
        expect(find.text('Từng bước suy luận'), findsOneWidget);
        expect(find.textContaining('Vì sao đúng'), findsOneWidget);
        expect(find.text('Phân tích các lựa chọn'), findsOneWidget);
        expect(find.text('Lỗi thường gặp'), findsOneWidget);
        expect(find.textContaining('Từ vựng / Mẫu câu liên quan'), findsOneWidget);
        expect(find.textContaining('Mẹo ghi nhớ'), findsOneWidget);
        expect(find.textContaining('Ghi chú CEFR'), findsOneWidget);
        expect(find.textContaining('Gợi ý ôn tập'), findsOneWidget);
        expect(find.textContaining('Đáp án chấp nhận'), findsOneWidget);

        // Open full detail sheet via "Mở rộng"
        await tester.ensureVisible(find.text('Mở rộng'));
        await tester.tap(find.text('Mở rộng'));
        await tester.pumpAndSettle();
        expect(find.text('Giải thích chi tiết'), findsOneWidget);
      },
    );

    testWidgets('shows AI badge when source_type == ai_generated', (tester) async {
      await tester.pumpWidget(
        _wrapTestApp(
          home: Scaffold(
            body: SingleChildScrollView(
              child: GameAnswerExplanationCard(
                isCorrect: true,
                selectedAnswer: 'has lived',
                correctAnswer: 'has lived',
                explanation: _sampleDeepExplanation(sourceType: 'ai_generated'),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.textContaining('AI'), findsWidgets);
    });
  });

  group('Phase 3 — GrammarQuizScreen manual Back/Next (never auto-next)', () {
    testWidgets(
      'keeps explanation visible without auto-advancing and navigates with Next/Back',
      (tester) async {
        tester.view.physicalSize = const Size(1280, 1200);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);

        final fakeRepo = _FakeGamesRepository();
        final gp = GamesProvider(
          repository: fakeRepo,
          notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
        );

        await tester.pumpWidget(
          _wrapTestApp(
            viewport: const Size(1280, 1200),
            gamesProvider: gp,
            home: const GrammarQuizScreen(level: 'B1', difficulty: 'medium'),
          ),
        );
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 50));

        expect(find.text('She ___ in Hue since 2019.'), findsOneWidget);

        // Answer Question 1
        await tester.tap(find.text('has lived'));
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 50));

        // Wait 3 seconds — MUST NOT auto-advance to Question 2!
        await tester.pump(const Duration(seconds: 3));
        expect(find.text('She ___ in Hue since 2019.'), findsOneWidget);
        expect(find.text('Giải thích kỹ hơn'), findsOneWidget);

        // Explicit Next moves to Question 2
        await tester.ensureVisible(find.text('Tiếp theo'));
        await tester.tap(find.text('Tiếp theo'));
        await tester.pumpAndSettle();
        expect(find.text('By the time we arrived, the train ___.'), findsOneWidget);

        // Explicit Back returns to Question 1 with explanation preserved
        await tester.ensureVisible(find.text('Quay lại'));
        await tester.tap(find.text('Quay lại'));
        await tester.pumpAndSettle();
        expect(find.text('She ___ in Hue since 2019.'), findsOneWidget);
        expect(find.text('Giải thích kỹ hơn'), findsOneWidget);
      },
    );
  });

  group('Phase 6/7 — GameResultScreen 5 actions + responsive Light/Dark', () {
    final resultWithMistake = GameResult(
      sessionId: 'sess-result-1',
      gameType: GameType.wordScramble,
      score: 40,
      correctAnswers: 2,
      totalQuestions: 3,
      xpEarned: 20,
      gemsEarned: 1,
      durationSeconds: 32,
      cefrLevel: 'B1',
      roundMode: 'new',
      missedWordIds: const ['w-wrong'],
      allWordIds: const ['w-1', 'w-2', 'w-wrong'],
      encounteredWords: const [
        GameEncounterWord(id: 'w-1', word: 'journey', vietnameseTranslation: 'chuyến đi', isCorrect: true),
        GameEncounterWord(id: 'w-2', word: 'polite', vietnameseTranslation: 'lịch sự', isCorrect: true),
        GameEncounterWord(id: 'w-wrong', word: 'convenient', vietnameseTranslation: 'thuận tiện', isCorrect: false),
      ],
      reviewWords: const [
        GameEncounterWord(id: 'w-wrong', word: 'convenient', vietnameseTranslation: 'thuận tiện', isCorrect: false),
      ],
    );

    const awardNew = XPAwardResult(
      xpAwarded: 20,
      baseXp: 20,
      newTotalXp: 120,
      oldLevel: 1,
      newLevel: 1,
      gemsAwarded: 1,
      roundMode: 'new',
      awardStatus: 'awarded',
      message: '+20 XP',
    );

    const awardReplay = XPAwardResult(
      xpAwarded: 0,
      baseXp: 0,
      newTotalXp: 120,
      oldLevel: 1,
      newLevel: 1,
      gemsAwarded: 0,
      roundMode: 'replay',
      awardStatus: 'replay_no_reward',
      message: 'Replay round completed',
    );

    testWidgets('triggers all 5 in-flow actions and displays replay zero-reward notice', (tester) async {
      tester.view.physicalSize = const Size(1280, 1400);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      var newRoundTapped = false;
      var replayTapped = false;
      var reviewTapped = false;
      var exitTapped = false;
      String? changedLevel;

      await tester.pumpWidget(
        _wrapTestApp(
          viewport: const Size(1280, 1400),
          home: GameResultScreen(
            result: resultWithMistake,
            xpResult: awardNew,
            onPlayNewRound: () => newRoundTapped = true,
            onReplayRound: () => replayTapped = true,
            onReviewMistakes: () => reviewTapped = true,
            onChangeMode: ({required level, difficulty, variant}) {
              changedLevel = level;
            },
            onBackToHub: () => exitTapped = true,
          ),
        ),
      );
      await tester.pump(const Duration(milliseconds: 1900));

      expect(find.text('Chơi tiếp — Bộ từ mới'), findsOneWidget);
      expect(find.text('Chơi lại round này'), findsOneWidget);
      expect(find.text('Ôn từ trả lời sai'), findsOneWidget);
      expect(find.text('Đổi chế độ'), findsOneWidget);
      expect(find.text('Thoát về trò chơi'), findsOneWidget);

      await tester.ensureVisible(find.text('Chơi tiếp — Bộ từ mới'));
      await tester.tap(find.text('Chơi tiếp — Bộ từ mới'));
      await tester.pump();
      expect(newRoundTapped, isTrue);

      await tester.ensureVisible(find.text('Chơi lại round này'));
      await tester.tap(find.text('Chơi lại round này'));
      await tester.pump();
      expect(replayTapped, isTrue);

      await tester.ensureVisible(find.text('Ôn từ trả lời sai'));
      await tester.tap(find.text('Ôn từ trả lời sai'));
      await tester.pump();
      expect(reviewTapped, isTrue);

      await tester.ensureVisible(find.text('Thoát về trò chơi'));
      await tester.tap(find.text('Thoát về trò chơi'));
      await tester.pump();
      expect(exitTapped, isTrue);

      // Test "Đổi chế độ" bottom sheet
      await tester.ensureVisible(find.text('Đổi chế độ'));
      await tester.tap(find.text('Đổi chế độ'));
      await tester.pumpAndSettle();
      expect(find.text('Đổi chế độ & Trình độ'), findsOneWidget);
      await tester.tap(find.text('B2'));
      await tester.pump();
      await tester.tap(find.text('Bắt đầu ngay'));
      await tester.pumpAndSettle();
      expect(changedLevel, 'B2');
    });

    testWidgets('displays honest replay_no_reward banner and 100%-mastered review state', (tester) async {
      const masteredResult = GameResult(
        sessionId: 'sess-replay-1',
        gameType: GameType.wordScramble,
        score: 30,
        correctAnswers: 3,
        totalQuestions: 3,
        xpEarned: 0,
        gemsEarned: 0,
        durationSeconds: 20,
        cefrLevel: 'A2',
        roundMode: 'replay',
        allWordIds: ['w-1'],
        encounteredWords: [
          GameEncounterWord(id: 'w-1', word: 'journey', isCorrect: true),
        ],
      );

      await tester.pumpWidget(
        _wrapTestApp(
          home: const GameResultScreen(
            result: masteredResult,
            xpResult: awardReplay,
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      await tester.pumpAndSettle();

      expect(find.textContaining('không cộng thêm XP/Gems'), findsOneWidget);
      expect(find.textContaining('100% chính xác'), findsWidgets);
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
            FlutterError.onError = (details) {
              errors.add(details);
            };
            try {
              await tester.pumpWidget(
                _wrapTestApp(
                  viewport: entry.size,
                  brightness: brightness,
                  home: GameResultScreen(
                    result: resultWithMistake,
                    xpResult: awardNew,
                  ),
                ),
              );
              await tester.pump();
              await tester.pump(const Duration(milliseconds: 500));
              await tester.pumpAndSettle();
            } finally {
              FlutterError.onError = prevOnError;
            }

            expect(
              errors.where((e) => e.toString().contains('RenderFlex overflowed')),
              isEmpty,
            );
          },
        );
      }
    }
  });

  testWidgets(
    'GamePoolNoticeBanner displays 60/30/10 adaptive mixBreakdown chips',
    (tester) async {
      await tester.pumpWidget(
        _wrapTestApp(
          home: const Scaffold(
            body: GamePoolNoticeBanner(
              poolMeta: GamePoolMetadata(
                eligiblePoolCount: 22,
                unseenPoolCount: 12,
                mixBreakdown: {'new': 6, 'review': 3, 'mastered': 1},
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.textContaining('Mới: 6'), findsOneWidget);
      expect(find.textContaining('Ôn tập: 3'), findsOneWidget);
      expect(find.textContaining('Thành thạo: 1'), findsOneWidget);
    },
  );
}
