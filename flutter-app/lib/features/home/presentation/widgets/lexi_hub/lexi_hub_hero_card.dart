import 'dart:math' as math;

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/course/presentation/screens/course_detail_screen.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';

/// Deep Navy observatory hero card highlighting the learner's active course or
/// next recommended CEFR launchpad using real backend course data.
class LexiHubHeroCard extends StatelessWidget {
  const LexiHubHeroCard({super.key});

  CourseEntity? _pickActiveCourse(HomeProvider home) {
    if (home.enrolledCourses.isNotEmpty) {
      return home.enrolledCourses.firstWhere(
        (c) => (c.userProgress ?? 0) < 100,
        orElse: () => home.enrolledCourses.first,
      );
    }
    if (home.featuredCourses.isNotEmpty) {
      return home.featuredCourses.first;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final home = context.watch<HomeProvider>();
    final activeCourse = _pickActiveCourse(home);
    final isEnrolled = home.enrolledCourses.isNotEmpty && activeCourse != null;
    final rawProgress = activeCourse?.userProgress ?? 0.0;
    final normalizedProgress = (rawProgress / 100).clamp(0.0, 1.0);
    final publishedCount = home.featuredCourses.length;

    final badgeLabel = isEnrolled
        ? '${'home.universeHeroBadge'.tr()} · ${activeCourse.level}'
        : activeCourse != null
        ? '${activeCourse.level} · ${'home.universeCoursesCount'.tr(namedArgs: {'count': '$publishedCount'})}'
        : 'home.universeHeroBadge'.tr();

    final title = activeCourse != null
        ? activeCourse.title
        : 'home.universeStartTitle'.tr();

    final desc = activeCourse?.description ?? '';
    final subtitle = isEnrolled
        ? (desc.isNotEmpty
              ? desc
              : '${activeCourse.totalLessons} ${'course.lessons'.tr()}')
        : 'home.universeStartSubtitle'.tr();

    void handlePrimaryAction() {
      if (activeCourse != null) {
        LearnerRoute.push(
          context,
          (_) => CourseDetailScreen(courseId: activeCourse.id),
        );
      } else {
        Navigator.of(context).pushNamed('/courses');
      }
    }

    final primaryActionLabel = isEnrolled
        ? 'home.continueLesson'.tr()
        : activeCourse != null
        ? 'home.startLearning'.tr()
        : 'home.universeBrowseCourses'.tr();

    if (u.isChristmasWinter) {
      return WinterHeroCard(
        badgeLabel: badgeLabel,
        badgeIcon: Icons.ac_unit_rounded,
        title: title,
        subtitle: subtitle,
        trailing: const OtterMascotWidget(
          expression: OtterExpression.happy,
          santaCostume: true,
          size: 56,
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            if (isEnrolled) ...[
              Row(
                children: [
                  Expanded(
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(999),
                      child: LinearProgressIndicator(
                        value: normalizedProgress,
                        minHeight: 8,
                        backgroundColor: Colors.white.withValues(alpha: 0.16),
                        valueColor: AlwaysStoppedAnimation<Color>(u.warmGold),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    '${rawProgress.round()}%',
                    style: Theme.of(context).textTheme.labelLarge?.copyWith(
                      color: u.heroTextPrimary,
                      fontWeight: FontWeight.w800,
                      fontFeatures: const [FontFeature.tabularFigures()],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
            ],
            Wrap(
              spacing: 10,
              runSpacing: 10,
              children: [
                FilledButton.icon(
                  onPressed: handlePrimaryAction,
                  style: FilledButton.styleFrom(
                    backgroundColor: u.christmasRed,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 18,
                      vertical: 12,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  icon: const Icon(Icons.play_arrow_rounded, size: 20),
                  label: Text(
                    primaryActionLabel,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                ),
                OutlinedButton.icon(
                  onPressed: () => Navigator.of(context).pushNamed('/lexi'),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: u.heroTextPrimary,
                    side: BorderSide(
                      color: u.warmGold.withValues(alpha: 0.45),
                      width: 1.4,
                    ),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 12,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  icon: const Icon(Icons.auto_awesome_rounded, size: 18),
                  label: Text(
                    'home.universeAskLexi'.tr(),
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                ),
              ],
            ),
          ],
        ),
      );
    }

    return UniverseCard(
      variant: UniverseCardVariant.hero,
      padding: EdgeInsets.zero,
      child: Stack(
        children: [
          Positioned.fill(
            child: CustomPaint(
              painter: _ObservatoryConstellationPainter(
                tealColor: u.teal,
                violetColor: u.violet,
                amberColor: u.amber,
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(22),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 5,
                  ),
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: 0.10),
                    borderRadius: BorderRadius.circular(999),
                    border: Border.all(
                      color: u.teal.withValues(alpha: 0.45),
                      width: 1,
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.explore_rounded, size: 14, color: u.teal),
                      const SizedBox(width: 6),
                      Flexible(
                        child: Text(
                          badgeLabel,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.labelSmall
                              ?.copyWith(
                                color: u.heroTextPrimary,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 0.4,
                              ),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 14),
                Text(
                  title,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    color: u.heroTextPrimary,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -0.4,
                    height: 1.2,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  subtitle,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: u.heroTextSecondary,
                    height: 1.4,
                  ),
                ),
                if (isEnrolled) ...[
                  const SizedBox(height: 16),
                  Row(
                    children: [
                      Expanded(
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(999),
                          child: LinearProgressIndicator(
                            value: normalizedProgress,
                            minHeight: 8,
                            backgroundColor: Colors.white.withValues(
                              alpha: 0.14,
                            ),
                            valueColor: AlwaysStoppedAnimation<Color>(u.teal),
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text(
                        '${rawProgress.round()}%',
                        style: Theme.of(context).textTheme.labelLarge?.copyWith(
                          color: u.heroTextPrimary,
                          fontWeight: FontWeight.w800,
                          fontFeatures: const [FontFeature.tabularFigures()],
                        ),
                      ),
                    ],
                  ),
                ],
                const SizedBox(height: 18),
                Wrap(
                  spacing: 10,
                  runSpacing: 10,
                  children: [
                    FilledButton.icon(
                      onPressed: () {
                        if (activeCourse != null) {
                          LearnerRoute.push(
                            context,
                            (_) => CourseDetailScreen(courseId: activeCourse.id),
                          );
                        } else {
                          Navigator.of(context).pushNamed('/courses');
                        }
                      },
                      style: FilledButton.styleFrom(
                        backgroundColor: u.teal,
                        foregroundColor: u.onTeal,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 18,
                          vertical: 12,
                        ),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      icon: const Icon(Icons.play_arrow_rounded, size: 20),
                      label: Text(
                        isEnrolled
                            ? 'home.continueLesson'.tr()
                            : activeCourse != null
                            ? 'home.startLearning'.tr()
                            : 'home.universeBrowseCourses'.tr(),
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                    OutlinedButton.icon(
                      onPressed: () => Navigator.of(context).pushNamed('/lexi'),
                      style: OutlinedButton.styleFrom(
                        foregroundColor: u.heroTextPrimary,
                        side: BorderSide(
                          color: Colors.white.withValues(alpha: 0.28),
                          width: 1.4,
                        ),
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 12,
                        ),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      icon: const Icon(Icons.auto_awesome_rounded, size: 18),
                      label: Text(
                        'home.universeAskLexi'.tr(),
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _ObservatoryConstellationPainter extends CustomPainter {
  const _ObservatoryConstellationPainter({
    required this.tealColor,
    required this.violetColor,
    required this.amberColor,
  });

  final Color tealColor;
  final Color violetColor;
  final Color amberColor;

  @override
  void paint(Canvas canvas, Size size) {
    final orbitCenter = Offset(size.width * 0.92, size.height * 0.18);
    final arcPaint = Paint()
      ..color = tealColor.withValues(alpha: 0.18)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.2;

    for (final radius in [52.0, 88.0, 126.0]) {
      canvas.drawCircle(orbitCenter, radius, arcPaint);
    }

    final starPaint = Paint()..color = amberColor.withValues(alpha: 0.55);
    final violetDot = Paint()..color = violetColor.withValues(alpha: 0.45);
    canvas.drawCircle(
      Offset(orbitCenter.dx - 52 * math.cos(0.6), orbitCenter.dy + 52 * math.sin(0.6)),
      3.0,
      starPaint,
    );
    canvas.drawCircle(
      Offset(orbitCenter.dx - 88 * math.cos(0.95), orbitCenter.dy + 88 * math.sin(0.95)),
      2.5,
      violetDot,
    );
  }

  @override
  bool shouldRepaint(covariant _ObservatoryConstellationPainter oldDelegate) {
    return oldDelegate.tealColor != tealColor ||
        oldDelegate.violetColor != violetColor ||
        oldDelegate.amberColor != amberColor;
  }
}
