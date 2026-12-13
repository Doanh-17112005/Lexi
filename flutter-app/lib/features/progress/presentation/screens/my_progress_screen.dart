import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/features/course/presentation/screens/course_detail_screen.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/progress/domain/entities/user_progress_entity.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/progress_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/progress_card.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/course_progress_card.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/content_activity_tab.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/weekly_recap_banner.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/xp_line_chart.dart';

/// My Progress Screen
/// Displays user's overall progress statistics
class MyProgressScreen extends StatefulWidget {
  const MyProgressScreen({super.key});

  @override
  State<MyProgressScreen> createState() => _MyProgressScreenState();
}

class _MyProgressScreenState extends State<MyProgressScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ProgressProvider>().fetchMyProgress();
      context.read<HomeProvider>().loadWeeklyProgress();
    });
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Scaffold(
      backgroundColor: u.isChristmasWinter ? Colors.transparent : null,
      appBar: AppBar(
        backgroundColor: u.isChristmasWinter ? u.surface : null,
        title: Text('progress.title'.tr()),
        centerTitle: true,
      ),
      body: Consumer<ProgressProvider>(
        builder: (context, progressProvider, child) {
          if (progressProvider.isLoading) {
            return LoadingScreen(message: 'progress.loadingProgress'.tr());
          }

          if (progressProvider.errorMessage != null) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    Icons.error_outline,
                    size: 64,
                    color: Theme.of(context).colorScheme.error,
                  ),
                  const SizedBox(height: 16),
                  Text(
                    progressProvider.errorMessage!,
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.bodyLarge,
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton.icon(
                    onPressed: () {
                      progressProvider.fetchMyProgress();
                      context.read<HomeProvider>().loadWeeklyProgress();
                    },
                    icon: const Icon(Icons.refresh),
                    label: Text('common.retry'.tr()),
                  ),
                ],
              ),
            );
          }

          final summary = progressProvider.summary;
          final courseProgressList = progressProvider.courseProgressList;

          if (summary == null) {
            return Center(child: Text('progress.noProgressDataAvailable'.tr()));
          }

          return RefreshIndicator(
            onRefresh: () => Future.wait([
              progressProvider.fetchMyProgress(),
              context.read<HomeProvider>().loadWeeklyProgress(),
            ]),
            child: SingleChildScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 960),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _buildMomentumBanner(context, summary),
                      const SizedBox(height: 16),
                      const WeeklyRecapBanner(),
                      const SizedBox(height: 16),
                      // Overall Stats
                      ProgressCard(
                        title: 'progress.overallStatistics'.tr(),
                        icon: Icons.analytics,
                        children: [
                          _buildStatRow(
                            context,
                            'profile.totalXp'.tr(),
                            summary.totalXp.toString(),
                            Icons.star,
                          ),
                          const Divider(),
                          _buildStatRow(
                            context,
                            'progress.coursesEnrolledStat'.tr(),
                            summary.coursesEnrolled.toString(),
                            Icons.school,
                          ),
                          const Divider(),
                          _buildStatRow(
                            context,
                            'progress.coursesCompletedStat'.tr(),
                            summary.coursesCompleted.toString(),
                            Icons.check_circle,
                          ),
                          const Divider(),
                          _buildStatRow(
                            context,
                            'progress.lessonsCompletedStat'.tr(),
                            summary.lessonsCompleted.toString(),
                            Icons.done_all,
                          ),
                          const Divider(),
                          _buildStatRow(
                            context,
                            'profile.currentStreak'.tr(),
                            'profile.daysCount'.tr(
                              namedArgs: {'count': '${summary.currentStreak}'},
                            ),
                            Icons.local_fire_department,
                          ),
                          const Divider(),
                          _buildStatRow(
                            context,
                            'profile.longestStreak'.tr(),
                            'profile.daysCount'.tr(
                              namedArgs: {'count': '${summary.longestStreak}'},
                            ),
                            Icons.military_tech,
                          ),
                        ],
                      ),

                      const SizedBox(height: 24),

                      // Weekly Overview Charts
                      _WeeklyOverviewSection(),

                      const SizedBox(height: 24),

                      // Course Progress
                      Text(
                        'progress.courseProgressTitle'.tr(),
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(height: 12),

                      if (courseProgressList.isEmpty)
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(24),
                            child: Center(
                              child: Column(
                                children: [
                                  Icon(
                                    Icons.inbox,
                                    size: 48,
                                    color: Theme.of(
                                      context,
                                    ).colorScheme.onSurfaceVariant,
                                  ),
                                  const SizedBox(height: 8),
                                  Text(
                                    'profile.noEnrolledCoursesYet'.tr(),
                                    style: Theme.of(
                                      context,
                                    ).textTheme.bodyLarge,
                                  ),
                                ],
                              ),
                            ),
                          ),
                        )
                      else
                        ...courseProgressList.map((courseProgress) {
                          return CourseProgressCard(
                            courseProgress: courseProgress,
                            onTap: courseProgress.courseId.isEmpty
                                ? null
                                : () async {
                                    await Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => CourseDetailScreen(
                                          courseId: courseProgress.courseId,
                                        ),
                                      ),
                                    );
                                    if (!context.mounted) return;
                                    await Future.wait([
                                      context
                                          .read<ProgressProvider>()
                                          .fetchMyProgress(),
                                      context
                                          .read<HomeProvider>()
                                          .loadWeeklyProgress(),
                                    ]);
                                  },
                          );
                        }),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildMomentumBanner(
    BuildContext context,
    UserProgressSummary summary,
  ) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;
    final weekly = context.watch<HomeProvider>().weeklyProgress;
    final hasStreak = summary.currentStreak > 0;

    final banner = LexiIllustratedBanner(
      scene: hasStreak
          ? LexiIllustrationSceneType.rewardsMomentum
          : LexiIllustrationSceneType.dailyPlanReview,
      badgeLabel: isVi ? 'Nhịp độ học tập' : 'Learning Momentum',
      badgeIcon: Icons.bolt_rounded,
      title: hasStreak
          ? (isVi
                ? '${summary.currentStreak} ngày giữ nhịp học'
                : '${summary.currentStreak}-Day Learning Momentum')
          : (isVi
                ? 'Kế hoạch học tập hôm nay'
                : 'Today’s Study Momentum'),
      description: isVi
          ? 'Tích lũy ${summary.totalXp} XP qua ${summary.lessonsCompleted} bài học. Tuần này: ${weekly.totalXP} XP trong ${weekly.daysActive}/7 ngày.'
          : 'Earned ${summary.totalXp} XP across ${summary.lessonsCompleted} lessons. This week: ${weekly.totalXP} XP in ${weekly.daysActive}/7 active days.',
      showDefaultCues: false,
      cues: [
        LexiIllustrationCue(
          label: '${summary.totalXp} XP',
          icon: Icons.star_rounded,
          tone: LexiCueTone.amber,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: isVi ? '${summary.currentStreak} ngày' : '${summary.currentStreak}d',
          icon: Icons.local_fire_department_rounded,
          tone: LexiCueTone.coral,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        _MomentumStatPill(
          icon: Icons.star_rounded,
          label: '${summary.totalXp} XP',
          color: u.amberText,
          backgroundColor: u.amberContainer,
        ),
        _MomentumStatPill(
          icon: Icons.local_fire_department_rounded,
          label: 'profile.daysCount'.tr(
            namedArgs: {'count': '${summary.currentStreak}'},
          ),
          color: u.coralText,
          backgroundColor: u.coralContainer,
        ),
        _MomentumStatPill(
          icon: Icons.done_all_rounded,
          label: isVi
              ? '${summary.lessonsCompleted} bài'
              : '${summary.lessonsCompleted} lessons',
          color: u.tealText,
          backgroundColor: u.tealContainer,
        ),
      ],
    );

    if (!u.isChristmasWinter) return banner;

    final weeklyRatio = (weekly.daysActive / 7).clamp(0.0, 1.0);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        banner,
        const SizedBox(height: 12),
        WinterHeroCard(
          badgeLabel: isVi ? 'Mục tiêu mùa đông' : 'Winter Study Tracker',
          title: isVi
              ? 'Giữ nhịp học tuần này'
              : 'Weekly Momentum with Lexi',
          subtitle: isVi
              ? 'Bạn đã học ${weekly.daysActive}/7 ngày trong tuần này.'
              : 'Active ${weekly.daysActive} of 7 days this week.',
          leading: const OtterMascotWidget(
            expression: OtterExpression.encouraging,
            santaCostume: true,
            size: 52,
          ),
          trailing: WinterProgressRing(
            progress: weeklyRatio,
            size: 56,
            strokeWidth: 5.5,
            progressColor: u.warmGold,
            trackColor: Colors.white.withValues(alpha: 0.16),
            centerChild: Text(
              '${weekly.daysActive}/7',
              style: TextStyle(
                color: u.heroTextPrimary,
                fontSize: 11.5,
                fontWeight: FontWeight.w800,
              ),
            ),
          ),
          padding: const EdgeInsets.all(16),
        ),
      ],
    );
  }

  Widget _buildStatRow(
    BuildContext context,
    String label,
    String value,
    IconData icon,
  ) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          Icon(icon, size: 20, color: Theme.of(context).colorScheme.primary),
          SizedBox(width: 12),
          Expanded(
            child: Text(label, style: Theme.of(context).textTheme.bodyLarge),
          ),
          Text(
            value,
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
              fontWeight: FontWeight.bold,
              color: Theme.of(context).colorScheme.primary,
            ),
          ),
        ],
      ),
    );
  }
}

