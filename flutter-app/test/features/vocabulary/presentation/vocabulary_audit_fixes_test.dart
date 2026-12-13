import 'dart:convert';
import 'dart:io';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/vocabulary/data/models/vocabulary_tags.dart';
import 'package:lexilingo_app/features/vocabulary/data/services/flashcard_status_service.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/review_session_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/user_vocabulary_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_due_vocabulary_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/submit_review_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/session_complete_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/vocabulary_speaking_practice_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/word_of_day_screen.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LocalI18nLoader extends AssetLoader {
  const _LocalI18nLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async {
    final file = File('$path/${locale.languageCode}.json');
    if (!file.existsSync()) return {};
    return jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  }
}

class _SpyApiClient extends Fake implements ApiClient {
  int patchCalls = 0;

  @override
  Future<Map<String, dynamic>> patch(
    String path, {
    Map<String, String>? headers,
    Object? body,
    Duration? timeout,
  }) async {
    patchCalls++;
    return {'status': 'mastered'};
  }
}

class _AuditVocabRepository extends Fake implements VocabularyRepository {
  VocabularyStatus returnedReviewStatus = VocabularyStatus.learning;
  bool failAddToCollection = false;

  late final VocabularyItemEntity motherItem = VocabularyItemEntity(
    id: 'vocab-mother',
    word: 'mother',
    definition: 'A female parent.',
    translation: const {
      'vi': 'mẹ',
      'examples': [
        {'en': 'My mother cooks dinner every night.', 'vi': 'Mẹ tôi nấu bữa tối.'},
      ],
    },
    pronunciation: '/ˈmʌð.ər/',
    partOfSpeech: 'noun',
    difficultyLevel: 'A1',
    tags: const ['family'],
    createdAt: DateTime.utc(2026, 1, 1),
  );

  late final UserVocabularyEntity userMother = UserVocabularyEntity(
    id: 'uv-mother',
    userId: 'user-1',
    vocabularyId: 'vocab-mother',
    word: 'mother',
    definition: 'A female parent.',
    vietnameseTranslation: 'mẹ',
    pronunciation: '/ˈmʌð.ər/',
    status: VocabularyStatus.learning,
    nextReviewDate: DateTime.utc(2026, 1, 2),
    addedAt: DateTime.utc(2026, 1, 1),
  );

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getDueVocabulary({
    int limit = 20,
  }) async {
    return Right([userMother]);
  }

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getUserCollection({
    VocabularyStatus? status,
    int limit = 50,
    int offset = 0,
  }) async {
    if (offset > 0) return const Right([]);
    return Right([userMother]);
  }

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
    if (offset > 0) return const Right([]);
    return Right([motherItem]);
  }

  @override
  Future<Either<Failure, VocabularyItemEntity>> getVocabularyItem(
    String vocabularyId,
  ) async {
    return Right(motherItem);
  }

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getDeckItems(
    String deckId,
  ) async {
    return Right([userMother]);
  }

  @override
  Future<Either<Failure, ReviewResultEntity>> submitReview(
    String userVocabularyId,
    ReviewQuality quality, {
    int? timeSpentMs,
    String? idempotencyKey,
  }) async {
    return Right(
      ReviewResultEntity(
        userVocabularyId: userVocabularyId,
        quality: quality,
        xpEarned: 10,
        newEaseFactor: 2.5,
        newInterval: 1,
        newRepetitions: 1,
        nextReviewDate: DateTime.utc(2026, 1, 3),
        reviewedAt: DateTime.utc(2026, 1, 2),
        newStatus: returnedReviewStatus,
      ),
    );
  }

  @override
  Future<Either<Failure, UserVocabularyEntity>> addToCollection(
    String vocabularyId,
  ) async {
    if (failAddToCollection) {
      return const Left(ServerFailure(''));
    }
    return Right(userMother);
  }
}

class _StubStreakProvider extends ChangeNotifier implements StreakProvider {
  @override
  bool get milestoneJustReached => false;

  @override
  int get currentStreak => 0;

  @override
  Future<bool> updateStreak() async => false;

