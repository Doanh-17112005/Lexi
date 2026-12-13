import 'package:dartz/dartz.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/network/network_info.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/review_session_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/user_vocabulary_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocab_word.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocab_repository.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/add_word_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_due_vocabulary_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_words_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/submit_review_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/quiz_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/vocab_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/flashcard_widget.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/vocab_word_detail_sheet.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _ConnectedNet implements NetworkInfo {
  @override
  Future<bool> get isConnected async => true;
}

class _StubLocalRepo implements VocabRepository {
  @override
  Future<Either<Failure, void>> addWord(VocabWord word) async =>
      const Right(null);

  @override
  Future<Either<Failure, List<VocabWord>>> getWords() async => const Right([]);
}

class _FakeRotationRepo extends Fake implements VocabularyRepository {
  final List<int> requestedOffsets = [];
  final List<VocabularyItemEntity> catalog = List.generate(
    45,
    (i) => VocabularyItemEntity(
      id: 'v-$i',
      word: 'word$i',
      definition: 'Definition for word$i',
      partOfSpeech: 'noun',
      difficultyLevel: 'B1',
      tags: const ['general'],
      createdAt: DateTime.utc(2026, 11, 28),
    ),
  );

  @override
  Future<Either<Failure, List<UserVocabularyEntity>>> getDueVocabulary({
    int limit = 20,
  }) async => const Right([]);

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
    requestedOffsets.add(offset);
    return Right(catalog.skip(offset).take(limit).toList());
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
      nextReviewDate: DateTime.utc(2026, 11, 29),
      addedAt: DateTime.utc(2026, 11, 28),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  testWidgets('FlashcardWidget shows word on front even when tagged general', (
    tester,
  ) async {
    final item = VocabularyItemEntity(
      id: 'v-gen',
      word: 'resilient',
      definition: 'Able to recover quickly.',
      pronunciation: '/rɪˈzɪl.i.ənt/',
      partOfSpeech: 'adjective',
      difficultyLevel: 'B2',
      tags: const ['general'],
      createdAt: DateTime.utc(2026, 11, 28),
    );
    final uv = UserVocabularyEntity(
      id: 'uv-gen',
      userId: 'u-1',
      vocabularyId: 'v-gen',
      status: VocabularyStatus.learning,
      nextReviewDate: DateTime.utc(2026, 11, 29),
      addedAt: DateTime.utc(2026, 11, 28),
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: FlashcardWidget(
            card: ReviewCardEntity(userVocabulary: uv, vocabularyItem: item),
            isFlipped: false,
            onTap: () {},
          ),
        ),
      ),
    );