/// Weekly overview section showing XP trend and lessons bar chart.
class _WeeklyOverviewSection extends StatefulWidget {
  const _WeeklyOverviewSection();

  @override
  State<_WeeklyOverviewSection> createState() => _WeeklyOverviewSectionState();
}

class _WeeklyOverviewSectionState extends State<_WeeklyOverviewSection>
    with SingleTickerProviderStateMixin {
  late final TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 4, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final primary = AppColorRoles.primary(isDark);

    return Consumer<HomeProvider>(
      builder: (context, homeProvider, _) {
        final weekly = homeProvider.weeklyProgress;

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'progress.weeklyOverview'.tr(),
              style: Theme.of(
                context,
              ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 4),
            Text(
              'progress.weeklySummary'.tr(namedArgs: {'xp': '${weekly.totalXP}', 'lessons': '${weekly.totalLessons}', 'days': '${weekly.daysActive}'}),
              style: TextStyle(
                fontSize: 13,
                color: AppColorRoles.textMuted(isDark),
              ),
            ),
            if (homeProvider.isLoadingWeekly &&
                weekly.totalXP == 0 &&
                weekly.totalLessons == 0) ...[
              const SizedBox(height: 8),
              const LinearProgressIndicator(minHeight: 3),
            ] else if (homeProvider.weeklyError != null) ...[
              const SizedBox(height: 8),
              Row(
                children: [
                  Expanded(
                    child: Text(
                      homeProvider.weeklyError!,
                      style: TextStyle(
                        fontSize: 12,
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  ),
                  TextButton.icon(
                    onPressed: homeProvider.loadWeeklyProgress,
                    icon: const Icon(Icons.refresh, size: 16),
                    label: Text('common.retry'.tr()),
                  ),
                ],
              ),
            ],
            const SizedBox(height: 12),
            Container(
              decoration: BoxDecoration(
                color: isDark ? AppColors.surfaceDarkMuted : AppColors.grey100,
                borderRadius: BorderRadius.circular(10),
              ),
              child: TabBar(
                controller: _tabController,
                indicatorSize: TabBarIndicatorSize.tab,
                dividerColor: Colors.transparent,
                indicator: BoxDecoration(
                  color: primary,
                  borderRadius: BorderRadius.circular(8),
                ),
                labelColor: AppColors.surfaceLight,
                unselectedLabelColor: AppColorRoles.textMuted(isDark),
                labelStyle: const TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                ),
                isScrollable: false,
                labelPadding: EdgeInsets.zero,
                tabs: [
                  const Tab(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text('XP'),
                    ),
                  ),
                  Tab(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text('progress.tabLessons'.tr()),
                    ),
                  ),
                  Tab(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text('progress.tabActivity'.tr()),
                    ),
                  ),
                  Tab(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text('progress.tabContent'.tr()),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            SizedBox(
              height: 200,
              child: TabBarView(
                controller: _tabController,
                children: [
                  XpLineChart(weeklyProgress: weekly),
                  LessonsBarChart(weeklyProgress: weekly),
                  Padding(
                    padding: const EdgeInsets.only(top: 20),
                    child: WeekActivityHeatmap(weeklyProgress: weekly),
                  ),
                  const ContentActivityTab(),
                ],
              ),
            ),
          ],
        );
      },
    );
  }
}

class _MomentumStatPill extends StatelessWidget {
  const _MomentumStatPill({
    required this.icon,
    required this.label,
    required this.color,
    required this.backgroundColor,
  });

  final IconData icon;
  final String label;
  final Color color;
  final Color backgroundColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: backgroundColor,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: color),
          const SizedBox(width: 5),
          Flexible(
            child: Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: TextStyle(
                color: color,
                fontSize: 12,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
