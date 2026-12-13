import 'dart:async';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/level_up_dialog.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/streak_milestone_overlay.dart';
import 'package:provider/provider.dart';

typedef GameModeStartCallback =
    void Function({
      required String level,
      String? difficulty,
      String? variant,
    });

typedef GameScreenBuilder =
    Widget Function(
      GameType gameType, {
      String mode,
      String? sourceSessionId,
      List<String>? wordIds,
      String? level,
      String? topic,
      String? variant,
      String? difficulty,
    });

/// Shows the result after completing any game session.
///
/// Uses the LexiLingo Universe design system (`UniverseTokens` +
/// `LexiIllustratedBanner`), displays authoritative backend XP/Gems & honest
/// replay notices, encountered/review word breakdowns, and all 5 continuous
/// round actions directly in-flow.
class GameResultScreen extends StatefulWidget {
  /// Registered by `GamesHubScreen` so `GameResultScreen` stays a 1-way DAG
  /// with zero cyclic imports back to individual game screens.
  static GameScreenBuilder? registeredScreenBuilder;
  static void Function(BuildContext)? registeredPlayedVocabularyOpener;

  final GameResult result;
  final XPAwardResult? xpResult;
  final VoidCallback? onPlayAgain;
  final VoidCallback? onPlayNewRound;
  final VoidCallback? onReplayRound;
  final VoidCallback? onReviewMistakes;
  final GameModeStartCallback? onChangeMode;
  final VoidCallback? onOpenPlayedVocabulary;
  final VoidCallback? onBackToHub;
  final GameScreenBuilder? screenBuilder;

  const GameResultScreen({
    super.key,
    required this.result,
    this.xpResult,
    this.onPlayAgain,
    this.onPlayNewRound,
    this.onReplayRound,
    this.onReviewMistakes,
    this.onChangeMode,
    this.onOpenPlayedVocabulary,
    this.onBackToHub,
    this.screenBuilder,
  });

  /// Builds the target game screen via [registeredScreenBuilder] if registered.
  static Widget? buildGameScreen(
    GameType gameType, {
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    String? level,
    String? topic,
    String? variant,
    String? difficulty,
  }) {
    final builder = registeredScreenBuilder;
    if (builder == null) return null;
    return builder(
      gameType,
      mode: mode,
      sourceSessionId: sourceSessionId,
      wordIds: wordIds,
      level: level,
      topic: topic,
      variant: variant,
      difficulty: difficulty,
    );
  }

  @override
  State<GameResultScreen> createState() => _GameResultScreenState();
}

