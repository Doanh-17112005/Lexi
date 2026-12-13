import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/games_repository.dart';
import 'package:lexilingo_app/features/games/data/repositories/played_vocabulary_repository.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/providers/played_vocabulary_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/grammar_quiz_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/played_vocabulary_screen.dart';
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

const _viStrings = <String, dynamic>{
  'common': {'retry': 'Thử lại'},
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
    'grammarQuizTitle': 'Thử thách Ngữ pháp',
    'loadFailed': 'Không thể tải trò chơi',
    'retryLoad': 'Thử lại',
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

class _E2EAssetLoader extends AssetLoader {
  const _E2EAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _viStrings;
}

class _FiveRoundGamesRepository extends GamesRepository {
  int roundCounter = 0;
  int failNextLoads = 0;
  final List<String> startedModes = [];
  final List<String?> startedSourceSessionIds = [];
  final List<PlayedVocabularyEntry> recordedHistory = [];
  final Map<
    String,
    Map<String, ({String word, String correct, String translation})>
  >
  _sessionAnswers = {};

  static const _roundQuestions =
      <({String prompt, String correct, String wrong, String vi})>[
        (
          prompt: 'Lan ___ a teacher.',
          correct: 'is',
          wrong: 'are',
          vi: 'Lan là một giáo viên.',
        ),
        (
          prompt: 'I ___ from Vietnam.',
          correct: 'am',
          wrong: 'was',
          vi: 'Tôi đến từ Việt Nam.',
        ),
        (
          prompt: 'They ___ early yesterday.',
          correct: 'arrived',
          wrong: 'arrive',
          vi: 'Họ đã đến sớm hôm qua.',
        ),
        (
          prompt: 'He enjoys ___ books.',
          correct: 'reading',
          wrong: 'to read',
          vi: 'Anh ấy thích đọc sách.',
        ),
        (
          prompt: 'If you keep ___, you succeed.',
          correct: 'trying',
          wrong: 'to try',
          vi: 'Nếu bạn tiếp tục cố gắng, bạn sẽ thành công.',
        ),
        (
          prompt: 'We stayed home ___ rain.',
          correct: 'despite',
          wrong: 'although',
          vi: 'Chúng tôi ở nhà bất chấp cơn mưa.',
        ),
        (
          prompt: 'She contributed to ___ it.',
          correct: 'building',
          wrong: 'build',
          vi: 'Cô ấy đã góp phần xây dựng nó.',
        ),
        (
          prompt: 'The report ___ reviewed early.',
          correct: 'was',
          wrong: 'were',
          vi: 'Bản báo cáo đã được xem lại sớm.',
        ),
        (
          prompt: 'Seldom ___ such clarity.',
          correct: 'have we seen',
          wrong: 'we have seen',
          vi: 'Hiếm khi chúng ta thấy sự rõ nét đến vậy.',
        ),
        (
          prompt: 'Had we checked ___, it passed.',
          correct: 'earlier',
          wrong: 'early too',
          vi: 'Giá mà chúng ta kiểm tra sớm hơn, nó đã đạt.',
        ),
      ];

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
    if (failNextLoads > 0) {
      failNextLoads -= 1;
      throw Exception('Mạng tạm thời gián đoạn, thử lại ngay.');
    }

    roundCounter += 1;
    startedModes.add(mode);
    startedSourceSessionIds.add(sourceSessionId);

    final sid = 'sess-round-$roundCounter';
    final effectiveRound = (mode == 'replay' && sourceSessionId != null)
        ? (int.tryParse(sourceSessionId.split('-').last) ?? roundCounter)
        : roundCounter;
    final baseIdx = ((effectiveRound - 1) * 2) % _roundQuestions.length;
    final q0 = _roundQuestions[baseIdx];
    final q1 = _roundQuestions[(baseIdx + 1) % _roundQuestions.length];

    _sessionAnswers[sid] = {
      '1': (word: q0.correct, correct: q0.correct, translation: q0.vi),
      '2': (word: q1.correct, correct: q1.correct, translation: q1.vi),
    };

    return GrammarQuizGame(
      sessionId: sid,
      cefrLevel: level,
      topic: topic ?? 'to_be',
      difficultyTier: difficulty ?? 'easy',
      timerSecondsPerQuestion: 30,
      totalXp: 20,
      questions: [
        GrammarQuizQuestion(
          id: '1',
          question: '[R$roundCounter] ${q0.prompt}',
          options: [q0.correct, q0.wrong, 'be', 'none'],
          correctAnswer: '',
          explanation: '',
          topic: 'to_be',
          cefrLevel: level,
        ),
        GrammarQuizQuestion(
          id: '2',
          question: '[R$roundCounter] ${q1.prompt}',
          options: [q1.wrong, q1.correct, 'be', 'none'],
          correctAnswer: '',
          explanation: '',
          topic: 'present_simple',
          cefrLevel: level,
        ),
      ],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
      eligiblePoolCount: 20,
      unseenPoolCount: 12,
      poolExhausted: false,
    );
  }

  @override
  Future<GameAnswerFeedback> saveGameAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    final truth = _sessionAnswers[sessionId]![itemId]!;
    final isOk = answer.trim() == truth.correct;

    final existingIdx = recordedHistory.indexWhere(
      (e) => e.word == truth.correct,
    );
    final now = DateTime.now();
    if (existingIdx >= 0) {
      final prev = recordedHistory[existingIdx];
      recordedHistory[existingIdx] = prev.copyWith(
        totalEncounters: prev.totalEncounters + 1,
        correctAttempts: prev.correctAttempts + (isOk ? 1 : 0),
        incorrectAttempts: prev.incorrectAttempts + (isOk ? 0 : 1),
        knowledgeState: isOk ? 'learning' : 'unknown',
        lastResult: isOk ? 'correct' : 'incorrect',
        lastEncounteredAt: now,
      );
    } else {
      recordedHistory.add(
        PlayedVocabularyEntry(
          entryId: 'hist-${recordedHistory.length + 1}',
          word: truth.correct,
          cefrLevel: 'A1',
          vietnameseTranslation: truth.translation,
          totalEncounters: 1,
          correctAttempts: isOk ? 1 : 0,
          incorrectAttempts: isOk ? 0 : 1,
          knowledgeState: isOk ? 'learning' : 'unknown',
          lastResult: isOk ? 'correct' : 'incorrect',
          lastGameType: 'grammar_quiz',
          lastEncounteredAt: now,
          gameTypesPlayed: const ['grammar_quiz'],
        ),
      );
    }

    return GameAnswerFeedback(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
      isCorrect: isOk,
      correctAnswer: truth.correct,
      alreadySubmitted: false,
      explanation: GameExplanation(
        summary: isOk
            ? 'Bạn đã chọn đúng "${truth.correct}" phù hợp ngữ pháp.'
            : 'Đáp án đúng phải là "${truth.correct}" thay vì "$answer".',
        rule: 'Hòa hợp chủ ngữ và thì động từ trong câu chuẩn.',
        example: truth.translation,
        correctAnswer: truth.correct,
        completeSentence: truth.translation,
        vietnameseTranslation: truth.translation,
        whyCorrect:
            '"${truth.correct}" đáp ứng đúng cấu trúc ngữ pháp của câu.',
        memoryTip:
            'Luôn kiểm tra chủ ngữ và trạng từ thời gian trước khi chọn.',
        optionAnalysis: {
          truth.correct: 'Đúng — khớp hoàn toàn cấu trúc câu.',
          answer: isOk ? 'Đúng.' : 'Sai — không hòa hợp đúng dạng từ.',
        },
        sourceType: 'verified_authored',
      ),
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
    return completeGameSession(
      sessionId: sessionId,
      answers: answers,
      clientDurationSeconds: clientDurationSeconds,
      hintsUsed: hintsUsed,
    );
  }

  @override
  Future<XPAwardResult> completeGameSession({
    required String sessionId,
    required List<Map<String, String>> answers,
    int? clientDurationSeconds,
    int hintsUsed = 0,
  }) async {
    final roundIdx = int.tryParse(sessionId.split('-').last) ?? 1;
    final mode = startedModes[roundIdx - 1];
    final isReplay = mode == 'replay';
    final map = _sessionAnswers[sessionId] ?? {};
    var correctCount = 0;
    final encountered = <GameEncounterWord>[];
    for (final a in answers) {
      final itemKey = a['id'] ?? '1';
      final truth = map[itemKey]!;
      final ok = a['answer'] == truth.correct;
      if (ok) correctCount += 1;
      encountered.add(
        GameEncounterWord(
          id: 'w-$itemKey',
          word: truth.word,
          isCorrect: ok,
          needsReview: !ok,
          vietnameseTranslation: truth.translation,
          cefrLevel: 'A1',
        ),
      );
    }

    return XPAwardResult(
      xpAwarded: isReplay ? 0 : correctCount * 10,
      baseXp: correctCount * 10,
      newTotalXp: 100 + correctCount * 10,
      oldLevel: 2,
      newLevel: 2,
      gemsAwarded: isReplay ? 0 : (correctCount == answers.length ? 3 : 1),
      roundMode: mode,
      awardStatus: isReplay ? 'replay_no_reward' : 'awarded',
      message: isReplay ? 'Replay round completed' : '+${correctCount * 10} XP',
      encounteredWords: encountered,
      reviewWords: encountered.where((w) => !w.isCorrect).toList(),
    );
  }
}

