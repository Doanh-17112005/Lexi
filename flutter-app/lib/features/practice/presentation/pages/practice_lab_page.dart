import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/services/entitlement_service.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/premium_gate.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/practice/presentation/pages/six_skill_studio_screen.dart';
import 'package:lexilingo_app/features/practice/presentation/widgets/practice_lab_models.dart';
import 'package:lexilingo_app/features/practice/presentation/widgets/practice_lab_navigation.dart';
import 'package:provider/provider.dart';

import '../../../ielts/presentation/pages/ielts_tests_page.dart';

class PracticeLabPage extends StatefulWidget {
  const PracticeLabPage({super.key});

  @override
  State<PracticeLabPage> createState() => _PracticeLabPageState();
}

class _PracticeLabPageState extends State<PracticeLabPage> {
  // Drives which cards may be recommended. Assume no entitlement until the
  // check answers, so a free learner is never shown a locked card as their
  // top suggestion while it resolves.
  bool _hasPremium = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ProficiencyProvider>().loadProfile();
    });
    _loadPremiumStatus();
  }

  Future<void> _loadPremiumStatus() async {
    try {
      final isPremium = sl.isRegistered<EntitlementService>()
          ? await sl<EntitlementService>().fetchCached()
          : false;
      if (!mounted || isPremium == _hasPremium) return;
      setState(() => _hasPremium = isPremium);
    } catch (_) {
      // Entitlement unknown — leave it locked rather than promoting a card
      // the learner may not be able to open.
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Scaffold(
      backgroundColor: u.scaffoldBackground,
      appBar: AppBar(title: Text('practiceLab.title'.tr())),
      body: SafeArea(
        child: Consumer<ProficiencyProvider>(
          builder: (context, proficiency, _) {
            final items = buildPracticeLabItems(
              weakestSkills: proficiency.weakestSkills,
            );
            final recommended = recommendedPracticeItems(
              items: items,
              hasPremium: _hasPremium,
            );
            final hasRecommendations = items.any((item) => item.recommended);

            return Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 1180),
                child: RefreshIndicator(
                  onRefresh: proficiency.loadProfile,
                  child: ListView(
                    physics: const AlwaysScrollableScrollPhysics(),
                    padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
                    children: [
                      _PracticeLabHero(
                        levelCode: proficiency.levelCode,
                        recommendedCount: hasRecommendations
                            ? recommended.length
                            : 0,
                        isLoading: proficiency.isLoading,
                      ),
                      const SizedBox(height: 16),
                      const _IeltsEntryCard(),
                      const SizedBox(height: 14),
                      _SixSkillStudioCard(levelCode: proficiency.levelCode),
                      const SizedBox(height: 20),
                      _SectionHeader(
                        title: 'practiceLab.recommendedTitle'.tr(),
                        subtitle: hasRecommendations
                            ? 'practiceLab.recommendedSubtitle'.tr()
                            : 'practiceLab.fallbackSubtitle'.tr(),
                      ),
                      const SizedBox(height: 12),
                      _ResponsiveSkillGrid(
                        items: recommended,
                        desktopCols: 2,
                        tabletCols: 2,
                        compact: true,
                        onTapItem: (item) => openPracticeLabItem(context, item),
                      ),
                      const SizedBox(height: 24),
                      _SectionHeader(
                        title: 'practiceLab.allSkillsTitle'.tr(),
                        subtitle: 'practiceLab.allSkillsSubtitle'.tr(),
                      ),
                      const SizedBox(height: 12),
                      _ResponsiveSkillGrid(
                        items: items,
                        desktopCols: 3,
                        tabletCols: 2,
                        compact: false,
                        onTapItem: (item) => openPracticeLabItem(context, item),
                      ),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}

class _ResponsiveSkillGrid extends StatelessWidget {
  const _ResponsiveSkillGrid({
    required this.items,
    required this.desktopCols,
    required this.tabletCols,
    required this.compact,
    required this.onTapItem,
  });

  final List<PracticeLabItem> items;
  final int desktopCols;
  final int tabletCols;
  final bool compact;
  final ValueChanged<PracticeLabItem> onTapItem;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) return const SizedBox.shrink();

    return LayoutBuilder(
      builder: (context, constraints) {
        final width = constraints.maxWidth;
        final cols = width >= 1040
            ? desktopCols
            : width >= 640
            ? tabletCols
            : 1;
        const gap = 14.0;

        if (cols == 1) {
          return Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              for (int i = 0; i < items.length; i++) ...[
                if (i > 0) const SizedBox(height: gap),
                _PracticeLabCardGate(
                  item: items[i],
                  compact: compact,
                  onTap: () => onTapItem(items[i]),
                ),
              ],
            ],
          );
        }

        final rows = <List<PracticeLabItem>>[];
        for (int i = 0; i < items.length; i += cols) {
          rows.add(
            items.sublist(
              i,
              (i + cols) > items.length ? items.length : i + cols,
            ),
          );
        }

        return Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (int r = 0; r < rows.length; r++) ...[
              if (r > 0) const SizedBox(height: gap),
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  for (int c = 0; c < cols; c++) ...[
                    if (c > 0) const SizedBox(width: gap),
                    Expanded(
                      child: c < rows[r].length
                          ? _PracticeLabCardGate(
                              item: rows[r][c],
                              compact: compact,
                              onTap: () => onTapItem(rows[r][c]),
                            )
                          : const SizedBox.shrink(),
                    ),
                  ],
                ],
              ),
            ],
          ],
        );
      },
    );
  }
}