class _GameResultScreenState extends State<GameResultScreen>
    with TickerProviderStateMixin {
  late AnimationController _xpController;
  late Animation<int> _xpAnimation;
  late AnimationController _starsController;
  late Animation<double> _starsAnimation;
  XPAwardResult? _xpResult;
  bool _isRetrying = false;

  int get _xpEarned => _xpResult?.xpAwarded ?? 0;

  @override
  void initState() {
    super.initState();
    _xpResult = widget.xpResult;

    _xpController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1400),
    );
    _xpAnimation = IntTween(
      begin: 0,
      end: _xpEarned,
    ).animate(CurvedAnimation(parent: _xpController, curve: Curves.easeOut));

    _starsController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 800),
    );
    _starsAnimation = CurvedAnimation(
      parent: _starsController,
      curve: Curves.elasticOut,
    );

    Future.delayed(const Duration(milliseconds: 400), () {
      if (mounted) {
        _starsController.forward();
        _xpController.forward();
      }
    });

    final xpResult = _xpResult;
    if (xpResult != null && xpResult.leveledUp && !xpResult.isReplayNoReward) {
      Future.delayed(const Duration(milliseconds: 1800), () {
        if (mounted) {
          LevelUpDialog.show(
            context,
            newLevel: xpResult.newLevel,
            xpAwarded: xpResult.xpAwarded,
          );
        }
      });
    }

    WidgetsBinding.instance.addPostFrameCallback((_) async {
      if (!mounted) return;
      final streakProvider = context.read<StreakProvider>();
      await streakProvider.updateStreak();
      if (!mounted) return;
      if (streakProvider.milestoneJustReached) {
        await StreakMilestoneOverlay.show(
          context,
          streakDays: streakProvider.currentStreak,
          onDismiss: streakProvider.clearMilestone,
        );
      }
    });
  }

  @override
  void dispose() {
    _xpController.dispose();
    _starsController.dispose();
    super.dispose();
  }

  String _trSafe(
    String key, {
    required String en,
    required String vi,
    Map<String, String>? namedArgs,
  }) {
    final translated = namedArgs != null
        ? key.tr(namedArgs: namedArgs)
        : key.tr();
    if (translated != key) return translated;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    var fallback = isVi ? vi : en;
    if (namedArgs != null) {
      namedArgs.forEach((k, v) => fallback = fallback.replaceAll('{$k}', v));
    }
    return fallback;
  }

  String _roundModeLabel(String mode, bool isVi) => switch (mode) {
    'replay' => isVi ? 'Chơi lại round' : 'Replay Round',
    'review' => isVi ? 'Ôn từ sai' : 'Mistake Review',
    _ => isVi ? 'Bộ từ mới' : 'Fresh Round',
  };

  List<String> get _resolvedMissedWordIds {
    if (widget.result.missedWordIds.isNotEmpty) {
      return widget.result.missedWordIds;
    }
    final reviewFromResult = widget.result.effectiveReviewWords
        .map((w) => w.id)
        .where((id) => id.isNotEmpty)
        .toList();
    if (reviewFromResult.isNotEmpty) return reviewFromResult;
    return const [];
  }

  List<String> get _resolvedAllWordIds {
    if (widget.result.allWordIds.isNotEmpty) {
      return widget.result.allWordIds;
    }
    return widget.result.effectiveEncounteredWords
        .map((w) => w.id)
        .where((id) => id.isNotEmpty)
        .toList();
  }

  void _launchGameRound({
    required String mode,
    String? sourceSessionId,
    List<String>? wordIds,
    String? level,
    String? difficulty,
    String? variant,
    String? topic,
    bool preserveTopicFallback = true,
  }) {
    final builder =
        widget.screenBuilder ?? GameResultScreen.registeredScreenBuilder;
    if (builder == null) {
      Navigator.pop(context);
      return;
    }
    final resolvedTopic = topic ?? (preserveTopicFallback ? widget.result.topic : null);
    final screen = builder(
      widget.result.gameType,
      mode: mode,
      sourceSessionId: sourceSessionId,
      wordIds: wordIds,
      level: level ?? widget.result.cefrLevel,
      topic: resolvedTopic,
      difficulty: difficulty ?? widget.result.difficultyTier,
      variant: variant ?? widget.result.variant,
    );
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => screen),
    );
  }

  void _handlePlayNewRound() {
    try {
      context.read<GamesProvider>().prepareNextNewRound(
        widget.result.gameType,
        excludeIds: _resolvedAllWordIds,
      );
    } catch (_) {}
    if (widget.onPlayNewRound != null) {
      widget.onPlayNewRound!();
      return;
    }
    if (widget.onPlayAgain != null) {
      Navigator.pop(context);
      widget.onPlayAgain!();
      return;
    }
    _launchGameRound(mode: 'new');
  }

  void _handleReplayRound() {
    if (widget.onReplayRound != null) {
      widget.onReplayRound!();
      return;
    }
    final sourceId =
        widget.result.sessionId ?? _xpResult?.sessionId ?? '';
    _launchGameRound(
      mode: 'replay',
      sourceSessionId: sourceId.isNotEmpty ? sourceId : null,
      wordIds: _resolvedAllWordIds.isNotEmpty ? _resolvedAllWordIds : null,
    );
  }

  void _handleReviewMistakes({bool reviewAllEncountered = false}) {
    if (widget.onReviewMistakes != null) {
      widget.onReviewMistakes!();
      return;
    }
    final targetIds = reviewAllEncountered
        ? _resolvedAllWordIds
        : _resolvedMissedWordIds;
    final sourceId =
        widget.result.sessionId ?? _xpResult?.sessionId ?? '';
    _launchGameRound(
      mode: 'review',
      sourceSessionId: sourceId.isNotEmpty ? sourceId : null,
      wordIds: targetIds.isNotEmpty ? targetIds : null,
    );
  }

  void _handleOpenPlayedVocabulary() {
    if (widget.onOpenPlayedVocabulary != null) {
      widget.onOpenPlayedVocabulary!();
      return;
    }
    final opener = GameResultScreen.registeredPlayedVocabularyOpener;
    if (opener != null) {
      opener(context);
    }
  }

  Future<void> _openModeSwitcher() async {
    final selection = await showGameModeSwitcherSheet(
      context,
      gameType: widget.result.gameType,
      currentLevel: widget.result.cefrLevel,
      currentDifficulty: widget.result.difficultyTier,
      currentVariant: widget.result.variant,
      currentTopic: widget.result.topic,
    );
    if (selection == null || !mounted) return;
    if (widget.onChangeMode != null) {
      widget.onChangeMode!(
        level: selection.level,
        difficulty: selection.difficulty,
        variant: selection.variant,
      );
      return;
    }
    _launchGameRound(
      mode: 'new',
      level: selection.level,
      difficulty: selection.difficulty,
      variant: selection.variant,
      topic: selection.topic,
      preserveTopicFallback: false,
    );
  }

  void _handleBackToHub() {
    if (widget.onBackToHub != null) {
      widget.onBackToHub!();
      return;
    }
    Navigator.popUntil(
      context,
      (route) => route.isFirst || route.settings.name == '/games',
    );
  }

  @override
  Widget build(BuildContext context) {
    final result = widget.result;
    final xpResult = _xpResult;
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    final effectiveRoundMode = xpResult?.roundMode ?? result.roundMode;
    final isReplay =
        (xpResult?.isReplayNoReward ?? false) || effectiveRoundMode == 'replay';

    return Scaffold(
      backgroundColor: u.scaffoldBackground,
      appBar: AppBar(
        automaticallyImplyLeading: false,
        title: Text(
          _trSafe(
            'games.resultTitle',
            en: '{game} — Result',
            vi: '{game} — Kết quả',
            namedArgs: {'game': result.gameType.displayName},
          ),
          style: TextStyle(color: u.textPrimary, fontWeight: FontWeight.w800),
        ),
        backgroundColor: u.isChristmasWinter ? u.headerGlassSurface : u.surface,
        elevation: 0,
      ),
      body: ChristmasConfettiBurst(
        active: u.isChristmasWinter && result.accuracy >= 60,
        child: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 760),
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (xpResult == null) ...[
                    _buildRewardsCard(xpResult, u, isVi),
                    const SizedBox(height: 16),
                  ],
                  if (u.isChristmasWinter) ...[
                    WinterHeroCard(
                      badgeLabel:
                          'CEFR ${result.cefrLevel} • ${_roundModeLabel(effectiveRoundMode, isVi)}',
                      badgeIcon: Icons.park_rounded,
                      title: result.accuracy >= 80
                          ? (isVi
                                ? 'Tuyệt vời! Chúc mừng bạn!'
                                : 'Festive Victory!')
                          : (isVi ? 'Hoàn thành xuất sắc!' : 'Nice Winter Round!'),
                      subtitle: isVi
                          ? '${result.correctAnswers}/${result.totalQuestions} câu chính xác cùng Lexi'
                          : '${result.correctAnswers}/${result.totalQuestions} correct answers with Lexi',
                      leading: const OtterMascotWidget(
                        expression: OtterExpression.celebrating,
                        santaCostume: true,
                        size: 62,
                      ),
                      trailing: ChristmasGiftReveal(
                        badgeText: '+$_xpEarned XP',
                        size: 68,
                      ),
                      padding: const EdgeInsets.all(16),
                    ),
                    const SizedBox(height: 12),
                  ],
                LexiIllustratedBanner(
                  scene: result.gameType == GameType.grammarQuiz
                      ? LexiIllustrationSceneType.grammarCefr
                      : LexiIllustrationSceneType.gamesPractice,
                  badgeLabel:
                      'CEFR ${result.cefrLevel} • ${_roundModeLabel(effectiveRoundMode, isVi)}',
                  badgeIcon: result.gameType.icon,
                  title: result.accuracy >= 80
                      ? (isVi ? 'Hoàn thành xuất sắc!' : 'Great Round!')
                      : (isVi ? 'Hoàn thành lượt chơi!' : 'Round Complete!'),
                  description: isReplay
                      ? (isVi
                            ? 'Lượt chơi lại giúp bạn củng cố trí nhớ mà không trùng phần thưởng.'
                            : 'Replay round helps reinforce memory without duplicate rewards.')
                      : (isVi
                            ? 'Xem chi tiết điểm số, phần thưởng thực nhận và chọn bước tiếp theo ngay bên dưới.'
                            : 'Review your score, authoritative rewards, and jump straight into your next round.'),
                  metricLabel:
                      '${result.correctAnswers}/${result.totalQuestions} ${isVi ? 'đúng' : 'correct'}',
                  metricIcon: Icons.check_circle_outline_rounded,
                  compact: true,
                ),
                const SizedBox(height: 16),
                _buildStarRow(result.stars, showMascot: !u.isChristmasWinter),
                const SizedBox(height: 16),
                _buildScoreCard(result, u, isVi),
                if (xpResult != null) ...[
                  const SizedBox(height: 16),
                  _buildRewardsCard(xpResult, u, isVi),
                ],
                if (xpResult != null && xpResult.multiplier > 1.0) ...[
                  const SizedBox(height: 12),
                  Center(child: _buildMultiplierBadge(xpResult.multiplier, u)),
                ],
                const SizedBox(height: 16),
                _buildWordsBreakdownCard(result, u, isVi),
                const SizedBox(height: 24),
                _buildContinuousActions(context, u, isVi),
                const SizedBox(height: 24),
              ],
            ),
          ),
        ),
        ),
      ),
    );
  }

  Widget _buildStarRow(int stars, {bool showMascot = true}) {
    final u = context.universe;
    return ScaleTransition(
      scale: _starsAnimation,
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          if (showMascot) ...[
            OtterMascotWidget(
              expression: OtterExpression.celebrating,
              santaCostume: u.isChristmasWinter,
              size: 48,
            ),
            const SizedBox(width: 10),
          ],
          ...List.generate(3, (i) {
            final filled = i < stars;
            return Padding(
              padding: const EdgeInsets.symmetric(horizontal: 6),
              child: Icon(
                filled ? Icons.star_rounded : Icons.star_outline_rounded,
                color: filled
                    ? (u.isChristmasWinter ? u.warmGold : u.amber)
                    : u.borderStrong,
                size: filled ? 50 : 42,
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _buildScoreCard(GameResult result, UniverseTokens u, bool isVi) {
    final accuracyColor = result.accuracy >= 90
        ? u.tealText
        : result.accuracy >= 60
        ? u.amberText
        : u.coralText;
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: u.borderSubtle),
        boxShadow: [
          BoxShadow(
            color: u.shadowColor,
            blurRadius: 12,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(result.gameType.icon, size: 26, color: u.teal),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  isVi ? 'Thống kê lượt chơi' : 'Round Summary',
                  style: TextStyle(
                    color: u.textPrimary,
                    fontWeight: FontWeight.w800,
                    fontSize: 15.5,
                  ),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: u.tealContainer,
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Text(
                  result.cefrLevel,
                  style: TextStyle(
                    color: u.tealText,
                    fontWeight: FontWeight.w800,
                    fontSize: 12,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          _statRow(
            _trSafe(
              'gameResult.accuracyLabel',
              en: 'Accuracy',
              vi: 'Độ chính xác',
            ),
            '${result.accuracy.toStringAsFixed(0)}%',
            color: accuracyColor,
            u: u,
          ),
          _statRow(
            _trSafe(
              'gameResult.correctLabel',
              en: 'Correct / Incorrect',
              vi: 'Đúng / Sai',
            ),
            isVi
                ? '${result.correctAnswers} đúng · ${result.incorrectAnswers} sai (${result.totalQuestions} câu)'
                : '${result.correctAnswers} correct · ${result.incorrectAnswers} wrong (${result.totalQuestions})',
            u: u,
          ),
          _statRow(
            _trSafe('gameResult.scoreLabel', en: 'Score', vi: 'Điểm'),
            '${result.score}',
            u: u,
          ),
          _statRow(
            _trSafe('gameResult.durationLabel', en: 'Duration', vi: 'Thời gian'),
            '${result.durationSeconds}s',
            u: u,
          ),
          _statRow(
            _trSafe('gameResult.levelLabel', en: 'Level', vi: 'Cấp độ'),
            result.cefrLevel,
            u: u,
          ),
        ],
      ),
    );
  }

  Widget _statRow(
    String label,
    String value, {
    Color? color,
    required UniverseTokens u,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Flexible(
            flex: 2,
            child: Text(
              label,
              style: TextStyle(color: u.textSecondary, fontSize: 13.5),
            ),
          ),
          const SizedBox(width: 12),
          Flexible(
            flex: 3,
            child: Text(
              value,
              textAlign: TextAlign.end,
              softWrap: true,
              style: TextStyle(
                fontWeight: FontWeight.w700,
                fontSize: 13.5,
                color: color ?? u.textPrimary,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRewardsCard(
    XPAwardResult? xpResult,
    UniverseTokens u,
    bool isVi,
  ) {
    if (xpResult == null) {
      return Container(
        width: double.infinity,
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.errorContainer,
          borderRadius: BorderRadius.circular(18),
        ),
        child: Column(
          children: [
            Icon(
              Icons.cloud_off_rounded,
              color: Theme.of(context).colorScheme.onErrorContainer,
              size: 32,
            ),
            const SizedBox(height: 8),
            Text(
              _trSafe(
                'gameResult.xpNotAwarded',
                en: 'XP was not awarded. Your game result is preserved.',
                vi: 'XP chưa được cộng. Kết quả chơi của bạn vẫn được giữ lại.',
              ),
              textAlign: TextAlign.center,
              style: TextStyle(
                color: Theme.of(context).colorScheme.onErrorContainer,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
            FilledButton.tonalIcon(
              onPressed: _isRetrying ? null : _retryAward,
              icon: _isRetrying
                  ? const SizedBox.square(
                      dimension: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.refresh_rounded),
              label: Text(
                _trSafe(
                  'gameResult.retryXp',
                  en: 'Retry XP award',
                  vi: 'Thử cộng XP lại',
                ),
              ),
            ),
          ],
        ),
      );
    }

    final isReplay = xpResult.isReplayNoReward;
    final isAlready = xpResult.isAlreadyAwarded;
    final gems = xpResult.gemsAwarded > 0
        ? xpResult.gemsAwarded
        : widget.result.gemsEarned;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: u.heroSurface,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: u.heroSurfaceBorder),
      ),
      child: Column(
        children: [
          if (isReplay || isAlready) ...[
            Container(
              width: double.infinity,
              margin: const EdgeInsets.only(bottom: 14),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
              decoration: BoxDecoration(
                color: u.amberContainer,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: u.amber.withValues(alpha: 0.45)),
              ),
              child: Row(
                children: [
                  Icon(Icons.info_outline_rounded, size: 18, color: u.amberText),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      isReplay
                          ? (isVi
                                ? 'Lượt chơi lại (Replay): không cộng thêm XP/Gems để giữ công bằng. Lịch sử ôn tập vẫn được lưu!'
                                : 'Replay round: 0 duplicate XP/Gems awarded. Your practice progress is still recorded.')
                          : (isVi
                                ? 'Phần thưởng lượt chơi này đã được ghi nhận trước đó.'
                                : 'Rewards for this session were already credited earlier.'),
                      style: TextStyle(
                        color: u.amberText,
                        fontSize: 12.5,
                        fontWeight: FontWeight.w700,
                        height: 1.35,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
          Wrap(
            alignment: WrapAlignment.center,
            spacing: 28,
            runSpacing: 12,
            children: [
              Column(
                children: [
                  Text(
                    _trSafe(
                      'gameResult.xpEarnedLabel',
                      en: 'XP Earned',
                      vi: 'XP kiếm được',
                    ),
                    style: TextStyle(color: u.heroTextSecondary, fontSize: 12.5),
                  ),
                  const SizedBox(height: 4),
                  AnimatedBuilder(
                    animation: _xpAnimation,
                    builder: (_, __) => Text(
                      '+${_xpAnimation.value}',
                      style: TextStyle(
                        color: u.heroTextPrimary,
                        fontWeight: FontWeight.w900,
                        fontSize: 36,
                      ),
                    ),
                  ),
                ],
              ),
              Column(
                children: [
                  Text(
                    isVi ? 'Gems nhận được' : 'Gems Earned',
                    style: TextStyle(color: u.heroTextSecondary, fontSize: 12.5),
                  ),
                  const SizedBox(height: 4),
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.diamond_rounded, color: u.teal, size: 26),
                      const SizedBox(width: 6),
                      Text(
                        '+$gems',
                        style: TextStyle(
                          color: u.heroTextPrimary,
                          fontWeight: FontWeight.w900,
                          fontSize: 34,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 14),
          _xpStatRow(
            _trSafe('gameResult.totalXpLabel', en: 'Total XP', vi: 'Tổng XP'),
            '${xpResult.newTotalXp}',
            u,
          ),
          _xpStatRow(
            _trSafe(
              'gameResult.dailyXpLabel',
              en: 'Daily XP',
              vi: 'XP hôm nay',
            ),
            '${xpResult.dailyXpToday}',
            u,
          ),
          _xpStatRow(
            _trSafe('gameResult.streakLabel', en: 'Streak', vi: 'Chuỗi ngày'),
            '${xpResult.streakDays} ${isVi ? 'ngày' : 'days'}',
            u,
          ),
        ],
      ),
    );
  }

  Widget _buildWordsBreakdownCard(
    GameResult result,
    UniverseTokens u,
    bool isVi,
  ) {
    final encountered = result.effectiveEncounteredWords;
    final review = result.effectiveReviewWords;
    final encounteredCount = encountered.isNotEmpty
        ? encountered.length
        : result.totalQuestions;
    final reviewCount = review.isNotEmpty
        ? review.length
        : result.incorrectAnswers;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: u.borderSubtle),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.auto_stories_rounded, size: 20, color: u.violet),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  isVi
                      ? 'Từ vựng & Mục cần ôn tập'
                      : 'Encountered & Review Breakdown',
                  style: TextStyle(
                    color: u.textPrimary,
                    fontWeight: FontWeight.w800,
                    fontSize: 15,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 10,
            runSpacing: 8,
            children: [
              _SummaryChip(
                icon: Icons.visibility_rounded,
                label: isVi
                    ? 'Từ đã gặp: $encounteredCount'
                    : 'Encountered: $encounteredCount',
                bg: u.tealContainer,
                fg: u.tealText,
              ),
              _SummaryChip(
                icon: reviewCount == 0
                    ? Icons.verified_rounded
                    : Icons.replay_rounded,
                label: isVi
                    ? 'Cần ôn lại: $reviewCount'
                    : 'Need review: $reviewCount',
                bg: reviewCount == 0 ? u.tealContainer : u.coralContainer,
                fg: reviewCount == 0 ? u.tealText : u.coralText,
              ),
            ],
          ),
          if (review.isNotEmpty) ...[
            const SizedBox(height: 12),
            Text(
              isVi ? 'Ưu tiên ôn tập ngay:' : 'Priority review items:',
              style: TextStyle(
                color: u.textSecondary,
                fontSize: 12.5,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: [
                for (final w in review.take(8))
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 10,
                      vertical: 5,
                    ),
                    decoration: BoxDecoration(
                      color: u.coralContainer.withValues(alpha: 0.7),
                      borderRadius: BorderRadius.circular(999),
                      border: Border.all(
                        color: u.coral.withValues(alpha: 0.35),
                      ),
                    ),
                    child: Text(
                      w.vietnameseTranslation != null &&
                              w.vietnameseTranslation!.isNotEmpty
                          ? '${w.word} (${w.vietnameseTranslation})'
                          : w.word,
                      style: TextStyle(
                        color: u.coralText,
                        fontSize: 12,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
              ],
            ),
          ] else if (encountered.isNotEmpty) ...[
            const SizedBox(height: 10),
            Text(
              isVi
                  ? '100% thành thạo trong lượt này — không có từ trả lời sai!'
                  : '100% mastered in this round — zero missed items!',
              style: TextStyle(
                color: u.tealText,
                fontSize: 13,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ],
      ),
    );
  }

  Future<void> _retryAward() async {
    setState(() => _isRetrying = true);
    final result = await context.read<GamesProvider>().retryLastCompletion();
    if (!mounted) return;
    setState(() {
      _isRetrying = false;
      _xpResult = result;
      _xpAnimation = IntTween(
        begin: 0,
        end: result?.xpAwarded ?? 0,
      ).animate(CurvedAnimation(parent: _xpController, curve: Curves.easeOut));
    });
    if (result != null) {
      _xpController
        ..reset()
        ..forward();
      if (result.leveledUp && !result.isReplayNoReward) {
        LevelUpDialog.show(
          context,
          newLevel: result.newLevel,
          xpAwarded: result.xpAwarded,
        );
      }
    }
  }

  Widget _xpStatRow(String label, String value, UniverseTokens u) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Flexible(
            child: Text(
              label,
              style: TextStyle(color: u.heroTextSecondary, fontSize: 13),
            ),
          ),
          const SizedBox(width: 12),
          Flexible(
            child: Text(
              value,
              textAlign: TextAlign.end,
              softWrap: true,
              style: TextStyle(
                color: u.heroTextPrimary,
                fontWeight: FontWeight.bold,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMultiplierBadge(double multiplier, UniverseTokens u) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      decoration: BoxDecoration(
        color: u.amberContainer,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: u.amber.withValues(alpha: 0.45)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            Icons.local_fire_department_rounded,
            color: u.amberText,
            size: 16,
          ),
          const SizedBox(width: 6),
          Text(
            _trSafe(
              'gameResult.streakBonusLabel',
              en: 'Streak bonus: {multiplier}x',
              vi: 'Thưởng chuỗi: {multiplier}x',
              namedArgs: {'multiplier': multiplier.toStringAsFixed(1)},
            ),
            style: TextStyle(
              color: u.amberText,
              fontWeight: FontWeight.bold,
              fontSize: 13,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildContinuousActions(
    BuildContext context,
    UniverseTokens u,
    bool isVi,
  ) {
    final missedIds = _resolvedMissedWordIds;
    final allIds = _resolvedAllWordIds;
    final hasMistakes = missedIds.isNotEmpty || widget.result.incorrectAnswers > 0;
    final canReviewEncountered = !hasMistakes && allIds.isNotEmpty;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // A. Chơi tiếp — Bộ từ mới
        ElevatedButton.icon(
          onPressed: _handlePlayNewRound,
          style: ElevatedButton.styleFrom(
            backgroundColor: u.teal,
            foregroundColor: u.onTeal,
            padding: const EdgeInsets.symmetric(vertical: 15, horizontal: 16),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
          ),
          icon: const Icon(Icons.bolt_rounded),
          label: Text(
            _trSafe(
              'gameResult.playNextNewSet',
              en: 'Continue — New Word Set',
              vi: 'Chơi tiếp — Bộ từ mới',
            ),
            style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15.5),
          ),
        ),
        const SizedBox(height: 10),

        // B. Chơi lại round này
        FilledButton.tonalIcon(
          onPressed: _handleReplayRound,
          style: FilledButton.styleFrom(
            backgroundColor: u.violetContainer,
            foregroundColor: u.violetText,
            padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
          ),
          icon: const Icon(Icons.replay_rounded),
          label: Text(
            _trSafe(
              'gameResult.replayThisRound',
              en: 'Replay This Round',
              vi: 'Chơi lại round này',
            ),
            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
          ),
        ),
        const SizedBox(height: 10),

        // C. Ôn từ trả lời sai (or 100% mastered notice + review encountered option)
        OutlinedButton.icon(
          onPressed: (hasMistakes || canReviewEncountered || widget.onReviewMistakes != null)
              ? () => _handleReviewMistakes(
                    reviewAllEncountered: !hasMistakes && canReviewEncountered,
                  )
              : null,
          style: OutlinedButton.styleFrom(
            foregroundColor: hasMistakes ? u.coralText : u.tealText,
            side: BorderSide(
              color: hasMistakes
                  ? u.coral.withValues(alpha: 0.6)
                  : u.teal.withValues(alpha: 0.45),
            ),
            padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
          ),
          icon: Icon(
            hasMistakes
                ? Icons.auto_fix_high_rounded
                : Icons.verified_outlined,
          ),
          label: Text(
            hasMistakes
                ? _trSafe(
                    'gameResult.reviewMistakesButton',
                    en: 'Review Missed Words',
                    vi: 'Ôn từ trả lời sai',
                  )
                : (canReviewEncountered
                      ? (isVi
                            ? '100% chính xác • Ôn lại từ đã gặp'
                            : '100% Mastered • Review Encountered Words')
                      : (isVi
                            ? '100% chính xác — Không có lỗi sai để ôn'
                            : '100% Mastered — No mistakes to review')),
            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
            textAlign: TextAlign.center,
          ),
        ),
        const SizedBox(height: 10),

        // D. Đổi chế độ & E. Thoát về trò chơi
        LayoutBuilder(
          builder: (context, constraints) {
            final changeModeBtn = OutlinedButton.icon(
              onPressed: _openModeSwitcher,
              style: OutlinedButton.styleFrom(
                foregroundColor: u.textPrimary,
                side: BorderSide(color: u.borderStrong),
                padding: const EdgeInsets.symmetric(
                  vertical: 13,
                  horizontal: 14,
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(14),
                ),
              ),
              icon: const Icon(Icons.tune_rounded),
              label: Text(
                _trSafe(
                  'gameResult.changeModeButton',
                  en: 'Switch Mode',
                  vi: 'Đổi chế độ',
                ),
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            );

            final exitBtn = TextButton.icon(
              onPressed: _handleBackToHub,
              style: TextButton.styleFrom(
                foregroundColor: u.textSecondary,
                padding: const EdgeInsets.symmetric(
                  vertical: 13,
                  horizontal: 14,
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(14),
                ),
              ),
              icon: const Icon(Icons.grid_view_rounded),
              label: Text(
                _trSafe(
                  'gameResult.backToGamesButton',
                  en: 'Back to Games',
                  vi: 'Thoát về trò chơi',
                ),
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            );

            if (constraints.maxWidth < 420) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  changeModeBtn,
                  const SizedBox(height: 8),
                  exitBtn,
                ],
              );
            }
            return Row(
              children: [
                Expanded(child: changeModeBtn),
                const SizedBox(width: 10),
                Expanded(child: exitBtn),
              ],
            );
          },
        ),
        if (widget.onOpenPlayedVocabulary != null ||
            GameResultScreen.registeredPlayedVocabularyOpener != null) ...[
          const SizedBox(height: 8),
          TextButton.icon(
            onPressed: _handleOpenPlayedVocabulary,
            style: TextButton.styleFrom(
              foregroundColor: u.tealText,
              padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 12),
            ),
            icon: const Icon(Icons.history_edu_rounded, size: 18),
            label: Text(
              isVi ? 'Từ vựng đã từng chơi' : 'Played Vocabulary',
              style: const TextStyle(fontWeight: FontWeight.w700),
            ),
          ),
        ],
      ],
    );
  }
}

class _SummaryChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color bg;
  final Color fg;

  const _SummaryChip({
    required this.icon,
    required this.label,
    required this.bg,
    required this.fg,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 15, color: fg),
          const SizedBox(width: 6),
          Flexible(
            child: Text(
              label,
              softWrap: true,
              style: TextStyle(
                color: fg,
                fontSize: 12.5,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
