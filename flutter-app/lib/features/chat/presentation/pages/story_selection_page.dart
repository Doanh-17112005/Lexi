import 'package:easy_localization/easy_localization.dart';
import 'package:lexilingo_app/core/services/analytics_service.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import '../../domain/entities/story.dart';
import '../providers/story_provider.dart';
import '../utils/topic_icon_resolver.dart';
import 'topic_chat_page.dart';

/// Story Selection Page - Modern Redesign
class StorySelectionPage extends StatefulWidget {
  const StorySelectionPage({super.key});

  @override
  State<StorySelectionPage> createState() => _StorySelectionPageState();
}

class _StorySelectionPageState extends State<StorySelectionPage> {
  final TextEditingController _searchController = TextEditingController();
  String _searchQuery = '';
  DifficultyLevel? _selectedDifficulty;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final provider = context.read<StoryProvider>();
      provider.loadStories();
      provider.loadCategories();
    });
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final u = context.universe;
    final accent = u.isChristmasWinter ? u.teal : AppColorRoles.primary(isDark);

    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
      appBar: AppBar(
        toolbarHeight: 86,
        backgroundColor: u.isChristmasWinter
            ? u.surface
            : theme.scaffoldBackgroundColor,
        elevation: 0,
        automaticallyImplyLeading: false,
        titleSpacing: 16,
        title: Consumer<StoryProvider>(
          builder: (context, provider, _) {
            final total = provider.stories.length;
            return Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: accent,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    Icons.forum_rounded,
                    color: Theme.of(context).colorScheme.surface,
                    size: 22,
                  ),
                ),
                const SizedBox(width: 12),
                Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'storySelection.pageTitle'.tr(),
                      style: theme.textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: AppColorRoles.textPrimary(isDark),
                      ),
                    ),
                    Text(
                      'storySelection.topicsAvailableCount'.tr(
                        namedArgs: {'total': '$total'},
                      ),
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: isDark
                            ? AppColors.textMuted
                            : AppColors.textGrey,
                      ),
                    ),
                  ],
                ),
              ],
            );
          },
        ),
        actions: const [],
      ),
      body: Consumer<StoryProvider>(
        builder: (context, provider, child) {
          final filteredStories = provider.stories.where((s) {
            final matchesSearch =
                s.title.en.toLowerCase().contains(_searchQuery.toLowerCase()) ||
                s.category.toLowerCase().contains(_searchQuery.toLowerCase());
            final matchesDifficulty =
                _selectedDifficulty == null ||
                s.difficultyLevel == _selectedDifficulty;
            return matchesSearch && matchesDifficulty;
          }).toList();

          return Align(
            alignment: Alignment.topCenter,
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 900),
              child: Column(
                children: [
                  // Search Bar
                  Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: _buildSearchBar(theme, isDark),
                  ),

                  // Filter Chips
                  _buildFilterChips(theme, isDark),

                  // Content
                  Expanded(
                    child: provider.isLoading && provider.stories.isEmpty
                        ? const Center(child: LottieLoadingWidget.medium())
                        : _buildStoryList(
                            filteredStories,
                            provider.stories.length,
                            theme,
                            isDark,
                          ),
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildSearchBar(ThemeData theme, bool isDark) {
    final accent = AppColorRoles.primary(isDark);
    return Container(
      height: 56,
      decoration: BoxDecoration(
        color: isDark ? AppColors.surfaceDarkMuted : Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: AppColors.backgroundDark.withValues(
              alpha: isDark ? 0.35 : 0.10,
            ),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Center(
        child: TextField(
          controller: _searchController,
          onChanged: (val) => setState(() => _searchQuery = val),
          textAlignVertical: TextAlignVertical.center,
          style: TextStyle(color: AppColorRoles.textPrimary(isDark)),
          decoration: InputDecoration(
            hintText: 'storySelection.searchHint'.tr(),
            hintStyle: TextStyle(color: AppColorRoles.textMuted(isDark)),
            prefixIcon: Icon(
              Icons.search,
              color: isDark ? accent : theme.primaryColor,
            ),
            border: InputBorder.none,
          ),
        ),
      ),
    );
  }

  Widget _buildFilterChips(ThemeData theme, bool isDark) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Row(
        children: [
          _buildChip(
            'storySelection.filterAll'.tr(),
            _selectedDifficulty == null,
            () {
              setState(() => _selectedDifficulty = null);
            },
            theme,
            isDark,
          ),
          const SizedBox(width: 8),
          _buildChip(
            'storySelection.filterBeginner'.tr(),
            _selectedDifficulty == DifficultyLevel.A1 ||
                _selectedDifficulty == DifficultyLevel.A2,
            () {
              setState(() => _selectedDifficulty = DifficultyLevel.A1);
            },
            theme,
            isDark,
          ),
          const SizedBox(width: 8),
          _buildChip(
            'storySelection.filterIntermediate'.tr(),
            _selectedDifficulty == DifficultyLevel.B1 ||
                _selectedDifficulty == DifficultyLevel.B2,
            () {
              setState(() => _selectedDifficulty = DifficultyLevel.B1);
            },
            theme,
            isDark,
          ),
          const SizedBox(width: 8),
          _buildChip(
            'storySelection.filterAdvanced'.tr(),
            _selectedDifficulty == DifficultyLevel.C1 ||
                _selectedDifficulty == DifficultyLevel.C2,
            () {
              setState(() => _selectedDifficulty = DifficultyLevel.C1);
            },
            theme,
            isDark,
          ),
        ],
      ),
    );
  }

  Widget _buildChip(
    String label,
    bool isSelected,
    VoidCallback onTap,
    ThemeData theme,
    bool isDark,
  ) {
    final accent = AppColorRoles.primary(isDark);
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 10),
        decoration: BoxDecoration(
          color: isSelected
              ? accent
              : (isDark ? AppColors.surfaceDarkMuted : Colors.white),
          borderRadius: BorderRadius.circular(999),
          border: isSelected
              ? null
              : Border.all(
                  color: (isDark ? accent : theme.primaryColor).withValues(
                    alpha: 0.2,
                  ),
                ),
          boxShadow: isSelected
              ? [
                  BoxShadow(
                    color: (isDark ? accent : theme.primaryColor).withValues(
                      alpha: 0.3,
                    ),
                    blurRadius: 8,
                    offset: const Offset(0, 4),
                  ),
                ]
              : null,
        ),
        child: Text(
          label,
          style: TextStyle(
            color: isSelected
                ? AppColors.slate900
                : AppColorRoles.textSecondary(isDark),
            fontWeight: isSelected ? FontWeight.bold : FontWeight.w500,
            fontSize: 14,
          ),
        ),
      ),
    );
  }

  Widget _buildStoryList(
    List<StoryListItem> stories,
    int totalCount,
    ThemeData theme,
    bool isDark,
  ) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;
    final banner = LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.speaking,
      compact: true,
      badgeLabel: isVi ? 'Nhập vai & Hội thoại' : 'Story Roleplay',
      badgeIcon: Icons.record_voice_over_rounded,
      title: isVi
          ? 'Chọn chủ đề phiêu lưu cùng AI'
          : 'Pick a real-world story adventure',
      description: isVi
          ? 'Thực hành nghe – nói theo tình huống đời thực từ A1 đến C2 với phản hồi tự nhiên.'
          : 'Practice speaking and listening across everyday A1–C2 scenarios with guided AI feedback.',
      metricLabel: 'storySelection.topicsAvailableCount'.tr(
        namedArgs: {'total': '$totalCount'},
      ),
      metricIcon: Icons.forum_rounded,
      trailing: u.isChristmasWinter
          ? const OtterMascotWidget(
              expression: OtterExpression.happy,
              santaCostume: true,
              size: 44,
            )
          : null,
      cues: const [
        LexiIllustrationCue(
          label: 'Speaking',
          icon: Icons.mic_rounded,
          tone: LexiCueTone.coral,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: 'Listening',
          icon: Icons.headphones_rounded,
          tone: LexiCueTone.violet,
          alignment: Alignment.bottomRight,
        ),
      ],
    );

    if (stories.isEmpty) {
      return ListView(
        padding: const EdgeInsets.all(16),
        children: [
          banner,
          const SizedBox(height: 24),
          _buildEmptyState(isDark),
        ],
      );
    }

    return LayoutBuilder(
      builder: (context, constraints) {
        final isWide = constraints.maxWidth >= 660;
        return CustomScrollView(
          slivers: [
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
              sliver: SliverToBoxAdapter(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    banner,
                    const SizedBox(height: 18),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Expanded(
                          child: Text(
                            'storySelection.popularScenariosTitle'.tr(),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                              color: AppColorRoles.textPrimary(isDark),
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                        Text(
                          'storySelection.seeAllLink'.tr(),
                          style: TextStyle(
                            color: isDark
                                ? AppColorRoles.primary(isDark)
                                : theme.primaryColor,
                            fontWeight: FontWeight.bold,
                            fontSize: 14,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                  ],
                ),
              ),
            ),
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
              sliver: isWide
                  ? SliverGrid(
                      gridDelegate:
                          const SliverGridDelegateWithFixedCrossAxisCount(
                            crossAxisCount: 2,
                            crossAxisSpacing: 12,
                            mainAxisSpacing: 12,
                            mainAxisExtent: 98,
                          ),
                      delegate: SliverChildBuilderDelegate(
                        (context, index) => _TopicListItem(
                          story: stories[index],
                          onTap: () => _handleTopicSelection(stories[index]),
                          theme: theme,
                          isDark: isDark,
                          bottomMargin: 0,
                        ),
                        childCount: stories.length,
                      ),
                    )
                  : SliverList(
                      delegate: SliverChildBuilderDelegate(
                        (context, index) => _TopicListItem(
                          story: stories[index],
                          onTap: () => _handleTopicSelection(stories[index]),
                          theme: theme,
                          isDark: isDark,
                        ),
                        childCount: stories.length,
                      ),
                    ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildEmptyState(bool isDark) {
    if (context.universe.isChristmasWinter) {
      return WinterEmptyState(
        title: 'storySelection.noTopicsFound'.tr(),
        mascotExpression: OtterExpression.encouraging,
        santaCostume: true,
      );
    }
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            Icons.search_off,
            size: 64,
            color: isDark ? Colors.grey[700] : Colors.grey[300],
          ),
          const SizedBox(height: 16),
          Text(
            'storySelection.noTopicsFound'.tr(),
            style: TextStyle(
              fontWeight: FontWeight.bold,
              color: AppColorRoles.textSecondary(isDark),
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _handleTopicSelection(StoryListItem story) async {
    trackContentInteraction(
      itemType: 'topic',
      itemId: story.storyId,
      action: 'open',
      topic: story.category,
      source: 'story_selection',
    );
    await Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => TopicChatPage(story: story)),
    );
  }
}

class _TopicListItem extends StatelessWidget {
  final StoryListItem story;
  final VoidCallback onTap;
  final ThemeData theme;
  final bool isDark;
  final bool isWarming;
  final double bottomMargin;

  const _TopicListItem({
    required this.story,
    required this.onTap,
    required this.theme,
    required this.isDark,
    // ignore: unused_element_parameter
    this.isWarming = false,
    this.bottomMargin = 12,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: bottomMargin),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: isDark ? AppColors.surfaceDarkMuted : Colors.white,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color:
                  (isDark ? AppColorRoles.primary(isDark) : theme.primaryColor)
                      .withValues(alpha: isDark ? 0.20 : 0.05),
            ),
            boxShadow: [
              BoxShadow(
                color: AppColors.backgroundDark.withValues(
                  alpha: isDark ? 0.25 : 0.08,
                ),
                blurRadius: 10,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: Row(
            children: [
              // Icon
              Container(
                width: 56,
                height: 56,
                decoration: BoxDecoration(
                  color:
                      (isDark
                              ? AppColorRoles.primary(isDark)
                              : theme.primaryColor)
                          .withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(
                  TopicIconResolver.forStory(story),
                  color: isDark
                      ? AppColorRoles.primary(isDark)
                      : theme.primaryColor,
                  size: 28,
                ),
              ),
              const SizedBox(width: 16),
              // Info
              Expanded(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      story.title.en,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        fontSize: 16,
                        color: AppColorRoles.textPrimary(isDark),
                      ),
                    ),
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        CefrBadge(level: story.difficultyLevel.shortName),
                        const SizedBox(width: 8),
                        Icon(
                          Icons.timer_outlined,
                          size: 14,
                          color: AppColorRoles.textMuted(isDark),
                        ),
                        const SizedBox(width: 4),
                        Flexible(
                          child: Text(
                            'course.durationMin'.tr(
                              namedArgs: {'count': '${story.estimatedMinutes}'},
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: TextStyle(
                              fontSize: 12,
                              color: AppColorRoles.textMuted(isDark),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              if (isWarming)
                const SizedBox(
                  width: 20,
                  height: 20,
                  child: LottieLoadingWidget.tiny(),
                )
              else
                Icon(
                  Icons.chevron_right,
                  color: isDark
                      ? AppColorRoles.primary(isDark)
                      : theme.primaryColor,
                  size: 24,
                ),
            ],
          ),
        ),
      ),
    );
  }
}
