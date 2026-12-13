import 'dart:convert';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/achievements/domain/entities/achievement_entity.dart';
import 'package:lexilingo_app/features/achievements/presentation/providers/achievement_provider.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_category_entity.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_detail_entity.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/course/presentation/providers/course_provider.dart';
import 'package:lexilingo_app/features/course/presentation/screens/course_list_screen.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_constellation_map.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_world_inspector.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_models.dart';
import 'package:lexilingo_app/features/gamification/presentation/providers/gamification_provider.dart';
import 'package:lexilingo_app/features/learning/domain/entities/course_roadmap.dart';
import 'package:lexilingo_app/features/learning/presentation/providers/learning_provider.dart';
import 'package:lexilingo_app/features/level/domain/entities/level_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/level_provider.dart';
import 'package:lexilingo_app/features/progress/domain/entities/streak_entity.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LocalJsonAssetLoader extends AssetLoader {
  const _LocalJsonAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async {
    final file = File('$path/${locale.languageCode}.json');
    if (!file.existsSync()) return {};
    return jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  }
}

class _StubCourseProvider extends ChangeNotifier implements CourseProvider {
  _StubCourseProvider({
    this.coursesList = const [],
    this.detailById = const {},
    this.loadingCourses = false,
    this.loadingDetail = false,
    this.errorMsg,
  });

  final List<CourseEntity> coursesList;
  final Map<String, CourseDetailEntity> detailById;
  final bool loadingCourses;
  final bool loadingDetail;
  final String? errorMsg;

  String? _selectedDetailId;

  @override
  List<CourseEntity> get courses => coursesList;

  @override
  List<CourseEntity> get filteredCourses => coursesList;

  @override
  List<CourseCategoryEntity> get categories => const [];

  @override
  bool get isLoadingCourses => loadingCourses;

  @override
  bool get isLoadingCategories => false;

  @override
  bool get isLoadingDetail => loadingDetail;

  @override
  bool get isEnrolling => false;

  @override
  String? get coursesError => errorMsg;

  @override
  String? get detailError => null;

  @override
  bool get hasActiveFilters => false;

  @override
  String get sortOrder => 'default';

  @override
  CourseDetailEntity? get courseDetail =>
      _selectedDetailId != null ? detailById[_selectedDetailId] : null;

  @override
  Future<void> loadCategories({bool activeOnly = true}) async {}

  @override
  Future<void> loadCourses({
    int page = 1,
    String? language,
    String? level,
    bool append = false,
  }) async {}

  @override
  Future<void> loadMoreCourses() async {}

