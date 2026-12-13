import 'dart:convert';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/network/network_info.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/features/vocabulary/data/models/vocabulary_tags.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/user_vocabulary_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocab_word.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocab_repository.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/add_word_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_due_vocabulary_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_words_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/submit_review_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/pages/vocab_library_page.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/quiz_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/vocab_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/flashcard_review_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/quiz_review_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/quiz_option_card.dart';
import 'package:lexilingo_app/features/vocabulary/vocabulary_di.dart'
    as vocab_di;
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _AlwaysConnectedNetworkInfo implements NetworkInfo {
  @override
  Future<bool> get isConnected async => true;
}

class _EmptyLocalVocabRepository implements VocabRepository {
  @override
  Future<Either<Failure, void>> addWord(VocabWord word) async =>
      const Right(null);

  @override
  Future<Either<Failure, List<VocabWord>>> getWords() async => const Right([]);
}

class _FakeVocabularyRepository extends Fake implements VocabularyRepository {
  final List<VocabularyItemEntity> catalog;

  _FakeVocabularyRepository(this.catalog);

  @override
  Future<Either<Failure, List<VocabularyItemEntity>>> getVocabularyItems({
    String? courseId,
    String? lessonId,
    String? difficultyLevel,
    String? tag,
    String? search,
    int limit = 50,
    int offset = 0,
  }) async {
    final canonical = normalizeVocabularyTopic(tag);
    final matched = catalog
        .where(
          (item) =>
              canonical == null ||
              normalizeVocabularyTags(item.tags).contains(canonical),
        )
        .skip(offset)
        .take(limit)
        .toList();
    return Right(matched);
  }

  @override
  Future<Either<Failure, VocabularyItemEntity>> getVocabularyItem(
    String id,
  ) async {
    final found = catalog.where((item) => item.id == id).firstOrNull;
    if (found == null) {
      return const Left(ServerFailure('Not found'));
    }
    return Right(found);
  }

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getDueVocabulary({
    int limit = 20,
    String? courseId,
  }) async {
    final due = catalog
        .take(limit)
        .map(
          (item) => UserVocabularyEntity(
            id: 'uv-${item.id}',
            userId: 'user-1',
            vocabularyId: item.id,
            word: item.word,
            status: VocabularyStatus.learning,
            nextReviewDate: DateTime.utc(2026, 11, 18),
            addedAt: DateTime.utc(2026, 11, 18),
          ),
        )
        .toList();
    return Right(due);
  }

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getUserCollection({
    VocabularyStatus? status,
    int limit = 50,
    int offset = 0,
  }) async => const Right([]);

  @override
  Future<Either<Failure, UserVocabularyEntity>> addToCollection(
    String vocabularyId,
  ) async => Right(
    UserVocabularyEntity(
      id: 'uv-$vocabularyId',
      userId: 'user-1',
      vocabularyId: vocabularyId,
      status: VocabularyStatus.learning,
      nextReviewDate: DateTime.utc(2026, 11, 18),
      addedAt: DateTime.utc(2026, 11, 18),
    ),
  );
}

class _VocabTestAssetLoader extends AssetLoader {
  const _VocabTestAssetLoader();

