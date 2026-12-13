import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/learning/domain/entities/answer_response.dart';
import 'package:lexilingo_app/features/learning/domain/entities/course_roadmap.dart';
import 'package:lexilingo_app/features/learning/domain/entities/lesson_attempt.dart';
import 'package:lexilingo_app/features/learning/domain/entities/lesson_complete.dart';
import 'package:lexilingo_app/features/learning/domain/entities/lesson_entity.dart';
import 'package:lexilingo_app/features/learning/domain/repositories/learning_repository.dart';
import 'package:lexilingo_app/features/learning/domain/usecases/complete_lesson_usecase.dart';
import 'package:lexilingo_app/features/learning/domain/usecases/get_course_roadmap_usecase.dart';
import 'package:lexilingo_app/features/learning/domain/usecases/get_lesson_content_usecase.dart';
import 'package:lexilingo_app/features/learning/domain/usecases/start_lesson_usecase.dart';
import 'package:lexilingo_app/features/learning/domain/usecases/submit_answer_usecase.dart';
import 'package:lexilingo_app/features/learning/presentation/providers/learning_provider.dart';
import 'package:lexilingo_app/features/learning/presentation/screens/learning_session_screen.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LessonUiAssetLoader extends AssetLoader {
  const _LessonUiAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async => {
    'common': {
      'retry': 'Thử lại',
      'skip': 'Bỏ qua',
      'cancel': 'Hủy',
      'error': 'Lỗi',
      'back': 'Quay lại',
    },
    'lesson': {
      'sessionTitle': 'Bài học',
      'loadingLesson': 'Đang tải...',
      'noLessonData': 'Không có dữ liệu',
      'phaseTaskCycle': 'Thực hành',
      'checkAnswer': 'Kiểm tra',
      'continueButton': 'Tiếp theo',
    },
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
    },
    'voice': {'ttsSpeedTooltip': 'Tốc độ', 'listen': 'Nghe'},
  };
}

class _FakeLessonRepo implements LearningRepository {
  final LessonEntity lesson;

  _FakeLessonRepo(this.lesson);

  @override
  Future<Either<Failure, LessonAttempt>> startLesson(String lessonId) async =>
      Right(
        LessonAttempt(
          attemptId: 'att-deep-1',
          lessonId: lessonId,
          startedAt: DateTime(2026),
          totalQuestions: lesson.exercises.length,
          livesRemaining: 3,
          hintsAvailable: 3,
        ),
      );

  @override
  Future<Either<Failure, LessonEntity>> getLessonContent(
    String lessonId,
  ) async => Right(lesson);

  @override
  Future<Either<Failure, void>> markTheoryViewed(String lessonId) async =>
      const Right(null);

  @override
  Future<Either<Failure, AnswerResponse>> submitAnswer({
    required String attemptId,
    required String questionId,
    required String questionType,
    required dynamic userAnswer,
    required int timeSpentMs,
    bool hintUsed = false,
    double? confidenceScore,
  }) async {
    final answerStr = userAnswer?.toString() ?? '';
    final isQ1 = questionId == 'ex-1';
    final correct = isQ1 ? 'are' : 'walks';
    final isRight = answerStr.trim().toLowerCase() == correct;
    return Right(
      AnswerResponse(
        questionAttemptId: 'qa-$questionId',
        isCorrect: isRight,
        correctAnswer: correct,
        explanation: isQ1
            ? 'Chủ ngữ số nhiều "My parents" đi với động từ to-be "are".'
            : 'Chủ ngữ ngôi thứ 3 số ít "She" đi với "walks".',
        explanationDetail: GameExplanation(
          summary: isQ1
              ? 'Chủ ngữ số nhiều "My parents" đi với "are".'
              : 'Chủ ngữ "She" đi với "walks".',
          correctAnswer: correct,
          completeSentence: isQ1
              ? 'My parents are doctors in Da Nang.'
              : 'She walks to school every morning.',
          vietnameseTranslation: isQ1
              ? 'Bố mẹ tôi là bác sĩ ở Đà Nẵng.'
              : 'Cô ấy đi bộ đến trường mỗi sáng.',
          grammarRule:
              'Hiện tại đơn với động từ to-be: I am; He/She/It is; You/We/They/Danh từ số nhiều are.',
          whyCorrect:
              '"My parents" là danh từ số nhiều nên bắt buộc chọn "are".',
          optionAnalysis: const {
            'are': 'Đúng — dùng cho chủ ngữ số nhiều.',
            'is': 'Sai — "is" chỉ dùng cho ngôi thứ 3 số ít.',
            'am': 'Sai — "am" chỉ đi với chủ ngữ "I".',
          },
          additionalExamples: const [
            GameExampleItem(
              en: 'Her friends are very helpful.',
              vi: 'Những người bạn của cô ấy rất nhiệt tình.',
            ),
          ],
          commonMistakes: const [
            'Nhầm chủ ngữ số nhiều kết thúc bằng -s là số ít.',
          ],
          memoryTip:
              'Nhìn đuôi -s ở "parents" -> chọn ngay "are" cho số nhiều!',
          ipa: '/ɑːr/',
          partOfSpeech: 'verb',
          cefrLevel: 'A1',
          explanationDepth: 'foundational',
          cefrNote: 'Giải thích trình độ A1 (nền tảng rõ ràng).',
          sourceType: 'verified_authored',
        ),
        xpEarned: isRight ? 10 : 0,
        livesRemaining: isRight ? 3 : 2,
        hintsRemaining: 3,
        currentScore: isRight ? 100.0 : 0.0,
      ),
    );
  }

