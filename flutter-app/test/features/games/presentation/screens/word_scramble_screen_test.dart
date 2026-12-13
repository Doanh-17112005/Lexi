import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/games_repository.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/word_scramble_screen.dart';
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
  'lesson': {'checkAnswer': 'Kiểm tra'},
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
    'previousQuestion': 'Câu trước',
    'nextQuestion': 'Câu tiếp theo',
    'finishGame': 'Hoàn thành',
  },
  'wordScramble': {
    'wordProgress': 'Từ {current}/{total}',
    'yourAnswerLabel': 'Câu trả lời:',
    'availableLettersLabel': 'Các chữ cái có sẵn:',
    'hintButton': 'Gợi ý',
    'skipButton': 'Bỏ qua',
    'hintCardLabel': 'Gợi ý',
    'fullDefinitionLabel': 'Định nghĩa đầy đủ',
  },
};

class _ViLoader extends AssetLoader {
  const _ViLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _viStrings;
}

class _FakeWordScrambleRepository extends GamesRepository {
  @override
  Future<String?> getSavedSessionId({
    required GameType gameType,
    required String level,
  }) async => null;

  @override
  Future<void> saveSessionId({
    required GameType gameType,
    required String level,
    required String sessionId,
  }) async {}

  @override
  Future<void> clearSavedSession({
    required GameType gameType,
    required String level,
  }) async {}

  @override
  Future<WordScrambleGame> startWordScrambleRound({
    String level = 'A1',
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    return const WordScrambleGame(
      sessionId: 'ws-test-session',
      cefrLevel: 'A1',
      timerSeconds: 60,
      baseXpPerWord: 10,
      streakBonusThreshold: 3,
      words: [
        ScrambleWord(
          wordId: 'w-bored',
          word: 'bored',
          shuffledLetters: ['B', 'O', 'E', 'R', 'D'],
          hint: 'chán nản',
          definition:
              'Feeling tired and uninterested because nothing exciting is happening.',
          exampleSentence: 'Interactive word games keep learners sharp so nobody feels bored.',
          ipaPronunciation: '/bɔːd/',
          xpValue: 10,
          letterCount: 5,
          cefrLevel: 'A1',
          vietnameseTranslation: 'chán nản, buồn chán',
        ),
        ScrambleWord(
          wordId: 'w-happy',
          word: 'happy',
          shuffledLetters: ['H', 'A', 'P', 'P', 'Y'],
          hint: 'vui vẻ',
          definition: 'Feeling or showing pleasure or contentment.',
          exampleSentence: 'She feels happy today.',
          ipaPronunciation: '/ˈhæpi/',
          xpValue: 10,
          letterCount: 5,
          cefrLevel: 'A1',
          vietnameseTranslation: 'vui vẻ',
        ),
      ],
    );
  }

  @override
  Future<GameAnswerFeedback> saveGameAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    final target = itemId == 'w-bored' ? 'bored' : 'happy';
    final isCorrect = answer.trim().toLowerCase() == target;
    return GameAnswerFeedback(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
      isCorrect: isCorrect,
      correctAnswer: target,
      explanation: GameExplanation(
        summary: "Từ '$target' ($target)",
        correctAnswer: target,
        completeSentence: itemId == 'w-bored'
            ? 'Interactive word games keep learners sharp so nobody feels bored.'
            : 'She feels happy today.',
        vietnameseMeaning: itemId == 'w-bored'
            ? 'chán nản, buồn chán'
            : 'vui vẻ',
        ipa: itemId == 'w-bored' ? '/bɔːd/' : '/ˈhæpi/',
        partOfSpeech: 'adjective',
        cefrLevel: 'A1',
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
    return XPAwardResult(
      xpAwarded: 10,
      baseXp: 10,
      newTotalXp: 110,
      oldLevel: 1,
      newLevel: 1,
      gemsAwarded: 2,
      roundMode: 'new',
      awardStatus: 'awarded',
      sessionId: sessionId,
      message: '+10 XP',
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
          currentStreak: 1,
          longestStreak: 1,
          totalDaysActive: 1,
          freezeCount: 0,
          streakIncreased: false,
          streakSaved: false,
        ),
      );

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Widget _wrapWordScramble(GamesProvider provider) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _ViLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<GamesProvider>.value(value: provider),
        ChangeNotifierProvider<GamificationProvider>(
          create: (_) =>
              GamificationProvider(repository: _FakeGamificationRepository()),
        ),
        ChangeNotifierProvider<StreakProvider>(
          create: (_) => StreakProvider(repository: _FakeProgressRepository()),
        ),
      ],
      child: Builder(
        builder: (context) => MaterialApp(
          locale: context.locale,
          supportedLocales: context.supportedLocales,
          localizationsDelegates: context.localizationDelegates,
          theme: ThemeData.light(useMaterial3: true).copyWith(
            extensions: [UniverseTokens.light],
          ),
          home: const WordScrambleScreen(),
        ),
      ),
    ),
  );
}

String _slotText(WidgetTester tester, String keyPrefix, int index) {
  final finder = find.byKey(Key('$keyPrefix$index'));
  expect(finder, findsOneWidget);
  final textWidget = tester.widget<Text>(
    find.descendant(of: finder, matching: find.byType(Text)),
  );
  return textWidget.data ?? '';
}

