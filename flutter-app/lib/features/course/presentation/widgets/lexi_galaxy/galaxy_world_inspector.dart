import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_detail_entity.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/course/presentation/providers/course_provider.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_planet_painter.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_models.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_navigation.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/learning/domain/entities/course_roadmap.dart';

/// Expandable CEFR world details and real backend lesson path inspector.
class GalaxyWorldInspector extends StatefulWidget {
  const GalaxyWorldInspector({
    super.key,
    required this.node,
    this.isLoadingDetail = false,
    this.detailError,
    this.onRetryDetail,
  });

  final GalaxyWorldNode node;
  final bool isLoadingDetail;
  final String? detailError;
  final VoidCallback? onRetryDetail;

  @override
  State<GalaxyWorldInspector> createState() => _GalaxyWorldInspectorState();
}

class _GalaxyWorldInspectorState extends State<GalaxyWorldInspector> {
  final Set<String> _collapsedUnitIds = <String>{};

  Future<void> _handleEnroll(BuildContext context, CourseEntity course) async {
    final provider = context.read<CourseProvider>();
    final messenger = ScaffoldMessenger.of(context);
    provider.clearEnrollmentMessages();
    final ok = await provider.enrollInCourse(course.id);
    if (!context.mounted) return;
    if (ok) {
      await provider.loadCourseDetail(course.id, forceRefresh: true);
      if (!context.mounted) return;
      try {
        await context.read<HomeProvider>().loadEnrolledCourses();
      } catch (_) {}
      if (!context.mounted) return;
      messenger.showSnackBar(
        SnackBar(
          content: Text(
            provider.enrollmentSuccess ?? 'course.enrolledSuccess'.tr(),
          ),
        ),
      );
    } else {
      messenger.showSnackBar(
        SnackBar(
          content: Text(provider.enrollmentError ?? 'course.enrollFailed'.tr()),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final node = widget.node;
    final course = node.course;
    final accent = node.spec.primaryAccent(u);

    if (course == null) {
      return UniverseCard(
        variant: UniverseCardVariant.standard,
        padding: const EdgeInsets.all(22),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              children: [
                GalaxyPlanetArtwork(node: node, size: 64, isSelected: true),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _CefrWorldChip(
                        cefrCode: node.spec.cefrCode,
                        statusLabel: 'course.galaxyStatusEmpty'.tr(),
                        accentColor: u.textMuted,
                        containerColor: u.surfaceAlt,
                      ),
                      const SizedBox(height: 6),
                      Text(
                        node.spec.worldName,
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      Text(
                        node.spec.taglineKey.tr(),
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: u.textMuted,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 18),
            UniverseCard(
              variant: UniverseCardVariant.recessed,
              borderRadius: 16,
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Icon(Icons.public_off_rounded, color: u.textMuted, size: 22),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'course.galaxyWorldNotLinked'.tr(
                        namedArgs: {'cefr': node.spec.cefrCode},
                      ),
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: u.textSecondary,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      );
    }

    final courseProvider = context.watch<CourseProvider>();
    final progressPct = (node.progressFraction * 100).round();
    final hasGenuineMilestone =
        node.status == GalaxyWorldStatus.completed || node.completedLessons > 0;

    return UniverseCard(
      variant: UniverseCardVariant.standard,
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          // Selected World Hero Header
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              GalaxyPlanetArtwork(node: node, size: 70, isSelected: true),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Wrap(
                      spacing: 8,
                      runSpacing: 6,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        _CefrWorldChip(
                          cefrCode: node.spec.cefrCode,
                          statusLabel: _statusText(node.status),
                          accentColor: accent,
                          containerColor: accent.withValues(alpha: 0.14),
                        ),
                        if (node.isEnrolled)
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 9,
                              vertical: 4,
                            ),
                            decoration: BoxDecoration(
                              color: u.tealContainer,
                              borderRadius: BorderRadius.circular(999),
                            ),
                            child: Text(
                              '$progressPct%',
                              style: Theme.of(context).textTheme.labelSmall
                                  ?.copyWith(
                                    color: u.tealText,
                                    fontWeight: FontWeight.w800,
                                    fontFeatures: const [
                                      FontFeature.tabularFigures(),
                                    ],
                                  ),
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      node.spec.worldName,
                      style: Theme.of(context).textTheme.labelMedium?.copyWith(
                        color: accent,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      course.title,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                        letterSpacing: -0.3,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),

          if (course.description != null && course.description!.isNotEmpty) ...[
            const SizedBox(height: 12),
            Text(
              course.description!,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: u.textSecondary,
                height: 1.4,
              ),
            ),
          ],

          const SizedBox(height: 14),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              _MetadataChip(
                icon: Icons.bolt_rounded,
                label: '${course.totalXp} XP',
                color: u.amberText,
                background: u.amberContainer,
              ),
              _MetadataChip(
                icon: Icons.menu_book_rounded,
                label: 'course.totalLessonsCount'.tr(
                  namedArgs: {'count': '${node.totalLessons}'},
                ),
                color: u.tealText,
                background: u.tealContainer,
              ),
              if (course.estimatedDuration > 0)
                _MetadataChip(
                  icon: Icons.schedule_rounded,
                  label: 'course.durationMin'.tr(
                    namedArgs: {'count': '${course.estimatedDuration}'},
                  ),
                  color: u.violetText,
                  background: u.violetContainer,
                ),
              for (final tag in course.tags.take(3))
                _MetadataChip(
                  icon: Icons.tag_rounded,
                  label: tag,
                  color: u.textSecondary,
                  background: u.surfaceAlt,
                ),
            ],
          ),

          // Milestone visual celebration strictly driven by real backend completion
          if (hasGenuineMilestone) ...[
            const SizedBox(height: 14),
            UniverseCard(
              variant: UniverseCardVariant.highlighted,
              accentColor: u.teal,
              borderRadius: 16,
              padding: const EdgeInsets.all(14),
              showShadow: false,
              child: Row(
                children: [
                  Container(
                    width: 38,
                    height: 38,
                    decoration: BoxDecoration(
                      color: u.tealContainer,
                      borderRadius: BorderRadius.circular(11),
                    ),
                    child: Icon(
                      Icons.emoji_events_rounded,
                      color: u.tealText,
                      size: 20,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'course.galaxyMilestoneTitle'.tr(),
                          style: Theme.of(context).textTheme.labelLarge
                              ?.copyWith(
                                color: u.textPrimary,
                                fontWeight: FontWeight.w800,
                              ),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          node.status == GalaxyWorldStatus.completed
                              ? 'course.galaxyMilestoneCompletedBody'.tr()
                              : 'course.galaxyMilestoneProgressBody'.tr(
                                  namedArgs: {
                                    'done': '${node.completedLessons}',
                                    'total': '${node.totalLessons}',
                                  },
                                ),
                          style: Theme.of(context).textTheme.bodySmall
                              ?.copyWith(color: u.textSecondary),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],

          const SizedBox(height: 14),
          Wrap(
            spacing: 10,
            runSpacing: 10,
            children: [
              if (!node.isEnrolled)
                FilledButton.icon(
                  onPressed: courseProvider.isEnrolling
                      ? null
                      : () => _handleEnroll(context, course),
                  style: FilledButton.styleFrom(
                    backgroundColor: u.teal,
                    foregroundColor: u.onTeal,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 11,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(13),
                    ),
                  ),
                  icon: const Icon(Icons.rocket_launch_rounded, size: 18),
                  label: Text(
                    courseProvider.isEnrolling
                        ? 'course.enrolling'.tr()
                        : 'course.startLearning'.tr(),
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                )
              else
                FilledButton.icon(
                  onPressed: () =>
                      LexiGalaxyNavigation.openFullRoadmap(context, course),
                  style: FilledButton.styleFrom(
                    backgroundColor: u.teal,
                    foregroundColor: u.onTeal,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 11,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(13),
                    ),
                  ),
                  icon: const Icon(Icons.account_tree_rounded, size: 18),
                  label: Text(
                    'course.viewFullRoadmap'.tr(),
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                ),
              OutlinedButton.icon(
                onPressed: () =>
                    LexiGalaxyNavigation.openCourseDetail(context, course),
                style: OutlinedButton.styleFrom(
                  foregroundColor: u.textPrimary,
                  side: BorderSide(color: u.borderStrong, width: 1.3),
                  padding: const EdgeInsets.symmetric(
                    horizontal: 14,
                    vertical: 11,
                  ),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(13),
                  ),
                ),
                icon: const Icon(Icons.info_outline_rounded, size: 18),
                label: Text(
                  'course.galaxyCourseDetails'.tr(),
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
              ),
            ],
          ),

          const SizedBox(height: 18),
          Divider(color: u.borderSubtle, height: 1),
          const SizedBox(height: 16),

          NebulaSectionHeader(
            title: 'course.learningRoadmap'.tr(),
            icon: Icons.route_rounded,
            accentColor: accent,
          ),
          const SizedBox(height: 12),

          _buildLearningPathContent(context, node, course, accent),
        ],
      ),
    );
  }

  Widget _buildLearningPathContent(
    BuildContext context,
    GalaxyWorldNode node,
    CourseEntity course,
    Color accent,
  ) {
    final u = context.universe;

    if (widget.isLoadingDetail && node.detail == null && node.roadmap == null) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 20),
        child: Column(
          children: [
            LinearProgressIndicator(
              backgroundColor: u.surfaceAlt,
              valueColor: AlwaysStoppedAnimation<Color>(accent),
            ),
            const SizedBox(height: 10),
            Text(
              'common.loading'.tr(),
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: u.textMuted,
              ),
            ),
          ],
        ),
      );
    }

    if (widget.detailError != null &&
        node.detail == null &&
        node.roadmap == null) {
      return UniverseCard(
        variant: UniverseCardVariant.recessed,
        borderRadius: 16,
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(Icons.error_outline_rounded, color: u.coral, size: 22),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                widget.detailError!,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: u.textSecondary,
                ),
              ),
            ),
            if (widget.onRetryDetail != null)
              TextButton(
                onPressed: widget.onRetryDetail,
                child: Text('common.retry'.tr()),
              ),
          ],
        ),
      );
    }

    final mergedUnits = _mergeUnits(node.detail, node.roadmap);
    final totalUnitLessons = mergedUnits.fold<int>(
      0,
      (sum, unit) => sum + unit.lessons.length,
    );

    if (mergedUnits.isEmpty || totalUnitLessons == 0) {
      return UniverseCard(
        variant: UniverseCardVariant.recessed,
        borderRadius: 16,
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.auto_stories_outlined, color: u.textMuted, size: 20),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    'course.galaxyNoContentTitle'.tr(),
                    style: Theme.of(context).textTheme.titleSmall?.copyWith(
                      color: u.textPrimary,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              'course.galaxyNoContentBody'.tr(),
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: u.textSecondary,
                height: 1.4,
              ),
            ),
          ],
        ),
      );
    }

    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (int i = 0; i < mergedUnits.length; i++) ...[
          if (i > 0) const SizedBox(height: 12),
          _ExpandableUnitCard(
            unit: mergedUnits[i],
            unitIndex: i + 1,
            courseId: course.id,
            accentColor: accent,
            isExpanded: !_collapsedUnitIds.contains(mergedUnits[i].id),
            onToggle: () {
              setState(() {
                final id = mergedUnits[i].id;
                if (_collapsedUnitIds.contains(id)) {
                  _collapsedUnitIds.remove(id);
                } else {
                  _collapsedUnitIds.add(id);
                }
              });
            },
          ),
        ],
      ],
    );
  }

  List<_MergedUnit> _mergeUnits(
    CourseDetailEntity? detail,
    CourseRoadmap? roadmap,
  ) {
    final roadmapUnitById = <String, UnitRoadmap>{};
    if (roadmap != null) {
      for (final u in roadmap.units) {
        roadmapUnitById[u.unitId] = u;
      }
    }

    if (detail != null && detail.units.isNotEmpty) {
      return detail.units.map((unit) {
        final rUnit = roadmapUnitById[unit.id];
        final rLessons = <String, LessonProgress>{};
        if (rUnit != null) {
          for (final l in rUnit.lessons) {
            rLessons[l.lessonId] = l;
          }
        }
        final mergedLessons = unit.lessons.map((lesson) {
          final rp = rLessons[lesson.id];
          return _MergedLesson(
            id: lesson.id,
            title: lesson.title,
            lessonType: lesson.lessonType,
            xpReward: lesson.xpReward,
            objective: rp?.description,
            isLocked: rp?.isLocked ?? (lesson.isLocked ?? false),
            isCompleted: rp?.isCompleted ?? (lesson.isCompleted ?? false),
            isCurrent: rp?.isCurrent ?? false,
            completionPercentage: rp?.completionPercentage ??
                ((lesson.isCompleted == true) ? 100.0 : 0.0),
          );
        }).toList();

        return _MergedUnit(
          id: unit.id,
          title: unit.title,
          description: unit.description ?? rUnit?.description,
          lessons: mergedLessons,
        );
      }).toList();
    }

    if (roadmap != null && roadmap.units.isNotEmpty) {
      return roadmap.units.map((unit) {
        return _MergedUnit(
          id: unit.unitId,
          title: unit.title,
          description: unit.description,
          lessons: unit.lessons
              .map(
                (l) => _MergedLesson(
                  id: l.lessonId,
                  title: l.title,
                  lessonType: 'lesson',
                  xpReward: 10,
                  objective: l.description,
                  isLocked: l.isLocked,
                  isCompleted: l.isCompleted,
                  isCurrent: l.isCurrent,
                  completionPercentage: l.completionPercentage,
                ),
              )
              .toList(),
        );
      }).toList();
    }

    return const [];
  }

  String _statusText(GalaxyWorldStatus status) {
    switch (status) {
      case GalaxyWorldStatus.completed:
        return 'course.galaxyStatusCompleted'.tr();
      case GalaxyWorldStatus.active:
        return 'course.galaxyStatusActive'.tr();
      case GalaxyWorldStatus.available:
        return 'course.galaxyStatusAvailable'.tr();
      case GalaxyWorldStatus.locked:
        return 'course.galaxyStatusLocked'.tr();
      case GalaxyWorldStatus.unlinked:
        return 'course.galaxyStatusEmpty'.tr();
    }
  }
}

