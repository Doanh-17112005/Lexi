import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:provider/provider.dart';
import 'package:shimmer/shimmer.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/xp_progress_bar.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/streak_indicator.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_card.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/daily_challenge_card.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/daily_challenge_mapper.dart';
import 'package:lexilingo_app/features/progress/domain/entities/daily_challenge_entity.dart'
    as progress;
import 'package:lexilingo_app/features/progress/presentation/providers/daily_challenges_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/fill_blank_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/grammar_quiz_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/hangman_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/matching_game_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/played_vocabulary_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/spelling_bee_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/word_scramble_screen.dart';

/// Main games hub screen — entry point for all English games.
///
/// Displays XP progress, streak, daily XP cap, level selector, game grid,
/// played vocabulary history entrypoint, and a leaderboard preview.
class GamesHubScreen extends StatefulWidget {
  const GamesHubScreen({super.key});

  /// Shared launcher used by `PlayedVocabularyScreen`, `GameResultScreen`,
  /// and continuous rounds.
  static Widget buildGameScreen(
    GameType gameType, {
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    String? level,
    String? topic,
    String? variant,
    String? difficulty,
  }) {
    GameResultScreen.registeredScreenBuilder ??= GamesHubScreen.buildGameScreen;
    GameResultScreen.registeredPlayedVocabularyOpener ??= openPlayedVocabulary;
    return switch (gameType) {
      GameType.wordScramble => WordScrambleScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        difficulty: difficulty,
      ),
      GameType.matching => MatchingGameScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        variant: variant,
        difficulty: difficulty,
      ),
      GameType.spellingBee => SpellingBeeScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        difficulty: difficulty,
      ),
      GameType.hangman => HangmanScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        difficulty: difficulty,
      ),
      GameType.fillBlank => FillBlankScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        difficulty: difficulty,
      ),
      GameType.grammarQuiz => GrammarQuizScreen(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        level: level,
        topic: topic,
        difficulty: difficulty,
      ),
    };
  }

  /// Opens [PlayedVocabularyScreen] with direct re-launch into any game mode.
  static void openPlayedVocabulary(BuildContext context) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => PlayedVocabularyScreen(
          onLaunchGame: (
            ctx,
            gameType,
            wordIds, {
            mode = 'replay',
            level,
            topic,
          }) {
            final screen = GamesHubScreen.buildGameScreen(
              gameType,
              mode: mode,
              wordIds: wordIds,
              level: level,
              topic: topic,
            );
            Navigator.of(ctx).push(MaterialPageRoute(builder: (_) => screen));
          },
        ),
      ),
    );
  }

  @override
  State<GamesHubScreen> createState() => _GamesHubScreenState();
}