class _PracticeLabCardGate extends StatelessWidget {
  const _PracticeLabCardGate({
    required this.item,
    required this.onTap,
    this.compact = false,
  });

  final PracticeLabItem item;
  final VoidCallback onTap;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    final card = _PracticeLabSkillCard(
      item: item,
      compact: compact,
      onTap: onTap,
    );

    if (!item.premiumOnly) return card;

    return PremiumGate(
      lockedChild: _LockedPracticeLabCard(item: item, compact: compact),
      child: card,
    );
  }
}

class _PracticeLabHero extends StatelessWidget {
  const _PracticeLabHero({
    required this.levelCode,
    required this.recommendedCount,
    required this.isLoading,
  });

  final String levelCode;
  final int recommendedCount;
  final bool isLoading;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.placementOrbit,
      badgeLabel: 'practiceLab.title'.tr(),
      badgeIcon: Icons.science_rounded,
      title: 'practiceLab.heroTitle'.tr(),
      description: 'practiceLab.heroSubtitle'.tr(),
      trailing: u.isChristmasWinter
          ? const OtterMascotWidget(
              expression: OtterExpression.encouraging,
              santaCostume: true,
              size: 46,
            )
          : null,
      cues: [
        LexiIllustrationCue(
          label: 'CEFR $levelCode',
          icon: Icons.verified_outlined,
          tone: LexiCueTone.violet,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: isVi ? '6 kỹ năng' : '6 skills',
          icon: Icons.track_changes_rounded,
          tone: LexiCueTone.teal,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        _HeroMetricChip(
          icon: Icons.school_rounded,
          label: 'practiceLab.currentLevel'.tr(),
          value: levelCode,
          accentColor: u.violetText,
        ),
        _HeroMetricChip(
          icon: Icons.auto_awesome_rounded,
          label: 'practiceLab.recommended'.tr(),
          value: isLoading ? '...' : '$recommendedCount',
          accentColor: u.tealText,
        ),
      ],
    );
  }
}

class _HeroMetricChip extends StatelessWidget {
  const _HeroMetricChip({
    required this.icon,
    required this.label,
    required this.value,
    required this.accentColor,
  });

  final IconData icon;
  final String label;
  final String value;
  final Color accentColor;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: u.borderSubtle),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 15, color: accentColor),
          const SizedBox(width: 7),
          Flexible(
            child: Text(
              '$label: $value',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: u.textPrimary,
                fontWeight: FontWeight.w800,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  const _SectionHeader({required this.title, required this.subtitle});

  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
            color: u.textPrimary,
            fontWeight: FontWeight.w900,
          ),
        ),
        const SizedBox(height: 3),
        Text(
          subtitle,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
            color: u.textSecondary,
            height: 1.35,
          ),
        ),
      ],
    );
  }
}

LexiIllustrationSceneType _sceneForPracticeItem(PracticeLabItem item) {
  switch (item.destination) {
    case PracticeLabDestination.vocabularyReview:
      return LexiIllustrationSceneType.flashcardsReview;
    case PracticeLabDestination.voicePractice:
      return LexiIllustrationSceneType.speaking;
    case PracticeLabDestination.podcast:
      return LexiIllustrationSceneType.listening;
    case PracticeLabDestination.news:
      return LexiIllustrationSceneType.booksLibrary;
    case PracticeLabDestination.games:
      return LexiIllustrationSceneType.grammarCefr;
    case PracticeLabDestination.mistakeNotebook:
      return LexiIllustrationSceneType.dailyPlanReview;
    case PracticeLabDestination.lexi:
      return LexiIllustrationSceneType.writingPractice;
  }
}

class _PracticeLabSkillCard extends StatelessWidget {
  const _PracticeLabSkillCard({
    required this.item,
    required this.onTap,
    this.compact = false,
  });