Color? _slotBgColor(WidgetTester tester, String keyPrefix, int index) {
  final container = tester.widget<AnimatedContainer>(
    find.byKey(Key('$keyPrefix$index')),
  );
  return (container.decoration as BoxDecoration).color;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  testWidgets(
    'does not auto-submit on last tile tap; allows fixing letters before Kiểm tra',
    (tester) async {
      final provider = GamesProvider(
        repository: _FakeWordScrambleRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(_wrapWordScramble(provider));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      // Place B O E R D into slots
      for (var i = 0; i < 5; i++) {
        await tester.tap(
          find.byKey(ValueKey('pool_${i}_${['B', 'O', 'E', 'R', 'D'][i]}')),
        );
        await tester.pump();
      }

      // Still ungraded so learner can review and fix slots
      expect(find.text('Chưa chính xác'), findsNothing);
      expect(find.text('Chính xác!'), findsNothing);

      // Remove E (slot 2) and R (slot 3), then place R then E
      await tester.tap(find.byKey(const Key('word_scramble_slot_2')));
      await tester.pump();
      await tester.tap(find.byKey(const Key('word_scramble_slot_3')));
      await tester.pump();
      await tester.tap(find.text('R').last);
      await tester.pump();
      await tester.tap(find.text('E').last);
      await tester.pump();

      // Now explicitly tap Kiểm tra
      await tester.tap(find.byKey(const Key('word_scramble_check_button')));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(find.text('Chính xác!'), findsOneWidget);
      for (var i = 0; i < 5; i++) {
        expect(_slotText(tester, 'word_scramble_slot_', i), 'BORED'[i]);
        expect(
          _slotBgColor(tester, 'word_scramble_slot_', i),
          AppColors.greenSuccess,
        );
      }

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    },
  );

  testWidgets(
    'wrong answer preserves submitted letters with per-letter colors and shows separate correct answer row across navigation',
    (tester) async {
      tester.view.physicalSize = const Size(1280, 960);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final provider = GamesProvider(
        repository: _FakeWordScrambleRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(_wrapWordScramble(provider));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      // Submit BOERD (mistapped E/R order for BORED)
      for (var i = 0; i < 5; i++) {
        await tester.tap(
          find.byKey(ValueKey('pool_${i}_${['B', 'O', 'E', 'R', 'D'][i]}')),
        );
        await tester.pump();
      }
      await tester.tap(find.byKey(const Key('word_scramble_check_button')));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(find.text('Chưa chính xác'), findsOneWidget);
      expect(find.text('Đáp án của bạn: boerd'), findsOneWidget);

      // User's answer slots MUST keep BOERD (B,O,D green; E,R red)
      for (var i = 0; i < 5; i++) {
        expect(_slotText(tester, 'word_scramble_slot_', i), 'BOERD'[i]);
      }
      expect(
        _slotBgColor(tester, 'word_scramble_slot_', 0),
        AppColors.greenSuccess,
      );
      expect(
        _slotBgColor(tester, 'word_scramble_slot_', 1),
        AppColors.greenSuccess,
      );
      expect(
        _slotBgColor(tester, 'word_scramble_slot_', 2),
        AppColors.errorDark,
      );
      expect(
        _slotBgColor(tester, 'word_scramble_slot_', 3),
        AppColors.errorDark,
      );
      expect(
        _slotBgColor(tester, 'word_scramble_slot_', 4),
        AppColors.greenSuccess,
      );

      // Separate correct-spelling tiles MUST show BORED in green
      for (var i = 0; i < 5; i++) {
        expect(
          _slotText(tester, 'word_scramble_correct_slot_', i),
          'BORED'[i],
        );
        expect(
          _slotBgColor(tester, 'word_scramble_correct_slot_', i),
          AppColors.greenSuccess,
        );
      }

      // Navigate Next -> confirm Word 2 -> Previous -> confirm Word 1 still preserves BOERD
      await tester.ensureVisible(find.text('Câu tiếp theo'));
      await tester.tap(find.text('Câu tiếp theo'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));
      expect(find.text('Từ 2/2'), findsOneWidget);

      await tester.ensureVisible(find.text('Câu trước'));
      await tester.tap(find.text('Câu trước'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));
      expect(find.text('Từ 1/2'), findsOneWidget);

      for (var i = 0; i < 5; i++) {
        expect(_slotText(tester, 'word_scramble_slot_', i), 'BOERD'[i]);
        expect(
          _slotText(tester, 'word_scramble_correct_slot_', i),
          'BORED'[i],
        );
      }

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    },
  );

  testWidgets('Clear button resets placed slots back to pool', (tester) async {
    final provider = GamesProvider(
      repository: _FakeWordScrambleRepository(),
      notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
    );

    await tester.pumpWidget(_wrapWordScramble(provider));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 100));

    await tester.tap(find.byKey(const ValueKey('pool_0_B')));
    await tester.pump();
    await tester.tap(find.byKey(const ValueKey('pool_1_O')));
    await tester.pump();
    expect(_slotText(tester, 'word_scramble_slot_', 0), 'B');
    expect(_slotText(tester, 'word_scramble_slot_', 1), 'O');

    await tester.tap(find.byKey(const Key('word_scramble_clear_button')));
    await tester.pump();

    expect(_slotText(tester, 'word_scramble_slot_', 0), '');
    expect(_slotText(tester, 'word_scramble_slot_', 1), '');
    expect(find.byKey(const ValueKey('pool_0_B')), findsOneWidget);
    expect(find.byKey(const ValueKey('pool_1_O')), findsOneWidget);

    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pump();
  });
}
