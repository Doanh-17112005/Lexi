import 'dart:async';
import 'dart:math';
import 'package:confetti/confetti.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/shop_item.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_load_state.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_powerup_tray.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_question_navigation.dart';

const _fillBlankPowerUps = [
  ShopItemEntity.effectTimeFreeze,
  ShopItemEntity.effectExtraTime,
  ShopItemEntity.effectSkipToken,
  ShopItemEntity.effectRevealHint,
  ShopItemEntity.effectLuckyClover,
  ShopItemEntity.effectScoreMultiplier,
];

/// Fill in the Blank game screen.
///
/// Shows a sentence with a missing word and 4 answer options in a 2x2 grid.
/// 15-second countdown per question with grammar tip feedback and step-by-step review.
class FillBlankScreen extends StatefulWidget {
  final String mode;
  final String? sourceSessionId;
  final List<String>? wordIds;
  final String? level;
  final String? topic;
  final String? difficulty;

  const FillBlankScreen({
    super.key,
    this.mode = 'new',
    this.sourceSessionId,
    this.wordIds,
    this.level,
    this.topic,
    this.difficulty,
  });

  @override
  State<FillBlankScreen> createState() => _FillBlankScreenState();
}

class _FillBlankScreenState extends State<FillBlankScreen> {
  late ConfettiController _confettiController;
  Timer? _timer;
  int _questionIndex = 0;
  int _timeLeft = 15;
  int _correctCount = 0;
  int? _selectedIndex;
  bool _answered = false;
  bool _gameLoaded = false;
  bool _isFinishing = false;
  bool _isSavingAnswer = false;
  bool _restoredSession = false;
  String? _answerSaveError;
  final Map<String, String> _submittedAnswers = {};
  final Set<int> _eliminatedIndices = {};
  bool _luckyCloverActive = false;
  int _scoreMultiplier = 1;
  final _random = Random();

  // Multi-question state & review tracking
  final Map<int, int> _selectedIndices = {};
  final Map<int, String> _chosenAnswers = {};
  final Map<int, String> _resolvedCorrectAnswers = {};
  final Map<int, bool> _answerCorrectness = {};
  final Map<int, GameExplanation> _explanationDetails = {};
  final Set<int> _answeredIndices = {};