  @override
  Future<Map<String, dynamic>> load(String path, Locale locale) async {
    final isVi = locale.languageCode == 'vi';
    return {
      'common': {
        'retry': isVi ? 'Thử lại' : 'Retry',
        'cancel': isVi ? 'Hủy' : 'Cancel',
        'create': isVi ? 'Tạo' : 'Create',
        'delete': isVi ? 'Xóa' : 'Delete',
      },
      'vocabulary': {
        'library': isVi ? 'Thư viện từ vựng' : 'Vocabulary Library',
        'tabWords': isVi ? 'Từ vựng' : 'Words',
        'tabTopics': isVi ? 'Thẻ theo chủ đề' : 'Topics',
        'searchPlaceholder': isVi ? 'Tìm kiếm từ vựng...' : 'Search words...',
        'filterAll': isVi ? 'Tất cả' : 'All',
        'recentWordsHeader': isVi ? 'TỪ VỰNG GẦN ĐÂY' : 'RECENT WORDS',
        'wordCount': isVi ? '{count} từ' : '{count} words',
        'systemTopicsHeader': isVi ? 'Chủ đề hệ thống' : 'System Topics',
        'customDecksHeader': isVi ? 'Bộ sưu tập của bạn' : 'Custom Decks',
        'createCustomDeck': isVi ? 'Tạo bộ thẻ' : 'Create Deck',
        'startLearning': isVi ? 'Bắt đầu' : 'Start',
        'noDefinitionYet': isVi ? 'Chưa có định nghĩa' : 'No definition yet',
        'startStudyFailed': isVi
            ? 'Không thể bắt đầu phiên học'
            : 'Failed to start study session',
        'topicGeneral': isVi ? 'Tổng hợp' : 'General',
        'topicGeneralSubtitle': isVi ? 'Từ vựng cốt lõi' : 'Core everyday words',
        'topicTravel': isVi ? 'Du lịch' : 'Travel',
        'topicTravelSubtitle': isVi ? 'Chuyến đi' : 'Trips & transport',
        'topicBusiness': isVi ? 'Kinh doanh' : 'Business',
        'topicBusinessSubtitle': isVi ? 'Công việc' : 'Work & meetings',
        'topicDailyLife': isVi ? 'Cuộc sống hàng ngày' : 'Daily Life',
        'topicDailyLifeSubtitle': isVi ? 'Sinh hoạt' : 'Routines & home',
        'topicScience': isVi ? 'Khoa học' : 'Science',
        'topicScienceSubtitle': isVi ? 'Nghiên cứu' : 'Research & discovery',
        'topicTechnology': isVi ? 'Công nghệ' : 'Technology',
        'topicTechnologySubtitle': isVi ? 'Phần mềm' : 'Digital & software',
      },
      'vocabQuiz': {
        'chooseMode': isVi ? 'Chọn chế độ ôn tập' : 'Choose study mode',
        'modeQuizTitle': isVi ? 'Trắc nghiệm' : 'Quiz Mode',
        'modeQuizSubtitle': isVi
            ? 'Kiểm tra phản xạ từ vựng'
            : 'Multiple-choice practice',
        'modeFlashcardTitle': isVi ? 'Thẻ ghi nhớ' : 'Flashcards',
        'modeFlashcardSubtitle': isVi
            ? 'Lật thẻ với SRS'
            : 'Flip cards with SRS',
        'empty': isVi ? 'Trống' : 'Empty',
        'term': isVi ? 'TỪ VỰNG' : 'TERM',
        'definition': isVi ? 'ĐỊNH NGHĨA' : 'DEFINITION',
        'chooseCorrect': isVi ? 'Chọn đáp án đúng' : 'Choose the correct answer',
        'exitTitle': isVi ? 'Thoát?' : 'Exit quiz?',
        'exitMessage': isVi ? 'Tiến độ sẽ được lưu.' : 'Progress is saved.',
      },
      'lesson': {
        'exit': isVi ? 'Thoát' : 'Exit',
        'exercise': {'speakingTitle': isVi ? 'Luyện nói' : 'Speaking'},
      },
      'flashcard': {
        'reviewSessionTitle': isVi ? 'Ôn tập thẻ' : 'Flashcard Review',
        'loadingVocabulary': isVi ? 'Đang tải...' : 'Loading...',
        'tryAgain': isVi ? 'Thử lại' : 'Try again',
        'noReviewSessionAvailable': isVi ? 'Không có thẻ' : 'No cards available',
        'sessionComplete': isVi ? 'Hoàn thành' : 'Complete',
      },
      'emptyState': {
        'noVocabulary': isVi ? 'Chưa có từ vựng' : 'No Vocabulary',
        'noVocabularyDesc': isVi
            ? 'Thêm từ mới để bắt đầu thư viện của bạn.'
            : 'Add words to build your vocabulary library.',
        'addWords': isVi ? 'Thêm từ' : 'Add Words',
      },
    };
  }
}

List<Map<String, dynamic>> _seedPayloads() => [
  {
    'id': 'v-1',
    'word': 'articulate',
    'definition': 'Able to express ideas clearly.',
    'difficulty_level': 'C1',
    'tags': {'topic': ['general']},
  },
  {
    'id': 'v-2',
    'word': 'airport',
    'definition': 'A place where aircraft take off and land.',
    'difficulty_level': 'A2',
    'tags': {'topic': ['travel']},
  },
  {
    'id': 'v-3',
    'word': 'negotiate',
    'definition': 'To discuss formally to reach agreement.',
    'difficulty_level': 'B2',
    'tags': {'topic': ['business']},
  },
  {
    'id': 'v-4',
    'word': 'morning',
    'definition': 'The early part of the day before noon.',
    'difficulty_level': 'A1',
    'tags': {'topic': ['daily_life']},
  },
  {
    'id': 'v-5',
    'word': 'habit',
    'definition': 'Something that you do regularly.',
    'difficulty_level': 'B1',
    'tags': {'topic': ['daily']},
  },
  {
    'id': 'v-6',
    'word': 'evidence',
    'definition': 'Facts that support a scientific conclusion.',
    'difficulty_level': 'B2',
    'tags': {'topic': ['science']},
  },
  {
    'id': 'v-7',
    'word': 'innovation',
    'definition': 'A new idea, method, or device.',
    'difficulty_level': 'C1',
    'tags': {'topic': ['technology']},
  },
];

