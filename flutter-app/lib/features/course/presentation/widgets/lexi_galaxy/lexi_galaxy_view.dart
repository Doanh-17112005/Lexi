import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/features/achievements/presentation/providers/achievement_provider.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_detail_entity.dart';
import 'package:lexilingo_app/features/course/presentation/providers/course_provider.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_constellation_map.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_world_inspector.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_models.dart';
import 'package:lexilingo_app/features/gamification/gamification.dart';
import 'package:lexilingo_app/features/learning/domain/entities/course_roadmap.dart';
import 'package:lexilingo_app/features/learning/presentation/providers/learning_provider.dart';
import 'package:lexilingo_app/features/level/level.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/points_calendar_dialog.dart';

T? _maybeWatch<T>(BuildContext context) {
  try {
    return context.watch<T>();
  } catch (_) {
    return null;
  }
}

T? _maybeRead<T>(BuildContext context) {
  try {
    return context.read<T>();
  } catch (_) {
    return null;
  }
}

/// Top-level Lexi Galaxy interactive CEFR A1–C2 journey view backed by
/// existing Course, Learning, Gamification, Streak, Level & Achievement data.
class LexiGalaxyView extends StatefulWidget {
  const LexiGalaxyView({super.key});

  @override
  State<LexiGalaxyView> createState() => _LexiGalaxyViewState();
}

class _LexiGalaxyViewState extends State<LexiGalaxyView> {
  String? _selectedCefr;
  String? _lastFetchedCourseId;
  final Map<String, CourseDetailEntity> _detailCache = {};
  final Map<String, CourseRoadmap> _roadmapCache = {};

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final achievements = _maybeRead<AchievementProvider>(context);
      if (achievements != null &&
          achievements.allAchievements.isEmpty &&
          !achievements.isLoading) {
        achievements.loadAll();
      }
      final gamification = _maybeRead<GamificationProvider>(context);
      if (gamification != null &&
          gamification.wallet == null &&
          !gamification.isLoadingWallet) {
        gamification.loadWallet();
      }
    });
  }

  void _ensureWorldLoaded(GalaxyWorldNode node) {
    final course = node.course;
    if (course == null || _lastFetchedCourseId == course.id) return;
    _lastFetchedCourseId = course.id;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      _maybeRead<CourseProvider>(context)?.loadCourseDetail(course.id);
      _maybeRead<LearningProvider>(context)?.loadRoadmap(course.id);
    });
  }

  @override
  Widget build(BuildContext context) {
    final courseProvider = context.watch<CourseProvider>();
    final learningProvider = _maybeWatch<LearningProvider>(context);

    if (courseProvider.isLoadingCourses && courseProvider.courses.isEmpty) {
      return const Padding(
        padding: EdgeInsets.symmetric(vertical: 64),
        child: Center(child: LottieLoadingWidget.medium()),
      );
    }

    if (courseProvider.coursesError != null && courseProvider.courses.isEmpty) {
      return Padding(
        padding: const EdgeInsets.all(24),
        child: ErrorDisplayWidget.fromMessage(
          message: courseProvider.coursesError!,
          onRetry: () {
            courseProvider.refreshCourses();
            courseProvider.loadCategories();
          },
        ),
      );
    }

    if (courseProvider.courses.isEmpty) {
      return Padding(
        padding: const EdgeInsets.all(24),
        child: EmptyStateWidget.courses(),
      );
    }

    final activeDetail = courseProvider.courseDetail;
    if (activeDetail != null) {
      _detailCache[activeDetail.id] = activeDetail;
    }
    final activeRoadmap = learningProvider?.courseRoadmap;
    if (activeRoadmap != null) {
      _roadmapCache[activeRoadmap.courseId] = activeRoadmap;
    }

    final nodes = buildLexiGalaxyNodes(
      courseProvider.courses,
      activeDetail: activeDetail,
      activeRoadmap: activeRoadmap,
      detailCache: _detailCache,
      roadmapCache: _roadmapCache,
    );

    final activeCefr = _selectedCefr ?? resolveInitialGalaxyCefr(nodes);
    final selectedNode = nodes.firstWhere(
      (n) => n.spec.cefrCode == activeCefr,
      orElse: () => nodes.first,
    );
    _ensureWorldLoaded(selectedNode);

    return LayoutBuilder(
      builder: (context, constraints) {
        final width = constraints.maxWidth;
        final isDesktop = width >= 1040;
        final isMobile = width < 640;

        final inspector = GalaxyWorldInspector(
          node: selectedNode,
          isLoadingDetail:
              courseProvider.isLoadingDetail ||
              (learningProvider?.isLoadingRoadmap ?? false),
          detailError: courseProvider.detailError,
          onRetryDetail: selectedNode.course == null
              ? null
              : () {
                  courseProvider.loadCourseDetail(
                    selectedNode.course!.id,
                    forceRefresh: true,
                  );
                  learningProvider?.loadRoadmap(selectedNode.course!.id);
                },
        );

        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          mainAxisSize: MainAxisSize.min,
          children: [
            const _GalaxyGamificationBar(),
            const SizedBox(height: 16),
            if (isDesktop)
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    flex: 6,
                    child: GalaxyConstellationMap(
                      nodes: nodes,
                      selectedCefr: activeCefr,
                      onSelectWorld: (node) {
                        setState(() {
                          _selectedCefr = node.spec.cefrCode;
                          _lastFetchedCourseId = null;
                        });
                      },
                    ),
                  ),
                  const SizedBox(width: 18),
                  Expanded(flex: 5, child: inspector),
                ],
              )
            else if (!isMobile)
              Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  GalaxyConstellationMap(
                    nodes: nodes,
                    selectedCefr: activeCefr,
                    onSelectWorld: (node) {
                      setState(() {
                        _selectedCefr = node.spec.cefrCode;
                        _lastFetchedCourseId = null;
                      });
                    },
                  ),
                  const SizedBox(height: 16),
                  inspector,
                ],
              )
            else
              GalaxyMobilePathList(
                nodes: nodes,
                selectedCefr: activeCefr,
                onSelectWorld: (node) {
                  setState(() {
                    _selectedCefr = node.spec.cefrCode;
                    _lastFetchedCourseId = null;
                  });
                },
                inspectorBuilder: (_) => inspector,
              ),
          ],
        );
      },
    );
  }
}

