import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/gamification/presentation/widgets/active_boosts_bar.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/enrolled_courses_section.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/featured_courses_section.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/promo_banner_section.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/recommendations_section.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_page/today_plan_section.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_header.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_hero_card.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_illustrated_showcase.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_modules_dock.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/lexi_hub/lexi_hub_orbit_telemetry_card.dart';
import 'package:lexilingo_app/features/level/level.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/daily_challenges_widget.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/weekly_recap_banner.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/daily_review_card.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/word_of_day_card.dart';

T? _maybeWatch<T>(BuildContext context) {
  try {
    return context.watch<T>();
  } catch (_) {
    return null;
  }
}

/// Responsive "LexiLingo — Your English Universe" command-center dashboard.
///
/// Breakpoints:
/// - Desktop (>= 1040px): Two-column command center (7:4 Bento grid)
/// - Tablet (640..1039px): Balanced Bento pairs + full-width decks
/// - Mobile (< 640px): Focused vertical observatory flow
class LexiHubBody extends StatelessWidget {
  const LexiHubBody({super.key});

  String _companionStage(int level) {
    if (level >= 25) return 'home.universeCompanionStage4'.tr();
    if (level >= 12) return 'home.universeCompanionStage3'.tr();
    if (level >= 5) return 'home.universeCompanionStage2'.tr();
    return 'home.universeCompanionStage1'.tr();
  }