    expect(find.text('resilient'), findsOneWidget);
    expect(find.text('/rɪˈzɪl.i.ənt/'), findsOneWidget);
    expect(find.text('vocabulary.audioQuestionHint'), findsNothing);
  });

  testWidgets('VocabWordDetailSheet always renders SpeakButton without audioUrl', (
    tester,
  ) async {
    final word = VocabWord(
      vocabularyId: 'v-1',
      word: 'eloquent',
      definition: 'Fluent and persuasive in speaking or writing.',
      pronunciation: '/ˈel.ə.kwənt/',
      partOfSpeech: 'adjective',
      difficultyLevel: 'C1',
      vietnameseTranslation: 'hùng biện',
      audioUrl: null,
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Builder(
            builder: (context) => TextButton(
              onPressed: () => showVocabWordDetail(context, word),
              child: const Text('Open'),
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.text('Open'));
    await tester.pumpAndSettle();

    expect(find.byType(SpeakButton), findsOneWidget);
    expect(find.text('eloquent'), findsOneWidget);
  });

  test('FlashcardProvider forceDailyFresh rotates beyond 120-item offset', () async {
    final repo = _FakeRotationRepo();
    final provider = FlashcardProvider(
      getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
      submitReviewUseCase: SubmitReviewUseCase(repo),
      vocabularyRepository: repo,
    );

    await provider.startReviewSession();
    final firstWords = provider.currentSession!.cards
        .map((c) => c.vocabularyItem.word)
        .toList();

    await provider.startReviewSession(forceDailyFresh: true);
    final secondWords = provider.currentSession!.cards
        .map((c) => c.vocabularyItem.word)
        .toList();

    expect(firstWords, isNotEmpty);
    expect(secondWords, isNotEmpty);
    expect(repo.requestedOffsets.length, greaterThanOrEqualTo(2));
    expect(
      repo.requestedOffsets.last,
      isNot(equals(repo.requestedOffsets.first)),
    );
    provider.dispose();
  });

  test('QuizProvider falls back to catalog words when due list is empty', () async {
    final repo = _FakeRotationRepo();
    final quiz = QuizProvider(
      getDueVocabularyUseCase: GetDueVocabularyUseCase(repo),
      submitReviewUseCase: SubmitReviewUseCase(repo),
      vocabularyRepository: repo,
    );

    await quiz.startQuizSession(wordTarget: 5);
    expect(quiz.errorMessage, isNull);
    expect(quiz.hasSession, isTrue);
    expect(quiz.totalQuestions, 10);
    quiz.dispose();
  });

  test('VocabProvider saveToCollection preserves rich fields and filters work', () async {
    final apiClient = ApiClient(
      client: MockClient((req) async {
        if (req.url.path == '/vocabulary/items') {
          return http.Response(
            '[{"id":"v-rich","word":"meticulous","definition":"Very careful and precise.","part_of_speech":"adjective","difficulty_level":"C1","tags":["business"],"translation":{"vi":"tỉ mỉ","collocations":["meticulous planning"],"synonyms":["thorough"],"antonyms":["careless"],"memory_tip":"Gắn với sự chi tiết"}}]',
            200,
            headers: {'content-type': 'application/json'},
          );
        }
        if (req.url.path == '/vocabulary/collection' && req.method == 'GET') {
          return http.Response(
            '{"items":[],"total":0,"limit":100,"offset":0,"has_more":false}',
            200,
            headers: {'content-type': 'application/json'},
          );
        }
        if (req.url.path == '/vocabulary/collection' && req.method == 'POST') {
          return http.Response(
            '{"id":"uv-rich","user_id":"u-1","vocabulary_id":"v-rich","status":"learning","ease_factor":2.5,"interval":1,"repetitions":0,"next_review_date":"2026-11-29T00:00:00Z","total_reviews":0,"correct_reviews":0,"streak":0,"longest_streak":0,"total_xp_earned":0,"added_at":"2026-11-28T00:00:00Z"}',
            201,
            headers: {'content-type': 'application/json'},
          );
        }
        if (req.url.path == '/vocabulary/stats') {
          return http.Response(
            '{"total":1,"learning":1,"reviewing":0,"mastered":0,"due_for_review":1,"total_xp":10,"best_streak":2}',
            200,
            headers: {'content-type': 'application/json'},
          );
        }
        return http.Response('{}', 200);
      }),
      baseUrl: 'http://test.local',
      networkInfo: _ConnectedNet(),
    );

    final provider = VocabProvider(
      getWordsUseCase: GetWordsUseCase(_StubLocalRepo()),
      addWordUseCase: AddWordUseCase(_StubLocalRepo()),
      apiClient: apiClient,
    );

    while (provider.isLoading) {
      await Future<void>.delayed(const Duration(milliseconds: 10));
    }
    await provider.loadStats();

    expect(provider.stats?.dueForReview, 1);
    final saved = await provider.saveToCollection(provider.words.first);
    expect(saved, isTrue);

    final updated = provider.words.first;
    expect(updated.userVocabularyId, 'uv-rich');
    expect(updated.vietnameseTranslation, 'tỉ mỉ');
    expect(updated.collocations, ['meticulous planning']);
    expect(updated.synonyms, ['thorough']);
    expect(updated.memoryTip, 'Gắn với sự chi tiết');

    provider.setCollectionFilter(VocabCollectionFilter.saved);
    expect(provider.filteredWords.length, 1);
    provider.setCollectionFilter(VocabCollectionFilter.mastered);
    expect(provider.filteredWords, isEmpty);
    provider.dispose();
  });
}