class _GamesHubScreenState extends State<GamesHubScreen>
    with TickerProviderStateMixin {
  static const _levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];

  // Podium animation (skill: ui-ux-pro-max → staggered rise)
  late AnimationController _podiumController;
  late Animation<double> _anim2nd;
  late Animation<double> _anim1st;
  late Animation<double> _anim3rd;

  @override
  void initState() {
    super.initState();
    GameResultScreen.registeredScreenBuilder ??= GamesHubScreen.buildGameScreen;
    GameResultScreen.registeredPlayedVocabularyOpener ??=
        GamesHubScreen.openPlayedVocabulary;
    _podiumController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 900),
    );
    _anim2nd = CurvedAnimation(
      parent: _podiumController,
      curve: const Interval(0.0, 0.85, curve: Curves.easeOutBack),
    );
    _anim1st = CurvedAnimation(
      parent: _podiumController,
      curve: const Interval(0.15, 1.0, curve: Curves.easeOutBack),
    );
    _anim3rd = CurvedAnimation(
      parent: _podiumController,
      curve: const Interval(0.05, 0.90, curve: Curves.easeOutBack),
    );
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final p = context.read<GamesProvider>();
      p.loadXPProfile();
      p.loadLeaderboard();
      context.read<DailyChallengesProvider>().loadChallenges();
      Future.delayed(const Duration(milliseconds: 600), () {
        if (mounted) _podiumController.forward();
      });
    });
  }

  @override
  void dispose() {
    _podiumController.dispose();
    super.dispose();
  }

  void _navigateToGame(BuildContext context, GameType gameType) {
    final provider = context.read<GamesProvider>();
    final screen = GamesHubScreen.buildGameScreen(
      gameType,
      level: provider.selectedLevel,
      topic: provider.selectedTopic,
      difficulty: provider.selectedDifficulty,
    );
    Navigator.push(context, MaterialPageRoute(builder: (_) => screen));
  }

  void _openPlayedVocabulary(BuildContext context) {
    GamesHubScreen.openPlayedVocabulary(context);
  }

  @override
  Widget build(BuildContext context) {
    GameResultScreen.registeredScreenBuilder ??= GamesHubScreen.buildGameScreen;
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final titleColor = isWinter
        ? u.textPrimary
        : (isDark ? AppColors.textInverted : AppColors.textDark);
    return Scaffold(
      backgroundColor: isWinter
          ? Colors.transparent
          : Theme.of(context).colorScheme.surfaceContainer,
      body: ChristmasGameArenaWrapper(
        child: Consumer2<GamesProvider, DailyChallengesProvider>(
          builder: (context, provider, challengesProvider, _) {
            return Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 1180),
                child: CustomScrollView(
                  slivers: [
                    _buildAppBar(provider, titleColor, u),
                    SliverToBoxAdapter(
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const SizedBox(height: 16),
                            if (isWinter) ...[
                              _buildWinterHeroBanner(context, provider),
                              const SizedBox(height: 14),
                            ],
                            _buildIllustratedShowcase(
                              context,
                              provider,
                              challengesProvider,
                            ),
                            const SizedBox(height: 14),
                            _buildPlayedVocabularyEntryCard(context),
                            const SizedBox(height: 16),
                            _buildXpHeader(provider),
                            const SizedBox(height: 16),
                            _buildDailyChallenge(context, challengesProvider),
                            const SizedBox(height: 20),
                            _buildLevelPicker(provider),
                            const SizedBox(height: 20),
                            _buildSectionTitle(
                              'gamesHub.gamesSectionTitle'.tr(),
                              titleColor,
                            ),
                            const SizedBox(height: 12),
                            _buildGameGrid(context, provider),
                            const SizedBox(height: 24),
                            _buildSectionTitle(
                              'gamesHub.leaderboardSectionTitle'.tr(),
                              titleColor,
                            ),
                            const SizedBox(height: 12),
                            _buildLeaderboard(provider),
                            const SizedBox(height: 32),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  String _grammarDifficultyLabel(String difficulty, bool isVi) {
    switch (difficulty) {
      case 'easy':
        return isVi ? 'Dễ' : 'Easy';
      case 'hard':
        return isVi ? 'Khó' : 'Hard';
      default:
        return isVi ? 'Trung bình' : 'Medium';
    }
  }

  Widget _buildIllustratedShowcase(
    BuildContext context,
    GamesProvider provider,
    DailyChallengesProvider challengesProvider,
  ) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final selectedChallenge = _selectDailyChallenge(challengesProvider);
    final difficultyLabel = _grammarDifficultyLabel(
      provider.selectedGrammarDifficulty,
      isVi,
    );
    final challengeDescription = selectedChallenge != null
        ? toGameDailyChallenge(selectedChallenge).description
        : (isVi
            ? 'Chinh phục 6 mini-game từ vựng, chính tả và ngữ pháp để tích lũy XP.'
            : 'Play 6 vocabulary, spelling, matching, and grammar challenges to earn XP.');
    final arenaMetric = challengesProvider.totalChallenges > 0
        ? '${challengesProvider.completedCount}/${challengesProvider.totalChallenges} ${isVi ? 'hoàn thành' : 'done'}'
        : '${GameType.values.length} ${isVi ? 'trò chơi' : 'games'}';

    final grammarCard = LexiIllustratedCard(
      scene: LexiIllustrationSceneType.grammarCefr,
      badgeLabel: 'CEFR ${provider.selectedLevel}',
      badgeIcon: Icons.school_rounded,
      title: isVi
          ? 'Ngữ pháp theo CEFR & Thử thách'
          : 'Grammar by CEFR & Challenge',
      description: isVi
          ? 'Luyện cấu trúc câu theo trình độ ${provider.selectedLevel} với 3 mức độ ($difficultyLabel).'
          : 'Practice grammar structures tuned to ${provider.selectedLevel} across 3 challenge tiers.',
      metricLabel: difficultyLabel,
      metricIcon: Icons.tune_rounded,
      ctaLabel: isVi ? 'Làm quiz' : 'Start quiz',
      compact: true,
      titleMaxLines: 1,
      descriptionMaxLines: 2,
      cues: [
        LexiIllustrationCue(
          label: provider.selectedLevel,
          icon: Icons.stairs_rounded,
          tone: LexiCueTone.teal,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: difficultyLabel,
          icon: Icons.auto_awesome_rounded,
          tone: LexiCueTone.violet,
          alignment: Alignment.topRight,
        ),
      ],
      onTap: () => _navigateToGame(context, GameType.grammarQuiz),
    );

    final arenaCard = LexiIllustratedCard(
      scene: LexiIllustrationSceneType.gamesPractice,
      badgeLabel: isVi ? 'Đấu trường trò chơi' : 'Games Arena',
      badgeIcon: Icons.sports_esports_rounded,
      title: isVi
          ? '6 Mini-game & Thử thách ngày'
          : '6 Mini-Games & Daily Challenge',
      description: challengeDescription,
      metricLabel: arenaMetric,
      metricIcon: challengesProvider.totalChallenges > 0
          ? Icons.flag_rounded
          : Icons.extension_rounded,
      ctaLabel: selectedChallenge?.isCompleted == true
          ? (isVi ? 'Nhận thưởng' : 'Claim reward')
          : (isVi ? 'Chơi ngay' : 'Play now'),
      compact: true,
      titleMaxLines: 1,
      descriptionMaxLines: 2,
      cues: [
        LexiIllustrationCue(
          label: '${GameType.values.length} ${isVi ? 'game' : 'games'}',
          icon: Icons.grid_view_rounded,
          tone: LexiCueTone.coral,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: provider.streakDays > 0
              ? '${provider.streakDays}d ${isVi ? 'chuỗi' : 'streak'}'
              : provider.selectedLevel,
          icon: Icons.local_fire_department_rounded,
          tone: LexiCueTone.amber,
          alignment: Alignment.bottomRight,
        ),
      ],
      onTap: () {
        if (selectedChallenge != null) {
          _handleDailyChallengeTap(selectedChallenge, challengesProvider);
          return;
        }
        _navigateToGame(context, GameType.wordScramble);
      },
    );

    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth >= 640) {
          return Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(child: grammarCard),
              const SizedBox(width: 14),
              Expanded(child: arenaCard),
            ],
          );
        }

        return Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            grammarCard,
            const SizedBox(height: 14),
            arenaCard,
          ],
        );
      },
    );
  }

  Widget _buildPlayedVocabularyEntryCard(BuildContext context) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    return LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.flashcardsReview,
      badgeLabel: isVi ? 'Kho từ đã gặp' : 'Encounter History',
      badgeIcon: Icons.history_edu_rounded,
      title: isVi ? 'Từ vựng đã từng chơi' : 'My Played Vocabulary',
      description: isVi
          ? 'Xem lại tất cả từ đã gặp trong các mini-game, lọc từ hay sai và chơi lại bộ từ đã chọn.'
          : 'Review every word encountered in games, filter missed words, and replay custom word sets.',
      metricLabel: isVi ? 'Ôn tập & Lọc thông minh' : 'Smart Review',
      metricIcon: Icons.filter_list_rounded,
      ctaLabel: isVi ? 'Mở kho từ' : 'Open list',
      compact: true,
      onTap: () => _openPlayedVocabulary(context),
    );
  }

  Widget _buildWinterHeroBanner(BuildContext context, GamesProvider provider) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;
    final dailyXp = provider.dailyXpToday;
    final dailyCap = dailyXp + provider.dailyCapRemaining;
    final progress = dailyCap > 0 ? (dailyXp / dailyCap).clamp(0.0, 1.0) : 0.0;
    return WinterHeroCard(
      badgeLabel: isVi ? 'Mùa Đông Giáng Sinh' : 'Christmas Winter Arena',
      title: isVi
          ? 'Thử thách lễ hội cùng Lexi'
          : 'Winter Games with Lexi',
      subtitle: isVi
          ? 'Luyện tập 6 mini-game và giữ vững chuỗi ngày học mùa đông.'
          : 'Play 6 festive vocabulary & grammar challenges to grow your streak.',
      leading: const OtterMascotWidget(
        expression: OtterExpression.happy,
        santaCostume: true,
        size: 56,
      ),
      trailing: WinterProgressRing(
        progress: progress,
        size: 58,
        strokeWidth: 5.5,
        progressColor: u.warmGold,
        trackColor: Colors.white.withValues(alpha: 0.16),
        centerChild: Text(
          '${(progress * 100).round()}%',
          style: TextStyle(
            color: u.heroTextPrimary,
            fontSize: 11.5,
            fontWeight: FontWeight.w800,
          ),
        ),
      ),
    );
  }

  SliverAppBar _buildAppBar(
    GamesProvider provider,
    Color titleColor,
    UniverseTokens u,
  ) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final isWinter = u.isChristmasWinter;
    return SliverAppBar(
      floating: true,
      backgroundColor: isWinter
          ? u.headerGlassSurface
          : Theme.of(context).colorScheme.surface,
      elevation: 0,
      title: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (isWinter) ...[
            Icon(Icons.park_rounded, size: 18, color: u.pineGreenText),
            const SizedBox(width: 8),
          ],
          Flexible(
            child: Text(
              'gamesHub.title'.tr(),
              overflow: TextOverflow.ellipsis,
              style: TextStyle(
                color: titleColor,
                fontWeight: FontWeight.bold,
                fontSize: 20,
              ),
            ),
          ),
        ],
      ),
      actions: [
        IconButton(
          icon: const Icon(Icons.history_edu_rounded),
          tooltip: isVi ? 'Từ vựng đã từng chơi' : 'My Played Vocabulary',
          onPressed: () => _openPlayedVocabulary(context),
        ),
        Padding(
          padding: const EdgeInsets.only(right: 12),
          child: StreakIndicator(
            streakDays: provider.streakDays,
            compact: true,
          ),
        ),
      ],
    );
  }

  Widget _buildXpHeader(GamesProvider provider) {
    if (provider.isLoading && provider.xpProfile == null) {
      return Shimmer.fromColors(
        baseColor: AppColors.grey200,
        highlightColor: AppColors.grey100,
        child: Container(
          height: 120,
          decoration: BoxDecoration(
            color: Theme.of(context).colorScheme.surface,
            borderRadius: BorderRadius.circular(16),
          ),
        ),
      );
    }

    if (provider.error != null && provider.xpProfile == null) {
      return Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.red.shade50,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: Colors.red.shade200),
        ),
        child: Row(
          children: [
            Icon(Icons.error_outline_rounded, color: Colors.red.shade400),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                'gamesHub.xpLoadError'.tr(),
                style: TextStyle(color: Colors.red.shade700, fontSize: 13),
              ),
            ),
            IconButton(
              icon: const Icon(Icons.refresh_rounded),
              color: Colors.red.shade400,
              onPressed: () => provider.loadXPProfile(),
            ),
          ],
        ),
      );
    }

    final profile = provider.xpProfile;
    final dailyXp = provider.dailyXpToday;
    final dailyCap = dailyXp + provider.dailyCapRemaining;
    final u = context.universe;
    final isWinter = u.isChristmasWinter;

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isWinter ? u.surface : Theme.of(context).colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: isWinter ? Border.all(color: u.frostBorder) : null,
        boxShadow: [
          BoxShadow(
            color: isWinter
                ? u.shadowColor
                : Colors.black.withValues(alpha: 0.06),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        children: [
          XPProgressBar(
            totalXp: profile?.totalXp ?? 0,
            numericLevel: profile?.numericLevel ?? 1,
            progressPercent: profile?.levelProgressPercent ?? 0,
            xpForNextLevel: profile?.xpForNextLevel ?? 100,
            currentXpInLevel: profile?.currentXpInLevel ?? 0,
          ),
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(
                Icons.bolt_rounded,
                color: AppColors.textGrey,
                size: 16,
              ),
              const SizedBox(width: 4),
              Text(
                'games.dailyXpToday'.tr(namedArgs: {'current': '$dailyXp', 'cap': '$dailyCap'}),
                style: const TextStyle(
                  fontSize: 13,
                  color: AppColors.textGrey,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  progress.DailyChallengeEntity? _selectDailyChallenge(
    DailyChallengesProvider provider,
  ) {
    final challenges = provider.challenges;
    if (challenges.isEmpty) return null;
    for (final challenge in challenges) {
      if (!challenge.isCompleted) return challenge;
    }
    return challenges.first;
  }

  Future<void> _handleDailyChallengeTap(
    progress.DailyChallengeEntity challenge,
    DailyChallengesProvider provider,
  ) async {
    if (challenge.isCompleted) {
      final claimed = await provider.claimReward(challenge.id);
      if (!mounted) return;
      if (claimed) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('dailyChallenges.rewardClaimed'.tr())),
        );
        await provider.refresh();
      }
      return;
    }

    _navigateToGame(context, gameTypeForDailyChallenge(challenge));
  }

  Widget _buildDailyChallenge(
    BuildContext context,
    DailyChallengesProvider challengesProvider,
  ) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final titleColor = isDark ? AppColors.textInverted : AppColors.textDark;
    final selectedChallenge = _selectDailyChallenge(challengesProvider);
    final challenge = selectedChallenge != null
        ? toGameDailyChallenge(selectedChallenge)
        : DailyChallenge(
            gameType: GameType.fillBlank.apiKey,
            description: 'games.fillBlankChallenge'.tr(),
            bonusMultiplier: 2,
            completed: false,
            resetsAt: DateTime.now().add(const Duration(days: 1)),
          );
    final rewardClaimable =
        selectedChallenge?.isCompleted == true &&
        !challengesProvider.isRewardClaimed(selectedChallenge!.id);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildSectionTitle('gamesHub.dailyChallengeLabel'.tr(), titleColor),
        const SizedBox(height: 10),
        if (challengesProvider.isLoading && selectedChallenge == null)
          Shimmer.fromColors(
            baseColor: AppColors.grey200,
            highlightColor: AppColors.grey100,
            child: Container(
              height: 88,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surface,
                borderRadius: BorderRadius.circular(16),
              ),
            ),
          )
        else
          DailyChallengeCard(
            challenge: challenge,
            allowCompletedTap: rewardClaimable,
            onTap: () {
              if (selectedChallenge != null) {
                _handleDailyChallengeTap(selectedChallenge, challengesProvider);
                return;
              }
              _navigateToGame(context, GameType.fillBlank);
            },
          ),
      ],
    );
  }

  Widget _buildLevelPicker(GamesProvider provider) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final titleColor = isDark ? Colors.white70 : AppColors.textGrey;
    final unselectedLabel = isDark
        ? AppColors.textInverted
        : AppColors.textDark;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'gamesHub.difficultyLabel'.tr(),
          style: TextStyle(
            fontWeight: FontWeight.bold,
            fontSize: 14,
            color: titleColor,
          ),
        ),
        const SizedBox(height: 8),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: _levels.map((level) {
              final selected = provider.selectedLevel == level;
              return Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ChoiceChip(
                  label: Text(level),
                  selected: selected,
                  onSelected: (_) => provider.setLevel(level),
                  selectedColor: AppColors.primary,
                  labelStyle: TextStyle(
                    color: selected ? Colors.white : unselectedLabel,
                    fontWeight: FontWeight.bold,
                  ),
                  backgroundColor: Theme.of(context).colorScheme.surface,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(8),
                    side: BorderSide(
                      color: selected ? AppColors.primary : AppColors.grey300,
                    ),
                  ),
                ),
              );
            }).toList(),
          ),
        ),
      ],
    );
  }

  Widget _buildSectionTitle(String title, Color titleColor) {
    return Text(
      title,
      style: TextStyle(
        fontSize: 17,
        fontWeight: FontWeight.bold,
        color: titleColor,
      ),
    );
  }

  Widget _buildGameGrid(BuildContext context, GamesProvider provider) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final width = constraints.maxWidth;
        final crossAxisCount = width >= 1000
            ? 4
            : width >= 680
            ? 3
            : 2;

        return GridView.builder(
          physics: const NeverScrollableScrollPhysics(),
          shrinkWrap: true,
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: crossAxisCount,
            mainAxisSpacing: 12,
            crossAxisSpacing: 12,
            childAspectRatio: 0.85,
          ),
          itemCount: GameType.values.length,
          itemBuilder: (context, index) {
            final type = GameType.values[index];
            return GameCard(
              gameType: type,
              onTap: () => _navigateToGame(context, type),
            );
          },
        );
      },
    );
  }

  Widget _buildLeaderboard(GamesProvider provider) {
    final board = provider.leaderboard;
    if (board.isEmpty) {
      return Container(
        padding: EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.surface,
          borderRadius: BorderRadius.circular(16),
        ),
        child: Center(
          child: Text(
            'gamesHub.noLeaderboardData'.tr(),
            style: TextStyle(color: AppColors.textGrey),
          ),
        ),
      );
    }

    final top3 = board.take(3).toList();
    final first = top3.isNotEmpty ? top3[0] : null;
    final second = top3.length > 1 ? top3[1] : null;
    final third = top3.length > 2 ? top3[2] : null;

    return Container(
      padding: EdgeInsets.fromLTRB(12, 20, 12, 16),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        children: [
          // Podium: 2nd | 1st | 3rd (staggered rise animation)
          Row(
            crossAxisAlignment: CrossAxisAlignment.end,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (second != null)
                Expanded(
                  child: _buildPodiumColumn(second, 1, 72, AppColors.silver),
                ),
              if (second != null) const SizedBox(width: 8),
              if (first != null)
                Expanded(
                  child: _buildPodiumColumn(first, 0, 104, AppColors.gold),
                ),
              if (third != null) const SizedBox(width: 8),
              if (third != null)
                Expanded(
                  child: _buildPodiumColumn(third, 2, 56, AppColors.bronze),
                ),
            ],
          ),
          // 4th–8th entries below podium
          if (board.length > 3) ...[
            const SizedBox(height: 16),
            const Divider(height: 1),
            ...board.skip(3).take(5).toList().asMap().entries.map((e) {
              final user = e.value;
              final isDark = Theme.of(context).brightness == Brightness.dark;
              final usernameColor = isDark
                  ? AppColors.textInverted
                  : AppColors.textDark;
              return ListTile(
                dense: true,
                leading: Container(
                  width: 28,
                  height: 28,
                  decoration: const BoxDecoration(
                    color: AppColors.grey200,
                    shape: BoxShape.circle,
                  ),
                  child: Center(
                    child: Text(
                      '${e.key + 4}',
                      style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.bold,
                        color: AppColors.textGrey,
                      ),
                    ),
                  ),
                ),
                title: Text(
                  user.username,
                  style: TextStyle(
                    color: usernameColor,
                    fontWeight: FontWeight.w600,
                    fontSize: 14,
                  ),
                ),
                trailing: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Text(
                      '${user.totalXp} XP',
                      style: const TextStyle(
                        fontWeight: FontWeight.bold,
                        color: AppColors.primary,
                        fontSize: 13,
                      ),
                    ),
                    Text(
                      'games.weeklyXp'.tr(namedArgs: {'xp': '${user.weeklyXp}'}),
                      style: const TextStyle(
                        fontSize: 11,
                        color: AppColors.textGrey,
                      ),
                    ),
                  ],
                ),
              );
            }),
          ],
        ],
      ),
    );
  }

  /// Single podium column: avatar + name + XP + platform block.
  ///
  /// [rank] 0 = 1st (gold), 1 = 2nd (silver), 2 = 3rd (bronze).
  Widget _buildPodiumColumn(
    LeaderboardUser user,
    int rank,
    double podiumHeight,
    Color color,
  ) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final anims = [_anim1st, _anim2nd, _anim3rd];
    final anim = anims[rank];
    const rankLabels = ['1st', '2nd', '3rd'];
    const medalColors = [AppColors.gold, AppColors.silver, AppColors.bronze];
    final textColor = rank == 0
        ? const Color(0xFF9A7A00) // dark gold for legibility
        : color.withValues(alpha: 0.85);
    final usernameColor = isDark ? AppColors.textInverted : AppColors.textDark;

    return AnimatedBuilder(
      animation: anim,
      builder: (context, child) => Opacity(
        opacity: anim.value.clamp(0.0, 1.0),
        child: Transform.translate(
          offset: Offset(0, (1.0 - anim.value) * 60),
          child: child,
        ),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            Icons.workspace_premium_rounded,
            size: 24,
            color: medalColors[rank],
          ),
          const SizedBox(height: 4),
          Container(
            width: 44,
            height: 44,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: color.withValues(alpha: 0.15),
              border: Border.all(color: color, width: 2),
            ),
            child: Center(
              child: Text(
                user.username.isNotEmpty ? user.username[0].toUpperCase() : '?',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 18,
                  color: textColor,
                ),
              ),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            user.username,
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              color: usernameColor,
            ),
            overflow: TextOverflow.ellipsis,
            textAlign: TextAlign.center,
            maxLines: 1,
          ),
          const SizedBox(height: 2),
          Text(
            '${user.totalXp} XP',
            style: const TextStyle(fontSize: 10, color: AppColors.textGrey),
          ),
          const SizedBox(height: 6),
          Container(
            width: double.infinity,
            height: podiumHeight,
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: [color, color.withValues(alpha: 0.75)],
              ),
              borderRadius: const BorderRadius.vertical(
                top: Radius.circular(8),
              ),
            ),
            alignment: Alignment.center,
            child: Text(
              rankLabels[rank],
              style: TextStyle(
                fontWeight: FontWeight.bold,
                color: AppColors.surfaceLight,
                fontSize: 15,
                shadows: [
                  Shadow(
                    color: Colors.black26,
                    offset: Offset(0, 1),
                    blurRadius: 2,
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