List<VocabularyItemEntity> _seedEntities() => _seedPayloads()
    .map(
      (raw) => VocabularyItemEntity(
        id: raw['id'] as String,
        word: raw['word'] as String,
        definition: raw['definition'] as String,
        partOfSpeech: 'noun',
        difficultyLevel: raw['difficulty_level'] as String,
        tags: normalizeVocabularyTags(raw['tags']),
        createdAt: DateTime.utc(2026, 11, 18),
      ),
    )
    .toList();

VocabProvider _createVocabProvider({
  required List<Map<String, dynamic>> payloads,
  List<Map<String, dynamic>> decks = const [],
}) {
  final apiClient = ApiClient(
    client: MockClient((request) async {
      if (request.url.path == '/vocabulary/collection') {
        return http.Response(
          jsonEncode({'items': [], 'total': 0, 'has_more': false}),
          200,
          headers: {'content-type': 'application/json'},
        );
      }
      if (request.url.path == '/vocabulary/decks') {
        return http.Response(
          jsonEncode(decks),
          200,
          headers: {'content-type': 'application/json'},
        );
      }
      if (request.url.path == '/vocabulary/items') {
        final level = request.url.queryParameters['difficulty_level'];
        final tag = request.url.queryParameters['tag'];
        final filtered = payloads.where((raw) {
          if (level != null && raw['difficulty_level'] != level) return false;
          if (tag != null &&
              !normalizeVocabularyTags(raw['tags']).contains(tag)) {
            return false;
          }
          return true;
        }).toList();
        return http.Response(
          jsonEncode({'data': filtered}),
          200,
          headers: {'content-type': 'application/json'},
        );
      }
      return http.Response('Not Found', 404);
    }),
    baseUrl: 'http://test.local',
    networkInfo: _AlwaysConnectedNetworkInfo(),
    enableLogging: false,
  );

  final localRepo = _EmptyLocalVocabRepository();
  return VocabProvider(
    getWordsUseCase: GetWordsUseCase(localRepo),
    addWordUseCase: AddWordUseCase(localRepo),
    apiClient: apiClient,
  );
}

Widget _wrapLibrary({
  required VocabProvider vocabProvider,
  required FlashcardProvider flashcardProvider,
  ThemeData? theme,
  Locale locale = const Locale('en'),
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('en'), Locale('vi')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('en'),
    startLocale: locale,
    useOnlyLangCode: true,
    assetLoader: const _VocabTestAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<VocabProvider>.value(value: vocabProvider),
        ChangeNotifierProvider<FlashcardProvider>.value(
          value: flashcardProvider,
        ),
        ChangeNotifierProvider<TtsSettingsProvider>(
          create: (_) => TtsSettingsProvider(),
        ),
      ],
      child: Builder(
        builder: (context) => MaterialApp(
          theme: theme ?? AppTheme.lightTheme,
          locale: context.locale,
          supportedLocales: context.supportedLocales,
          localizationsDelegates: context.localizationDelegates,
          home: const VocabLibraryPage(),
        ),
      ),
    ),
  );
}