  @override
  void initState() {
    super.initState();
    _confettiController = ConfettiController(
      duration: const Duration(seconds: 2),
    );
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadGame();
    });
  }

  Future<void> _loadGame({
    String? overrideLevel,
    String? overrideDifficulty,
    String? overrideTopic,
    String? overrideMode,
  }) async {
    await context.read<GamesProvider>().loadFillBlank(
      mode: overrideMode ?? widget.mode,
      sourceSessionId: overrideMode == 'new' ? null : widget.sourceSessionId,
      wordIds: overrideMode == 'new' ? null : widget.wordIds,
      level: overrideLevel ?? widget.level,
      topic: overrideTopic ?? widget.topic,
      difficulty: overrideDifficulty ?? widget.difficulty,
      forceNew:
          overrideLevel != null ||
          overrideDifficulty != null ||
          overrideTopic != null ||
          overrideMode != null,
    );
    if (mounted) _loadCurrentQuestion();
  }

  Future<void> _switchMode() async {
    if (_isFinishing) return;
    final provider = context.read<GamesProvider>();
    final selection = await showGameModeSwitcherSheet(
      context,
      gameType: GameType.fillBlank,
      currentLevel: provider.selectedLevel,
      currentDifficulty: provider.selectedDifficulty,
      currentTopic: provider.selectedTopic ?? widget.topic,
    );
    if (selection == null || !mounted) return;
    _timer?.cancel();
    setState(() {
      _questionIndex = 0;
      _correctCount = 0;
      _selectedIndex = null;
      _answered = false;
      _gameLoaded = false;
      _restoredSession = false;
      _submittedAnswers.clear();
      _eliminatedIndices.clear();
      _selectedIndices.clear();
      _chosenAnswers.clear();
      _resolvedCorrectAnswers.clear();
      _answerCorrectness.clear();
      _explanationDetails.clear();
      _answeredIndices.clear();
    });
    await _loadGame(
      overrideLevel: selection.level,
      overrideDifficulty: selection.difficulty,
      overrideTopic: selection.topic,
      overrideMode: 'new',
    );
  }

  @override
  void dispose() {
    _timer?.cancel();
    _confettiController.dispose();
    super.dispose();
  }

  void _loadCurrentQuestion() {
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank;
    if (game == null) return;
    _restoreSessionAnswers(provider, game);

    if (_answeredIndices.contains(_questionIndex)) {
      // Reviewing an already answered question
      _timer?.cancel();
      setState(() {
        _gameLoaded = true;
        _answered = true;
        _selectedIndex = _selectedIndices[_questionIndex];
      });
    } else {
      // New unanswered question
      _startQuestion();
    }
  }

  void _restoreSessionAnswers(GamesProvider provider, FillBlankGame game) {
    if (_restoredSession) return;
    _restoredSession = true;
    for (var index = 0; index < game.questions.length; index++) {
      final question = game.questions[index];
      final feedback = provider.sessionAnswers[question.id];
      if (feedback == null) continue;
      _submittedAnswers[question.id] = feedback.answer;
      _chosenAnswers[index] = feedback.answer;
      _selectedIndices[index] = question.options.indexOf(feedback.answer);
      if (feedback.correctAnswer.isNotEmpty) {
        _resolvedCorrectAnswers[index] = feedback.correctAnswer;
      }
      _answerCorrectness[index] = feedback.isCorrect;
      _explanationDetails[index] = feedback.explanation;
      _answeredIndices.add(index);
      if (feedback.isCorrect) _correctCount++;
    }
    if (_answeredIndices.isNotEmpty) {
      _questionIndex = List.generate(game.questions.length, (index) => index)
          .firstWhere(
            (index) => !_answeredIndices.contains(index),
            orElse: () => game.questions.length - 1,
          );
    }
  }

  void _startQuestion() {
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank;
    if (game == null) return;
    final seconds = game.timerSecondsPerQuestion;
    setState(() {
      _gameLoaded = true;
      _timeLeft = seconds;
      _selectedIndex = null;
      _answered = false;
      _eliminatedIndices.clear();
    });
    _timer?.cancel();
    _timer = Timer.periodic(const Duration(seconds: 1), (t) {
      if (!mounted) {
        t.cancel();
        return;
      }
      setState(() => _timeLeft--);
      if (_timeLeft <= 0) {
        t.cancel();
        _handleTimeout();
      }
    });
  }

  void _onPowerUpUsed(String itemType, Map<String, dynamic> effects) {
    if (_answered) return;
    final game = context.read<GamesProvider>().fillBlank;
    if (game == null) return;
    final q = game.questions[_questionIndex];
    switch (itemType) {
      case ShopItemEntity.effectTimeFreeze:
      case ShopItemEntity.effectExtraTime:
        final seconds = (effects['seconds'] as num?)?.toInt() ?? 10;
        setState(
          () => _timeLeft = (_timeLeft + seconds).clamp(
            0,
            game.timerSecondsPerQuestion,
          ),
        );
        break;
      case ShopItemEntity.effectSkipToken:
        _timer?.cancel();
        _handleTimeout();
        break;
      case ShopItemEntity.effectRevealHint:
        if (q.correctAnswer.isEmpty) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text(
                'Gợi ý 50/50 không khả dụng khi đáp án được bảo mật trên máy chủ.',
              ),
            ),
          );
          break;
        }
        final wrongIndices = List.generate(q.options.length, (i) => i)
            .where(
              (i) =>
                  q.options[i] != q.correctAnswer &&
                  !_eliminatedIndices.contains(i),
            )
            .toList();
        wrongIndices.shuffle(_random);
        setState(() {
          _eliminatedIndices.addAll(wrongIndices.take(2));
        });
        break;
      case ShopItemEntity.effectLuckyClover:
        setState(() => _luckyCloverActive = true);
        break;
      case ShopItemEntity.effectScoreMultiplier:
        final multiplier = (effects['multiplier'] as num?)?.toInt() ?? 2;
        setState(() => _scoreMultiplier = multiplier);
        break;
    }
  }

  void _handleTimeout() {
    if (_answered || _answeredIndices.contains(_questionIndex)) return;
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank!;
    final q = game.questions[_questionIndex];
    final questionId = q.id;

    _submittedAnswers[questionId] = '';
    _selectedIndices[_questionIndex] = -1;
    _chosenAnswers[_questionIndex] = '';
    _answerCorrectness[_questionIndex] = false;
    _answeredIndices.add(_questionIndex);

    final explanation = q.explanationDetail.summary.isNotEmpty
        ? q.explanationDetail
        : GameExplanation(
            summary: q.explanation.isNotEmpty
                ? q.explanation
                : 'fillBlank.timeoutFeedback'.tr(),
            rule: q.grammarTip,
            example: q.sentence.replaceAll('___', q.correctAnswer),
          );
    _explanationDetails[_questionIndex] = explanation;

    setState(() {
      _answered = true;
      _selectedIndex = -1;
    });

    _persistAnswer(game.sessionId, questionId, '', _questionIndex);
  }

  void _selectAnswer(int index) {
    if (_answered ||
        _answeredIndices.contains(_questionIndex) ||
        _eliminatedIndices.contains(index)) {
      return;
    }
    _timer?.cancel();
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank!;
    final q = game.questions[_questionIndex];

    final selectedText = q.options[index];
    _submittedAnswers[q.id] = selectedText;
    _selectedIndices[_questionIndex] = index;
    _chosenAnswers[_questionIndex] = selectedText;
    _answeredIndices.add(_questionIndex);

    if (q.correctAnswer.isNotEmpty) {
      var correct = selectedText == q.correctAnswer;
      if (!correct && _luckyCloverActive && _random.nextDouble() < 0.3) {
        correct = true;
        _luckyCloverActive = false;
      }
      _resolvedCorrectAnswers[_questionIndex] = q.correctAnswer;
      _answerCorrectness[_questionIndex] = correct;
      if (correct) _correctCount++;

      final explanation = q.explanationDetail.summary.isNotEmpty
          ? q.explanationDetail
          : GameExplanation(
              summary: correct
                  ? (q.grammarTip.isNotEmpty
                        ? q.grammarTip
                        : 'fillBlank.correctFeedback'.tr())
                  : (q.explanation.isNotEmpty
                        ? q.explanation
                        : 'fillBlank.incorrectFeedback'.tr()),
              rule: q.grammarTip,
              example: q.sentence.replaceAll('___', q.correctAnswer),
            );
      _explanationDetails[_questionIndex] = explanation;
    }

    setState(() {
      _selectedIndex = index;
      _answered = true;
    });

    _persistAnswer(game.sessionId, q.id, selectedText, _questionIndex);
  }

  Future<void> _persistAnswer(
    String sessionId,
    String itemId,
    String answer,
    int questionIndex,
  ) async {
    if (sessionId.isEmpty || _isSavingAnswer) return;
    setState(() {
      _isSavingAnswer = true;
      _answerSaveError = null;
    });
    final feedback = await context.read<GamesProvider>().saveAnswer(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
    );
    if (!mounted) return;
    setState(() {
      _isSavingAnswer = false;
      if (feedback == null) {
        _answerSaveError = 'save_failed';
        return;
      }
      final prevCorrect = _answerCorrectness[questionIndex];
      if (prevCorrect == null) {
        if (feedback.isCorrect) _correctCount++;
      } else if (prevCorrect != feedback.isCorrect) {
        _correctCount += feedback.isCorrect ? 1 : -1;
      }
      _answerCorrectness[questionIndex] = feedback.isCorrect;
      if (feedback.correctAnswer.isNotEmpty) {
        _resolvedCorrectAnswers[questionIndex] = feedback.correctAnswer;
      }
      _explanationDetails[questionIndex] = feedback.explanation;
      _answerSaveError = null;
    });
  }

  void _retryCurrentAnswerSave() {
    final game = context.read<GamesProvider>().fillBlank;
    if (game == null) return;
    final question = game.questions[_questionIndex];
    _persistAnswer(
      game.sessionId,
      question.id,
      _submittedAnswers[question.id] ?? '',
      _questionIndex,
    );
  }

  void _previousQuestion() {
    if (_questionIndex <= 0 || _isFinishing) return;
    _timer?.cancel();
    setState(() => _questionIndex--);
    _loadCurrentQuestion();
  }

  void _nextQuestion() {
    if (!mounted || _isFinishing) return;
    final game = context.read<GamesProvider>().fillBlank;
    if (game == null) return;
    if (_questionIndex + 1 >= game.questions.length) {
      _finishGame();
      return;
    }
    _timer?.cancel();
    setState(() => _questionIndex++);
    _loadCurrentQuestion();
  }

  Future<void> _abandonGame() async {
    if (_isFinishing) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('games.exitTitle'.tr()),
        content: Text('games.exitXpByQuestions'.tr()),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text('games.keepPlaying'.tr()),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text('games.exit'.tr()),
          ),
        ],
      ),
    );
    if (confirmed != true || !mounted || _isFinishing) return;
    _isFinishing = true;
    _timer?.cancel();
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank;
    if (game != null) {
      await provider.completeGame(
        gameType: GameType.fillBlank,
        score: _correctCount,
        totalQuestions: game.questions.length,
        correctAnswers: _correctCount,
        answers: [
          for (final q in game.questions)
            {'id': q.id, 'answer': _submittedAnswers[q.id] ?? ''},
        ],
      );
    }
    if (mounted) Navigator.of(context).pop();
  }

  void _finishGame() async {
    if (_isFinishing) return;
    _isFinishing = true;
    _timer?.cancel();
    final provider = context.read<GamesProvider>();
    final game = provider.fillBlank!;
    if (game.questions.isNotEmpty &&
        _correctCount / game.questions.length >= 0.6) {
      _confettiController.play();
      await Future.delayed(const Duration(milliseconds: 1200));
    }
    if (!mounted) return;
    final xpResult = await provider.completeGame(
      gameType: GameType.fillBlank,
      score: _correctCount * _scoreMultiplier,
      totalQuestions: game.questions.length,
      correctAnswers: _correctCount,
      answers: [
        for (final question in game.questions)
          {'id': question.id, 'answer': _submittedAnswers[question.id] ?? ''},
      ],
    );
    if (!mounted) return;
    final encountered = <GameEncounterWord>[];
    final reviewList = <GameEncounterWord>[];
    final missedIds = <String>[];
    for (var i = 0; i < game.questions.length; i++) {
      final q = game.questions[i];
      final ok = _answerCorrectness[i] ?? false;
      final flagged = provider.isFlaggedForReview(q.id);
      final needsReview = !ok || flagged;
      final effectiveCorrect =
          _resolvedCorrectAnswers[i] ?? q.correctAnswer;
      final item = GameEncounterWord(
        id: q.id,
        word: effectiveCorrect.isNotEmpty ? effectiveCorrect : q.sentence,
        definition: q.sentence,
        cefrLevel: q.cefrLevel,
        isCorrect: ok,
        needsReview: needsReview,
      );
      encountered.add(item);
      if (needsReview) {
        reviewList.add(item);
        if (q.id.isNotEmpty) missedIds.add(q.id);
      }
    }
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(
        builder: (_) => GameResultScreen(
          result: GameResult(
            gameType: GameType.fillBlank,
            cefrLevel: game.cefrLevel,
            score: _correctCount * _scoreMultiplier,
            totalQuestions: game.questions.length,
            correctAnswers: _correctCount,
            xpEarned: xpResult?.xpAwarded ?? 0,
            gemsEarned: xpResult?.gemsAwarded ?? 0,
            durationSeconds: 0,
            xpResult: xpResult,
            sessionId: game.sessionId,
            roundMode: xpResult?.roundMode ?? game.roundMode,
            topic: widget.topic,
            encounteredWords:
                (xpResult?.encounteredWords.isNotEmpty ?? false)
                    ? xpResult!.encounteredWords
                    : encountered,
            reviewWords:
                (xpResult?.reviewWords.isNotEmpty ?? false)
                    ? xpResult!.reviewWords
                    : reviewList,
            missedWordIds: missedIds,
            allWordIds: game.questions
                .map((q) => (q.questionKey != null && q.questionKey!.isNotEmpty)
                    ? q.questionKey!
                    : q.id)
                .where((id) => id.isNotEmpty)
                .toList(),
          ),
          xpResult: xpResult,
          screenBuilder: (
            gameType, {
            mode = 'new',
            sourceSessionId,
            wordIds,
            level,
            topic,
            variant,
            difficulty,
          }) =>
              GameResultScreen.buildGameScreen(
                gameType,
                mode: mode,
                sourceSessionId: sourceSessionId,
                wordIds: wordIds,
                level: level,
                topic: topic,
                variant: variant,
                difficulty: difficulty,
              ) ??
              FillBlankScreen(
                mode: mode,
                sourceSessionId: sourceSessionId,
                wordIds: wordIds,
                level: level,
                topic: topic,
              ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop) _abandonGame();
      },
      child: Consumer<GamesProvider>(
        builder: (context, provider, _) {
          if (provider.isLoading) {
            return const Scaffold(
              body: Center(child: LottieLoadingWidget.medium()),
            );
          }
          final game = provider.fillBlank;
          if (provider.error != null) {
            return GameLoadState(
              message: 'games.loadFailed'.tr(),
              onRetry: _loadGame,
            );
          }
          if (game == null || game.questions.isEmpty) {
            return GameLoadState(
              message: 'games.emptyGame'.tr(),
              onRetry: _loadGame,
            );
          }
          if (!_gameLoaded) {
            return const Scaffold(
              body: Center(child: LottieLoadingWidget.medium()),
            );
          }
          final q = game.questions[_questionIndex];
          final isQuestionAnswered = _answeredIndices.contains(_questionIndex);
          final savedSelectedIndex = _selectedIndices[_questionIndex];
          final effectiveCorrect =
              _resolvedCorrectAnswers[_questionIndex] ?? q.correctAnswer;
          final explanation =
              _explanationDetails[_questionIndex] ??
              (q.explanationDetail.summary.isNotEmpty
                  ? q.explanationDetail
                  : GameExplanation(
                      summary: q.explanation,
                      rule: q.grammarTip,
                      example: effectiveCorrect.isNotEmpty
                          ? q.sentence.replaceAll('___', effectiveCorrect)
                          : '',
                    ));

          final u = context.universe;
          final isWinter = u.isChristmasWinter;
          return ChristmasGameArenaWrapper(
            child: Scaffold(
            backgroundColor: isWinter ? Colors.transparent : null,
            appBar: AppBar(
              backgroundColor: isWinter
                  ? u.headerGlassSurface
                  : Theme.of(context).colorScheme.surface,
              elevation: 0,
              title: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (isWinter) ...[
                    Icon(Icons.ac_unit_rounded, size: 16, color: u.teal),
                    const SizedBox(width: 6),
                  ],
                  Text(
                    'fillBlank.questionProgress'.tr(
                      namedArgs: {
                        'current': '${_questionIndex + 1}',
                        'total': '${game.questions.length}',
                      },
                    ),
                    style: TextStyle(
                      color: isWinter
                          ? u.textPrimary
                          : Theme.of(context).colorScheme.onSurface,
                    ),
                  ),
                ],
              ),
              centerTitle: true,
              actions: [
                IconButton(
                  icon: const Icon(Icons.tune_rounded),
                  tooltip: 'Đổi chế độ',
                  onPressed: _switchMode,
                ),
              ],
            ),
            body: Stack(
              children: [
                Column(
                  children: [
                    // Question progress indicator
                    Padding(
                      padding: const EdgeInsets.only(top: 8, bottom: 6),
                      child: GameQuestionProgress(
                        currentIndex: _questionIndex,
                        total: game.questions.length,
                        answeredIndices: _answeredIndices,
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 4,
                      ),
                      child: GamePowerUpTray(
                        availableTypes: _fillBlankPowerUps,
                        enabled: !isQuestionAnswered,
                        onUse: _onPowerUpUsed,
                      ),
                    ),
                    if (_luckyCloverActive)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 6),
                        child: ActivePowerUpBadge(
                          itemType: ShopItemEntity.effectLuckyClover,
                          label: 'games.luckyCloverActive'.tr(),
                        ),
                      ),
                    // Timer bar (only ticking if unanswered)
                    if (!isQuestionAnswered)
                      Padding(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 6,
                        ),
                        child: Row(
                          children: [
                            const Icon(
                              Icons.timer_outlined,
                              size: 16,
                              color: AppColors.primary,
                            ),
                            const SizedBox(width: 6),
                            Expanded(
                              child: LinearProgressIndicator(
                                value: _timeLeft / game.timerSecondsPerQuestion,
                                backgroundColor: Theme.of(
                                  context,
                                ).colorScheme.surfaceContainerHighest,
                                color: _timeLeft > 5
                                    ? AppColors.primary
                                    : AppColors.errorBright,
                                minHeight: 6,
                              ),
                            ),
                            const SizedBox(width: 6),
                            Text(
                              'fillBlank.timerFormat'.tr(
                                namedArgs: {'seconds': '$_timeLeft'},
                              ),
                              style: TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 13,
                                color: _timeLeft > 5
                                    ? Theme.of(
                                        context,
                                      ).colorScheme.onSurfaceVariant
                                    : AppColors.errorBright,
                              ),
                            ),
                          ],
                        ),
                      ),
                    Expanded(
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            GamePoolNoticeBanner(
                              poolMeta: game.poolMetadata,
                              onSwitchMode: _switchMode,
                            ),
                            // Question sentence card
                            Container(
                              width: double.infinity,
                              padding: const EdgeInsets.all(20),
                              decoration: BoxDecoration(
                                color: Theme.of(context).colorScheme.surface,
                                borderRadius: BorderRadius.circular(16),
                                boxShadow: [
                                  BoxShadow(
                                    color: Theme.of(context).colorScheme.shadow
                                        .withValues(alpha: 0.06),
                                    blurRadius: 8,
                                  ),
                                ],
                              ),
                              child: Text(
                                q.sentence,
                                style: TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.w600,
                                  color: Theme.of(
                                    context,
                                  ).colorScheme.onSurface,
                                  height: 1.5,
                                ),
                              ),
                            ),
                            const SizedBox(height: 16),
                            // Options grid
                            GridView.count(
                              physics: const NeverScrollableScrollPhysics(),
                              shrinkWrap: true,
                              crossAxisCount: 2,
                              mainAxisSpacing: 12,
                              crossAxisSpacing: 12,
                              childAspectRatio: 2.4,
                              children: List.generate(q.options.length, (i) {
                                final eliminated = _eliminatedIndices.contains(
                                  i,
                                );
                                Color bg = Theme.of(
                                  context,
                                ).colorScheme.surface;
                                Color border = Theme.of(
                                  context,
                                ).colorScheme.outlineVariant;
                                Color text = Theme.of(
                                  context,
                                ).colorScheme.onSurface;

                                if (isQuestionAnswered &&
                                    effectiveCorrect.isNotEmpty) {
                                  if (q.options[i] == effectiveCorrect) {
                                    bg = AppColors.greenSuccess.withValues(
                                      alpha: 0.12,
                                    );
                                    border = AppColors.greenSuccess;
                                    text = AppColors.greenSuccess;
                                  } else if (i == savedSelectedIndex) {
                                    bg = Colors.red.withValues(alpha: 0.12);
                                    border = AppColors.errorBright;
                                    text = AppColors.errorBright;
                                  }
                                } else if (isQuestionAnswered &&
                                    i == savedSelectedIndex) {
                                  bg = AppColors.primary.withValues(alpha: 0.12);
                                  border = AppColors.primary;
                                  text = AppColors.primary;
                                } else if (_selectedIndex == i) {
                                  bg = AppColors.primary.withValues(alpha: 0.1);
                                  border = AppColors.primary;
                                  text = AppColors.primary;
                                } else if (eliminated) {
                                  bg = Theme.of(
                                    context,
                                  ).colorScheme.surfaceContainerHighest;
                                  text = Theme.of(context)
                                      .colorScheme
                                      .onSurfaceVariant
                                      .withValues(alpha: 0.4);
                                }

                                return GestureDetector(
                                  onTap: (isQuestionAnswered || eliminated)
                                      ? null
                                      : () => _selectAnswer(i),
                                  child: AnimatedContainer(
                                    duration: const Duration(milliseconds: 200),
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 12,
                                    ),
                                    decoration: BoxDecoration(
                                      color: bg,
                                      borderRadius: BorderRadius.circular(12),
                                      border: Border.all(
                                        color: border,
                                        width: 1.5,
                                      ),
                                    ),
                                    alignment: Alignment.center,
                                    child: Text(
                                      q.options[i],
                                      style: TextStyle(
                                        fontWeight: FontWeight.w600,
                                        fontSize: 14,
                                        color: text,
                                      ),
                                      textAlign: TextAlign.center,
                                    ),
                                  ),
                                );
                              }),
                            ),
                            // Detailed Explanation Card
                            if (isQuestionAnswered) ...[
                              const SizedBox(height: 16),
                              if (_answerCorrectness.containsKey(
                                _questionIndex,
                              ))
                                GameAnswerExplanationCard(
                                  isCorrect:
                                      _answerCorrectness[_questionIndex] ??
                                      false,
                                  selectedAnswer:
                                      _chosenAnswers[_questionIndex] ?? '',
                                  correctAnswer: effectiveCorrect,
                                  explanation: explanation,
                                  fallbackRule: q.grammarTip,
                                  fallbackExample: effectiveCorrect.isNotEmpty
                                      ? q.sentence.replaceAll(
                                          '___',
                                          effectiveCorrect,
                                        )
                                      : '',
                                  questionPrompt: q.sentence,
                                  isSavedToNotebook: provider.isSavedInNotebook(
                                    q.id,
                                  ),
                                  isFlaggedForReview: provider
                                      .isFlaggedForReview(q.id),
                                  onSaveToNotebook: () {
                                    provider.saveToNotebook(
                                      itemId: q.id,
                                      gameType: GameType.fillBlank,
                                      question: q.sentence,
                                      selectedAnswer:
                                          _chosenAnswers[_questionIndex] ?? '',
                                      correctAnswer: effectiveCorrect,
                                      explanation:
                                          explanation.summary.isNotEmpty
                                          ? explanation.summary
                                          : q.grammarTip,
                                    );
                                  },
                                  onToggleReviewFlag: () {
                                    provider.toggleReviewFlag(q.id);
                                  },
                                )
                              else if (_isSavingAnswer)
                                const Padding(
                                  padding: EdgeInsets.symmetric(vertical: 12),
                                  child: Center(
                                    child: Text(
                                      'Đang chấm đáp án & tạo giải thích chi tiết...',
                                    ),
                                  ),
                                ),
                              GameAnswerSaveStatus(
                                isSaving: _isSavingAnswer,
                                error: _answerSaveError,
                                onRetry: _retryCurrentAnswerSave,
                              ),
                            ],
                            const SizedBox(height: 20),
                            // Navigation Buttons (Previous & Next)
                            GameQuestionNavigation(
                              canGoPrevious: _questionIndex > 0,
                              canGoNext:
                                  isQuestionAnswered &&
                                  !_isSavingAnswer &&
                                  _answerSaveError == null,
                              isLastQuestion:
                                  _questionIndex == game.questions.length - 1,
                              isBusy:
                                  _isFinishing ||
                                  _isSavingAnswer ||
                                  _answerSaveError != null,
                              onPrevious: _previousQuestion,
                              onNext: _nextQuestion,
                            ),
                            const SizedBox(height: 16),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
                // Confetti overlay
                Align(
                  alignment: Alignment.topCenter,
                  child: ConfettiWidget(
                    confettiController: _confettiController,
                    blastDirectionality: BlastDirectionality.explosive,
                    numberOfParticles: 20,
                    gravity: 0.4,
                    colors: const [
                      AppColors.primary,
                      Colors.yellow,
                      AppColors.greenSuccessBright,
                      AppColors.orange,
                    ],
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
}
