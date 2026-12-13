import 'dart:async';
import 'dart:typed_data';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:just_audio/just_audio.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/games_repository.dart';
import 'package:lexilingo_app/features/games/data/services/game_pronunciation_service.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/fill_blank_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/grammar_quiz_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/hangman_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/matching_game_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/spelling_bee_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/word_scramble_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/deep_explanation_sheet.dart';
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
import 'package:lexilingo_app/features/voice/data/datasources/voice_remote_datasource.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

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
  'wordScramble': {
    'title': 'Word Scramble',
    'hintButton': 'Gợi ý',
    'skipButton': 'Bỏ qua',
  },
  'matching': {
    'title': 'Matching Game',
  },
  'spellingBee': {
    'title': 'Spelling Bee',
    'submitButton': 'Kiểm tra chính tả',
  },
  'hangman': {
    'title': 'Hangman',
    'hintUsedLabel': 'Đã mở',
  },
  'fillBlank': {
    'title': 'Fill in the Blank',
  },
  'grammarQuiz': {
    'title': 'Grammar Quiz',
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

class _FakeVoiceRemoteDataSource implements VoiceRemoteDataSource {
  @override
  Future<Uint8List> synthesizeSpeech({required String text}) async =>
      Uint8List.fromList([0x49, 0x44, 0x33, 0x00]);

  @override
  Future<Map<String, dynamic>> transcribeAudio({
    required Uint8List audioData,
    required String filename,
    String? language,
  }) async => const {'text': ''};
}

class _FakeAudioPlayerAdapter implements AudioPlayerAdapter {
  final _ctrl = StreamController<PlayerState>.broadcast();

  @override
  Stream<PlayerState> get playerStateStream => _ctrl.stream;

  @override
  Future<void> playBytes(Uint8List bytes) async {
    _ctrl.add(PlayerState(true, ProcessingState.ready));
  }

  @override
  Future<void> playUrl(String url) async {
    _ctrl.add(PlayerState(true, ProcessingState.ready));
  }

  @override
  Future<void> stop() async {
    _ctrl.add(PlayerState(false, ProcessingState.idle));
  }

  @override
  Future<void> dispose() async {
    await _ctrl.close();
  }
}

GameExplanation _richGrammarExplanation({
  String correctAnswer = 'will have finished',
}) =>
    GameExplanation(
      summary: 'Dùng Future Perfect với mốc thời gian tương lai "by 6 PM".',
      rule: 'By + thời điểm tương lai + S + will have + V3/ed.',
      example: 'Engineers will have finished the audit by 6 PM.',
      correctAnswer: correctAnswer,
      completeSentence: 'Engineers will have finished the audit by 6 PM.',
      vietnameseTranslation:
          'Các kỹ sư sẽ hoàn thành kiểm toán trước 6 giờ tối.',
      vietnameseMeaning: 'Sẽ hoàn thành trước một mốc thời gian tương lai.',
      grammarRule:
          'Thì Tương lai hoàn thành (will have + V3) diễn tả hành động hoàn tất trước một thời điểm xác định trong tương lai.',
      stepByStep: const [
        'Bước 1: Gặp cụm "by 6 PM" chỉ mốc hoàn thành trước thời điểm tương lai.',
        'Bước 2: Chọn cấu trúc will have + V3/ed.',
      ],
      whyCorrect:
          '"will have finished" diễn đạt đúng việc hành động đã hoàn tất trước 6 giờ tối.',
      optionAnalysis: const {
        'will have finished': 'Đúng — Tương lai hoàn thành với "by 6 PM".',
        'finish': 'Sai — Hiện tại đơn không diễn tả mốc hoàn tất tương lai.',
        'finished': 'Sai — Quá khứ đơn lệch khung thời gian tương lai.',
      },
      whyOthersWrong: const {
        'finish': 'Hiện tại đơn dùng cho lịch trình cố định hoặc thói quen.',
        'finished': 'Quá khứ đơn chỉ sự việc đã chấm dứt trong quá khứ.',
      },
      additionalExamples: const [
        GameExampleItem(
          en: 'She will have submitted the report by noon.',
          vi: 'Cô ấy sẽ nộp xong báo cáo trước trưa.',
        ),
      ],
      bilingualExamples: const [
        GameExampleItem(
          en: 'She will have submitted the report by noon.',
          vi: 'Cô ấy sẽ nộp xong báo cáo trước trưa.',
        ),
      ],
      usageContext:
          'Thường dùng trong báo cáo tiến độ, lịch trình công việc và đặt mục tiêu thời hạn.',
      alternatives: const ['will complete ... by 6 PM', 'are expected to finish by 6 PM'],
      commonMistakes: const ['Nhầm lẫn giữa Future Simple và Future Perfect sau "by".'],
      memoryTip: 'Thấy "by + giờ/ngày tương lai" -> nghĩ ngay tới will have + V3.',
      ipa: '/wɪl hæv ˈfɪnɪʃt/',
      partOfSpeech: 'verb phrase',
      cefrLevel: 'B1',
      explanationDepth: 'intermediate',
      reviewRecommendation: 'Ôn lại nhóm câu có từ khóa "by + future time".',
      acceptedAnswers: [correctAnswer],
      sourceType: 'verified_authored',
    );

GameExplanation _spellingOnlyVocabExplanation(String word) => GameExplanation(
  summary: '"$word" là danh từ chỉ lịch trình di chuyển.',
  rule: '',
  example: 'Check the $word before leaving.',
  correctAnswer: word,
  completeSentence: 'Check the $word before leaving.',
  vietnameseTranslation: '',
  vietnameseMeaning: 'hành trình / lịch trình chuyến đi',
  grammarRule: '',
  stepByStep: const [],
  whyCorrect: '"$word" có âm /ə/ và nghĩa đúng với gợi ý.',
  optionAnalysis: const {},
  whyOthersWrong: const {},
  additionalExamples: const [],
  bilingualExamples: const [],
  usageContext: 'Dùng trong bối cảnh du lịch và kế hoạch di chuyển.',
  alternatives: const ['schedule', 'route'],
  commonMistakes: const ['Viết thiếu âm cuối không nhấn.'],
  memoryTip: 'Chia từ thành từng âm tiết rõ ràng khi viết chính tả.',
  ipa: '/ɪˈtɪnəreri/',
  partOfSpeech: 'noun',
  cefrLevel: 'A2',
  explanationDepth: 'foundational',
  sourceType: 'verified_authored',
);

class _SixGamesRecordingRepository extends GamesRepository {
  final List<Map<String, dynamic>> startCalls = [];
  final List<String> completionKeys = [];
  bool failNextSaveAnswer = false;
  bool failNextComplete = false;
  GameSessionProgress? savedProgress;
  String? storedSessionId;

  @override
  Future<String?> getSavedSessionId({
    required GameType gameType,
    required String level,
  }) async => storedSessionId;

  @override
  Future<void> saveSessionId({
    required GameType gameType,
    required String level,
    required String sessionId,
  }) async {
    storedSessionId = sessionId;
  }

  @override
  Future<void> clearSavedSession({
    required GameType gameType,
    required String level,
  }) async {
    storedSessionId = null;
  }

  @override
  Future<GameSessionProgress> getGameSessionProgress(String sessionId) async {
    if (savedProgress != null) return savedProgress!;
    throw Exception('No saved progress');
  }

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
    startCalls.add({
      'game': 'word_scramble',
      'level': level,
      'topic': topic,
      'difficulty': difficulty,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': excludeIds,
    });
    return WordScrambleGame(
      sessionId: 'ws-sess-${startCalls.length}',
      cefrLevel: level,
      timerSeconds: 45,
      baseXpPerWord: 10,
      streakBonusThreshold: 3,
      words: const [
        ScrambleWord(
          wordId: 'ws-1',
          word: 'passport',
          shuffledLetters: ['P', 'A', 'S', 'S', 'P', 'O', 'R', 'T'],
          hint: 'Travel ID',
          definition: 'Official travel document',
          exampleSentence: 'Show your passport at the gate.',
          ipaPronunciation: '/ˈpɑːspɔːrt/',
          xpValue: 10,
          letterCount: 8,
          cefrLevel: 'A1',
          vietnameseTranslation: 'hộ chiếu',
        ),
      ],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

  @override
  Future<MatchingGame> startMatchingRound({
    String level = 'A1',
    int count = 6,
    String variant = 'definition',
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    startCalls.add({
      'game': 'matching',
      'level': level,
      'topic': topic,
      'difficulty': difficulty,
      'variant': variant,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': excludeIds,
    });
    return MatchingGame(
      sessionId: 'mg-sess-${startCalls.length}',
      cefrLevel: level,
      variant: variant,
      timerSeconds: 60,
      timeBonusThreshold: 0.5,
      baseXp: 20,
      pairs: const [
        MatchingPair(
          wordId: 'mg-1',
          word: 'ticket',
          matchText: 'vé tàu hoặc vé máy bay',
          variant: 'vietnamese',
        ),
      ],
      wordsColumn: const ['ticket'],
      definitionsColumn: const ['vé tàu hoặc vé máy bay'],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

  @override
  Future<SpellingBeeGame> startSpellingBeeRound({
    String level = 'A1',
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    startCalls.add({
      'game': 'spelling_bee',
      'level': level,
      'topic': topic,
      'difficulty': difficulty,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': excludeIds,
    });
    return SpellingBeeGame(
      sessionId: 'sb-sess-${startCalls.length}',
      cefrLevel: level,
      timerSeconds: 60,
      words: const [
        SpellingBeeWord(
          wordId: 'sb-1',
          word: 'airport',
          ipaPronunciation: '/ˈerpɔːrt/',
          definition: 'Place where planes land and take off',
          exampleSentence: 'Arrive at the airport early.',
          xpValue: 15,
          maxReplays: 3,
          vietnameseTranslation: 'sân bay',
        ),
      ],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

  @override
  Future<HangmanGame> startHangmanRound({
    String level = 'A1',
    String? category,
    String? topic,
    String? difficulty,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
  }) async {
    startCalls.add({
      'game': 'hangman',
      'level': level,
      'topic': topic ?? category,
      'difficulty': difficulty,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': excludeIds,
    });
    final lives = difficulty == 'hard' ? 5 : (difficulty == 'easy' ? 7 : 6);
    return HangmanGame(
      sessionId: 'hm-sess-${startCalls.length}',
      wordId: 'hm-1',
      word: 'CAT',
      letterCount: 3,
      category: topic ?? category ?? 'animals',
      cefrLevel: level,
      hints: const HangmanHints(
        hint1Free: 'Small pet animal',
        hint2XpCost: 3,
        hint2Definition: 'A small domesticated feline',
        hint3XpCost: 4,
      ),
      maxLives: lives,
      baseXp: 15,
      vietnameseTranslation: 'con mèo',
      exampleSentence: 'The cat sleeps on the sofa.',
      ipaPronunciation: '/kæt/',
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

  @override
  Future<FillBlankGame> startFillBlankRound({
    String level = 'A1',
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    startCalls.add({
      'game': 'fill_blank',
      'level': level,
      'topic': topic,
      'difficulty': difficulty,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': excludeIds,
    });
    return FillBlankGame(
      sessionId: 'fb-sess-${startCalls.length}',
      cefrLevel: level,
      timerSecondsPerQuestion: 20,
      totalXp: 20,
      questions: const [
        FillBlankQuestion(
          id: '1',
          sentence: 'Engineers ___ the audit by 6 PM.',
          options: ['will have finished', 'finish', 'finished'],
          correctAnswer: '', // Zero pre-submit answer leak
          cefrLevel: 'B1',
        ),
      ],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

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
    startCalls.add({
      'game': 'grammar_quiz',
      'level': level,
      'topic': topic,
      'difficulty': difficulty,
      'mode': mode,
      'sourceSessionId': sourceSessionId,
      'wordIds': wordIds,
      'excludeIds': GamesRepository.scopedExcludedIds,
    });
    return GrammarQuizGame(
      sessionId: 'gq-sess-${startCalls.length}',
      cefrLevel: level,
      topic: topic ?? 'tenses',
      difficultyTier: difficulty ?? 'medium',
      timerSecondsPerQuestion: 15,
      totalXp: 25,
      questions: const [
        GrammarQuizQuestion(
          id: '1',
          question: 'By 6 PM tomorrow, they ___ the migration.',
          options: ['will have finished', 'finish', 'finished'],
          correctAnswer: '', // Zero pre-submit answer leak
          topic: 'tenses',
          cefrLevel: 'B1',
        ),
      ],
      roundMode: mode,
      sourceSessionId: sourceSessionId,
    );
  }

  @override
  Future<GameAnswerFeedback> saveGameAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    if (failNextSaveAnswer) {
      failNextSaveAnswer = false;
      throw Exception('network timeout');
    }
    if (sessionId.startsWith('sb-')) {
      return GameAnswerFeedback(
        sessionId: sessionId,
        itemId: itemId,
        answer: answer,
        isCorrect: answer.toLowerCase() == 'airport',
        correctAnswer: 'airport',
        explanation: _spellingOnlyVocabExplanation('airport'),
      );
    }
    if (sessionId.startsWith('mg-') ||
        sessionId.startsWith('ws-') ||
        sessionId.startsWith('hm-')) {
      final word = sessionId.startsWith('mg-')
          ? 'ticket'
          : (sessionId.startsWith('hm-') ? 'cat' : 'passport');
      return GameAnswerFeedback(
        sessionId: sessionId,
        itemId: itemId,
        answer: answer,
        isCorrect: true,
        correctAnswer: word,
        explanation: _spellingOnlyVocabExplanation(word),
      );
    }
    return GameAnswerFeedback(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
      isCorrect: answer == 'will have finished',
      correctAnswer: 'will have finished',
      explanation: _richGrammarExplanation(),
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
    if (roundCompletionKey != null) {
      completionKeys.add(roundCompletionKey);
    }
    if (failNextComplete) {
      failNextComplete = false;
      throw Exception('offline during complete');
    }
    return XPAwardResult(
      xpAwarded: 25,
      baseXp: 25,
      newTotalXp: 150,
      oldLevel: 1,
      newLevel: 2,
      gemsAwarded: 3,
      roundMode: 'new',
      awardStatus: 'awarded',
      sessionId: sessionId,
      message: '+25 XP',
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
          currentStreak: 4,
          longestStreak: 7,
          totalDaysActive: 12,
          freezeCount: 1,
          streakIncreased: false,
          streakSaved: false,
        ),
      );

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

ThemeData _testTheme() => ThemeData.light(useMaterial3: true).copyWith(
  extensions: [UniverseTokens.light],
);

Widget _wrapTestApp({
  required Widget home,
  required GamesProvider gamesProvider,
  Size viewport = const Size(412, 915),
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _ViTestAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<GamesProvider>.value(value: gamesProvider),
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
            theme: _testTheme(),
            home: home,
          ),
        ),
      ),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  group('GamesProvider filter forwarding, excludeIds & retry resilience', () {
    test('forwards CEFR, topic, difficulty & excludeIds across all 6 games', () async {
      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await provider.loadWordScramble(
        level: 'B1',
        topic: 'travel',
        difficulty: 'hard',
        excludeIds: const ['w1', 'w2'],
      );
      await provider.loadMatchingGame(
        level: 'B1',
        topic: 'travel',
        difficulty: 'medium',
        variant: 'vietnamese',
        excludeIds: const ['m1'],
      );
      await provider.loadSpellingBee(
        level: 'B2',
        topic: 'technology',
        difficulty: 'easy',
        excludeIds: const ['s1'],
      );
      await provider.loadHangman(
        level: 'A2',
        topic: 'animals',
        difficulty: 'hard',
        excludeIds: const ['h1'],
      );
      await provider.loadFillBlank(
        level: 'B1',
        topic: 'tenses',
        difficulty: 'medium',
        excludeIds: const ['f1'],
      );
      await provider.loadGrammarQuiz(
        level: 'B1',
        topic: 'tenses',
        difficulty: 'hard',
        excludeIds: const ['g1', 'g2'],
      );

      expect(repo.startCalls, hasLength(6));
      for (final call in repo.startCalls) {
        expect(call['excludeIds'], isNotEmpty);
        expect(call['topic'], isNotNull);
        expect(call['difficulty'], isNotNull);
      }
      expect(repo.startCalls.last['game'], 'grammar_quiz');
      expect(repo.startCalls.last['excludeIds'], equals(['g1', 'g2']));
    });

    test('retries completeGame with identical idempotency key after transient failure', () async {
      final repo = _SixGamesRecordingRepository()..failNextComplete = true;
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );
      await provider.loadFillBlank(level: 'B1');
      final sessionId = provider.fillBlank!.sessionId;

      repo.failNextSaveAnswer = true;
      final firstSave = await provider.saveAnswer(
        sessionId: sessionId,
        itemId: '1',
        answer: 'will have finished',
      );
      expect(firstSave, isNull);
      final retrySave = await provider.saveAnswer(
        sessionId: sessionId,
        itemId: '1',
        answer: 'will have finished',
      );
      expect(retrySave, isNotNull);
      expect(retrySave!.isCorrect, isTrue);

      final firstComplete = await provider.completeGame(
        gameType: GameType.fillBlank,
        sessionId: sessionId,
        score: 100,
        totalQuestions: 1,
        correctAnswers: 1,
        answers: const [{'id': '1', 'answer': 'will have finished'}],
      );
      expect(firstComplete, isNull);
      expect(provider.awardError, isNotNull);
      expect(provider.lastGameResult, isNotNull);

      final retryComplete = await provider.retryLastCompletion();
      expect(retryComplete, isNotNull);
      expect(retryComplete!.awardStatus, 'awarded');
      expect(repo.completionKeys, hasLength(2));
      expect(repo.completionKeys[0], repo.completionKeys[1]);
    });
  });

  group('All 6 game screens UI: zero auto-advance, filter changes, explanations', () {
    testWidgets('WordScrambleScreen keeps explanation on screen and forwards filters', (tester) async {
      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const WordScrambleScreen(level: 'A1', topic: 'travel', difficulty: 'easy'),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(repo.startCalls.first['difficulty'], 'easy');
      expect(repo.startCalls.first['topic'], 'travel');

      // Skip triggers feedback card and must NOT auto-advance after 2s
      await tester.tap(find.text('Bỏ qua'));
      await tester.pump();
      await tester.pump(const Duration(seconds: 2));
      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);

      // Clean up active timer before unmounting
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });

    testWidgets('MatchingGameScreen pairs without auto-advance and supports clean cards', (tester) async {
      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const MatchingGameScreen(
            level: 'A1',
            variant: 'vietnamese',
            topic: 'travel',
            difficulty: 'medium',
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(repo.startCalls.first['variant'], 'vietnamese');
      expect(repo.startCalls.first['difficulty'], 'medium');

      await tester.tap(find.text('vé tàu hoặc vé máy bay'));
      await tester.pump();
      await tester.pump(const Duration(seconds: 2));

      expect(find.textContaining('chưa có dữ liệu'), findsNothing);

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });

    testWidgets('SpellingBeeScreen omits empty grammar_rule & keeps feedback without auto-advance', (tester) async {
      final prevAllowReassignment = sl.allowReassignment;
      sl.allowReassignment = true;
      final fakeAudio = _FakeAudioPlayerAdapter();
      final fakeService = GamePronunciationService(
        voiceDataSource: _FakeVoiceRemoteDataSource(),
        player: fakeAudio,
      );
      sl.registerSingleton<GamePronunciationService>(fakeService);
      addTearDown(() {
        sl.allowReassignment = prevAllowReassignment;
      });

      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const SpellingBeeScreen(
            level: 'A2',
            topic: 'travel',
            difficulty: 'easy',
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      await tester.enterText(find.byType(TextField), 'airport');
      await tester.tap(find.text('Kiểm tra chính tả'));
      await tester.pump();
      await tester.pump(const Duration(seconds: 2));

      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);
      expect(find.textContaining('chưa có dữ liệu'), findsNothing);
      expect(find.text('Phân tích các lựa chọn'), findsNothing);
      await tester.ensureVisible(find.text('Giải thích kỹ hơn'));
      await tester.tap(find.text('Giải thích kỹ hơn'));
      await tester.pump();
      expect(
        find.textContaining('Ngữ cảnh sử dụng', findRichText: true),
        findsOneWidget,
      );
      expect(
        find.textContaining('Cách diễn đạt thay thế', findRichText: true),
        findsOneWidget,
      );

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });

    testWidgets('HangmanScreen sets 5 lives on hard and shows explanation without auto-advance', (tester) async {
      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const HangmanScreen(
            level: 'A1',
            topic: 'animals',
            difficulty: 'hard',
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(repo.startCalls.first['difficulty'], 'hard');
      expect(find.byIcon(Icons.favorite), findsNWidgets(5));

      for (final ch in ['C', 'A', 'T']) {
        await tester.tap(find.text(ch).first);
        await tester.pump();
      }
      await tester.pump(const Duration(seconds: 2));

      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });

    testWidgets('FillBlankScreen blocks auto-advance, renders 12-section explanation & navigates to Result actions', (tester) async {
      final prevOpener = GameResultScreen.registeredPlayedVocabularyOpener;
      GameResultScreen.registeredPlayedVocabularyOpener = (_) async {};
      addTearDown(() => GameResultScreen.registeredPlayedVocabularyOpener = prevOpener);

      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const FillBlankScreen(
            level: 'B1',
            topic: 'tenses',
            difficulty: 'medium',
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      await tester.tap(find.text('will have finished'));
      await tester.pump();
      await tester.pump(const Duration(seconds: 2));

      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);
      await tester.ensureVisible(find.text('Giải thích kỹ hơn'));
      await tester.tap(find.text('Giải thích kỹ hơn'));
      await tester.pump();
      expect(
        find.textContaining('Ngữ cảnh sử dụng', findRichText: true),
        findsOneWidget,
      );
      expect(
        find.textContaining('Cách diễn đạt thay thế', findRichText: true),
        findsOneWidget,
      );

      await tester.ensureVisible(find.text('Hoàn thành'));
      await tester.tap(find.text('Hoàn thành'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 1300));
      await tester.pump(const Duration(milliseconds: 350));

      expect(find.byType(GameResultScreen), findsOneWidget);
      expect(find.text('Chơi tiếp — Bộ từ mới'), findsOneWidget);
      expect(find.text('Chơi lại round này'), findsOneWidget);
      expect(find.text('Từ vựng đã từng chơi'), findsOneWidget);

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump(const Duration(seconds: 2));
    });

    testWidgets('GrammarQuizScreen difficulty ChoiceChip preserves CEFR level & topic', (tester) async {
      final repo = _SixGamesRecordingRepository();
      final provider = GamesProvider(
        repository: repo,
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: const GrammarQuizScreen(
            level: 'B1',
            topic: 'tenses',
            difficulty: 'medium',
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(repo.startCalls, hasLength(1));
      expect(repo.startCalls.first['level'], 'B1');
      expect(repo.startCalls.first['topic'], 'tenses');
      expect(repo.startCalls.first['difficulty'], 'medium');

      await tester.tap(find.text('Khó'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(repo.startCalls, hasLength(2));
      expect(repo.startCalls.last['level'], 'B1');
      expect(repo.startCalls.last['topic'], 'tenses');
      expect(repo.startCalls.last['difficulty'], 'hard');

      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });
  });

  group('Explanation card & Mode switcher sheet quality gates', () {
    testWidgets('DeepExplanationSheet hides empty grammar/distractor cards on vocab-only item', (tester) async {
      final provider = GamesProvider(
        repository: _SixGamesRecordingRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: Scaffold(
            body: SingleChildScrollView(
              child: DeepExplanationSheet(
                isCorrect: true,
                selectedAnswer: 'airport',
                correctAnswer: 'airport',
                completeSentence: 'Check the airport before leaving.',
                explanation: _spellingOnlyVocabExplanation('airport'),
                fallbackRule: 'Place where planes land',
                fallbackExample: '',
                isSavedToNotebook: false,
                isFlaggedForReview: false,
                onSaveToNotebook: () {},
                onToggleReviewFlag: () {},
              ),
            ),
          ),
        ),
      );
      await tester.pump();

      expect(find.textContaining('chưa có dữ liệu'), findsNothing);
      expect(find.text('Ngữ cảnh sử dụng'), findsOneWidget);
      expect(find.text('Cách diễn đạt thay thế'), findsOneWidget);
      expect(find.textContaining('Đây là đáp án đúng'), findsNothing);
    });

    testWidgets('GameAnswerExplanationCard hides empty example toggle & placeholders when no examples exist', (tester) async {
      final provider = GamesProvider(
        repository: _SixGamesRecordingRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );
      const minimalExplanation = GameExplanation(
        summary: 'Từ "queue" viết với hai cặp nguyên âm ue.',
        rule: '',
        example: '',
        correctAnswer: 'queue',
        completeSentence: '',
        vietnameseMeaning: 'hàng đợi',
        whyCorrect: 'Kết thúc bằng hai chữ cái "ue" kép.',
        grammarRule: '',
      );

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: Scaffold(
            body: SingleChildScrollView(
              child: GameAnswerExplanationCard(
                isCorrect: true,
                selectedAnswer: 'queue',
                correctAnswer: 'queue',
                explanation: minimalExplanation,
                fallbackRule: '',
                fallbackExample: '',
                isSavedToNotebook: false,
                isFlaggedForReview: false,
                onSaveToNotebook: () {},
              ),
            ),
          ),
        ),
      );
      await tester.pump();

      expect(find.text('Xem thêm ví dụ'), findsNothing);
      expect(find.textContaining('chưa có dữ liệu'), findsNothing);
      expect(find.textContaining('Chưa có ví dụ'), findsNothing);
    });

    testWidgets('showGameModeSwitcherSheet selects CEFR, difficulty & topic', (tester) async {
      final provider = GamesProvider(
        repository: _SixGamesRecordingRepository(),
        notebookRepository: const MistakeNotebookRepository(syncEnabled: false),
      );
      ({String level, String? difficulty, String? variant, String? topic})? picked;

      await tester.pumpWidget(
        _wrapTestApp(
          gamesProvider: provider,
          home: Builder(
            builder: (context) => Scaffold(
              body: ElevatedButton(
                onPressed: () async {
                  picked = await showGameModeSwitcherSheet(
                    context,
                    gameType: GameType.wordScramble,
                    currentLevel: 'A1',
                    currentDifficulty: 'mixed',
                    currentTopic: null,
                  );
                },
                child: const Text('Open Switcher'),
              ),
            ),
          ),
        ),
      );
      await tester.pump();

      await tester.tap(find.text('Open Switcher'));
      await tester.pumpAndSettle();

      await tester.ensureVisible(find.text('B2'));
      await tester.tap(find.text('B2'));
      await tester.ensureVisible(find.text('Khó'));
      await tester.tap(find.text('Khó'));
      await tester.ensureVisible(find.text('Du lịch'));
      await tester.tap(find.text('Du lịch'));
      await tester.ensureVisible(find.text('Bắt đầu ngay'));
      await tester.tap(find.text('Bắt đầu ngay'));
      await tester.pumpAndSettle();

      expect(picked, isNotNull);
      expect(picked!.level, 'B2');
      expect(picked!.difficulty, 'hard');
      expect(picked!.topic, 'travel');
    });
  });
}