void main() {
  late _FakeVocabularyRepository repo;

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  setUp(() {
    repo = _FakeVocabularyRepository(_seedEntities());
    if (vocab_di.getIt.isRegistered<QuizProvider>()) {
      vocab_di.getIt.unregister<QuizProvider>();
    }
    vocab_di.getIt.registerFactory<QuizProvider>(
      () => QuizProvider(
        getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
        submitReviewUseCase: SubmitReviewUseCase(repo),
        vocabularyRepository: repo,
      ),
    );
  });

  tearDown(() {
    if (vocab_di.getIt.isRegistered<QuizProvider>()) {
      vocab_di.getIt.unregister<QuizProvider>();
    }
  });

  group('VocabLibraryPage illustrated discovery responsive & theme matrix', () {
    for (final entry in [
      (name: 'Desktop 1440x900', size: const Size(1440, 900)),
      (name: 'Tablet 768x1024', size: const Size(768, 1024)),
      (name: 'Mobile 390x844', size: const Size(390, 844)),
    ]) {
      for (final isDark in [false, true]) {
        testWidgets(
          'renders ${entry.name} in ${isDark ? 'Dark' : 'Light'} mode with 0 RenderFlex overflow',
          (tester) async {
            tester.view.physicalSize = entry.size;
            tester.view.devicePixelRatio = 1.0;
            addTearDown(tester.view.reset);

            final vocabProvider = _createVocabProvider(
              payloads: _seedPayloads(),
              decks: const [
                {
                  'id': 'deck-1',
                  'name': 'Travel Essentials',
                  'color': '#0D9488',
                  'item_count': 4,
                },
              ],
            );
            final flashcardProvider = FlashcardProvider(
              getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
              submitReviewUseCase: SubmitReviewUseCase(repo),
              vocabularyRepository: repo,
            );

            await tester.pumpWidget(
              _wrapLibrary(
                vocabProvider: vocabProvider,
                flashcardProvider: flashcardProvider,
                theme: isDark ? AppTheme.darkTheme : AppTheme.lightTheme,
              ),
            );
            await tester.pumpAndSettle();

            expect(tester.takeException(), isNull);
            expect(find.text('Vocabulary by Topic'), findsOneWidget);
            expect(find.text('Vocabulary by CEFR'), findsOneWidget);
            expect(find.text('Flashcards & Review'), findsOneWidget);

            // Real provider metrics (no fake counts)
            expect(find.text('6 topics'), findsOneWidget);
            expect(find.text('5/6 levels · 7 words'), findsOneWidget);
            expect(find.text('1 decks'), findsOneWidget);

            final topicRect = tester.getRect(
              find.byKey(const ValueKey('vocab-discovery-topic-card')),
            );
            final cefrRect = tester.getRect(
              find.byKey(const ValueKey('vocab-discovery-cefr-card')),
            );

            if (entry.size.width >= 1040) {
              // 3-col Desktop
              final reviewRect = tester.getRect(
                find.byKey(const ValueKey('vocab-discovery-review-card')),
              );
              expect(topicRect.top, closeTo(cefrRect.top, 1.0));
              expect(cefrRect.top, closeTo(reviewRect.top, 1.0));
              expect(topicRect.left, lessThan(cefrRect.left));
              expect(cefrRect.left, lessThan(reviewRect.left));
            } else if (entry.size.width >= 640) {
              // 2-col Tablet + wide banner
              final reviewBannerRect = tester.getRect(
                find.byKey(const ValueKey('vocab-discovery-review-banner')),
              );
              expect(find.byType(LexiIllustratedBanner), findsOneWidget);
              expect(topicRect.top, closeTo(cefrRect.top, 1.0));
              expect(topicRect.left, lessThan(cefrRect.left));
              expect(reviewBannerRect.top, greaterThan(topicRect.bottom));
            } else {
              // 1-col Mobile
              final reviewRect = tester.getRect(
                find.byKey(const ValueKey('vocab-discovery-review-card')),
              );
              expect(topicRect.left, closeTo(cefrRect.left, 1.0));
              expect(cefrRect.left, closeTo(reviewRect.left, 1.0));
              expect(cefrRect.top, greaterThan(topicRect.bottom));
              expect(reviewRect.top, greaterThan(cefrRect.bottom));
            }
          },
        );
      }
    }

    testWidgets(
      'empty VocabProvider renders 0 fake metric counts and clean empty state',
      (tester) async {
        tester.view.physicalSize = const Size(390, 844);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.reset);

        final vocabProvider = _createVocabProvider(payloads: const []);
        final flashcardProvider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await tester.pumpWidget(
          _wrapLibrary(
            vocabProvider: vocabProvider,
            flashcardProvider: flashcardProvider,
          ),
        );
        await tester.pumpAndSettle();

        expect(tester.takeException(), isNull);
        expect(find.text('6 topics'), findsNothing);
        expect(find.text('0 words'), findsNothing);
        expect(find.text('0 decks'), findsNothing);
        expect(find.text('Vocabulary by Topic'), findsOneWidget);
      },
    );

    testWidgets('renders Vietnamese locale cleanly on Mobile 390x844', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(390, 844);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.reset);

      final vocabProvider = _createVocabProvider(payloads: _seedPayloads());
      final flashcardProvider = FlashcardProvider(
        getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
        submitReviewUseCase: SubmitReviewUseCase(repo),
        vocabularyRepository: repo,
      );

      await tester.pumpWidget(
        _wrapLibrary(
          vocabProvider: vocabProvider,
          flashcardProvider: flashcardProvider,
          locale: const Locale('vi'),
        ),
      );
      await tester.pumpAndSettle();

      expect(tester.takeException(), isNull);
      expect(find.text('Khám phá từ vựng'), findsOneWidget);
      expect(find.text('Từ vựng theo Chủ đề'), findsOneWidget);
      expect(find.text('Từ vựng theo CEFR'), findsOneWidget);
      expect(find.text('Thẻ ghi nhớ & Ôn tập'), findsOneWidget);
    });
  });

  group('VocabLibraryPage illustrated card interactive flows', () {
    testWidgets(
      'tapping Vocabulary by Topic activates real topic filtering and Clear filters resets',
      (tester) async {
        tester.view.physicalSize = const Size(1440, 900);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.reset);

        final vocabProvider = _createVocabProvider(payloads: _seedPayloads());
        final flashcardProvider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await tester.pumpWidget(
          _wrapLibrary(
            vocabProvider: vocabProvider,
            flashcardProvider: flashcardProvider,
          ),
        );
        await tester.pumpAndSettle();

        await tester.tap(
          find.byKey(const ValueKey('vocab-discovery-topic-card')),
        );
        await tester.pumpAndSettle();

        expect(find.text('Browse by Topic'), findsOneWidget);
        expect(find.text('Travel (1)'), findsOneWidget);

        await tester.tap(find.text('Travel (1)'));
        await tester.pumpAndSettle();

        expect(vocabProvider.selectedTag, 'travel');
        expect(find.text('Topic: Travel'), findsOneWidget);
        expect(find.text('airport'), findsOneWidget);
        expect(find.text('negotiate'), findsNothing);

        await tester.tap(find.text('Clear filters'));
        await tester.pumpAndSettle();

        expect(vocabProvider.selectedTag, isNull);
        expect(find.text('negotiate'), findsOneWidget);
      },
    );

    testWidgets(
      'tapping Vocabulary by CEFR activates real CEFR level filter',
      (tester) async {
        tester.view.physicalSize = const Size(1440, 900);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.reset);

        final vocabProvider = _createVocabProvider(payloads: _seedPayloads());
        final flashcardProvider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await tester.pumpWidget(
          _wrapLibrary(
            vocabProvider: vocabProvider,
            flashcardProvider: flashcardProvider,
          ),
        );
        await tester.pumpAndSettle();

        await tester.tap(
          find.byKey(const ValueKey('vocab-discovery-cefr-card')),
        );
        await tester.pumpAndSettle();

        expect(find.text('Filter by CEFR Level'), findsOneWidget);
        await tester.tap(find.text('Upper-Intermediate · Fluent ideas'));
        await tester.pumpAndSettle();

        expect(vocabProvider.selectedLevel, 'B2');
        expect(find.text('Level: B2 (2)'), findsOneWidget);
        expect(find.text('negotiate'), findsOneWidget);
        expect(find.text('evidence'), findsOneWidget);
        expect(find.text('airport'), findsNothing);
      },
    );

    testWidgets(
      'tapping Flashcards & Review launches Quiz mode and Flashcards mode',
      (tester) async {
        tester.view.physicalSize = const Size(1440, 900);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(tester.view.reset);

        final vocabProvider = _createVocabProvider(payloads: _seedPayloads());
        final flashcardProvider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await tester.pumpWidget(
          _wrapLibrary(
            vocabProvider: vocabProvider,
            flashcardProvider: flashcardProvider,
          ),
        );
        await tester.pumpAndSettle();

        // 1. Launch Quiz Mode
        await tester.tap(
          find.byKey(const ValueKey('vocab-discovery-review-card')),
        );
        await tester.pumpAndSettle();

        expect(find.text('Choose study mode'), findsOneWidget);
        await tester.tap(find.text('Quiz Mode'));
        await tester.pumpAndSettle();

        expect(find.byType(QuizReviewScreen), findsOneWidget);
        expect(find.byType(QuizOptionCard), findsWidgets);

        // Pop back to VocabLibraryPage via exit confirmation dialog
        await tester.tap(find.byIcon(Icons.close));
        await tester.pumpAndSettle();
        await tester.tap(find.text('Exit'));
        await tester.pumpAndSettle();

        // 2. Launch Flashcards Mode
        await tester.tap(
          find.byKey(const ValueKey('vocab-discovery-review-card')),
        );
        await tester.pumpAndSettle();

        await tester.tap(find.text('Flashcards'));
        await tester.pumpAndSettle();

        expect(find.byType(FlashcardReviewScreen), findsOneWidget);
      },
    );
  });
}
