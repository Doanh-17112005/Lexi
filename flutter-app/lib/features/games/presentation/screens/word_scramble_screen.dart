import 'dart:async';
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

const _wordScramblePowerUps = [
  ShopItemEntity.effectTimeFreeze,
  ShopItemEntity.effectExtraTime,
  ShopItemEntity.effectSkipToken,
  ShopItemEntity.effectRevealHint,
  ShopItemEntity.effectTranslateHint,
  ShopItemEntity.effectScoreMultiplier,
];

/// Word Scramble game screen.
///
/// Players unscramble letters to form target English vocabulary words.
/// Features interactive letter slots, hints, step-by-step navigation,
/// and comprehensive vocabulary explanations.
class WordScrambleScreen extends StatefulWidget {
  final String mode;
  final String? sourceSessionId;
  final List<String>? wordIds;
  final String? level;
  final String? topic;
  final String? difficulty;

  const WordScrambleScreen({
    super.key,
    this.mode = 'new',
    this.sourceSessionId,
    this.wordIds,
    this.level,
    this.topic,
    this.difficulty,
  });

  @override
  State<WordScrambleScreen> createState() => _WordScrambleScreenState();
}

class _WordScrambleScreenState extends State<WordScrambleScreen> {
  late ConfettiController _confettiController;
  Timer? _timer;
  int _currentWordIndex = 0;
  int _timeLeft = 60;
  int _correctCount = 0;
  bool _showHint = false;
  String? _translationReveal;
  bool _wordAnswered = false;
  bool _gameLoaded = false;
  bool _isFinishing = false;
  bool _isSavingAnswer = false;
  bool _restoredSession = false;
  String? _answerSaveError;
  String? _xpPopup;
  int _scoreMultiplier = 1;

  late List<String?> _answerSlots;
  late List<String> _poolLetters;
  late List<bool> _slotCorrect;
  late List<bool> _slotWrong;

  final Map<String, String> _submittedAnswers = {};
  final Set<int> _answeredIndices = {};
  final Map<int, bool> _wordSolved = {};
  final Map<int, GameExplanation> _explanations = {};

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
    await context.read<GamesProvider>().loadWordScramble(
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
    if (mounted) _loadCurrentWord();
  }

