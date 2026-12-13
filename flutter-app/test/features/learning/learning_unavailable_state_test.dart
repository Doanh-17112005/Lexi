import 'package:dartz/dartz.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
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
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:provider/provider.dart';

class _StubUnavailableLearningRepo implements LearningRepository {
  final Either<Failure, LessonEntity> contentOutcome;

  _StubUnavailableLearningRepo(this.contentOutcome);

  @override
  Future<Either<Failure, LessonAttempt>> startLesson(String lessonId) async =>
      const Left(PermissionFailure('Lesson is in draft/review and not published yet'));

  @override
  Future<Either<Failure, LessonEntity>> getLessonContent(String lessonId) async =>
      contentOutcome;

  @override
  Future<Either<Failure, AnswerResponse>> submitAnswer({
    required String attemptId,
    required String questionId,
    required String questionType,
    required dynamic userAnswer,
    required int timeSpentMs,
    bool hintUsed = false,
    double? confidenceScore,
  }) => throw UnimplementedError();

  @override
  Future<Either<Failure, LessonComplete>> completeLesson(String attemptId) =>
      throw UnimplementedError();

  @override
  Future<Either<Failure, CourseRoadmap>> getCourseRoadmap(String courseId) =>
      throw UnimplementedError();

  @override
  Future<Either<Failure, void>> markTheoryViewed(String lessonId) async =>
      const Right(null);
}

LearningProvider _buildProvider(Either<Failure, LessonEntity> outcome) {
  final repo = _StubUnavailableLearningRepo(outcome);
  return LearningProvider(
    startLessonUseCase: StartLessonUseCase(repository: repo),
    submitAnswerUseCase: SubmitAnswerUseCase(repository: repo),
    completeLessonUseCase: CompleteLessonUseCase(repository: repo),
    getCourseRoadmapUseCase: GetCourseRoadmapUseCase(repository: repo),
    getLessonContentUseCase: GetLessonContentUseCase(repository: repo),
  );
}

void main() {
  testWidgets(
    'LearningSessionScreen displays explicit unavailable state without blank screen or crash',
    (tester) async {
      final scenarios = <Either<Failure, LessonEntity>>[
        const Left(ConflictFailure('Lesson content is missing exercises')),
        const Left(
          PermissionFailure('Lesson is in draft/review and not published yet'),
        ),
        Right(
          LessonEntity(
            id: 'empty-lesson',
            title: 'Draft Six-Skill Unit',
            orderIndex: 1,
            estimatedMinutes: 5,
            xpReward: 10,
            exercises: const [],
          ),
        ),
      ];

      for (final outcome in scenarios) {
        final provider = _buildProvider(outcome);
        await tester.pumpWidget(
          MultiProvider(
            providers: [
              ChangeNotifierProvider.value(value: provider),
              ChangeNotifierProvider(create: (_) => TtsSettingsProvider()),
            ],
            child: MaterialApp(
              home: Scaffold(
                body: Builder(
                  builder: (context) => ElevatedButton(
                    onPressed: () {
                      Navigator.of(context).push(
                        MaterialPageRoute<void>(
                          builder: (_) => const LearningSessionScreen(
                            lessonId: 'draft-lesson',
                            courseId: 'a1-course',
                          ),
                        ),
                      );
                    },
                    child: const Text('Open Lesson'),
                  ),
                ),
              ),
            ),
          ),
        );

        await tester.tap(find.text('Open Lesson'));
        await tester.pumpAndSettle();

        expect(provider.isContentUnavailable, isTrue);
        expect(find.text('lesson.contentUnavailableTitle'), findsOneWidget);
        expect(find.byIcon(Icons.hourglass_empty_rounded), findsOneWidget);
        expect(find.text('common.back'), findsOneWidget);

        await tester.tap(find.text('common.back'));
        await tester.pumpAndSettle();
        expect(find.text('Open Lesson'), findsOneWidget);
        provider.dispose();
      }
    },
  );
}