  final PracticeLabItem item;
  final VoidCallback onTap;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    return LexiIllustratedCard(
      scene: _sceneForPracticeItem(item),
      badgeLabel: item.recommended ? 'practiceLab.focus'.tr() : null,
      badgeIcon: item.recommended ? Icons.auto_awesome_rounded : null,
      title: item.titleKey.tr(),
      description: item.subtitleKey.tr(),
      metricLabel: item.estimateKey.tr(),
      metricIcon: Icons.schedule_rounded,
      ctaLabel: item.actionKey.tr(),
      compact: compact,
      titleMaxLines: 1,
      descriptionMaxLines: 2,
      onTap: onTap,
    );
  }
}

class _LockedPracticeLabCard extends StatelessWidget {
  const _LockedPracticeLabCard({required this.item, required this.compact});

  final PracticeLabItem item;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    return LexiIllustratedCard(
      scene: _sceneForPracticeItem(item),
      badgeLabel: 'practiceLab.premiumOnly'.tr(),
      badgeIcon: Icons.workspace_premium_rounded,
      title: item.titleKey.tr(),
      description: 'practiceLab.premiumLockedSubtitle'.tr(),
      metricLabel: 'practiceLab.unlockPremium'.tr(),
      metricIcon: Icons.lock_open_rounded,
      ctaLabel: null,
      accentColor: AppColors.goldDark,
      compact: compact,
      titleMaxLines: 1,
      descriptionMaxLines: 2,
    );
  }
}

/// Entry point to the IELTS mock tests.
///
/// Deliberately a card of its own rather than a `PracticeLabItem`: a mock test
/// is a one-to-three-hour sitting covering all four skills, so it does not
/// belong in a list of per-skill drills the recommender ranks.
class _IeltsEntryCard extends StatelessWidget {
  const _IeltsEntryCard();

  @override
  Widget build(BuildContext context) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;

    return LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.writingPractice,
      illustrationOnLeading: true,
      compact: true,
      badgeLabel: 'IELTS',
      badgeIcon: Icons.school_outlined,
      title: 'IELTS mock tests',
      description:
          'Full four-skill papers, scored in bands with AI feedback on Writing and Speaking.',
      ctaLabel: isVi ? 'Làm đề thi' : 'Open tests',
      trailing: u.isChristmasWinter
          ? const OtterMascotWidget(
              expression: OtterExpression.thinking,
              santaCostume: true,
              size: 40,
            )
          : null,
      cues: const [
        LexiIllustrationCue(
          label: 'Band 4.0–9.0',
          icon: Icons.analytics_outlined,
          tone: LexiCueTone.teal,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: '4 Skills',
          icon: Icons.school_outlined,
          tone: LexiCueTone.violet,
          alignment: Alignment.bottomRight,
        ),
      ],
      onTap: () => Navigator.of(
        context,
      ).push(MaterialPageRoute(builder: (_) => const IeltsTestsPage())),
    );
  }
}

class _SixSkillStudioCard extends StatelessWidget {
  const _SixSkillStudioCard({required this.levelCode});

  final String levelCode;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return Material(
      color: Colors.transparent,
      child: InkWell(
        key: const Key('practice-six-skill-studio-card'),
        borderRadius: BorderRadius.circular(20),
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute(
            builder: (_) => SixSkillStudioScreen(initialCefr: levelCode),
          ),
        ),
        child: Container(
          padding: const EdgeInsets.all(18),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: u.isChristmasWinter
                  ? [
                      u.midnightBlue.withValues(alpha: 0.14),
                      u.pineGreen.withValues(alpha: 0.12),
                    ]
                  : [
                      AppColors.primary.withValues(alpha: 0.12),
                      AppColors.accentMint.withValues(alpha: 0.10),
                    ],
            ),
            borderRadius: BorderRadius.circular(20),
            border: Border.all(
              color: u.isChristmasWinter
                  ? u.frostBorder
                  : AppColors.primary.withValues(alpha: 0.25),
            ),
          ),
          child: Row(
            children: [
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: AppColors.primary.withValues(alpha: 0.14),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(
                  Icons.hub_rounded,
                  color: AppColors.primary,
                  size: 26,
                ),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'CEFR Six-Skill Studio (A1–C2)',
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      isVi
                          ? 'Vocabulary · Grammar · Listening · Reading · Writing · 12-Mode Speaking đồng bộ thích ứng.'
                          : 'Adaptive Vocabulary, Grammar, Listening, Reading, Writing & 12-Mode Speaking.',
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: u.textSecondary,
                        height: 1.35,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 10),
              FilledButton(
                onPressed: () => Navigator.of(context).push(
                  MaterialPageRoute(
                    builder: (_) =>
                        SixSkillStudioScreen(initialCefr: levelCode),
                  ),
                ),
                child: Text(isVi ? 'Mở Studio' : 'Open'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
