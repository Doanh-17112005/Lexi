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
import 'package:lexilingo_app/features/games/presentation/widgets/hangman_figure.dart';
import 'package:lexilingo_app/features/games/presentation/screens/game_result_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_load_state.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_powerup_tray.dart';

import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';

const _hangmanPowerUps = [
  ShopItemEntity.effectRevealHint,
  ShopItemEntity.effectTranslateHint,
  ShopItemEntity.effectMistakeShield,
  ShopItemEntity.effectExtraHeart,
  ShopItemEntity.effectSkipToken,
];

/// Classic Hangman game screen.
///
/// On-screen A-Z keyboard, progressive figure drawing, 3 hint levels,
/// win/lose animations.
class HangmanScreen extends StatefulWidget {
  final String mode;
  final String? sourceSessionId;
  final List<String>? wordIds;
  final String? level;
  final String? topic;
  final String? difficulty;

  const HangmanScreen({
    super.key,
    this.mode = 'new',
    this.sourceSessionId,
    this.wordIds,
    this.level,
    this.topic,
    this.difficulty,
  });

  @override
  State<HangmanScreen> createState() => _HangmanScreenState();
}

class _HangmanScreenState extends State<HangmanScreen>
    with TickerProviderStateMixin {
  late ConfettiController _confettiController;

  int _wrongGuesses = 0;
  final Set<String> _guessedLetters = {};
  final Set<String> _misplacedLetters = {};
  int? _selectedSlotIndex;
  String? _positionFeedback;
  bool _gameLoaded = false;
  bool _gameOver = false;
  bool _gameWon = false;
  bool _hint1Used = false;
  bool _hint2Used = false;
  bool _hint3Used = false;
  String? _revealedHint;
  String? _translationReveal;
  bool _isFinishing = false;
  bool _isSavingAnswer = false;
  bool _answerFinalized = false;
  String? _answerSaveError;
  GameExplanation? _answerExplanation;
  bool _shieldActive = false;
  int _extraLives = 0;

  @override
  void initState() {
    super.initState();
    _confettiController = ConfettiController(
      duration: const Duration(seconds: 3),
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
    await context.read<GamesProvider>().loadHangman(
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
    if (!mounted) return;
    final provider = context.read<GamesProvider>();
    final game = provider.hangman;
    if (game != null) {
      final feedback = provider.sessionAnswers[game.wordId];
      setState(() {
        _gameLoaded = true;
        if (feedback != null) {
          _gameOver = true;
          _gameWon = feedback.isCorrect;
          _answerFinalized = true;
          _answerExplanation = feedback.explanation;
          _guessedLetters.addAll(_wordLetters(game));
        }
      });
    }
  }

  Future<void> _switchMode() async {
    if (_isFinishing) return;
    final provider = context.read<GamesProvider>();
    final selection = await showGameModeSwitcherSheet(
      context,
      gameType: GameType.hangman,
      currentLevel: provider.selectedLevel,
      currentDifficulty: provider.selectedDifficulty,
      currentTopic: provider.selectedTopic ?? widget.topic,
    );
    if (selection == null || !mounted) return;
    setState(() {
      _wrongGuesses = 0;
      _guessedLetters.clear();
      _misplacedLetters.clear();
      _selectedSlotIndex = null;
      _positionFeedback = null;
      _gameLoaded = false;
      _gameOver = false;
      _gameWon = false;
      _hint1Used = false;
      _hint2Used = false;
      _hint3Used = false;
      _revealedHint = null;
      _translationReveal = null;
      _answerFinalized = false;
      _answerSaveError = null;
      _answerExplanation = null;
      _shieldActive = false;
      _extraLives = 0;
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
    _confettiController.dispose();
    super.dispose();
  }

  List<String> _wordLetters(HangmanGame game) =>
      game.word.toUpperCase().split('');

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

  static const Map<String, String> _topicLabelsEn = {
    'daily': 'Daily Life',
    'general': 'General',
    'travel': 'Travel',
    'business': 'Business',
    'science': 'Science',
    'technology': 'Technology',
    'nature': 'Nature',
    'education': 'Education',
    'health': 'Health',
    'history': 'History',
    'people': 'People',
    'society': 'Society',
    'adjectives': 'Adjectives',
    'verbs': 'Verbs',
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

  String _localizedCategoryLabel(String category, bool isVi) {
    final trimmed = category.trim();
    if (trimmed.isEmpty) return 'hangman.defaultCategory'.tr();
    final key = trimmed.toLowerCase();
    final map = isVi ? _topicLabelsVi : _topicLabelsEn;
    return map[key] ?? trimmed;
  }

  String? _maskWordInExample(String? exampleSentence, String word) {
    final ex = (exampleSentence ?? '').trim();
    final w = word.trim();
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

  String _formatFreeHint(String rawHint, HangmanGame game, bool isVi) {
    final trimmed = rawHint.trim();
    final topic = _localizedCategoryLabel(game.category, isVi);
    final maskedEx = _maskWordInExample(game.exampleSentence, game.word);
    final match = RegExp(
      r'^\s*([A-Za-z][A-Za-z\s/-]*?)\s*\(([^)]+)\)\s*-\s*(.+?)\s*$',
    ).firstMatch(trimmed);

    if (match != null) {
      final posRaw = match.group(1)!.trim();
      final posLabel = isVi
          ? (_posLabelsVi[posRaw.toLowerCase()] ?? posRaw)
          : posRaw;
      if (maskedEx != null) {
        return isVi
            ? 'Loại từ: $posLabel · Chủ đề: $topic — Ngữ cảnh: "$maskedEx"'
            : 'Part of speech: $posLabel · Topic: $topic — Context: "$maskedEx"';
      }
      final len = game.word.replaceAll(' ', '').length;
      return isVi
          ? 'Loại từ: $posLabel · Chủ đề: $topic ($len chữ cái)'
          : 'Part of speech: $posLabel · Topic: $topic ($len letters)';
    }

    if (trimmed.isNotEmpty) {
      if (trimmed.contains(' — Ngữ cảnh:') || trimmed.contains('chữ cái)')) {
        return trimmed;
      }
      final viNorm = (game.vietnameseTranslation ?? '').trim().toLowerCase();
      if (trimmed.toLowerCase() != viNorm) {
        return trimmed;
      }
    }

    if (maskedEx != null) {
      return isVi
          ? 'Chủ đề: $topic — Ngữ cảnh: "$maskedEx"'
          : 'Topic: $topic — Context: "$maskedEx"';
    }
    final len = game.word.replaceAll(' ', '').length;
    return isVi
        ? 'Chủ đề: $topic ($len chữ cái)'
        : 'Topic: $topic ($len letters)';
  }

  int _effectiveMaxLives(HangmanGame game) => game.maxLives + _extraLives;

  bool _isWordGuessed(HangmanGame game) {
    return _wordLetters(
      game,
    ).where((l) => l != ' ').every((l) => _guessedLetters.contains(l));
  }

  void _guessLetter(String letter, HangmanGame game) {
    if (_gameOver || _guessedLetters.contains(letter)) return;
    final word = _wordLetters(game);
    setState(() {
      if (!word.contains(letter)) {
        _guessedLetters.add(letter);
        _misplacedLetters.remove(letter);
        _positionFeedback = 'Chữ "$letter" không có trong từ (-1 mạng).';
        if (_shieldActive) {
          _shieldActive = false;
        } else {
          _wrongGuesses++;
        }
      } else if (_selectedSlotIndex != null &&
          _selectedSlotIndex! < word.length &&
          word[_selectedSlotIndex!] != letter) {
        // Right letter, wrong position! Highlight yellow, do not deduct life.
        _misplacedLetters.add(letter);
        _positionFeedback =
            'Chữ "$letter" có trong từ nhưng chưa đúng vị trí này (màu vàng).';
      } else {
        // Right letter & right position (or general reveal).
        _guessedLetters.add(letter);
        _misplacedLetters.remove(letter);
        _selectedSlotIndex = null;
        _positionFeedback = 'Chính xác! Chữ "$letter" đúng vị trí (màu xanh).';
      }
    });
    if (_wrongGuesses >= _effectiveMaxLives(game)) {
      setState(() {
        _gameOver = true;
        _gameWon = false;
      });
      _finalizeAnswer(game);
    } else if (_isWordGuessed(game)) {
      setState(() {
        _gameOver = true;
        _gameWon = true;
      });
      _confettiController.play();
      _finalizeAnswer(game);
    }
  }

  void _onPowerUpUsed(
    String itemType,
    Map<String, dynamic> effects,
    HangmanGame game,
  ) {
    if (_gameOver) return;
    switch (itemType) {
      case ShopItemEntity.effectRevealHint:
        final word = _wordLetters(game);
        final unguessed = word
            .where((l) => l != ' ' && !_guessedLetters.contains(l))
            .toList();
        if (unguessed.isEmpty) return;
        unguessed.shuffle();
        setState(() => _guessedLetters.add(unguessed.first));
        if (_isWordGuessed(game)) {
          setState(() {
            _gameOver = true;
            _gameWon = true;
          });
          _confettiController.play();
          _finalizeAnswer(game);
        }
        break;
      case ShopItemEntity.effectTranslateHint:
        setState(() => _translationReveal = game.vietnameseTranslation);
        break;
      case ShopItemEntity.effectMistakeShield:
        setState(() => _shieldActive = true);
        break;
      case ShopItemEntity.effectExtraHeart:
        final lives = (effects['lives'] as num?)?.toInt() ?? 1;
        setState(() => _extraLives += lives);
        break;
      case ShopItemEntity.effectSkipToken:
        setState(() {
          _gameOver = true;
          _gameWon = true;
          for (final l in _wordLetters(game)) {
            _guessedLetters.add(l);
          }
        });
        _confettiController.play();
        _finalizeAnswer(game);
        break;
    }
  }

  void _useHint1(HangmanGame game) {
    if (_hint1Used) return;
    final isVi = context.locale.languageCode.startsWith('vi');
    setState(() {
      _hint1Used = true;
      _revealedHint = _formatFreeHint(game.hints.hint1Free, game, isVi);
    });
  }

  void _useHint2(HangmanGame game) {
    if (_hint2Used) return;
    final isVi = context.locale.languageCode.startsWith('vi');
    final def = game.hints.hint2Definition.trim();
    final vi = (game.vietnameseTranslation ?? '').trim();
    String combined;
    if (def.isNotEmpty && vi.isNotEmpty) {
      combined = isVi ? '$def — Nghĩa: $vi' : '$def — Meaning: $vi';
    } else if (def.isNotEmpty) {
      combined = def;
    } else if (vi.isNotEmpty) {
      combined = isVi ? 'Nghĩa: $vi' : 'Meaning: $vi';
    } else {
      combined = _formatFreeHint(game.hints.hint1Free, game, isVi);
    }
    setState(() {
      _hint2Used = true;
      _revealedHint = combined;
    });
  }

  void _useHint3(HangmanGame game) {
    if (_hint3Used) return;
    // Reveal a random unguessed letter
    final word = _wordLetters(game);
    final unguessed = word
        .where((l) => l != ' ' && !_guessedLetters.contains(l))
        .toList();
    if (unguessed.isEmpty) return;
    unguessed.shuffle();
    setState(() {
      _hint3Used = true;
      _guessedLetters.add(unguessed.first);
    });
    if (_isWordGuessed(game)) {
      setState(() {
        _gameOver = true;
        _gameWon = true;
      });
      _confettiController.play();
      _finalizeAnswer(game);
    }
  }

  Future<void> _finalizeAnswer(HangmanGame game) async {
    if (_answerFinalized || _isSavingAnswer) return;
    final submittedAnswer = _gameWon ? game.word : '';
    setState(() {
      _isSavingAnswer = true;
      _answerSaveError = null;
      _answerExplanation = GameExplanation(
        summary: '${'games.correctAnswer'.tr()}: ${game.word}',
        correctAnswer: game.word,
        rule: game.hints.hint2Definition,
        whyCorrect: game.hints.hint2Definition,
        vietnameseTranslation: game.vietnameseTranslation ?? '',
        vietnameseMeaning: game.vietnameseTranslation ?? '',
        cefrLevel: game.cefrLevel,
        example: game.exampleSentence ?? game.hints.hint1Free,
        bilingualExamples: game.exampleSentence != null && game.exampleSentence!.isNotEmpty
            ? [GameExampleItem(en: game.exampleSentence!)]
            : const [],
      );
    });
    final feedback = await context.read<GamesProvider>().saveAnswer(
      sessionId: game.sessionId,
      itemId: game.wordId,
      answer: submittedAnswer,
    );
    if (!mounted) return;
    setState(() {
      _isSavingAnswer = false;
      if (feedback == null) {
        _answerSaveError = 'save_failed';
        return;
      }
      _answerFinalized = true;
      _gameWon = feedback.isCorrect;
      _answerExplanation = feedback.explanation;
      _answerSaveError = null;
    });
  }

  void _retryAnswerSave(HangmanGame game) {
    _finalizeAnswer(game);
  }

  Future<void> _abandonGame() async {
    if (_isFinishing) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('games.exitTitle'.tr()),
        content: Text('games.exitNoXpForWord'.tr()),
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
    final provider = context.read<GamesProvider>();
    final game = provider.hangman;
    if (game != null) {
      await provider.completeGame(
        gameType: GameType.hangman,
        score: 0,
        totalQuestions: 1,
        correctAnswers: 0,
        answers: [
          {'id': game.wordId, 'answer': ''},
        ],
      );
    }
    if (mounted) Navigator.of(context).pop();
  }

  Future<void> _finishGame(HangmanGame game) async {
    if (_isFinishing || !_answerFinalized || _answerSaveError != null) return;
    _isFinishing = true;
    // Proceed immediately on user action
    if (!mounted) return;
    final provider = context.read<GamesProvider>();
    final correctAnswers = _gameWon ? 1 : 0;
    final xpResult = await provider.completeGame(
      gameType: GameType.hangman,
      score: correctAnswers,
      totalQuestions: 1,
      correctAnswers: correctAnswers,
      answers: [
        {'id': game.wordId, 'answer': _gameWon ? game.word : ''},
      ],
      hintsUsed: (_hint2Used ? 1 : 0) + (_hint3Used ? 1 : 0),
    );
    if (!mounted) return;
    final flagged = provider.isFlaggedForReview(game.wordId);
    final needsReview = !_gameWon || flagged;
    final encountered = [
      GameEncounterWord(
        id: game.wordId,
        word: game.word,
        vietnameseTranslation: game.vietnameseTranslation,
        cefrLevel: game.cefrLevel,
        definition: game.hints.hint2Definition,
        ipaPronunciation: game.ipaPronunciation,
        isCorrect: _gameWon,
        needsReview: needsReview,
      ),
    ];
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(
        builder: (_) => GameResultScreen(
          result: GameResult(
            gameType: GameType.hangman,
            cefrLevel: game.cefrLevel,
            score: correctAnswers,
            totalQuestions: 1,
            correctAnswers: correctAnswers,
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
                    : (needsReview ? encountered : const []),
            missedWordIds:
                needsReview && game.wordId.isNotEmpty ? [game.wordId] : const [],
            allWordIds: game.wordId.isNotEmpty ? [game.wordId] : const [],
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
              HangmanScreen(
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
              final game = provider.hangman;
              if (provider.error != null) {
                return GameLoadState(
                  message: 'games.loadFailed'.tr(),
                  onRetry: _loadGame,
                );
              }
              if (game == null || game.word.isEmpty) {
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
              final word = _wordLetters(game);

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
                      Flexible(
                        child: Text(
                          'hangman.title'.tr(),
                          overflow: TextOverflow.ellipsis,
                          style: TextStyle(
                            color: isWinter
                                ? u.textPrimary
                                : Theme.of(context).colorScheme.onSurface,
                          ),
                        ),
                      ),
                    ],
                  ),
                  actions: [
                    IconButton(
                      icon: const Icon(Icons.tune_rounded),
                      tooltip: 'Đổi chế độ',
                      onPressed: _switchMode,
                    ),
                    Padding(
                      padding: const EdgeInsets.only(right: 12),
                      child: Row(
                        children: List.generate(
                          _effectiveMaxLives(game),
                          (i) => Icon(
                            Icons.favorite,
                            color: i < _effectiveMaxLives(game) - _wrongGuesses
                                ? AppColors.errorBright
                                : AppColors.grey300,
                            size: 18,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
                body: Column(
                  children: [
                    Padding(
                      padding: const EdgeInsets.fromLTRB(16, 6, 16, 0),
                      child: GamePoolNoticeBanner(
                        poolMeta: game.poolMetadata,
                        onSwitchMode: _switchMode,
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 6,
                      ),
                      child: GamePowerUpTray(
                        availableTypes: _hangmanPowerUps,
                        enabled: !_gameOver,
                        onUse: (type, effects) =>
                            _onPowerUpUsed(type, effects, game),
                      ),
                    ),
                    if (_shieldActive)
                      Padding(
                        padding: EdgeInsets.only(bottom: 6),
                        child: ActivePowerUpBadge(
                          itemType: ShopItemEntity.effectMistakeShield,
                          label: 'games.shieldActive'.tr(),
                        ),
                      ),
                    if (_translationReveal != null)
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: Container(
                          padding: const EdgeInsets.all(10),
                          margin: const EdgeInsets.only(bottom: 6),
                          decoration: BoxDecoration(
                            color: AppColors.purple.withValues(alpha: 0.12),
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(
                              color: AppColors.purple.withValues(alpha: 0.4),
                            ),
                          ),
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              const Icon(
                                Icons.translate_rounded,
                                size: 14,
                                color: AppColors.purple,
                              ),
                              const SizedBox(width: 6),
                              Flexible(
                                child: Text(
                                  _translationReveal!,
                                  style: const TextStyle(fontSize: 13),
                                  textAlign: TextAlign.center,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    // Category chip + CEFR badge
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 6,
                      ),
                      child: Builder(
                        builder: (context) {
                          final isVi = context.locale.languageCode.startsWith('vi');
                          final topicLabel = _localizedCategoryLabel(
                            game.category,
                            isVi,
                          );
                          final letterLen = word.where((l) => l != ' ').length;
                          return Row(
                            children: [
                              Flexible(
                                child: Chip(
                                  label: Text(
                                    isVi
                                        ? 'Chủ đề: $topicLabel ($letterLen chữ)'
                                        : 'Topic: $topicLabel ($letterLen letters)',
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(
                                      fontSize: 12,
                                      color: AppColors.primary,
                                      fontWeight: FontWeight.w600,
                                    ),
                                  ),
                                  backgroundColor: AppColors.primary.withValues(
                                    alpha: 0.1,
                                  ),
                                  side: const BorderSide(
                                    color: AppColors.primary,
                                  ),
                                ),
                              ),
                              if (game.cefrLevel.isNotEmpty) ...[
                                const SizedBox(width: 6),
                                Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 8,
                                    vertical: 4,
                                  ),
                                  decoration: BoxDecoration(
                                    color: AppColors.primary.withValues(
                                      alpha: 0.08,
                                    ),
                                    borderRadius: BorderRadius.circular(12),
                                  ),
                                  child: Text(
                                    game.cefrLevel,
                                    style: const TextStyle(
                                      fontSize: 11,
                                      fontWeight: FontWeight.w700,
                                      color: AppColors.primary,
                                    ),
                                  ),
                                ),
                              ],
                              const SizedBox(width: 8),
                              const Spacer(),
                              Text(
                                'hangman.livesLeftLabel'.tr(
                                  namedArgs: {
                                    'lives':
                                        '${_effectiveMaxLives(game) - _wrongGuesses}',
                                  },
                                ),
                                style: TextStyle(
                                  color: Theme.of(
                                    context,
                                  ).colorScheme.onSurfaceVariant,
                                  fontSize: 13,
                                ),
                              ),
                            ],
                          );
                        },
                      ),
                    ),
                    // Hangman figure
                    HangmanFigure(wrongGuesses: _wrongGuesses),
                    const SizedBox(height: 8),
                    // Initial topic guide or Hint reveal
                    if (_revealedHint != null)
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: Container(
                          padding: const EdgeInsets.all(10),
                          decoration: BoxDecoration(
                            color: AppColors.accentYellow.withValues(
                              alpha: 0.2,
                            ),
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: AppColors.accentYellow),
                          ),
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              const Icon(
                                Icons.lightbulb_outline_rounded,
                                size: 14,
                                color: AppColors.accentYellow,
                              ),
                              const SizedBox(width: 6),
                              Flexible(
                                child: Text(
                                  _revealedHint!,
                                  style: const TextStyle(fontSize: 13),
                                  textAlign: TextAlign.center,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    // Word blanks (tap a slot to check position: green = exact, yellow = wrong spot)
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      child: Wrap(
                        alignment: WrapAlignment.center,
                        spacing: 4,
                        children: List.generate(word.length, (index) {
                          final letter = word[index];
                          if (letter == ' ') {
                            return const SizedBox(width: 16);
                          }
                          final revealed = _guessedLetters.contains(letter);
                          final isSelectedSlot =
                              !revealed && _selectedSlotIndex == index;
                          return GestureDetector(
                            onTap: (!revealed && !_gameOver)
                                ? () => setState(() {
                                    _selectedSlotIndex =
                                        _selectedSlotIndex == index
                                        ? null
                                        : index;
                                  })
                                : null,
                            child: Container(
                              width: 32,
                              height: 40,
                              margin: const EdgeInsets.only(bottom: 4),
                              decoration: BoxDecoration(
                                color: revealed
                                    ? AppColors.greenSuccess.withValues(
                                        alpha: 0.14,
                                      )
                                    : (isSelectedSlot
                                          ? AppColors.accentYellow.withValues(
                                              alpha: 0.18,
                                            )
                                          : null),
                                borderRadius: BorderRadius.circular(6),
                                border: Border(
                                  bottom: BorderSide(
                                    color: revealed
                                        ? AppColors.greenSuccess
                                        : (isSelectedSlot
                                              ? AppColors.accentYellow
                                              : Theme.of(
                                                  context,
                                                ).colorScheme.outlineVariant),
                                    width: 2.5,
                                  ),
                                ),
                              ),
                              alignment: Alignment.center,
                              child: revealed
                                  ? Text(
                                      letter,
                                      style: const TextStyle(
                                        fontWeight: FontWeight.bold,
                                        fontSize: 20,
                                        color: AppColors.greenSuccess,
                                      ),
                                    )
                                  : null,
                            ),
                          );
                        }),
                      ),
                    ),
                    if (_positionFeedback != null && !_gameOver)
                      Padding(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 4,
                        ),
                        child: Text(
                          _positionFeedback!,
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                            color: _positionFeedback!.contains('vàng')
                                ? Colors.amber.shade800
                                : (_positionFeedback!.contains('xanh')
                                      ? AppColors.greenSuccess
                                      : AppColors.errorBright),
                          ),
                        ),
                      ),
                    // Lose reveal
                    if (_gameOver && !_gameWon)
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 20),
                        child: Text(
                          'hangman.wordRevealLabel'.tr(
                            namedArgs: {'word': game.word},
                          ),
                          style: const TextStyle(
                            color: AppColors.errorBright,
                            fontWeight: FontWeight.bold,
                            fontSize: 16,
                          ),
                          textAlign: TextAlign.center,
                        ),
                      ),
                    // Hint buttons
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 6,
                      ),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          _HintButton(
                            label: 'hangman.hint1Label'.tr(),
                            detail: 'hangman.hintFreeLabel'.tr(),
                            used: _hint1Used,
                            disabled: _gameOver,
                            onTap: () => _useHint1(game),
                            color: AppColors.greenSuccess,
                          ),
                          const SizedBox(width: 8),
                          _HintButton(
                            label: 'hangman.hint2Label'.tr(),
                            detail: '-${game.hints.hint2XpCost}XP',
                            used: _hint2Used,
                            disabled: _gameOver,
                            onTap: () => _useHint2(game),
                            color: AppColors.orange,
                          ),
                          const SizedBox(width: 8),
                          _HintButton(
                            label: 'hangman.hint3Label'.tr(),
                            detail: '-${game.hints.hint3XpCost}XP',
                            used: _hint3Used,
                            disabled: _gameOver,
                            onTap: () => _useHint3(game),
                            color: AppColors.purple,
                          ),
                        ],
                      ),
                    ),
                    // Keyboard or Explanation Card when over
                    Expanded(
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: _gameOver
                            ? SingleChildScrollView(
                                child: Column(
                                  children: [
                                    GameAnswerExplanationCard(
                                      isCorrect: _gameWon,
                                      selectedAnswer: _gameWon
                                          ? game.word
                                          : 'hangman.answerRevealLabel'.tr(),
                                      correctAnswer: game.word,
                                      explanation:
                                          _answerExplanation ??
                                          GameExplanation(
                                            summary:
                                                "${'games.correctAnswer'.tr()}: ${game.word}",
                                            rule: game.hints.hint2Definition,
                                            example:
                                                game.vietnameseTranslation ??
                                                game.hints.hint1Free,
                                          ),
                                      isSavedToNotebook: provider
                                          .isSavedInNotebook(game.wordId),
                                      isFlaggedForReview: provider
                                          .isFlaggedForReview(game.wordId),
                                      alsoSavesVocabulary: true,
                                      onSaveToNotebook: () {
                                        provider.saveToNotebook(
                                          itemId: game.wordId,
                                          gameType: GameType.hangman,
                                          question:
                                              game.hints.hint2Definition.isNotEmpty
                                              ? game.hints.hint2Definition
                                              : game.hints.hint1Free,
                                          selectedAnswer: _gameWon
                                              ? game.word
                                              : 'missed',
                                          correctAnswer: game.word,
                                          explanation:
                                              (_answerExplanation?.summary ??
                                                      '')
                                                  .isNotEmpty
                                              ? _answerExplanation!.summary
                                              : game.hints.hint2Definition,
                                          vocabularyWord: game.word,
                                          vocabularyDefinition:
                                              game.hints.hint2Definition,
                                          vocabularyTranslation:
                                              game.vietnameseTranslation,
                                          difficultyLevel: game.cefrLevel,
                                        );
                                      },
                                      onToggleReviewFlag: () {
                                        provider.toggleReviewFlag(game.wordId);
                                      },
                                    ),
                                    GameAnswerSaveStatus(
                                      isSaving: _isSavingAnswer,
                                      error: _answerSaveError,
                                      onRetry: () => _retryAnswerSave(game),
                                    ),
                                    const SizedBox(height: 16),
                                    SizedBox(
                                      width: double.infinity,
                                      child: FilledButton.icon(
                                        onPressed:
                                            _isFinishing ||
                                                _isSavingAnswer ||
                                                !_answerFinalized ||
                                                _answerSaveError != null
                                            ? null
                                            : () => _finishGame(game),
                                        icon: const Icon(Icons.flag_rounded),
                                        label: Text('games.finishGame'.tr()),
                                      ),
                                    ),
                                  ],
                                ),
                              )
                            : Center(
                                child: SingleChildScrollView(
                                  child: _Keyboard(
                                    guessedLetters: _guessedLetters,
                                    misplacedLetters: _misplacedLetters,
                                    wordLetters: word.toSet(),
                                    gameOver: _gameOver,
                                    onTap: (l) => _guessLetter(l, game),
                                  ),
                                ),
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
            numberOfParticles: 25,
            gravity: 0.3,
            colors: const [
              AppColors.primary,
              AppColors.accentYellow,
              AppColors.greenSuccess,
              Colors.pink,
            ],
          ),
        ],
      ),
    );
  }
}

class _HintButton extends StatelessWidget {
  final String label;
  final String detail;
  final bool used;
  final bool disabled;
  final VoidCallback onTap;
  final Color color;

  const _HintButton({
    required this.label,
    required this.detail,
    required this.used,
    required this.disabled,
    required this.onTap,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    final active = !used && !disabled;
    return GestureDetector(
      onTap: active ? onTap : null,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: active
              ? color.withValues(alpha: 0.1)
              : Theme.of(context).colorScheme.surfaceContainerHighest,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(
            color: active
                ? color
                : Theme.of(context).colorScheme.outlineVariant,
            width: 1.5,
          ),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              label,
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 12,
                color: active
                    ? color
                    : Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
            Text(
              used ? 'hangman.hintUsedLabel'.tr() : detail,
              style: TextStyle(
                fontSize: 10,
                color: active
                    ? color.withValues(alpha: 0.7)
                    : Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Keyboard extends StatelessWidget {
  final Set<String> guessedLetters;
  final Set<String> misplacedLetters;
  final Set<String> wordLetters;
  final bool gameOver;
  final ValueChanged<String> onTap;

  const _Keyboard({
    required this.guessedLetters,
    this.misplacedLetters = const {},
    required this.wordLetters,
    required this.gameOver,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    const rows = [
      ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
      ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
      ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
    ];
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: rows.map((row) {
        return Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: row.map((letter) {
            final guessed = guessedLetters.contains(letter);
            final correct = guessed && wordLetters.contains(letter);
            final wrong = guessed && !wordLetters.contains(letter);
            final misplaced = !guessed && misplacedLetters.contains(letter);
            Color bg = Theme.of(context).colorScheme.surface;
            Color text = Theme.of(context).colorScheme.onSurface;
            Color border = Theme.of(context).colorScheme.outlineVariant;
            if (correct) {
              bg = AppColors.greenSuccess;
              text = Colors.white;
              border = AppColors.greenSuccess;
            } else if (misplaced) {
              bg = Colors.amber.shade700;
              text = Colors.white;
              border = Colors.amber.shade700;
            } else if (wrong) {
              bg = AppColors.errorBright;
              text = Colors.white;
              border = AppColors.errorBright;
            }
            return GestureDetector(
              onTap: (!guessed && !gameOver) ? () => onTap(letter) : null,
              child: Container(
                width: 32,
                height: 36,
                margin: const EdgeInsets.all(2),
                decoration: BoxDecoration(
                  color: bg,
                  borderRadius: BorderRadius.circular(6),
                  border: Border.all(color: border),
                ),
                alignment: Alignment.center,
                child: Text(
                  letter,
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 13,
                    color: text,
                  ),
                ),
              ),
            );
          }).toList(),
        );
      }).toList(),
    );
  }
}