  @override
  Future<Either<Failure, LessonComplete>> completeLesson(String attemptId) async =>
      const Right(
        LessonComplete(
          attemptId: 'att-deep-1',
          passed: true,
          finalScore: 50.0,
          totalXpEarned: 20,
          timeSpentSeconds: 15,
          accuracy: 50.0,
          starsEarned: 2,
          totalQuestions: 2,
          correctAnswers: 1,
          wrongAnswers: 1,
          hintsUsed: 0,
          achievementsUnlocked: [],
        ),
      );

  @override
  Future<Either<Failure, CourseRoadmap>> getCourseRoadmap(String courseId) =>
      throw UnimplementedError();

  Future<Either<Failure, List<dynamic>>> getCourseLessons(String courseId) =>
      throw UnimplementedError();

  Future<Either<Failure, Map<String, dynamic>>> getUserProgressStats() =>
      throw UnimplementedError();
}

LessonEntity _sampleTwoExerciseLesson() => LessonEntity(
  id: 'lesson-a1-be',
  title: 'To Be & Daily Routine',
  orderIndex: 1,
  estimatedMinutes: 5,
  xpReward: 30,
  exercises: [
    Exercise(
      id: 'ex-1',
      type: ExerciseType.multipleChoice,
      phase: 'task_cycle',
      question: 'My parents {blank} doctors in Da Nang.',
      options: const ['am', 'is', 'are'],
      correctAnswer: '',
      metadata: const {'cefr_level': 'A1'},
    ),
    Exercise(
      id: 'ex-2',
      type: ExerciseType.multipleChoice,
      phase: 'task_cycle',
      question: 'She {blank} to school every morning.',
      options: const ['walk', 'walks', 'walking'],
      correctAnswer: '',
      metadata: const {'cefr_level': 'A1'},
    ),
  ],
);