  @override
  Future<void> loadCourseDetail(
    String courseId, {
    bool forceRefresh = false,
  }) async {
    _selectedDetailId = courseId;
    notifyListeners();
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubLearningProvider extends ChangeNotifier implements LearningProvider {
  _StubLearningProvider({this.roadmaps = const {}});

  final Map<String, CourseRoadmap> roadmaps;
  String? _activeCourseId;

  @override
  CourseRoadmap? get courseRoadmap =>
      _activeCourseId != null ? roadmaps[_activeCourseId] : null;

  @override
  bool get isLoadingRoadmap => false;

  @override
  Future<void> loadRoadmap(String courseId) async {
    _activeCourseId = courseId;
    notifyListeners();
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubLevelProvider extends ChangeNotifier implements LevelProvider {
  @override
  LevelStatus get levelStatus => const LevelStatus(
    currentTier: LevelTier(
      code: 'A1',
      name: 'Beginner',
      minXP: 0,
      maxXP: 500,
      colorHex: '#0D9488',
      iconIdentifier: 'star',
    ),
    totalXP: 320,
    xpInCurrentLevel: 20,
    xpToNextLevel: 100,
    progressPercentage: 0.2,
  );

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubGamificationProvider extends ChangeNotifier
    implements GamificationProvider {
  @override
  int get gems => 97;

  @override
  bool get isLoadingWallet => false;

  @override
  Future<void> loadWallet() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubStreakProvider extends ChangeNotifier implements StreakProvider {
  @override
  StreakEntity? get streak => const StreakEntity(
    currentStreak: 4,
    longestStreak: 8,
    totalDaysActive: 12,
    freezeCount: 1,
    isActiveToday: true,
    streakAtRisk: false,
  );

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubAchievementProvider extends ChangeNotifier
    implements AchievementProvider {
  @override
  List<AchievementEntity> get allAchievements => const [];

  @override
  int get unlockedCount => 5;

  @override
  int get totalCount => 44;

  @override
  bool get isLoading => false;

  @override
  Future<void> loadAll() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

List<CourseEntity> _sixRealShapeCourses() {
  const levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
  const titles = [
    'A1 - English Foundations',
    'A2 - Daily Communication',
    'B1 - Practical Intermediate',
    'B2 - Professional Fluency',
    'C1 - Advanced Academic & IELTS',
    'C2 - Native Mastery & Nuances',
  ];
  return List.generate(levels.length, (i) {
    return CourseEntity(
      id: 'course-${levels[i].toLowerCase()}',
      title: titles[i],
      description: 'Real CEFR ${levels[i]} course.',
      language: 'English',
      level: levels[i],
      tags: const ['cefr', 'interactive'],
      totalXp: 100 + i * 50,
      estimatedDuration: 0,
      totalLessons: 1,
      isPublished: true,
      createdAt: DateTime(2026, 1, 1),
      updatedAt: DateTime(2026, 1, 1),
      isEnrolled: i == 0,
      userProgress: i == 0 ? 50.0 : null,
    );
  });
}

Map<String, CourseDetailEntity> _sampleDetails() {
  return {
    'course-a1': CourseDetailEntity(
      id: 'course-a1',
      title: 'A1 - English Foundations',
      description: 'Essential grammar and daily expressions.',
      language: 'English',
      level: 'A1',
      tags: const ['cefr', 'interactive'],
      totalXp: 100,
      estimatedDuration: 0,
      totalLessons: 2,
      isPublished: true,
      createdAt: DateTime(2026, 1, 1),
      updatedAt: DateTime(2026, 1, 1),
      isEnrolled: true,
      userProgress: 50,
      units: const [
        UnitWithLessonsEntity(
          id: 'unit-a1-1',
          title: 'Unit 1: Greetings & Basics',
          description: 'Introduce yourself cleanly.',
          orderIndex: 1,
          lessons: [
            LessonInRoadmapEntity(
              id: 'lesson-a1-1',
              title: 'Hello & Introductions',
              orderIndex: 1,
              lessonType: 'vocabulary',
              xpReward: 50,
              isLocked: false,
              isCompleted: true,
            ),
            LessonInRoadmapEntity(
              id: 'lesson-a1-2',
              title: 'Present Simple Core',
              orderIndex: 2,
              lessonType: 'grammar',
              xpReward: 50,
              isLocked: true,
              isCompleted: false,
            ),
          ],
        ),
      ],
    ),
    'course-b2': CourseDetailEntity(
      id: 'course-b2',
      title: 'B2 - Professional Fluency',
      description: 'Workplace communication.',
      language: 'English',
      level: 'B2',
      tags: const ['cefr'],
      totalXp: 250,
      estimatedDuration: 0,
      totalLessons: 0,
      isPublished: true,
      createdAt: DateTime(2026, 1, 1),
      updatedAt: DateTime(2026, 1, 1),
      isEnrolled: false,
      units: const [],
    ),
  };
}

Map<String, CourseRoadmap> _sampleRoadmaps() {
  return {
    'course-a1': const CourseRoadmap(
      courseId: 'course-a1',
      courseTitle: 'A1 - English Foundations',
      level: 'A1',
      totalUnits: 1,
      completedUnits: 0,
      totalLessons: 2,
      completedLessons: 1,
      completionPercentage: 50,
      totalXpEarned: 50,
      currentStreak: 4,
      units: [
        UnitRoadmap(
          unitId: 'unit-a1-1',
          unitNumber: 1,
          title: 'Unit 1: Greetings & Basics',
          description: 'Introduce yourself cleanly.',
          totalLessons: 2,
          completedLessons: 1,
          completionPercentage: 50,
          isCurrent: true,
          backgroundColor: '#0D9488',
          lessons: [
            LessonProgress(
              lessonId: 'lesson-a1-1',
              lessonNumber: 1,
              title: 'Hello & Introductions',
              description: 'Master polite greetings and introductions.',
              isLocked: false,
              isCurrent: false,
              isCompleted: true,
              starsEarned: 3,
              attemptsCount: 1,
              completionPercentage: 100,
              backgroundColor: '#0D9488',
            ),
            LessonProgress(
              lessonId: 'lesson-a1-2',
              lessonNumber: 2,
              title: 'Present Simple Core',
              description: 'Use affirmative and negative present forms.',
              isLocked: true,
              isCurrent: false,
              isCompleted: false,
              starsEarned: 0,
              attemptsCount: 0,
              completionPercentage: 0,
              backgroundColor: '#0D9488',
            ),
          ],
        ),
      ],
    ),
  };
}

Future<void> _pumpCourseScreen(
  WidgetTester tester, {
  required Size viewportSize,
  required _StubCourseProvider courseProvider,
  _StubLearningProvider? learningProvider,
  bool darkMode = false,
  bool disableAnimations = false,
}) async {
  tester.view.devicePixelRatio = 1.0;
  tester.view.physicalSize = viewportSize;
  addTearDown(tester.view.resetDevicePixelRatio);
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    EasyLocalization(
      supportedLocales: const [Locale('en'), Locale('vi')],
      path: 'assets/i18n',
      fallbackLocale: const Locale('en'),
      startLocale: const Locale('en'),
      assetLoader: const _LocalJsonAssetLoader(),
      child: Builder(
        builder: (locContext) {
          return MultiProvider(
            providers: [
              ChangeNotifierProvider<CourseProvider>.value(
                value: courseProvider,
              ),
              ChangeNotifierProvider<LearningProvider>.value(
                value: learningProvider ?? _StubLearningProvider(),
              ),
              ChangeNotifierProvider<LevelProvider>.value(
                value: _StubLevelProvider(),
              ),
              ChangeNotifierProvider<GamificationProvider>.value(
                value: _StubGamificationProvider(),
              ),
              ChangeNotifierProvider<StreakProvider>.value(
                value: _StubStreakProvider(),
              ),
              ChangeNotifierProvider<AchievementProvider>.value(
                value: _StubAchievementProvider(),
              ),
            ],
            child: MediaQuery(
              data: MediaQueryData(
                size: viewportSize,
                disableAnimations: disableAnimations,
              ),
              child: MaterialApp(
                locale: locContext.locale,
                supportedLocales: locContext.supportedLocales,
                localizationsDelegates: locContext.localizationDelegates,
                theme: AppTheme.lightTheme,
                darkTheme: AppTheme.darkTheme,
                themeMode: darkMode ? ThemeMode.dark : ThemeMode.light,
                routes: {
                  '/achievements': (_) =>
                      const Scaffold(body: Text('Achievements Route')),
                },
                home: const CourseListScreen(),
              ),
            ),
          );
        },
      ),
    ),
  );

  await tester.pump();
  await tester.pump(const Duration(milliseconds: 120));
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  group('LexiGalaxy models', () {
    test('maps real 6 CEFR courses honestly without inventing locks', () {
      final nodes = buildLexiGalaxyNodes(_sixRealShapeCourses());

      expect(nodes.length, 6);
      expect(nodes.map((n) => n.spec.worldName), [
        'Launch Station',
        'Discovery Moon',
        'Orbit City',
        'Nebula Fields',
        'Stellar Academy',
        'Infinity Horizon',
      ]);
      expect(nodes[0].status, GalaxyWorldStatus.active);
      expect(nodes[1].status, GalaxyWorldStatus.available);
      expect(nodes[5].status, GalaxyWorldStatus.available);
      expect(resolveInitialGalaxyCefr(nodes), 'A1');
    });
  });

  group('LexiGalaxy responsive UI & states', () {
    testWidgets('Desktop 1440x900 renders split Galaxy + Lesson inspector', (
      tester,
    ) async {
      await _pumpCourseScreen(
        tester,
        viewportSize: const Size(1440, 900),
        courseProvider: _StubCourseProvider(
          coursesList: _sixRealShapeCourses(),
          detailById: _sampleDetails(),
        ),
        learningProvider: _StubLearningProvider(roadmaps: _sampleRoadmaps()),
      );

      expect(tester.takeException(), isNull);
      expect(find.byType(GalaxyConstellationMap), findsOneWidget);
      expect(find.byType(GalaxyWorldInspector), findsOneWidget);
      expect(find.text('Launch Station'), findsWidgets);
      expect(find.text('Infinity Horizon'), findsOneWidget);
      expect(find.text('Hello & Introductions'), findsOneWidget);
      expect(
        find.text('Master polite greetings and introductions.'),
        findsOneWidget,
      );
      expect(find.text('Review'), findsOneWidget);
      expect(find.text('Locked'), findsOneWidget);
      expect(find.text('5/44'), findsOneWidget);

      final mapRect = tester.getRect(find.byType(GalaxyConstellationMap));
      final inspectorRect = tester.getRect(find.byType(GalaxyWorldInspector));
      expect(mapRect.left, lessThan(inspectorRect.left));

      // Switch to B2 Nebula Fields and verify A1 retains its 50% badge on map
      await tester.tap(find.text('Nebula Fields'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 120));
      expect(tester.takeException(), isNull);
      expect(find.text('A1 · 50%'), findsOneWidget);
      expect(
        find.text('No lessons published in this orbit yet'),
        findsOneWidget,
      );

      // Switch to List view and confirm zero overflow
      await tester.tap(find.text('List'));
      await tester.pump(const Duration(milliseconds: 600));
      await tester.pump(const Duration(milliseconds: 50));
      expect(tester.takeException(), isNull);
      expect(find.byType(GalaxyConstellationMap), findsNothing);
    });

    testWidgets('Tablet 768x1024 Dark Mode renders cleanly with 0 overflow', (
      tester,
    ) async {
      await _pumpCourseScreen(
        tester,
        viewportSize: const Size(768, 1024),
        darkMode: true,
        courseProvider: _StubCourseProvider(
          coursesList: _sixRealShapeCourses(),
          detailById: _sampleDetails(),
        ),
        learningProvider: _StubLearningProvider(roadmaps: _sampleRoadmaps()),
      );

      expect(tester.takeException(), isNull);
      final mapRect = tester.getRect(find.byType(GalaxyConstellationMap));
      final inspectorRect = tester.getRect(find.byType(GalaxyWorldInspector));
      expect(mapRect.bottom, lessThanOrEqualTo(inspectorRect.top));
    });

    testWidgets(
      'Mobile 390x844 supports reduced-motion, world switching & empty lesson state',
      (tester) async {
        await _pumpCourseScreen(
          tester,
          viewportSize: const Size(390, 844),
          disableAnimations: true,
          courseProvider: _StubCourseProvider(
            coursesList: _sixRealShapeCourses(),
            detailById: _sampleDetails(),
          ),
          learningProvider: _StubLearningProvider(roadmaps: _sampleRoadmaps()),
        );

        expect(tester.takeException(), isNull);
        expect(find.byType(GalaxyMobilePathList), findsOneWidget);

        // Select B2 Nebula Fields (which has 0 lessons in detail)
        await tester.drag(
          find.byType(CustomScrollView),
          const Offset(0, -900),
        );
        await tester.pump();
        await tester.tap(find.text('Nebula Fields'));
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 120));

        expect(tester.takeException(), isNull);
        expect(
          find.text('No lessons published in this orbit yet'),
          findsOneWidget,
        );
      },
    );

    testWidgets('Renders loading, error and empty courses states honestly', (
      tester,
    ) async {
      await _pumpCourseScreen(
        tester,
        viewportSize: const Size(390, 844),
        courseProvider: _StubCourseProvider(
          coursesList: const [],
          loadingCourses: true,
        ),
      );
      expect(tester.takeException(), isNull);

      await _pumpCourseScreen(
        tester,
        viewportSize: const Size(390, 844),
        courseProvider: _StubCourseProvider(
          coursesList: const [],
          errorMsg: 'Network unreachable',
        ),
      );
      expect(tester.takeException(), isNull);
      expect(find.text('No Internet Connection'), findsOneWidget);
      expect(find.text('Try Again'), findsOneWidget);

      await _pumpCourseScreen(
        tester,
        viewportSize: const Size(390, 844),
        courseProvider: _StubCourseProvider(
          coursesList: const [],
          detailById: const {},
          loadingDetail: false,
        ),
      );
      expect(tester.takeException(), isNull);
    });
  });
}