  Widget _buildCompanionCard(BuildContext context) {
    final home = context.watch<HomeProvider>();
    final levelProvider = _maybeWatch<LevelProvider>(context);
    final streakProvider = _maybeWatch<StreakProvider>(context);

    final level = levelProvider?.displayLevel ?? 1;
    final cefr = levelProvider?.proficiencyLevel ?? 'A1';
    final streakDays = streakProvider?.streak?.currentStreak ?? home.streakDays;
    final xp = (levelProvider?.levelStatus.totalXP ?? 0) > 0
        ? levelProvider!.levelStatus.totalXP
        : home.totalXP;

    return LexiCompanionPreviewCard(
      level: level,
      cefrLevel: cefr,
      streakDays: streakDays,
      totalXP: xp,
      stageTitle: _companionStage(level),
      statusLine: 'home.universeCompanionStatus'.tr(
        namedArgs: {'xp': '$xp', 'streak': '$streakDays'},
      ),
      ctaLabel: 'home.universeAskLexi'.tr(),
      onChatTap: () => Navigator.of(context).pushNamed('/lexi'),
    );
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final home = context.watch<HomeProvider>();

    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1220),
        child: LayoutBuilder(
          builder: (context, constraints) {
            final width = constraints.maxWidth;
            final isDesktop = width >= 1040;
            final isTablet = width >= 640 && width < 1040;

            final companionCard = _buildCompanionCard(context);

            final recommendedBlock = Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: NebulaSectionHeader(
                    title: 'home.recommendedForYou'.tr(),
                    icon: u.isChristmasWinter
                        ? Icons.ac_unit_rounded
                        : Icons.explore_rounded,
                    accentColor: u.teal,
                  ),
                ),
                const SizedBox(height: 8),
                const RecommendationsSection(),
              ],
            );

            final enrolledBlock = home.enrolledCourses.isEmpty
                ? const SizedBox.shrink()
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: NebulaSectionHeader(
                          title: 'home.continueLearningSection'.tr(),
                          icon: Icons.menu_book_rounded,
                          accentColor: u.isChristmasWinter
                              ? u.christmasRed
                              : u.teal,
                          actionLabel: 'common.seeAll'.tr(),
                          onActionTap: () =>
                              Navigator.of(context).pushNamed('/courses'),
                        ),
                      ),
                      const SizedBox(height: 8),
                      const EnrolledCoursesSection(),
                    ],
                  );

            final featuredBlock = Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: NebulaSectionHeader(
                    title: 'home.featuredCourses'.tr(),
                    icon: u.isChristmasWinter
                        ? Icons.park_rounded
                        : Icons.public_rounded,
                    accentColor: u.isChristmasWinter ? u.teal : u.violet,
                    actionLabel: 'common.seeAll'.tr(),
                    onActionTap: () =>
                        Navigator.of(context).pushNamed('/courses'),
                  ),
                ),
                const SizedBox(height: 8),
                const FeaturedCoursesSection(),
              ],
            );

            if (isDesktop) {
              return Padding(
                padding: const EdgeInsets.fromLTRB(8, 16, 8, 28),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Padding(
                      padding: EdgeInsets.symmetric(horizontal: 16),
                      child: LexiHubHeader(),
                    ),
                    const PromoBannerSection(),
                    const SizedBox(height: 18),
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(
                          flex: 7,
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              const Padding(
                                padding: EdgeInsets.symmetric(horizontal: 16),
                                child: LexiHubHeroCard(),
                              ),
                              const SizedBox(height: 6),
                              const TodayPlanSection(),
                              const Padding(
                                padding: EdgeInsets.only(top: 14),
                                child: ActiveBoostsBar(),
                              ),
                              const Padding(
                                padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                                child: LexiHubModulesDock(),
                              ),
                              const Padding(
                                padding: EdgeInsets.fromLTRB(16, 18, 16, 0),
                                child: DailyChallengesCard(),
                              ),
                              const Padding(
                                padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                                child: WeeklyRecapBanner(),
                              ),
                            ],
                          ),
                        ),
                        Expanded(
                          flex: 4,
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              const Padding(
                                padding: EdgeInsets.symmetric(horizontal: 16),
                                child: LexiHubOrbitTelemetryCard(),
                              ),
                              Padding(
                                padding: const EdgeInsets.fromLTRB(
                                  16,
                                  16,
                                  16,
                                  0,
                                ),
                                child: companionCard,
                              ),
                              const Padding(
                                padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                                child: DailyReviewCard(),
                              ),
                              const Padding(
                                padding: EdgeInsets.only(top: 16),
                                child: WordOfDayCard(),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 22, 16, 0),
                      child: LexiHubIllustratedShowcase(),
                    ),
                    if (home.enrolledCourses.isNotEmpty) ...[
                      const SizedBox(height: 22),
                      enrolledBlock,
                    ],
                    const SizedBox(height: 22),
                    recommendedBlock,
                    const SizedBox(height: 22),
                    featuredBlock,
                  ],
                ),
              );
            }

            if (isTablet) {
              return Padding(
                padding: const EdgeInsets.fromLTRB(4, 16, 4, 28),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Padding(
                      padding: EdgeInsets.symmetric(horizontal: 16),
                      child: LexiHubHeader(),
                    ),
                    const PromoBannerSection(),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                      child: LexiHubHeroCard(),
                    ),
                    Padding(
                      padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Expanded(child: LexiHubOrbitTelemetryCard()),
                          const SizedBox(width: 14),
                          Expanded(child: companionCard),
                        ],
                      ),
                    ),
                    const SizedBox(height: 6),
                    const TodayPlanSection(),
                    const Padding(
                      padding: EdgeInsets.only(top: 14),
                      child: ActiveBoostsBar(),
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                      child: LexiHubModulesDock(),
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 20, 16, 0),
                      child: LexiHubIllustratedShowcase(),
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                      child: DailyReviewCard(),
                    ),
                    const Padding(
                      padding: EdgeInsets.only(top: 14),
                      child: WordOfDayCard(),
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                      child: DailyChallengesCard(),
                    ),
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                      child: WeeklyRecapBanner(),
                    ),
                    if (home.enrolledCourses.isNotEmpty) ...[
                      const SizedBox(height: 18),
                      enrolledBlock,
                    ],
                    const SizedBox(height: 18),
                    recommendedBlock,
                    const SizedBox(height: 18),
                    featuredBlock,
                  ],
                ),
              );
            }

            // Mobile (< 640px)
            return Padding(
              padding: const EdgeInsets.only(top: 12, bottom: 28),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Padding(
                    padding: EdgeInsets.symmetric(horizontal: 16),
                    child: LexiHubHeader(),
                  ),
                  const PromoBannerSection(),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: LexiHubHeroCard(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: LexiHubOrbitTelemetryCard(),
                  ),
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: companionCard,
                  ),
                  const TodayPlanSection(),
                  const Padding(
                    padding: EdgeInsets.only(top: 12),
                    child: ActiveBoostsBar(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 16, 16, 0),
                    child: LexiHubModulesDock(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 18, 16, 0),
                    child: LexiHubIllustratedShowcase(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: DailyReviewCard(),
                  ),
                  const Padding(
                    padding: EdgeInsets.only(top: 12),
                    child: WordOfDayCard(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: DailyChallengesCard(),
                  ),
                  const Padding(
                    padding: EdgeInsets.fromLTRB(16, 14, 16, 0),
                    child: WeeklyRecapBanner(),
                  ),
                  if (home.enrolledCourses.isNotEmpty) ...[
                    const SizedBox(height: 16),
                    enrolledBlock,
                  ],
                  const SizedBox(height: 16),
                  recommendedBlock,
                  const SizedBox(height: 16),
                  featuredBlock,
                ],
              ),
            );
          },
        ),
      ),
    );
  }
}