  @override
  void clearMilestone() {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

Widget _wrapWithLocalizedApp({
  required Widget child,
  ThemeMode themeMode = ThemeMode.light,
  Locale locale = const Locale('vi'),
  Route<dynamic>? Function(RouteSettings)? onGenerateRoute,
  List<ChangeNotifierProvider> extraProviders = const [],
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: locale,
    assetLoader: const _LocalI18nLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<TtsSettingsProvider>(
          create: (_) => TtsSettingsProvider(),
        ),
        ChangeNotifierProvider<StreakProvider>(
          create: (_) => _StubStreakProvider(),
        ),
        ...extraProviders,
      ],
      child: Builder(
        builder: (context) => MediaQuery(
          data: const MediaQueryData(size: Size(390, 844)),
          child: MaterialApp(
            locale: context.locale,
            supportedLocales: context.supportedLocales,
            localizationsDelegates: context.localizationDelegates,
            theme: AppTheme.lightTheme,
            darkTheme: AppTheme.darkTheme,
            themeMode: themeMode,
            onGenerateRoute: onGenerateRoute,
            home: onGenerateRoute == null ? child : null,
          ),
        ),
      ),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late _AuditVocabRepository repo;
  late _SpyApiClient spyApi;

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    repo = _AuditVocabRepository();
    spyApi = _SpyApiClient();
    await sl.reset();
    sl.registerSingleton<VocabularyRepository>(repo);
    sl.registerSingleton<ApiClient>(spyApi);
  });

  tearDown(() async {
    await sl.reset();
  });

  group('Vocabulary audit fixes — FlashcardProvider FSRS & hydration', () {
    test(
      'submitReview(good) preserves backend learning newStatus and does not PATCH /status',
      () async {
        final provider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await provider.startReviewSession();
        expect(provider.hasSession, isTrue);

        repo.returnedReviewStatus = VocabularyStatus.learning;
        await provider.submitReview(ReviewQuality.good);
        await Future<void>.delayed(const Duration(milliseconds: 20));

        expect(spyApi.patchCalls, 0);
        expect(
          provider.getCardStatus('vocab-mother'),
          FlashcardMasteryStatus.learning,
        );
      },
    );

    test(
      'submitReview mirrors mastered when backend FSRS returns newStatus=mastered',
      () async {
        final provider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await provider.startReviewSession();
        repo.returnedReviewStatus = VocabularyStatus.mastered;
        await provider.submitReview(ReviewQuality.easy);
        await Future<void>.delayed(const Duration(milliseconds: 20));

        expect(spyApi.patchCalls, 0);
        expect(
          provider.getCardStatus('vocab-mother'),
          FlashcardMasteryStatus.mastered,
        );
      },
    );

    test(
      'loadSavedStatuses, startTopicSession, and startDeckSession hydrate meaning & IPA',
      () async {
        // Seed a legacy record with empty meaning to ensure enrichment fills it.
        await FlashcardStatusService.setStatus(
          vocabularyId: 'vocab-mother',
          word: 'mother',
          meaning: '',
          pronunciation: null,
          status: FlashcardMasteryStatus.learning,
        );

        final provider = FlashcardProvider(
          getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
          submitReviewUseCase: SubmitReviewUseCase(repo),
          vocabularyRepository: repo,
        );

        await provider.startTopicSession(tag: 'family');
        expect(provider.learningCards.length, 1);
        expect(provider.learningCards.first.meaning, 'mẹ');
        expect(provider.learningCards.first.pronunciation, '/ˈmʌð.ər/');

        await provider.startDeckSession(deckId: 'deck-1');
        expect(provider.hasSession, isTrue);
        expect(provider.learningCards.first.meaning, 'mẹ');
      },
    );

    test(
      'filterLearnerTopicTags preserves real topics and strips QA/provenance metadata',
      () {
        final filtered = filterLearnerTopicTags({
          'tags': ['general', 'travel', 'business', 'daily_life'],
          'topic': ['science', 'technology', 'ielts', 'academic'],
          'source': 'STAGING_7K',
          'qa_status': 'VERIFIED',
          'audit_status': 'CONFIRMED_SOURCE',
          'is_published': true,
          'publication_status': 'PUBLISHED',
          'source_reference':
              "CEFR Core Lexicon / Oxford Learner's & Cambridge EVP Cross-Check",
          'extra_note':
              'CEFR-J / Public A1 Descriptor Alignment + LexiLingo Editorial Authoring',
          'legacy_file': '07_vocabulary_anki+categorized',
        });

        expect(filtered, [
          'science',
          'technology',
          'ielts',
          'academic',
          'general',
          'travel',
          'business',
          'daily',
        ]);
      },
    );
  });