  Future<void> _switchMode() async {
    if (_isFinishing) return;
    final provider = context.read<GamesProvider>();
    final selection = await showGameModeSwitcherSheet(
      context,
      gameType: GameType.wordScramble,
      currentLevel: provider.selectedLevel,
      currentDifficulty: provider.selectedDifficulty,
      currentTopic: provider.selectedTopic ?? widget.topic,
    );
    if (selection == null || !mounted) return;
    _timer?.cancel();
    setState(() {
      _currentWordIndex = 0;
      _correctCount = 0;
      _gameLoaded = false;
      _wordAnswered = false;
      _restoredSession = false;
      _submittedAnswers.clear();
      _answeredIndices.clear();
      _wordSolved.clear();
      _explanations.clear();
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

  void _loadCurrentWord() {
    final provider = context.read<GamesProvider>();
    final game = provider.wordScramble;
    if (game == null || game.words.isEmpty) return;
    _restoreSessionAnswers(provider, game);

    if (_answeredIndices.contains(_currentWordIndex)) {
      _timer?.cancel();
      final word = game.words[_currentWordIndex];
      final solved = _wordSolved[_currentWordIndex] ?? false;
      final submitted = _submittedAnswers[word.wordId] ?? '';
      setState(() {
        _gameLoaded = true;
        _wordAnswered = true;
        _showHint = true;
        _translationReveal = word.vietnameseTranslation;
        _applyAnsweredSlots(
          submitted: submitted,
          targetWord: word.word,
          isCorrect: solved,
        );
      });
    } else {
      _initWord();
    }
  }

  void _restoreSessionAnswers(GamesProvider provider, WordScrambleGame game) {
    if (_restoredSession) return;
    _restoredSession = true;
    for (var index = 0; index < game.words.length; index++) {
      final word = game.words[index];
      final feedback = provider.sessionAnswers[word.wordId];
      if (feedback == null) continue;
      _submittedAnswers[word.wordId] = feedback.answer;
      _wordSolved[index] = feedback.isCorrect;
      _explanations[index] = feedback.explanation;
      _answeredIndices.add(index);
      if (feedback.isCorrect) _correctCount++;
    }
    if (_answeredIndices.isNotEmpty) {
      _currentWordIndex = List.generate(game.words.length, (index) => index)
          .firstWhere(
            (index) => !_answeredIndices.contains(index),
            orElse: () => game.words.length - 1,
          );
    }
  }

  void _initWord() {
    final game = context.read<GamesProvider>().wordScramble;
    if (game == null || _currentWordIndex >= game.words.length) return;
    final word = game.words[_currentWordIndex];
    setState(() {
      _gameLoaded = true;
      _wordAnswered = false;
      _showHint = false;
      _translationReveal = null;
      _xpPopup = null;
      _answerSlots = List<String?>.filled(word.word.length, null);
      _slotCorrect = List<bool>.filled(word.word.length, false);
      _slotWrong = List<bool>.filled(word.word.length, false);
      _poolLetters = List<String>.from(word.shuffledLetters);
    });
    _startTimer(game.timerSeconds);
  }

  void _onPowerUpUsed(String itemType, Map<String, dynamic> effects) {
    if (_wordAnswered) return;
    final game = context.read<GamesProvider>().wordScramble;
    if (game == null) return;
    final word = game.words[_currentWordIndex];
    switch (itemType) {
      case ShopItemEntity.effectTimeFreeze:
      case ShopItemEntity.effectExtraTime:
        final seconds = (effects['seconds'] as num?)?.toInt() ?? 10;
        setState(
          () => _timeLeft = (_timeLeft + seconds).clamp(0, game.timerSeconds),
        );
        break;
      case ShopItemEntity.effectSkipToken:
        _skipWord();
        break;
      case ShopItemEntity.effectRevealHint:
        _revealLetter(word);
        break;
      case ShopItemEntity.effectTranslateHint:
        setState(() => _translationReveal = word.vietnameseTranslation);
        break;
      case ShopItemEntity.effectScoreMultiplier:
        final multiplier = (effects['multiplier'] as num?)?.toInt() ?? 2;
        setState(() => _scoreMultiplier = multiplier);
        break;
    }
  }

  void _applyAnsweredSlots({
    required String submitted,
    required String targetWord,
    required bool isCorrect,
  }) {
    final targetLetters = targetWord.trim().toUpperCase().split('');
    final submittedLetters = submitted.trim().toUpperCase().split('');
    _poolLetters = List<String>.filled(targetLetters.length, '');
    if (submittedLetters.isEmpty) {
      _answerSlots = List<String?>.filled(targetLetters.length, null);
      _slotCorrect = List<bool>.filled(targetLetters.length, false);
      _slotWrong = List<bool>.filled(targetLetters.length, false);
      return;
    }

    _answerSlots = List<String?>.generate(
      targetLetters.length,
      (i) => i < submittedLetters.length ? submittedLetters[i] : null,
    );
    if (isCorrect) {
      _slotCorrect = List<bool>.filled(targetLetters.length, true);
      _slotWrong = List<bool>.filled(targetLetters.length, false);
      return;
    }

    _slotCorrect = List<bool>.generate(
      targetLetters.length,
      (i) => i < submittedLetters.length && submittedLetters[i] == targetLetters[i],
    );
    _slotWrong = List<bool>.generate(
      targetLetters.length,
      (i) => i >= submittedLetters.length || submittedLetters[i] != targetLetters[i],
    );
  }

  void _revealLetter(ScrambleWord word) {
    final correctLetters = word.word.toUpperCase().split('');
    final emptySlot = _answerSlots.indexWhere((s) => s == null);
    if (emptySlot == -1) return;
    final neededLetter = correctLetters[emptySlot];
    final poolIdx = _poolLetters.indexWhere((l) => l == neededLetter);
    if (poolIdx == -1) return;
    setState(() {
      _poolLetters[poolIdx] = '';
      _answerSlots[emptySlot] = neededLetter;
    });
  }

  void _startTimer(int seconds) {
    _timer?.cancel();
    _timeLeft = seconds;
    _timer = Timer.periodic(const Duration(seconds: 1), (t) {
      if (!mounted) {
        t.cancel();
        return;
      }
      setState(() => _timeLeft--);
      if (_timeLeft <= 0) {
        t.cancel();
        _skipWord();
      }
    });
  }

  void _tapPool(int index) {
    if (_wordAnswered || _answeredIndices.contains(_currentWordIndex)) return;
    final letter = _poolLetters[index];
    if (letter.isEmpty) return;
    final slotIdx = _answerSlots.indexWhere((s) => s == null);
    if (slotIdx == -1) return;
    setState(() {
      _poolLetters[index] = '';
      _answerSlots[slotIdx] = letter;
    });
  }

  void _tapSlot(int index) {
    if (_wordAnswered || _answeredIndices.contains(_currentWordIndex)) return;
    final letter = _answerSlots[index];
    if (letter == null || letter.isEmpty) return;
    final poolIdx = _poolLetters.indexWhere((l) => l.isEmpty);
    setState(() {
      _answerSlots[index] = null;
      if (poolIdx != -1) {
        _poolLetters[poolIdx] = letter;
      } else {
        _poolLetters.add(letter);
      }
    });
  }

  void _clearAnswerSlots() {
    if (_wordAnswered || _answeredIndices.contains(_currentWordIndex)) return;
    final game = context.read<GamesProvider>().wordScramble;
    if (game == null || _currentWordIndex >= game.words.length) return;
    final word = game.words[_currentWordIndex];
    setState(() {
      _answerSlots = List<String?>.filled(word.word.length, null);
      _slotCorrect = List<bool>.filled(word.word.length, false);
      _slotWrong = List<bool>.filled(word.word.length, false);
      _poolLetters = List<String>.from(word.shuffledLetters);
    });
  }

  void _checkAnswer() {
    if (_wordAnswered || _answeredIndices.contains(_currentWordIndex)) return;
    if (_answerSlots.any((s) => s == null)) return;
    final provider = context.read<GamesProvider>();
    final game = provider.wordScramble;
    if (game == null) return;
    final word = game.words[_currentWordIndex];
    final answer = _answerSlots.map((s) => s ?? '').join().trim().toLowerCase();
    final correct = word.word.trim().toLowerCase();

    final isCorrect = answer == correct;
    _timer?.cancel();
    _submittedAnswers[word.wordId] = answer;
    _answeredIndices.add(_currentWordIndex);
    _wordSolved[_currentWordIndex] = isCorrect;
    if (isCorrect) _correctCount++;

    _explanations[_currentWordIndex] = GameExplanation(
      summary:
          '${'games.correctAnswer'.tr()}: ${word.word} (${word.ipaPronunciation ?? ''}) - ${word.vietnameseTranslation ?? word.definition}',
      correctAnswer: word.word,
      rule: word.definition,
      whyCorrect: word.definition,
      vietnameseTranslation: word.vietnameseTranslation ?? '',
      vietnameseMeaning: word.vietnameseTranslation ?? '',
      ipa: word.ipaPronunciation ?? '',
      cefrLevel: word.cefrLevel,
      example: word.exampleSentence ?? word.hint,
      bilingualExamples: (word.exampleSentence ?? '').isNotEmpty
          ? [GameExampleItem(en: word.exampleSentence!)]
          : const [],
    );

    setState(() {
      _applyAnsweredSlots(
        submitted: answer,
        targetWord: word.word,
        isCorrect: isCorrect,
      );
      _wordAnswered = true;
      _xpPopup = isCorrect ? '+${word.xpValue * _scoreMultiplier} XP' : null;
    });
    if (isCorrect) _confettiController.play();
    _persistAnswer(game.sessionId, word.wordId, answer, _currentWordIndex);
  }

  void _previousWord() {
    if (_currentWordIndex <= 0 || _isFinishing) return;
    _timer?.cancel();
    setState(() => _currentWordIndex--);
    _loadCurrentWord();
  }

  void _nextWord() {
    if (!mounted || _isFinishing) return;
    final game = context.read<GamesProvider>().wordScramble;
    if (game == null) return;
    if (_currentWordIndex + 1 >= game.words.length) {
      _finishGame();
      return;
    }
    _timer?.cancel();
    setState(() => _currentWordIndex++);
    _loadCurrentWord();
  }

  void _skipWord() {
    if (_wordAnswered || _answeredIndices.contains(_currentWordIndex)) return;
    _timer?.cancel();
    final provider = context.read<GamesProvider>();
    final game = provider.wordScramble;
    if (game == null) return;
    final word = game.words[_currentWordIndex];

    _submittedAnswers[word.wordId] = '';
    _answeredIndices.add(_currentWordIndex);
    _wordSolved[_currentWordIndex] = false;

    final explanation = GameExplanation(
      summary:
          '${'games.correctAnswer'.tr()}: ${word.word} (${word.ipaPronunciation ?? ''}) - ${word.vietnameseTranslation ?? word.definition}',
      correctAnswer: word.word,
      rule: word.definition,
      whyCorrect: word.definition,
      vietnameseTranslation: word.vietnameseTranslation ?? '',
      vietnameseMeaning: word.vietnameseTranslation ?? '',
      ipa: word.ipaPronunciation ?? '',
      cefrLevel: word.cefrLevel,
      example: word.exampleSentence ?? word.hint,
      bilingualExamples: (word.exampleSentence ?? '').isNotEmpty
          ? [GameExampleItem(en: word.exampleSentence!)]
          : const [],
    );
    _explanations[_currentWordIndex] = explanation;

    setState(() {
      _wordAnswered = true;
      _applyAnsweredSlots(
        submitted: '',
        targetWord: word.word,
        isCorrect: false,
      );
    });

    _persistAnswer(game.sessionId, word.wordId, '', _currentWordIndex);
  }

  Future<void> _persistAnswer(
    String sessionId,
    String itemId,
    String answer,
    int wordIndex,
  ) async {
    if (sessionId.isEmpty || _isSavingAnswer) return;
    setState(() {
      _isSavingAnswer = true;
      _answerSaveError = null;
    });
    final provider = context.read<GamesProvider>();
    final feedback = await provider.saveAnswer(
      sessionId: sessionId,
      itemId: itemId,
      answer: answer,
    );
    if (!mounted) return;
    final game = provider.wordScramble;
    setState(() {
      _isSavingAnswer = false;
      if (feedback == null) {
        _answerSaveError = 'save_failed';
        return;
      }
      final wasCorrect = _wordSolved[wordIndex] ?? false;
      if (wasCorrect != feedback.isCorrect) {
        _correctCount += feedback.isCorrect ? 1 : -1;
      }
      _wordSolved[wordIndex] = feedback.isCorrect;
      _explanations[wordIndex] = feedback.explanation;
      if (game != null &&
          wordIndex == _currentWordIndex &&
          wordIndex < game.words.length) {
        _applyAnsweredSlots(
          submitted: _submittedAnswers[itemId] ?? answer,
          targetWord: game.words[wordIndex].word,
          isCorrect: feedback.isCorrect,
        );
      }
      _answerSaveError = null;
    });
  }

  void _retryCurrentAnswerSave() {
    final game = context.read<GamesProvider>().wordScramble;
    if (game == null) return;
    final word = game.words[_currentWordIndex];
    _persistAnswer(
      game.sessionId,
      word.wordId,
      _submittedAnswers[word.wordId] ?? '',
      _currentWordIndex,
    );
  }

  Future<void> _abandonGame() async {
    if (_isFinishing) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('games.exitTitle'.tr()),
        content: Text('games.exitXpByWords'.tr()),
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
    final game = provider.wordScramble;
    await provider.completeGame(
      gameType: GameType.wordScramble,
      score: _correctCount,
      totalQuestions: game?.words.length ?? 0,
      correctAnswers: _correctCount,
      answers: [
        for (final word in game?.words ?? <ScrambleWord>[])
          {'id': word.wordId, 'answer': _submittedAnswers[word.wordId] ?? ''},
      ],
    );
    if (mounted) Navigator.of(context).pop();
  }

  void _finishGame() async {
    if (_isFinishing) return;
    _isFinishing = true;
    _timer?.cancel();
    final provider = context.read<GamesProvider>();
    final game = provider.wordScramble;
    final xpResult = await provider.completeGame(
      gameType: GameType.wordScramble,
      score: _correctCount,
      totalQuestions: game?.words.length ?? 0,
      correctAnswers: _correctCount,
      answers: [
        for (final word in game?.words ?? <ScrambleWord>[])
          {'id': word.wordId, 'answer': _submittedAnswers[word.wordId] ?? ''},
      ],
    );
    if (!mounted) return;
    final words = game?.words ?? <ScrambleWord>[];
    final encountered = <GameEncounterWord>[];
    final reviewList = <GameEncounterWord>[];
    final missedIds = <String>[];
    for (var i = 0; i < words.length; i++) {
      final w = words[i];
      final ok = _wordSolved[i] ?? false;
      final flagged = provider.isFlaggedForReview(w.wordId);
      final needsReview = !ok || flagged;
      final item = GameEncounterWord(
        id: w.wordId,
        word: w.word,
        vietnameseTranslation: w.vietnameseTranslation,
        cefrLevel: w.cefrLevel,
        definition: w.definition,
        ipaPronunciation: w.ipaPronunciation,
        isCorrect: ok,
        needsReview: needsReview,
      );
      encountered.add(item);
      if (needsReview) {
        reviewList.add(item);
        if (w.wordId.isNotEmpty) missedIds.add(w.wordId);
      }
    }
    final result = GameResult(
      gameType: GameType.wordScramble,
      cefrLevel: game?.cefrLevel ?? provider.selectedLevel,
      score: _correctCount,
      totalQuestions: words.length,
      correctAnswers: _correctCount,
      xpEarned: xpResult?.xpAwarded ?? 0,
      gemsEarned: xpResult?.gemsAwarded ?? 0,
      durationSeconds: 0,
      xpResult: xpResult,
      sessionId: game?.sessionId,
      roundMode: xpResult?.roundMode ?? game?.roundMode ?? widget.mode,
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
      allWordIds: words
          .map((w) => w.wordId)
          .where((id) => id.isNotEmpty)
          .toList(),
    );
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(
        builder: (_) => GameResultScreen(
          result: result,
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
              WordScrambleScreen(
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

  Widget _buildLetterSlotTile({
    Key? key,
    required String letter,
    required Color backgroundColor,
    required Color borderColor,
    required Color textColor,
  }) {
    return AnimatedContainer(
      key: key,
      duration: const Duration(milliseconds: 150),
      width: 42,
      height: 48,
      margin: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: backgroundColor,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: borderColor, width: 1.5),
      ),
      alignment: Alignment.center,
      child: Text(
        letter,
        style: TextStyle(
          fontWeight: FontWeight.bold,
          fontSize: 18,
          color: textColor,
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
      child: Stack(
        alignment: Alignment.topCenter,
        children: [
          Consumer<GamesProvider>(
            builder: (context, provider, _) {
              if (provider.isLoading) {
                return const Scaffold(
                  body: Center(child: LottieLoadingWidget.medium()),
                );
              }
              final game = provider.wordScramble;
              if (provider.error != null) {
                return GameLoadState(
                  message: 'games.loadFailed'.tr(),
                  onRetry: _loadGame,
                );
              }
              if (game == null || game.words.isEmpty) {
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
              final word = game.words[_currentWordIndex];
              final isWordAnswered = _answeredIndices.contains(
                _currentWordIndex,
              );
              final isCorrect = _wordSolved[_currentWordIndex] ?? false;
              final explanation =
                  _explanations[_currentWordIndex] ??
                  GameExplanation(
                    summary: '${'games.correctAnswer'.tr()}: ${word.word}',
                    rule: word.definition,
                    example: word.exampleSentence ?? word.hint,
                  );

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
                        'wordScramble.wordProgress'.tr(
                          namedArgs: {
                            'current': '${_currentWordIndex + 1}',
                            'total': '${game.words.length}',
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
                    if (!isWordAnswered)
                      Padding(
                        padding: const EdgeInsets.only(right: 12),
                        child: Center(
                          child: _TimerDisplay(
                            timeLeft: _timeLeft,
                            total: game.timerSeconds,
                          ),
                        ),
                      ),
                  ],
                ),
                body: Column(
                  children: [
                    // Word progress dots
                    Padding(
                      padding: const EdgeInsets.only(top: 8, bottom: 6),
                      child: GameQuestionProgress(
                        currentIndex: _currentWordIndex,
                        total: game.words.length,
                        answeredIndices: _answeredIndices,
                      ),
                    ),
                    Expanded(
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 20,
                          vertical: 12,
                        ),
                        child: Column(
                          children: [
                            GamePoolNoticeBanner(
                              poolMeta: game.poolMetadata,
                              onSwitchMode: _switchMode,
                            ),
                            GamePowerUpTray(
                              availableTypes: _wordScramblePowerUps,
                              enabled: !isWordAnswered,
                              onUse: _onPowerUpUsed,
                            ),
                            const SizedBox(height: 8),
                            if (_xpPopup != null) _XpPopup(text: _xpPopup!),
                            const SizedBox(height: 4),
                            // Hint card
                            _HintCard(word: word, showHint: _showHint),
                            if (_translationReveal != null)
                              Padding(
                                padding: const EdgeInsets.only(top: 8),
                                child: _TranslationBanner(
                                  text: _translationReveal!,
                                ),
                              ),
                            const SizedBox(height: 16),
                            if (!isWordAnswered ||
                                (_submittedAnswers[word.wordId] ?? '')
                                    .trim()
                                    .isNotEmpty) ...[
                              Text(
                                'wordScramble.yourAnswerLabel'.tr(),
                                style: TextStyle(
                                  color: Theme.of(
                                    context,
                                  ).colorScheme.onSurfaceVariant,
                                  fontSize: 13,
                                ),
                              ),
                              const SizedBox(height: 6),
                              Wrap(
                                alignment: WrapAlignment.center,
                                children: List.generate(_answerSlots.length, (i) {
                                  final slotColor = _slotCorrect[i]
                                      ? AppColors.greenSuccess
                                      : _slotWrong[i]
                                      ? AppColors.errorDark
                                      : Theme.of(context).colorScheme.surface;
                                  final borderColor = _slotCorrect[i]
                                      ? AppColors.greenSuccess
                                      : _slotWrong[i]
                                      ? AppColors.errorDark
                                      : _answerSlots[i] != null
                                      ? AppColors.primary
                                      : Theme.of(
                                          context,
                                        ).colorScheme.outlineVariant;
                                  final textColor =
                                      (_slotCorrect[i] || _slotWrong[i])
                                      ? Colors.white
                                      : Theme.of(context).colorScheme.onSurface;
                                  return GestureDetector(
                                    onTap: isWordAnswered
                                        ? null
                                        : () => _tapSlot(i),
                                    child: _buildLetterSlotTile(
                                      key: Key('word_scramble_slot_$i'),
                                      letter: _answerSlots[i]?.toUpperCase() ?? '',
                                      backgroundColor: slotColor,
                                      borderColor: borderColor,
                                      textColor: textColor,
                                    ),
                                  );
                                }),
                              ),
                            ],
                            if (isWordAnswered && !isCorrect) ...[
                              const SizedBox(height: 12),
                              Text(
                                '${'games.correctAnswer'.tr()}:',
                                style: TextStyle(
                                  color: Theme.of(
                                    context,
                                  ).colorScheme.onSurfaceVariant,
                                  fontSize: 13,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                              const SizedBox(height: 6),
                              Wrap(
                                alignment: WrapAlignment.center,
                                children: () {
                                  final targetLetters = word.word
                                      .trim()
                                      .toUpperCase()
                                      .split('');
                                  return List.generate(targetLetters.length, (i) {
                                    return _buildLetterSlotTile(
                                      key: Key('word_scramble_correct_slot_$i'),
                                      letter: targetLetters[i],
                                      backgroundColor: AppColors.greenSuccess,
                                      borderColor: AppColors.greenSuccess,
                                      textColor: Colors.white,
                                    );
                                  });
                                }(),
                              ),
                            ],
                            const SizedBox(height: 16),
                            // Letter pool (only active if unanswered)
                            if (!isWordAnswered) ...[
                              Text(
                                'wordScramble.availableLettersLabel'.tr(),
                                style: TextStyle(
                                  color: Theme.of(
                                    context,
                                  ).colorScheme.onSurfaceVariant,
                                  fontSize: 13,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Wrap(
                                alignment: WrapAlignment.center,
                                children: List.generate(_poolLetters.length, (
                                  i,
                                ) {
                                  final letter = _poolLetters[i];
                                  if (letter.isEmpty) {
                                    return const SizedBox(
                                      width: 50,
                                      height: 56,
                                    );
                                  }
                                  return LetterTile(
                                    key: ValueKey('pool_${i}_$letter'),
                                    letter: letter,
                                    onTap: () => _tapPool(i),
                                  );
                                }),
                              ),
                              const SizedBox(height: 14),
                              FilledButton.icon(
                                key: const Key('word_scramble_check_button'),
                                onPressed: _answerSlots.every((s) => s != null)
                                    ? _checkAnswer
                                    : null,
                                icon: const Icon(Icons.check_rounded, size: 18),
                                label: Text('lesson.checkAnswer'.tr()),
                                style: FilledButton.styleFrom(
                                  backgroundColor: AppColors.primary,
                                  foregroundColor: Colors.white,
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 24,
                                    vertical: 12,
                                  ),
                                ),
                              ),
                              const SizedBox(height: 10),
                              // Clear, Hint & Skip row (wrapped for narrow viewports)
                              Wrap(
                                alignment: WrapAlignment.center,
                                spacing: 10,
                                runSpacing: 8,
                                children: [
                                  OutlinedButton.icon(
                                    key: const Key('word_scramble_clear_button'),
                                    onPressed:
                                        _answerSlots.any((s) => s != null)
                                        ? _clearAnswerSlots
                                        : null,
                                    icon: const Icon(
                                      Icons.backspace_outlined,
                                      size: 16,
                                    ),
                                    label: Text(
                                      Localizations.localeOf(
                                        context,
                                      ).languageCode.startsWith('vi')
                                          ? 'Xóa lại'
                                          : 'Clear',
                                    ),
                                  ),
                                  OutlinedButton.icon(
                                    onPressed: () =>
                                        setState(() => _showHint = !_showHint),
                                    icon: const Icon(
                                      Icons.lightbulb_outline,
                                      size: 16,
                                    ),
                                    label: Text('wordScramble.hintButton'.tr()),
                                    style: OutlinedButton.styleFrom(
                                      side: const BorderSide(
                                        color: AppColors.primary,
                                      ),
                                      foregroundColor: AppColors.primary,
                                    ),
                                  ),
                                  TextButton(
                                    onPressed: _skipWord,
                                    child: Text(
                                      'wordScramble.skipButton'.tr(),
                                      style: const TextStyle(
                                        color: AppColors.primary,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ],
                            // Detailed vocabulary explanation card when answered
                            if (isWordAnswered) ...[
                              const SizedBox(height: 16),
                              GameAnswerExplanationCard(
                                isCorrect: isCorrect,
                                selectedAnswer:
                                    _submittedAnswers[word.wordId] ?? '',
                                correctAnswer: word.word,
                                explanation: explanation,
                                fallbackRule: word.definition,
                                fallbackExample:
                                    word.exampleSentence ?? word.hint,
                                isSavedToNotebook: provider.isSavedInNotebook(
                                  word.wordId,
                                ),
                                isFlaggedForReview: provider.isFlaggedForReview(
                                  word.wordId,
                                ),
                                alsoSavesVocabulary: true,
                                onSaveToNotebook: () {
                                  provider.saveToNotebook(
                                    itemId: word.wordId,
                                    gameType: GameType.wordScramble,
                                    question: word.definition.isNotEmpty
                                        ? word.definition
                                        : word.hint,
                                    selectedAnswer:
                                        _submittedAnswers[word.wordId] ?? '',
                                    correctAnswer: word.word,
                                    explanation: explanation.summary.isNotEmpty
                                        ? explanation.summary
                                        : word.definition,
                                    vocabularyWord: word.word,
                                    vocabularyDefinition: word.definition,
                                    vocabularyTranslation:
                                        word.vietnameseTranslation,
                                    difficultyLevel: word.cefrLevel,
                                  );
                                },
                                onToggleReviewFlag: () {
                                  provider.toggleReviewFlag(word.wordId);
                                },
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
                              canGoPrevious: _currentWordIndex > 0,
                              canGoNext:
                                  isWordAnswered &&
                                  !_isSavingAnswer &&
                                  _answerSaveError == null,
                              isLastQuestion:
                                  _currentWordIndex == game.words.length - 1,
                              isBusy:
                                  _isFinishing ||
                                  _isSavingAnswer ||
                                  _answerSaveError != null,
                              onPrevious: _previousWord,
                              onNext: _nextWord,
                            ),
                            const SizedBox(height: 16),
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
          ConfettiWidget(
            confettiController: _confettiController,
            blastDirectionality: BlastDirectionality.explosive,
            numberOfParticles: 20,
            gravity: 0.4,
            emissionFrequency: 0.05,
            colors: const [
              AppColors.primary,
              AppColors.accentYellow,
              AppColors.greenSuccess,
            ],
          ),
        ],
      ),
    );
  }
}

class _TimerDisplay extends StatelessWidget {
  final int timeLeft;
  final int total;
  const _TimerDisplay({required this.timeLeft, required this.total});

  @override
  Widget build(BuildContext context) {
    final ratio = total > 0 ? timeLeft / total : 0.0;
    final color = ratio > 0.5
        ? AppColors.greenSuccess
        : ratio > 0.25
        ? AppColors.orange
        : AppColors.errorBright;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color),
      ),
      child: Text(
        '${timeLeft}s',
        style: TextStyle(
          fontWeight: FontWeight.bold,
          color: color,
          fontSize: 14,
        ),
      ),
    );
  }
}

class _TranslationBanner extends StatelessWidget {
  final String text;
  const _TranslationBanner({required this.text});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.primary.withValues(alpha: 0.3)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.translate, size: 16, color: AppColors.primary),
          const SizedBox(width: 8),
          Text(
            text,
            style: const TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.w600,
              color: AppColors.primary,
            ),
          ),
        ],
      ),
    );
  }
}

class _HintCard extends StatelessWidget {
  final ScrambleWord word;
  final bool showHint;
  const _HintCard({required this.word, required this.showHint});

  static const Map<String, String> _topicLabelsVi = {
    'daily': 'Đời sống hằng ngày',
    'general': 'Tổng quát',
    'travel': 'Du lịch',
    'business': 'Công việc',
    'science': 'Khoa học',
    'technology': 'Công nghệ',
    'nature': 'Thiên nhiên',
    'education': 'Giáo dục',
    'health': 'Sức khỏe',
    'history': 'Lịch sử',
    'people': 'Con người',
    'society': 'Xã hội',
    'adjectives': 'Tính từ',
    'verbs': 'Động từ',
  };

  static const Map<String, String> _posLabelsVi = {
    'noun': 'Danh từ',
    'verb': 'Động từ',
    'adjective': 'Tính từ',
    'adj': 'Tính từ',
    'adverb': 'Trạng từ',
    'adv': 'Trạng từ',
    'preposition': 'Giới từ',
    'prep': 'Giới từ',
    'pronoun': 'Đại từ',
    'conjunction': 'Liên từ',
    'interjection': 'Thán từ',
    'determiner': 'Hạn định từ',
  };

  String? _maskWordInExample(String? exampleSentence, String targetWord) {
    final ex = (exampleSentence ?? '').trim();
    final w = targetWord.trim();
    if (ex.isEmpty || w.isEmpty) return null;
    final escaped = RegExp.escape(w);
    final stems = <String>[escaped];
    if (w.toLowerCase().endsWith('y') && w.length >= 3) {
      stems.add('${RegExp.escape(w.substring(0, w.length - 1))}(?:ies|ied|ier|iest)');
    }
    final pattern = RegExp(
      '\\b(?:${stems.join('|')})(?:s|es|ed|ing|d|er|est)?\\b',
      caseSensitive: false,
    );
    final masked = ex.replaceAll(pattern, '____');
    return masked.contains('____') ? masked : null;
  }

  String _cleanClue(ScrambleWord word, bool isVi) {
    final raw = word.hint.trim();
    final maskedEx = _maskWordInExample(word.exampleSentence, word.word);
    final match = RegExp(
      r'^\s*([A-Za-z][A-Za-z\s/-]*?)\s*\(([^)]+)\)\s*-\s*(.+?)\s*$',
    ).firstMatch(raw);
    final catRaw = (match?.group(2) ?? '').trim();
    final catKey = catRaw.toLowerCase();
    final topic = isVi
        ? (_topicLabelsVi[catKey] ?? catRaw)
        : catRaw;

    String? posPart;
    if (match != null) {
      final posRaw = match.group(1)!.trim();
      final posLabel = isVi
          ? (_posLabelsVi[posRaw.toLowerCase()] ?? posRaw)
          : posRaw;
      posPart = isVi ? 'Loại từ: $posLabel' : 'Part of speech: $posLabel';
    }

    if (showHint) {
      final extra = <String>[
        if (posPart != null) posPart,
        if (topic.trim().isNotEmpty)
          (isVi ? 'Chủ đề: $topic' : 'Topic: $topic'),
      ].join(' · ');
      if (maskedEx != null) {
        return extra.isNotEmpty
            ? '$extra\n${isVi ? 'Ngữ cảnh' : 'Context'}: "$maskedEx"'
            : '${isVi ? 'Ngữ cảnh' : 'Context'}: "$maskedEx"';
      }
      if (raw.contains(' — Ngữ cảnh:') || raw.contains('Loại từ:')) {
        return raw;
      }
      if (word.definition.trim().isNotEmpty) {
        return extra.isNotEmpty
            ? '${word.definition.trim()}\n$extra'
            : word.definition.trim();
      }
      return extra;
    }

    if (word.definition.trim().isNotEmpty) {
      return word.definition.trim();
    }
    if (raw.isNotEmpty && match == null) {
      final viNorm = (word.vietnameseTranslation ?? '').trim().toLowerCase();
      if (raw.toLowerCase() != viNorm) return raw;
    }
    if (maskedEx != null) {
      return isVi ? 'Ngữ cảnh: "$maskedEx"' : 'Context: "$maskedEx"';
    }
    final fallbackTopic = topic.trim().isNotEmpty ? topic : word.cefrLevel;
    return isVi
        ? '${posPart ?? 'Từ vựng'} · Chủ đề: $fallbackTopic'
        : '${posPart ?? 'Vocabulary'} · Topic: $fallbackTopic';
  }

  @override
  Widget build(BuildContext context) {
    final isVi = context.locale.languageCode.startsWith('vi');
    final hintText = _cleanClue(word, isVi);
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
      ),
      child: Column(
        children: [
          Text(
            showHint
                ? 'wordScramble.fullDefinitionLabel'.tr()
                : 'wordScramble.hintCardLabel'.tr(),
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Theme.of(context).colorScheme.primary,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            hintText,
            style: TextStyle(
              fontSize: 14,
              color: Theme.of(context).colorScheme.onSurface,
            ),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }
}

class _XpPopup extends StatelessWidget {
  final String text;
  const _XpPopup({required this.text});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
      decoration: BoxDecoration(
        color: AppColors.primary,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        text,
        style: const TextStyle(
          color: Colors.white,
          fontWeight: FontWeight.bold,
          fontSize: 13,
        ),
      ),
    );
  }
}

class LetterTile extends StatelessWidget {
  final String letter;
  final VoidCallback onTap;

  const LetterTile({super.key, required this.letter, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 44,
        height: 50,
        margin: const EdgeInsets.all(4),
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.primaryContainer,
          borderRadius: BorderRadius.circular(10),
          boxShadow: [
            BoxShadow(
              color: Theme.of(
                context,
              ).colorScheme.shadow.withValues(alpha: 0.1),
              blurRadius: 4,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        alignment: Alignment.center,
        child: Text(
          letter,
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: Theme.of(context).colorScheme.onPrimaryContainer,
          ),
        ),
      ),
    );
  }
}