class _HistoryRepoFromRounds implements PlayedVocabularyRepository {
  final List<PlayedVocabularyEntry> items;
  _HistoryRepoFromRounds(this.items);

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
    Iterable<PlayedVocabularyEntry> list = items;
    if (category == 'wrong') {
      list = list.where((e) => e.hasWrongAttempts);
    } else if (category == 'unknown') {
      list = list.where((e) => e.isUnknown);
    }
    final result = list.toList();
    return PlayedVocabularyPage(
      items: result,
      total: result.length,
      countsByCategory: {
        'all': items.length,
        'wrong': items.where((e) => e.hasWrongAttempts).length,
        'unknown': items.where((e) => e.isUnknown).length,
        'known': items.where((e) => e.isKnown).length,
        'needs_review': items.where((e) => e.needsReview).length,
        'recent': items.length,
      },
    );
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _NoopGamificationRepo implements GamificationRepository {
  @override
  Future<List<InventoryItemEntity>> getInventory() async => [];
  @override
  Future<Map<String, dynamic>?> useItem(String inventoryId) async => null;
  @override
  Future<WalletEntity> getWallet() async => throw UnimplementedError();
  @override
  Future<List<WalletTransactionEntity>> getTransactions({
    int limit = 50,
  }) async => [];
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

class _NoopProgressRepo implements ProgressRepository {
  @override
  Future<Either<Failure, StreakUpdateResult>> updateStreak() async =>
      const Right(
        StreakUpdateResult(
          currentStreak: 2,
          longestStreak: 4,
          totalDaysActive: 5,
          freezeCount: 0,
          streakIncreased: true,
          streakSaved: false,
        ),
      );
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Widget _wrapE2EApp(Widget child, GamesProvider gp) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _E2EAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<GamesProvider>.value(value: gp),
        ChangeNotifierProvider<GamificationProvider>(
          create: (_) =>
              GamificationProvider(repository: _NoopGamificationRepo()),
        ),
        ChangeNotifierProvider<StreakProvider>(
          create: (_) => StreakProvider(repository: _NoopProgressRepo()),
        ),
      ],
      child: Builder(
        builder: (context) => MediaQuery(
          data: const MediaQueryData(size: Size(1280, 1200)),
          child: MaterialApp(
            locale: context.locale,
            supportedLocales: context.supportedLocales,
            localizationsDelegates: context.localizationDelegates,
            theme: ThemeData.light(useMaterial3: true).copyWith(
              extensions: [UniverseTokens.light],
            ),
            home: child,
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

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  testWidgets(
    'plays 5 continuous rounds in-flow without pre-submit leak or auto-next',
    (tester) async {
      tester.view.physicalSize = const Size(1280, 1200);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final repo = _FiveRoundGamesRepository();
      final gp = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapE2EApp(const GrammarQuizScreen(level: 'A1'), gp),
      );
      await tester.pumpAndSettle();

      // Rounds 1 -> 5 continuous gameplay in flow
      for (var round = 1; round <= 5; round++) {
        expect(find.textContaining('[R$round]'), findsOneWidget);
        // Zero pre-submit explanation leak
        expect(find.text('Chính xác!'), findsNothing);
        expect(find.text('Chưa chính xác'), findsNothing);

        final baseIdx =
            ((round - 1) * 2) %
            _FiveRoundGamesRepository._roundQuestions.length;
        final q0 = _FiveRoundGamesRepository._roundQuestions[baseIdx];
        final q1 =
            _FiveRoundGamesRepository._roundQuestions[(baseIdx + 1) %
                _FiveRoundGamesRepository._roundQuestions.length];

        // On round 2 intentionally tap a wrong option to verify Review Mistakes tracking
        final q0Choice = round == 2 ? q0.wrong : q0.correct;
        await tester.tap(find.text(q0Choice));
        await tester.pumpAndSettle();

        expect(
          find.text(round == 2 ? 'Chưa chính xác' : 'Chính xác!'),
          findsOneWidget,
        );
        // Zero auto-advance timer before user taps "Tiếp theo"
        await tester.pump(const Duration(seconds: 2));
        expect(find.textContaining('[R$round] ${q0.prompt}'), findsOneWidget);

        await tester.ensureVisible(find.text('Tiếp theo'));
        await tester.tap(find.text('Tiếp theo'));
        await tester.pumpAndSettle();

        // Question 2 remains clean until answered
        expect(find.textContaining('[R$round] ${q1.prompt}'), findsOneWidget);
        expect(find.text('Chính xác!'), findsNothing);
        await tester.tap(find.text(q1.correct));
        await tester.pumpAndSettle();
        expect(find.text('Chính xác!'), findsOneWidget);

        await tester.ensureVisible(find.text('Hoàn thành'));
        await tester.tap(find.text('Hoàn thành'));
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 1300));
        await tester.pump(const Duration(milliseconds: 500));
        await tester.pumpAndSettle();

        expect(find.byType(GameResultScreen), findsOneWidget);
        expect(find.text('Chơi tiếp — Bộ từ mới'), findsOneWidget);
        expect(find.text('Chơi lại round này'), findsOneWidget);

        if (round == 2) {
          expect(find.text('Ôn từ trả lời sai'), findsOneWidget);
        }

        if (round < 5) {
          await tester.ensureVisible(find.text('Chơi tiếp — Bộ từ mới'));
          await tester.tap(find.text('Chơi tiếp — Bộ từ mới'));
          await tester.pumpAndSettle();
        }
      }

      expect(repo.roundCounter, 5);
      expect(repo.startedModes, ['new', 'new', 'new', 'new', 'new']);

      // Replay mode from Round 5 result -> verify mode='replay' + sourceSessionId
      await tester.ensureVisible(find.text('Chơi lại round này'));
      await tester.tap(find.text('Chơi lại round này'));
      await tester.pumpAndSettle();
      expect(repo.startedModes.last, 'replay');
      expect(repo.startedSourceSessionIds.last, 'sess-round-5');

      // Complete Replay round and assert replay_no_reward (0 XP / 0 Gems)
      final baseReplay =
          (4 * 2) % _FiveRoundGamesRepository._roundQuestions.length;
      final rq0 = _FiveRoundGamesRepository._roundQuestions[baseReplay];
      final rq1 =
          _FiveRoundGamesRepository._roundQuestions[(baseReplay + 1) %
              _FiveRoundGamesRepository._roundQuestions.length];
      await tester.tap(find.text(rq0.correct));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Tiếp theo'));
      await tester.tap(find.text('Tiếp theo'));
      await tester.pumpAndSettle();
      await tester.tap(find.text(rq1.correct));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Hoàn thành'));
      await tester.tap(find.text('Hoàn thành'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 1300));
      await tester.pump(const Duration(milliseconds: 500));
      await tester.pumpAndSettle();
      expect(find.textContaining('không cộng thêm XP/Gems'), findsOneWidget);

      // Sync recorded vocabulary history to PlayedVocabularyScreen
      // Unmount the prior Navigator/MaterialApp stack cleanly before opening PlayedVocabularyScreen.
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
      final historyRepo = _HistoryRepoFromRounds(repo.recordedHistory);
      final historyProvider = PlayedVocabularyProvider(repository: historyRepo);
      await tester.pumpWidget(
        _wrapE2EApp(
          PlayedVocabularyScreen(
            provider: historyProvider,
            repository: historyRepo,
          ),
          gp,
        ),
      );
      await tester.pumpAndSettle();

      expect(
        find.byKey(const ValueKey('played-vocab-cat-all')),
        findsOneWidget,
      );
      expect(find.textContaining('Tất cả từ đã chơi'), findsWidgets);
      expect(find.textContaining('Từ trả lời sai'), findsWidgets);
      expect(find.text('arrived'), findsOneWidget);

      await tester.tap(find.byKey(const ValueKey('played-vocab-cat-wrong')));
      await tester.pumpAndSettle();
      expect(find.text('arrived'), findsOneWidget);
      expect(find.text('is'), findsNothing);
    },
  );

  testWidgets('recovers cleanly via Retry button after a transient load error', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(1280, 1000);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final repo = _FiveRoundGamesRepository()..failNextLoads = 1;
    final gp = GamesProvider(
      repository: repo,
      notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
    );

    await tester.pumpWidget(
      _wrapE2EApp(const GrammarQuizScreen(level: 'A1'), gp),
    );
    await tester.pumpAndSettle();

    expect(find.text('Không thể tải trò chơi'), findsOneWidget);
    await tester.tap(find.text('Thử lại'));
    await tester.pumpAndSettle();

    expect(find.textContaining('[R1]'), findsOneWidget);
  });
}