class _GalaxyGamificationBar extends StatelessWidget {
  const _GalaxyGamificationBar();

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final levelProvider = _maybeWatch<LevelProvider>(context);
    final gamificationProvider = _maybeWatch<GamificationProvider>(context);
    final streakProvider = _maybeWatch<StreakProvider>(context);
    final achievementProvider = _maybeWatch<AchievementProvider>(context);

    final xp = levelProvider?.levelStatus.totalXP ?? 0;
    final gems = gamificationProvider?.gems ?? 0;
    final streak = streakProvider?.streak;
    final streakDays = streak?.currentStreak ?? 0;
    final unlockedAch = achievementProvider?.unlockedCount ?? 0;
    final totalAch = achievementProvider?.totalCount ?? 0;

    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: [
        OrbitStatPill(
          icon: Icons.bolt_rounded,
          value: '$xp',
          label: 'XP',
          accentColor: u.amberText,
          containerColor: u.amberContainer,
          compact: true,
        ),
        OrbitStatPill(
          icon: Icons.diamond_rounded,
          value: '$gems',
          accentColor: u.violetText,
          containerColor: u.violetContainer,
          compact: true,
          onTap: () => LearnerRoute.push(context, (_) => const ShopScreen()),
        ),
        OrbitStatPill(
          icon: Icons.local_fire_department_rounded,
          value: '$streakDays',
          accentColor: u.coralText,
          containerColor: u.coralContainer,
          compact: true,
          onTap: streak != null
              ? () => showPointsCalendarDialog(context, streak)
              : null,
        ),
        OrbitStatPill(
          icon: Icons.emoji_events_rounded,
          value: totalAch > 0 ? '$unlockedAch/$totalAch' : '$unlockedAch',
          accentColor: u.tealText,
          containerColor: u.tealContainer,
          compact: true,
          onTap: () => Navigator.of(context).pushNamed('/achievements'),
        ),
      ],
    );
  }
}
