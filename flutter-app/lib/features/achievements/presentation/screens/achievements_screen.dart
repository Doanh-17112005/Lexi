/// Achievements Screen - Display all achievements and user progress
library;

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:share_plus/share_plus.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/features/achievements/presentation/providers/achievement_provider.dart';
import 'package:lexilingo_app/features/achievements/presentation/widgets/achievement_widgets.dart';
import 'package:lexilingo_app/features/achievements/domain/entities/achievement_entity.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/achievements/presentation/widgets/achievement_unlock_overlay.dart';

class AchievementsScreen extends StatefulWidget {
  const AchievementsScreen({super.key});

  @override
  State<AchievementsScreen> createState() => _AchievementsScreenState();
}

class _AchievementsScreenState extends State<AchievementsScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadData();
    });
  }

  Future<void> _loadData() async {
    final provider = context.read<AchievementProvider>();
    await provider.loadAll();
    final newlyUnlocked = await provider.checkAchievements();
    if (newlyUnlocked.isNotEmpty && mounted) {
      await AchievementUnlockOverlay.show(
        context,
        achievements: newlyUnlocked,
        onDismiss: provider.clearRecentlyUnlocked,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final u = context.universe;

    return Scaffold(
      backgroundColor: u.isChristmasWinter ? Colors.transparent : null,
      appBar: AppBar(
        backgroundColor: u.isChristmasWinter ? u.headerGlassSurface : null,
        title: Text('achievements.title'.tr()),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadData,
            tooltip: 'achievements.refresh'.tr(),
          ),
        ],
      ),
      body: Consumer<AchievementProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading) {
            return LoadingScreen(
              message: 'achievements.loadingAchievements'.tr(),
            );
          }

          if (provider.error != null) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.error_outline, size: 64, color: Colors.red[300]),
                  const SizedBox(height: 16),
                  Text(provider.error!, textAlign: TextAlign.center),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: _loadData,
                    child: Text('common.retry'.tr()),
                  ),
                ],
              ),
            );
          }

          final categories = provider.achievementsByCategory;

          return RefreshIndicator(
            onRefresh: _loadData,
            child: LayoutBuilder(
              builder: (context, constraints) {
                final maxW = constraints.maxWidth;
                final gridCols = maxW >= 1024 ? 5 : (maxW >= 680 ? 4 : 3);
                final horizontalPad = maxW > 1080 ? (maxW - 1040) / 2 : 12.0;

                return CustomScrollView(
                  slivers: [
                    // Progress header
                    SliverPadding(
                      padding: EdgeInsets.symmetric(
                        horizontal: maxW > 1080 ? (maxW - 1040) / 2 : 0,
                      ),
                      sliver: SliverToBoxAdapter(
                        child: Column(
                          children: [
                            _buildProgressHeader(
                              context,
                              provider,
                              theme,
                              categories.length,
                            ),
                            if (u.isChristmasWinter)
                              Padding(
                                padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
                                child: FestiveAchievementBadge(
                                  title: Localizations.localeOf(context).languageCode == 'vi'
                                      ? 'Cột mốc Giáng Sinh cùng Lexi'
                                      : 'Winter Milestone Showcase',
                                  subtitle: Localizations.localeOf(context).languageCode == 'vi'
                                      ? 'Đã mở khóa ${provider.unlockedCount}/${provider.totalCount} huy hiệu'
                                      : '${provider.unlockedCount} of ${provider.totalCount} badges unlocked',
                                  tierLabel: '${provider.completionPercentage.toStringAsFixed(0)}%',
                                  isUnlocked: provider.unlockedCount > 0,
                                ),
                              ),
                          ],
                        ),
                      ),
                    ),

                    // Category sections (skip 'xp' — covered by Level Milestones)
                    for (final entry in categories.entries)
                      if (entry.key.toLowerCase() != 'xp')
                        ..._buildCategorySection(
                          context,
                          provider,
                          entry.key,
                          entry.value,
                          crossAxisCount: gridCols,
                          horizontalPadding: horizontalPad,
                        ),

                    // Bottom padding
                    const SliverPadding(padding: EdgeInsets.only(bottom: 24)),
                  ],
                );
              },
            ),
          );
        },
      ),
    );
  }

  Widget _buildProgressHeader(
    BuildContext context,
    AchievementProvider provider,
    ThemeData theme,
    int categoryCount,
  ) {
    final percentage = provider.completionPercentage;
    final unlocked = provider.unlockedCount;
    final total = provider.totalCount;
    final remaining = (total - unlocked).clamp(0, total);
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;

    final banner = LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.rewardsMomentum,
      badgeLabel: 'achievements.yourProgress'.tr(),
      badgeIcon: Icons.emoji_events_rounded,
      title: 'achievements.unlockedCount'.tr(
        namedArgs: {'unlocked': '$unlocked', 'total': '$total'},
      ),
      description: isVi
          ? 'Hoàn thành bài học, duy trì chuỗi ngày và chinh phục thử thách để mở khóa huy hiệu mới.'
          : 'Complete lessons, protect your streak, and clear challenges to unlock new milestone badges.',
      showDefaultCues: false,
      cues: [
        LexiIllustrationCue(
          label: '$unlocked/$total',
          icon: Icons.military_tech_rounded,
          tone: LexiCueTone.amber,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: '${percentage.toStringAsFixed(0)}%',
          icon: Icons.auto_awesome_rounded,
          tone: LexiCueTone.teal,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        _AchievementHeaderPill(
          icon: Icons.category_rounded,
          label: isVi ? '$categoryCount nhóm' : '$categoryCount categories',
          color: u.violetText,
          backgroundColor: u.violetContainer,
        ),
        _AchievementHeaderPill(
          icon: Icons.lock_open_rounded,
          label: isVi ? 'Còn $remaining huy hiệu' : '$remaining to unlock',
          color: u.tealText,
          backgroundColor: u.tealContainer,
        ),
      ],
      trailing: u.isChristmasWinter
          ? WinterProgressRing(
              progress: (percentage / 100).clamp(0.0, 1.0),
              size: 56,
              strokeWidth: 6,
              trackColor: u.warmGoldContainer,
              progressColor: u.warmGold,
              centerChild: Text(
                '${percentage.toStringAsFixed(0)}%',
                style: TextStyle(
                  color: u.textPrimary,
                  fontWeight: FontWeight.bold,
                  fontSize: 12,
                ),
              ),
            )
          : AnimatedProgressRing(
              progress: (percentage / 100).clamp(0.0, 1.0),
              size: 56,
              strokeWidth: 6,
              backgroundColor: u.amberContainer,
              progressColor: u.amber,
              child: Text(
                '${percentage.toStringAsFixed(0)}%',
                style: TextStyle(
                  color: u.textPrimary,
                  fontWeight: FontWeight.bold,
                  fontSize: 12,
                ),
              ),
            ),
    );

    if (!u.isChristmasWinter) {
      return Padding(padding: const EdgeInsets.all(16), child: banner);
    }

    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          WinterHeroCard(
            badgeLabel: isVi ? 'Thành tựu mùa đông' : 'Winter Milestones',
            title: isVi
                ? 'Săn huy hiệu Giáng Sinh cùng Lexi'
                : 'Unlock Festive Achievements',
            subtitle: isVi
                ? 'Duy trì chuỗi học mỗi ngày để thắp sáng bộ sưu tập huy hiệu mùa đông.'
                : 'Keep your study streak shining to unlock seasonal badges.',
            leading: const OtterMascotWidget(
              expression: OtterExpression.celebrating,
              santaCostume: true,
              size: 50,
            ),
            trailing: Image.asset(
              ChristmasWonderlandArtwork.christmasTreeAsset,
              height: 58,
              fit: BoxFit.contain,
              errorBuilder: (_, __, ___) => const SizedBox.shrink(),
            ),
            padding: const EdgeInsets.all(16),
          ),
          const SizedBox(height: 12),
          banner,
        ],
      ),
    );
  }

  List<Widget> _buildCategorySection(
    BuildContext context,
    AchievementProvider provider,
    String category,
    List<AchievementEntity> achievements, {
    int crossAxisCount = 3,
    double horizontalPadding = 12,
  }) {
    final theme = Theme.of(context);
    final categoryName = _getCategoryDisplayName(category);
    final categoryIcon = _getCategoryIcon(category);

    return [
      SliverPadding(
        padding: EdgeInsets.fromLTRB(
          horizontalPadding + 4,
          16,
          horizontalPadding + 4,
          8,
        ),
        sliver: SliverToBoxAdapter(
          child: Row(
            children: [
              Icon(categoryIcon, size: 24),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  categoryName,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Text(
                '${achievements.where((a) => provider.isUnlocked(a.id)).length}/${achievements.length}',
                style: theme.textTheme.bodyMedium?.copyWith(color: Colors.grey),
              ),
            ],
          ),
        ),
      ),
      SliverPadding(
        padding: EdgeInsets.symmetric(horizontal: horizontalPadding),
        sliver: SliverGrid(
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: crossAxisCount,
            childAspectRatio: 0.75,
            crossAxisSpacing: 8,
            mainAxisSpacing: 8,
          ),
          delegate: SliverChildBuilderDelegate((context, index) {
            final achievement = achievements[index];
            final isUnlocked = provider.isUnlocked(achievement.id);
            return AchievementCard(
              achievement: achievement,
              isUnlocked: isUnlocked,
              onTap: () =>
                  _showAchievementDetails(context, achievement, isUnlocked),
            );
          }, childCount: achievements.length),
        ),
      ),
    ];
  }

  String _getCategoryDisplayName(String category) {
    switch (category.toLowerCase()) {
      case 'lesson':
      case 'lessons':
        return 'achievements.categoryLessons'.tr();
      case 'streak':
        return 'achievements.categoryStreaks'.tr();
      case 'vocabulary':
        return 'achievements.categoryVocabulary'.tr();
      case 'quiz':
        return 'achievements.categoryQuiz'.tr();
      case 'course':
        return 'achievements.categoryCourse'.tr();
      case 'voice':
        return 'achievements.categoryVoice'.tr();
      case 'level':
        return 'achievements.categoryLevel'.tr();
      case 'special':
        return 'achievements.categorySpecial'.tr();
      case 'skill':
        return 'achievements.categorySkill'.tr();
      case 'social':
        return 'achievements.categorySocial'.tr();
      case 'milestone':
        return 'achievements.categoryMilestone'.tr();
      default:
        return category[0].toUpperCase() + category.substring(1);
    }
  }

  IconData _getCategoryIcon(String category) {
    switch (category.toLowerCase()) {
      case 'lesson':
      case 'lessons':
        return Icons.menu_book;
      case 'streak':
        return Icons.local_fire_department;
      case 'vocabulary':
        return Icons.translate;
      case 'quiz':
        return Icons.quiz;
      case 'course':
        return Icons.school;
      case 'voice':
        return Icons.mic;
      case 'level':
        return Icons.trending_up;
      case 'special':
        return Icons.auto_awesome;
      case 'skill':
        return Icons.psychology;
      case 'social':
        return Icons.people;
      case 'milestone':
        return Icons.flag;
      default:
        return Icons.emoji_events;
    }
  }

  void _showAchievementDetails(
    BuildContext context,
    AchievementEntity achievement,
    bool isUnlocked,
  ) {
    final theme = Theme.of(context);
    final Color rarityColor = Color(achievement.rarityColorValue);

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (context) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
            // Handle bar
            Container(
              width: 40,
              height: 4,
              margin: const EdgeInsets.only(bottom: 20),
              decoration: BoxDecoration(
                color: Colors.grey[300],
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            // Badge
            AchievementBadge(
              achievement: achievement,
              isUnlocked: isUnlocked,
              size: 100,
            ),
            const SizedBox(height: 16),
            // Name
            Text(
              achievement.name,
              style: theme.textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            // Rarity badge
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
              decoration: BoxDecoration(
                color: rarityColor.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                achievement.rarityDisplayName,
                style: TextStyle(
                  color: rarityColor,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
            const SizedBox(height: 12),
            // Description
            Text(
              achievement.description,
              style: theme.textTheme.bodyLarge?.copyWith(
                color: Colors.grey[600],
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 16),
            // Rewards
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                if (achievement.xpReward > 0)
                  _buildRewardBadge(
                    Icons.star,
                    '${achievement.xpReward} XP',
                    AppColors.warning,
                  ),
                if (achievement.xpReward > 0 && achievement.gemsReward > 0)
                  const SizedBox(width: 12),
                if (achievement.gemsReward > 0)
                  _buildRewardBadge(
                    Icons.diamond,
                    '${achievement.gemsReward} Gems',
                    Colors.cyan,
                  ),
              ],
            ),
            const SizedBox(height: 24),
            // Status
            if (!isUnlocked)
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.lock, size: 16, color: Colors.grey),
                  const SizedBox(width: 4),
                  Text(
                    'achievements.completeToUnlock'.tr(),
                    style: TextStyle(
                      color: Colors.grey[500],
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ],
              )
            else ...[
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.check_circle, size: 16, color: Colors.green[600]),
                  const SizedBox(width: 4),
                  Text(
                    'achievements.achievementUnlocked'.tr(),
                    style: TextStyle(
                      color: Colors.green[600],
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              FilledButton.icon(
                icon: const Icon(Icons.share_rounded, size: 18),
                label: Text('achievements.share'.tr()),
                onPressed: () => _shareAchievement(achievement),
              ),
            ],
            const SizedBox(height: 16),
          ],
        ),
        ),
      ),
    );
  }

  void _shareAchievement(AchievementEntity achievement) {
    final text =
        '🏆 I just unlocked "${achievement.name}" on LexiLingo!\n'
        '${achievement.description}\n\n'
        'Join me and start learning English today! 🌟\n'
        '#LexiLingo #LanguageLearning';
    Share.share(text);
  }

  Widget _buildRewardBadge(IconData icon, String text, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: color.withValues(alpha: 0.5)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: color),
          const SizedBox(width: 4),
          Text(
            text,
            style: TextStyle(fontWeight: FontWeight.bold, color: color),
          ),
        ],
      ),
    );
  }
}

class _AchievementHeaderPill extends StatelessWidget {
  const _AchievementHeaderPill({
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
