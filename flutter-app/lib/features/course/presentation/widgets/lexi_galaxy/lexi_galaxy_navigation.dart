import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/course/presentation/providers/course_provider.dart';
import 'package:lexilingo_app/features/course/presentation/screens/course_detail_screen.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/learning/presentation/providers/learning_provider.dart';
import 'package:lexilingo_app/features/learning/presentation/screens/learning_roadmap_screen.dart';
import 'package:lexilingo_app/features/learning/presentation/screens/learning_session_screen.dart';
import 'package:lexilingo_app/features/level/presentation/providers/level_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';

/// Centralized navigation helpers for Lexi Galaxy so layout widgets stay
/// cleanly decoupled from route push and post-session state synchronization.
class LexiGalaxyNavigation {
  const LexiGalaxyNavigation._();

  static Future<void> openCourseDetail(
    BuildContext context,
    CourseEntity course,
  ) async {
    await LearnerRoute.push(
      context,
      (_) => CourseDetailScreen(
        courseId: course.id,
        initialThumbnailUrl: course.thumbnailUrl,
      ),
    );
    if (!context.mounted) return;
    await context.read<CourseProvider>().loadCourseDetail(
      course.id,
      forceRefresh: true,
    );
  }

  static Future<void> openFullRoadmap(
    BuildContext context,
    CourseEntity course,
  ) async {
    await LearnerRoute.push(
      context,
      (_) => LearningRoadmapScreen(
        courseId: course.id,
        courseTitle: course.title,
      ),
    );
    if (!context.mounted) return;
    await _syncAfterLearning(context, course.id);
  }

  static Future<void> launchLesson(
    BuildContext context, {
    required String courseId,
    required String lessonId,
  }) async {
    final completed = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => LearningSessionScreen(
          lessonId: lessonId,
          courseId: courseId,
        ),
      ),
    );
    if (completed == true && context.mounted) {
      await _syncAfterLearning(context, courseId);
    }
  }

  static Future<void> _syncAfterLearning(
    BuildContext context,
    String courseId,
  ) async {
    try {
      await context.read<CourseProvider>().loadCourseDetail(
        courseId,
        forceRefresh: true,
      );
    } catch (_) {}
    if (!context.mounted) return;
    try {
      await context.read<CourseProvider>().refreshCourses();
    } catch (_) {}
    if (!context.mounted) return;
    try {
      await context.read<LearningProvider>().loadRoadmap(courseId);
    } catch (_) {}
    if (!context.mounted) return;
    try {
      await context.read<HomeProvider>().loadEnrolledCourses();
    } catch (_) {}
    if (!context.mounted) return;
    try {
      await context.read<StreakProvider>().loadStreak();
    } catch (_) {}
    if (!context.mounted) return;
    try {
      await context.read<LevelProvider>().fetchLevelFull();
    } catch (_) {}
  }
}