Widget _buildSessionApp({
  required LearningProvider provider,
  Size viewport = const Size(1280, 860),
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _LessonUiAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<LearningProvider>.value(value: provider),
        ChangeNotifierProvider<TtsSettingsProvider>(
          create: (_) => TtsSettingsProvider(),
        ),
      ],
      child: Builder(
        builder: (context) => MediaQuery(
          data: MediaQueryData(size: viewport),
          child: MaterialApp(
            locale: context.locale,
            supportedLocales: context.supportedLocales,
            localizationsDelegates: context.localizationDelegates,
            theme: ThemeData.light(useMaterial3: true).copyWith(
              extensions: const [UniverseTokens.light],
            ),
            home: const LearningSessionScreen(
              lessonId: 'lesson-a1-be',
              courseId: 'course-a1',
            ),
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

  testWidgets(
    'LearningSessionScreen shows 9-point explanation, memoryTip, IPA, Review flag, and manual Back/Next without auto-advance',
    (tester) async {
      tester.view.physicalSize = const Size(1280, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final repo = _FakeLessonRepo(_sampleTwoExerciseLesson());
      final provider = LearningProvider(
        startLessonUseCase: StartLessonUseCase(repository: repo),
        submitAnswerUseCase: SubmitAnswerUseCase(repository: repo),
        completeLessonUseCase: CompleteLessonUseCase(repository: repo),
        getCourseRoadmapUseCase: GetCourseRoadmapUseCase(repository: repo),
        getLessonContentUseCase: GetLessonContentUseCase(repository: repo),
        mistakeRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(_buildSessionApp(provider: provider));
      await tester.pumpAndSettle();

      // Answer Q1 incorrectly -> rich explanation card shown, no auto-advance
      await tester.tap(find.text('is'));
      await tester.pumpAndSettle();
      await tester.pump(const Duration(seconds: 2));

      expect(provider.currentExerciseIndex, 0);
      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);
      expect(find.textContaining('Đáp án đúng: are'), findsOneWidget);
      expect(find.text('/ɑːr/'), findsOneWidget);
      expect(find.text('CEFR A1'), findsOneWidget);

      // Expand deeper breakdown to inspect memory tip & distractor analysis
      await tester.ensureVisible(find.text('Giải thích kỹ hơn'));
      await tester.tap(find.text('Giải thích kỹ hơn'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Mẹo ghi nhớ'), findsOneWidget);
      expect(find.textContaining('Phân tích các lựa chọn'), findsOneWidget);

      // Toggle Review flag via manual action bar
      await tester.tap(find.byKey(const Key('lesson-review-btn')));
      await tester.pump();
      expect(provider.isCurrentFlaggedForReview, isTrue);
      expect(find.text('Đã đánh dấu'), findsOneWidget);

      // Manual Next -> Q2, then manual Back -> returns to Q1 cleanly
      await tester.tap(find.byKey(const Key('lesson-next-btn')));
      await tester.pumpAndSettle();
      expect(provider.currentExerciseIndex, 1);

      expect(find.byKey(const Key('lesson-back-btn')), findsOneWidget);
      await tester.tap(find.byKey(const Key('lesson-back-btn')));
      await tester.pumpAndSettle();
      expect(provider.currentExerciseIndex, 0);
      expect(find.byType(GameAnswerExplanationCard), findsOneWidget);
    },
  );

  for (final vp in [
    (name: 'Desktop 1440x900', size: const Size(1440, 900)),
    (name: 'Tablet 768x1024', size: const Size(768, 1024)),
    (name: 'Mobile 390x844', size: const Size(390, 844)),
  ]) {
    testWidgets('zero RenderFlex overflow on ${vp.name}', (tester) async {
      tester.view.physicalSize = vp.size;
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final errors = <FlutterErrorDetails>[];
      final prevOnError = FlutterError.onError;
      FlutterError.onError = (details) => errors.add(details);
      addTearDown(() => FlutterError.onError = prevOnError);

      final repo = _FakeLessonRepo(_sampleTwoExerciseLesson());
      final provider = LearningProvider(
        startLessonUseCase: StartLessonUseCase(repository: repo),
        submitAnswerUseCase: SubmitAnswerUseCase(repository: repo),
        completeLessonUseCase: CompleteLessonUseCase(repository: repo),
        getCourseRoadmapUseCase: GetCourseRoadmapUseCase(repository: repo),
        getLessonContentUseCase: GetLessonContentUseCase(repository: repo),
        mistakeRepository: const MistakeNotebookRepository(syncEnabled: false),
      );

      await tester.pumpWidget(
        _buildSessionApp(provider: provider, viewport: vp.size),
      );
      await tester.pumpAndSettle();

      await tester.tap(find.text('are'));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('lesson-next-btn')));
      await tester.pumpAndSettle();
      // On Q2, Back + Skip + Check row must not overflow even at 390px
      expect(find.byKey(const Key('lesson-back-btn')), findsOneWidget);
      expect(
        errors.where((e) => e.toString().contains('RenderFlex overflowed')),
        isEmpty,
      );
    });
  }
}
