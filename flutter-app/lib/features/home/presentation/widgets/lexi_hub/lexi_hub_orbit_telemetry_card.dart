import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/level_and_daily_goal_row.dart';
import 'package:lexilingo_app/features/level/level.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/points_calendar_dialog.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';

T? _maybeWatch<T>(BuildContext context) {
  try {
    return context.watch<T>();
  } catch (_) {
    return null;
  }
}

/// Unified Orbit Telemetry card combining live 7-day streak pulse, daily XP
/// goal ring, and activity level progression.
class LexiHubOrbitTelemetryCard extends StatelessWidget {
  const LexiHubOrbitTelemetryCard({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final homeProvider = context.watch<HomeProvider>();
    final streakProvider = _maybeWatch<StreakProvider>(context);
    final levelProvider = _maybeWatch<LevelProvider>(context);
    final settingsProvider = _maybeWatch<SettingsProvider>(context);

    final streak = streakProvider?.streak;
    final currentStreak = streak?.currentStreak ?? homeProvider.streakDays;
    final isActiveToday = streak?.isActiveToday ?? false;

    final goalXP = settingsProvider?.dailyGoalXP ?? homeProvider.dailyGoalXP;
    final earnedXP = homeProvider.dailyXP;
    final goalPct = goalXP > 0 ? (earnedXP / goalXP).clamp(0.0, 1.0) : 0.0;
    final goalDone = goalPct >= 1.0;

    final level = levelProvider?.displayLevel ?? 1;
    final cefr = levelProvider?.proficiencyLevel ?? 'A1';
    final xpInLevel = levelProvider?.displayXpInLevel ?? 0;
    final xpForNext = levelProvider?.displayXpForNextLevel ?? 100;
    final levelPct = levelProvider?.displayLevelProgress ?? 0.0;

    final dayLabels = [
      'home.weekdayMonShort'.tr(),
      'home.weekdayTueShort'.tr(),
      'home.weekdayWedShort'.tr(),
      'home.weekdayThuShort'.tr(),
      'home.weekdayFriShort'.tr(),
      'home.weekdaySatShort'.tr(),
      'home.weekdaySunShort'.tr(),
    ];

    final weeklyFlags = List<bool>.generate(7, (index) {
      if (streak?.weeklyActivity != null &&
          index < streak!.weeklyActivity.length) {
        return streak.weeklyActivity[index];
      }
      if (index < homeProvider.weeklyProgress.weekProgress.length) {
        return homeProvider.weeklyProgress.weekProgress[index].xpEarned > 0;
      }
      return false;
    });
    final activeDaysCount = weeklyFlags.where((v) => v).length;
    final todayIdx = (DateTime.now().weekday - 1).clamp(0, 6);

    return UniverseCard(
      padding: const EdgeInsets.all(18),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  color: u.coralContainer,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(
                  Icons.local_fire_department_rounded,
                  color: u.coral,
                  size: 22,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'home.dayStreakCount'.tr(
                        namedArgs: {'count': '$currentStreak'},
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    Text(
                      isActiveToday
                          ? 'home.fireToday'.tr()
                          : 'home.completeLessonToday'.tr(),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: u.textMuted,
                        fontSize: 12,
                      ),
                    ),
                  ],
                ),
              ),
              if (streak != null)
                TextButton.icon(
                  onPressed: () => showPointsCalendarDialog(context, streak),
                  style: TextButton.styleFrom(
                    backgroundColor: u.tealContainer,
                    foregroundColor: u.tealText,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 10,
                      vertical: 6,
                    ),
                    minimumSize: const Size(0, 32),
                  ),
                  icon: const Icon(Icons.calendar_today_rounded, size: 13),
                  label: Text(
                    'home.calendar'.tr(),
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            children: List.generate(7, (index) {
              final active = weeklyFlags[index];
              final isToday = index == todayIdx;
              return Expanded(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      dayLabels[index],
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.labelSmall?.copyWith(
                        color: isToday ? u.coralText : u.textMuted,
                        fontWeight: isToday ? FontWeight.w800 : FontWeight.w600,
                        fontSize: 11,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Container(
                      width: 28,
                      height: 28,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: active ? u.coral : u.surfaceAlt,
                        border: Border.all(
                          color: isToday
                              ? u.coral
                              : active
                              ? u.coral
                              : u.borderSubtle,
                          width: isToday ? 2 : 1.2,
                        ),
                      ),
                      child: active
                          ? const Icon(
                              Icons.check_rounded,
                              size: 15,
                              color: Colors.white,
                            )
                          : null,
                    ),
                  ],
                ),
              );
            }),
          ),
          const SizedBox(height: 8),
          Text(
            'home.activeDaysThisWeek'.tr(
              namedArgs: {'count': '$activeDaysCount'},
            ),
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: u.textMuted,
              fontSize: 11.5,
            ),
          ),
          const SizedBox(height: 14),
          UniverseCard(
            variant: UniverseCardVariant.recessed,
            borderRadius: 16,
            padding: const EdgeInsets.all(14),
            onTap: () => showDailyGoalSelectionSheet(context, homeProvider),
            child: Row(
              children: [
                u.isChristmasWinter
                    ? WinterProgressRing(
                        progress: goalPct,
                        size: 62,
                        strokeWidth: 6,
                        trackColor: u.surface,
                        progressColor: goalDone ? u.teal : u.warmGold,
                        beaconColor: u.christmasRed,
                        centerChild: goalDone
                            ? Icon(Icons.check_rounded, color: u.teal, size: 22)
                            : Text(
                                '${(goalPct * 100).round()}%',
                                style: Theme.of(context).textTheme.labelMedium
                                    ?.copyWith(
                                      color: u.textPrimary,
                                      fontWeight: FontWeight.w800,
                                      fontFeatures: const [
                                        FontFeature.tabularFigures(),
                                      ],
                                    ),
                              ),
                      )
                    : CosmicProgressRing(
                        progress: goalPct,
                        size: 62,
                        strokeWidth: 6,
                        trackColor: u.surface,
                        progressColor: goalDone ? u.teal : u.amber,
                        centerChild: goalDone
                            ? Icon(Icons.check_rounded, color: u.teal, size: 22)
                            : Text(
                                '${(goalPct * 100).round()}%',
                                style: Theme.of(context).textTheme.labelMedium
                                    ?.copyWith(
                                      color: u.textPrimary,
                                      fontWeight: FontWeight.w800,
                                      fontFeatures: const [
                                        FontFeature.tabularFigures(),
                                      ],
                                    ),
                              ),
                      ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: Text(
                              'home.dailyGoal'.tr(),
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.titleSmall
                                  ?.copyWith(
                                    color: u.textPrimary,
                                    fontWeight: FontWeight.w700,
                                  ),
                            ),
                          ),
                          Icon(
                            Icons.tune_rounded,
                            size: 15,
                            color: u.textMuted,
                          ),
                        ],
                      ),
                      const SizedBox(height: 3),
                      Text(
                        '$earnedXP / $goalXP XP',
                        style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          color: goalDone ? u.tealText : u.amberText,
                          fontWeight: FontWeight.w800,
                          fontFeatures: const [FontFeature.tabularFigures()],
                        ),
                      ),
                      const SizedBox(height: 8),
                      Row(
                        children: [
                          Flexible(
                            child: Text(
                              'Lv.$level · $cefr',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.labelSmall
                                  ?.copyWith(
                                    color: u.textSecondary,
                                    fontWeight: FontWeight.w700,
                                  ),
                            ),
                          ),
                          const SizedBox(width: 8),
                          Text(
                            '$xpInLevel/$xpForNext XP',
                            style: Theme.of(context).textTheme.labelSmall
                                ?.copyWith(
                                  color: u.textMuted,
                                  fontFeatures: const [
                                    FontFeature.tabularFigures(),
                                  ],
                                ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(999),
                        child: LinearProgressIndicator(
                          value: levelPct.clamp(0.0, 1.0),
                          minHeight: 5,
                          backgroundColor: u.surface,
                          valueColor: AlwaysStoppedAnimation<Color>(u.teal),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