class _MergedUnit {
  const _MergedUnit({
    required this.id,
    required this.title,
    this.description,
    required this.lessons,
  });

  final String id;
  final String title;
  final String? description;
  final List<_MergedLesson> lessons;
}

class _MergedLesson {
  const _MergedLesson({
    required this.id,
    required this.title,
    required this.lessonType,
    required this.xpReward,
    this.objective,
    required this.isLocked,
    required this.isCompleted,
    required this.isCurrent,
    required this.completionPercentage,
  });

  final String id;
  final String title;
  final String lessonType;
  final int xpReward;
  final String? objective;
  final bool isLocked;
  final bool isCompleted;
  final bool isCurrent;
  final double completionPercentage;
}

class _ExpandableUnitCard extends StatelessWidget {
  const _ExpandableUnitCard({
    required this.unit,
    required this.unitIndex,
    required this.courseId,
    required this.accentColor,
    required this.isExpanded,
    required this.onToggle,
  });

  final _MergedUnit unit;
  final int unitIndex;
  final String courseId;
  final Color accentColor;
  final bool isExpanded;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final doneCount = unit.lessons.where((l) => l.isCompleted).length;

    return UniverseCard(
      variant: UniverseCardVariant.recessed,
      borderRadius: 16,
      padding: EdgeInsets.zero,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          InkWell(
            onTap: onToggle,
            borderRadius: BorderRadius.circular(16),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                children: [
                  Container(
                    width: 30,
                    height: 30,
                    decoration: BoxDecoration(
                      color: accentColor.withValues(alpha: 0.16),
                      borderRadius: BorderRadius.circular(9),
                    ),
                    child: Center(
                      child: Text(
                        '$unitIndex',
                        style: TextStyle(
                          color: accentColor,
                          fontWeight: FontWeight.w800,
                          fontSize: 13,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          unit.title,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.titleSmall
                              ?.copyWith(
                                color: u.textPrimary,
                                fontWeight: FontWeight.w700,
                              ),
                        ),
                        if (unit.description != null &&
                            unit.description!.isNotEmpty) ...[
                          const SizedBox(height: 2),
                          Text(
                            unit.description!,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: Theme.of(context).textTheme.bodySmall
                                ?.copyWith(color: u.textMuted, fontSize: 12),
                          ),
                        ],
                      ],
                    ),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    'course.galaxyUnitProgress'.tr(
                      namedArgs: {
                        'done': '$doneCount',
                        'total': '${unit.lessons.length}',
                      },
                    ),
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      color: u.textMuted,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(width: 4),
                  Icon(
                    isExpanded
                        ? Icons.keyboard_arrow_up_rounded
                        : Icons.keyboard_arrow_down_rounded,
                    color: u.textMuted,
                  ),
                ],
              ),
            ),
          ),
          if (isExpanded)
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  for (int i = 0; i < unit.lessons.length; i++) ...[
                    if (i > 0) const SizedBox(height: 8),
                    _GalaxyLessonTile(
                      lesson: unit.lessons[i],
                      courseId: courseId,
                      accentColor: accentColor,
                    ),
                  ],
                ],
              ),
            ),
        ],
      ),
    );
  }
}