  group('Vocabulary audit fixes — Screens', () {
    testWidgets(
      'VocabularySpeakingPracticeScreen renders single-slash IPA cleanly in Light & Dark 390x844',
      (tester) async {
        await tester.binding.setSurfaceSize(const Size(390, 844));
        addTearDown(() => tester.binding.setSurfaceSize(null));

        for (final mode in [ThemeMode.light, ThemeMode.dark]) {
          final provider = FlashcardProvider(
            getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
            submitReviewUseCase: SubmitReviewUseCase(repo),
            vocabularyRepository: repo,
          );
          await provider.startReviewSession();

          await tester.pumpWidget(
            _wrapWithLocalizedApp(
              themeMode: mode,
              extraProviders: [
                ChangeNotifierProvider<FlashcardProvider>.value(value: provider),
              ],
              child: const VocabularySpeakingPracticeScreen(),
            ),
          );
          await tester.pumpAndSettle();

          expect(find.text('mother'), findsOneWidget);
          expect(find.text('/ˈmʌð.ər/'), findsOneWidget);
          expect(find.text('//ˈmʌð.ər//'), findsNothing);
          expect(find.text('Chạm để ghi âm'), findsOneWidget);
          expect(tester.takeException(), isNull);
        }
      },
    );

    testWidgets(
      'SessionCompleteScreen handles null completedAt and fast dispose (<300ms) cleanly',
      (tester) async {
        await tester.binding.setSurfaceSize(const Size(390, 844));
        addTearDown(() => tester.binding.setSurfaceSize(null));

        final session = ReviewSessionEntity(
          cards: [
            ReviewCardEntity(
              userVocabulary: repo.userMother,
              vocabularyItem: repo.motherItem,
              isReviewed: true,
              reviewQuality: ReviewQuality.good,
            ),
          ],
          startedAt: DateTime.now().subtract(const Duration(seconds: 30)),
          completedAt: null,
          totalCards: 1,
          reviewedCards: 1,
          correctCount: 1,
          totalXpEarned: 10,
        );

        await tester.pumpWidget(
          _wrapWithLocalizedApp(
            child: SessionCompleteScreen(session: session),
          ),
        );
        await tester.pump(const Duration(milliseconds: 100));

        expect(find.textContaining('0m'), findsOneWidget);

        // Dispose before the 500ms delayed confetti callback fires.
        await tester.pumpWidget(const SizedBox.shrink());
        await tester.pump(const Duration(milliseconds: 600));

        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'WordOfDayScreen renders audio buttons, single-slash IPA, and shows SnackBar on save error',
      (tester) async {
        await tester.binding.setSurfaceSize(const Size(390, 844));
        addTearDown(() => tester.binding.setSurfaceSize(null));

        repo.failAddToCollection = true;
        final wodItem = VocabularyItemEntity(
          id: 'vocab-ephemeral',
          word: 'ephemeral',
          definition: 'Lasting for a very short time.',
          translation: const {
            'vi': 'phù du',
            'examples': ['Fame in the digital era is often ephemeral.'],
          },
          pronunciation: '/ɪˈfem.ər.əl/',
          partOfSpeech: 'adjective',
          difficultyLevel: 'C1',
          tags: const [
            'academic',
            'confirmed_source',
            'staging_7k',
            'CEFR-J / Public A1 Descriptor Alignment + LexiLingo Editorial Authoring',
          ],
          createdAt: DateTime.utc(2026, 1, 1),
        );

        await tester.pumpWidget(
          _wrapWithLocalizedApp(
            child: const SizedBox.shrink(),
            onGenerateRoute: (_) => MaterialPageRoute(
              settings: RouteSettings(arguments: wodItem),
              builder: (_) => const WordOfDayScreen(),
            ),
          ),
        );
        await tester.pumpAndSettle();

        expect(find.text('ephemeral'), findsOneWidget);
        expect(find.text('/ɪˈfem.ər.əl/'), findsOneWidget);
        expect(find.text('//ɪˈfem.ər.əl//'), findsNothing);
        expect(find.text('#academic'), findsOneWidget);
        expect(find.text('#confirmed_source'), findsNothing);
        expect(find.text('#staging_7k'), findsNothing);
        expect(find.byType(SpeakIconButton), findsAtLeastNWidgets(2));

        final addBtn = find.text('Thêm vào thẻ ghi nhớ');
        expect(addBtn, findsOneWidget);
        await tester.ensureVisible(addBtn);
        await tester.tap(addBtn);
        await tester.pumpAndSettle();

        expect(find.text('Không thể lưu từ vào từ vựng.'), findsOneWidget);
        expect(tester.takeException(), isNull);
      },
    );
  });
}