class _GalaxyLessonTile extends StatelessWidget {
  const _GalaxyLessonTile({
    required this.lesson,
    required this.courseId,
    required this.accentColor,
  });

  final _MergedLesson lesson;
  final String courseId;
  final Color accentColor;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isLocked = lesson.isLocked;
    final isCompleted = lesson.isCompleted;
    final progressPct = lesson.completionPercentage.round();

    final IconData statusIcon;
    final Color statusColor;
    if (isLocked) {
      statusIcon = Icons.lock_rounded;
      statusColor = u.textMuted;
    } else if (isCompleted) {
      statusIcon = Icons.check_circle_rounded;
      statusColor = u.teal;
    } else if (lesson.isCurrent) {
      statusIcon = Icons.play_circle_filled_rounded;
      statusColor = accentColor;
    } else {
      statusIcon = Icons.radio_button_checked_rounded;
      statusColor = accentColor;
    }

    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(13),
        border: Border.all(
          color: lesson.isCurrent && !isLocked
              ? accentColor.withValues(alpha: 0.45)
              : u.borderSubtle,
          width: 1.2,
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          Icon(statusIcon, size: 22, color: statusColor),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  lesson.title,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: isLocked ? u.textMuted : u.textPrimary,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                if (lesson.objective != null &&
                    lesson.objective!.isNotEmpty) ...[
                  const SizedBox(height: 2),
                  Text(
                    lesson.objective!,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: u.textSecondary,
                      fontSize: 12,
                    ),
                  ),
                ],
                const SizedBox(height: 6),
                Wrap(
                  spacing: 6,
                  runSpacing: 4,
                  children: [
                    _TinyBadge(
                      label: lesson.lessonType,
                      color: u.textSecondary,
                      bg: u.surfaceAlt,
                    ),
                    _TinyBadge(
                      label: '+${lesson.xpReward} XP',
                      color: u.amberText,
                      bg: u.amberContainer,
                    ),
                    if (progressPct > 0)
                      _TinyBadge(
                        label: '$progressPct%',
                        color: u.tealText,
                        bg: u.tealContainer,
                      ),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(width: 10),
          if (isLocked)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
              decoration: BoxDecoration(
                color: u.surfaceAlt,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Text(
                'course.locked'.tr(),
                style: Theme.of(context).textTheme.labelSmall?.copyWith(
                  color: u.textMuted,
                  fontWeight: FontWeight.w700,
                ),
              ),
            )
          else if (isCompleted)
            OutlinedButton(
              onPressed: () => LexiGalaxyNavigation.launchLesson(
                context,
                courseId: courseId,
                lessonId: lesson.id,
              ),
              style: OutlinedButton.styleFrom(
                foregroundColor: u.tealText,
                side: BorderSide(color: u.teal.withValues(alpha: 0.45)),
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 8,
                ),
                minimumSize: const Size(0, 34),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(10),
                ),
              ),
              child: Text(
                'course.galaxyReviewLesson'.tr(),
                style: const TextStyle(
                  fontWeight: FontWeight.w700,
                  fontSize: 12,
                ),
              ),
            )
          else
            FilledButton(
              onPressed: () => LexiGalaxyNavigation.launchLesson(
                context,
                courseId: courseId,
                lessonId: lesson.id,
              ),
              style: FilledButton.styleFrom(
                backgroundColor: u.teal,
                foregroundColor: u.onTeal,
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 8,
                ),
                minimumSize: const Size(0, 34),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(10),
                ),
              ),
              child: Text(
                lesson.completionPercentage > 0
                    ? 'course.galaxyResumeLesson'.tr()
                    : 'course.galaxyStartLesson'.tr(),
                style: const TextStyle(
                  fontWeight: FontWeight.w700,
                  fontSize: 12,
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _CefrWorldChip extends StatelessWidget {
  const _CefrWorldChip({
    required this.cefrCode,
    required this.statusLabel,
    required this.accentColor,
    required this.containerColor,
  });

  final String cefrCode;
  final String statusLabel;
  final Color accentColor;
  final Color containerColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: containerColor,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(
          color: accentColor.withValues(alpha: 0.35),
          width: 1,
        ),
      ),
      child: Text(
        '$cefrCode · $statusLabel',
        style: Theme.of(context).textTheme.labelSmall?.copyWith(
          color: accentColor,
          fontWeight: FontWeight.w800,
        ),
      ),
    );
  }
}

class _MetadataChip extends StatelessWidget {
  const _MetadataChip({
    required this.icon,
    required this.label,
    required this.color,
    required this.background,
  });

  final IconData icon;
  final String label;
  final Color color;
  final Color background;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 13, color: color),
          const SizedBox(width: 5),
          Text(
            label,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
              color: color,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _TinyBadge extends StatelessWidget {
  const _TinyBadge({
    required this.label,
    required this.color,
    required this.bg,
  });

  final String label;
  final Color color;
  final Color bg;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: TextStyle(
          color: color,
          fontSize: 10.5,
          fontWeight: FontWeight.w700,
        ),
      ),
    );
  }
}
