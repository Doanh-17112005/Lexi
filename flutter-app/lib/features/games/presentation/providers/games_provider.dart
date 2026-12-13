import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:lexilingo_app/core/error/exceptions.dart';
import 'package:lexilingo_app/core/network/response_models.dart';
import 'package:lexilingo_app/core/services/quick_save_vocabulary_service.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';
import '../../data/repositories/games_repository.dart';
import '../../domain/entities/game_entities.dart';

enum GameAwardStatus { idle, submitting, awarded, failed, alreadyAwarded }

class _PendingGameCompletion {
  final String sessionId;
  final List<Map<String, String>> answers;
  final int? durationSeconds;
  final int hintsUsed;
  final String? roundCompletionKey;

  const _PendingGameCompletion({
    required this.sessionId,
    required this.answers,
    required this.durationSeconds,
    required this.hintsUsed,
    this.roundCompletionKey,
  });
}

/// State management for English Games + XP System.
///
/// Phase 3: English Games.
class GamesProvider extends ChangeNotifier {
  final GamesRepository _repository;
  final MistakeNotebookRepository _notebookRepository;
  final QuickSaveVocabularyService? _quickSaveVocabularyService;

  GamesProvider({
    GamesRepository? repository,
    MistakeNotebookRepository? notebookRepository,
    QuickSaveVocabularyService? quickSaveVocabularyService,
  }) : _repository = repository ?? GamesRepository(),
       _notebookRepository =
           notebookRepository ?? const MistakeNotebookRepository(),
       _quickSaveVocabularyService = quickSaveVocabularyService;

  // ── Common State ──────────────────────────────────────────────────────────
  bool _isLoading = false;
  String? _error;
  String _selectedLevel = 'A1';
  GameType? _currentGame;
  DateTime? _gameStartTime;
  String _currentRoundMode = 'new';
  String? _currentSourceSessionId;
  String? _selectedTopic;
  String _selectedMatchingVariant = 'definition';
  String? _roundCompletionKey;
  bool _isLocalReplayClone = false;

  // ── Game Data State ───────────────────────────────────────────────────────
  WordScrambleGame? _wordScramble;
  FillBlankGame? _fillBlank;
  MatchingGame? _matching;
  SpellingBeeGame? _spellingBee;
  GrammarQuizGame? _grammarQuiz;
  HangmanGame? _hangman;
  String _selectedGrammarDifficulty = 'medium';
  String? _selectedDifficulty;

  // Local snapshots for safe offline replay fallback (zero duplicate reward).
  WordScrambleGame? _lastWordScrambleSnapshot;
  FillBlankGame? _lastFillBlankSnapshot;
  MatchingGame? _lastMatchingSnapshot;
  SpellingBeeGame? _lastSpellingBeeSnapshot;
  GrammarQuizGame? _lastGrammarQuizSnapshot;
  HangmanGame? _lastHangmanSnapshot;

  // Cross-round exclusion tracking so "Play New Set" avoids repeating just-played items.
  final Map<GameType, List<String>> _recentExcludedIdsByGame = {};
  final Map<GameType, String> _recentFilterSignatureByGame = {};
  final Set<GameType> _forceNextFreshRound = {};

  // ── XP/Profile State ──────────────────────────────────────────────────────
  XPProfile? _xpProfile;
  XPAwardResult? _lastXPResult;
  GameAwardStatus _awardStatus = GameAwardStatus.idle;
  String? _awardError;
  _PendingGameCompletion? _pendingCompletion;
  List<LeaderboardUser> _leaderboard = [];
  Map<String, dynamic>? _currentUserLeaderboard;

  // ── Game Result & Review Tracking ─────────────────────────────────────────
  GameResult? _lastGameResult;
  final Map<String, GameAnswerFeedback> _sessionAnswers = {};
  final Set<String> _flaggedReviewIds = {};
  final Set<String> _savedNotebookIds = {};
  final Set<String> _syncedVocabularyIds = {};

  // ── Getters ───────────────────────────────────────────────────────────────
  bool get isLoading => _isLoading;
  String? get error => _error;
  String get selectedLevel => _selectedLevel;
  String get selectedGrammarDifficulty => _selectedGrammarDifficulty;
  String? get selectedDifficulty => _selectedDifficulty;
  String get selectedMatchingVariant => _selectedMatchingVariant;
  String? get selectedTopic => _selectedTopic;
  String get currentRoundMode => _currentRoundMode;
  String? get currentSourceSessionId => _currentSourceSessionId;
  GameType? get currentGame => _currentGame;

  WordScrambleGame? get wordScramble => _wordScramble;
  FillBlankGame? get fillBlank => _fillBlank;
  MatchingGame? get matching => _matching;
  SpellingBeeGame? get spellingBee => _spellingBee;
  GrammarQuizGame? get grammarQuiz => _grammarQuiz;
  HangmanGame? get hangman => _hangman;

  GamePoolMetadata? get activePoolMetadata => switch (_currentGame) {
    GameType.wordScramble => _wordScramble?.poolMetadata,
    GameType.fillBlank => _fillBlank?.poolMetadata,
    GameType.matching => _matching?.poolMetadata,
    GameType.spellingBee => _spellingBee?.poolMetadata,
    GameType.grammarQuiz => _grammarQuiz?.poolMetadata,
    GameType.hangman => _hangman?.poolMetadata,
    null => null,
  };

  XPProfile? get xpProfile => _xpProfile;
  XPAwardResult? get lastXPResult => _lastXPResult;
  GameAwardStatus get awardStatus => _awardStatus;
  String? get awardError => _awardError;
  bool get isAwardSubmitting => _awardStatus == GameAwardStatus.submitting;
  List<LeaderboardUser> get leaderboard => _leaderboard;
  Map<String, dynamic>? get currentUserLeaderboard => _currentUserLeaderboard;
  GameResult? get lastGameResult => _lastGameResult;
  Map<String, GameAnswerFeedback> get sessionAnswers =>
      Map.unmodifiable(_sessionAnswers);
  Set<String> get flaggedReviewIds => Set.unmodifiable(_flaggedReviewIds);
  Set<String> get savedNotebookIds => Set.unmodifiable(_savedNotebookIds);

  bool isFlaggedForReview(String itemId) => _flaggedReviewIds.contains(itemId);
  bool isSavedInNotebook(String itemId) => _savedNotebookIds.contains(itemId);

  int get totalXp => _xpProfile?.totalXp ?? 0;
  int get numericLevel => _xpProfile?.numericLevel ?? 1;
  double get levelProgress => _xpProfile?.levelProgressPercent ?? 0;
  int get streakDays => _xpProfile?.streakDays ?? 0;
  int get dailyXpToday => _xpProfile?.dailyXpToday ?? 0;
  int get dailyCapRemaining => _xpProfile?.dailyCapRemaining ?? 500;

  // ── Level & Mode Selection ────────────────────────────────────────────────

  void setLevel(String level) {
    _selectedLevel = level;
    notifyListeners();
  }

  void setGrammarDifficulty(String difficulty) {
    if (const ['easy', 'medium', 'hard'].contains(difficulty)) {
      _selectedGrammarDifficulty = difficulty;
      _selectedDifficulty = difficulty;
      notifyListeners();
    }
  }

  void setDifficulty(String? difficulty) {
    if (difficulty == null || difficulty.isEmpty || difficulty == 'mixed') {
      _selectedDifficulty = null;
    } else if (const ['easy', 'medium', 'hard'].contains(difficulty)) {
      _selectedDifficulty = difficulty;
      _selectedGrammarDifficulty = difficulty;
    }
    notifyListeners();
  }

  void setTopic(String? topic) {
    final cleaned = topic?.trim();
    _selectedTopic = (cleaned == null || cleaned.isEmpty || cleaned == 'all')
        ? null
        : cleaned;
    notifyListeners();
  }

  void setMatchingVariant(String variant) {
    if (const ['definition', 'synonym', 'vietnamese'].contains(variant)) {
      _selectedMatchingVariant = variant;
      notifyListeners();
    }
  }

  void toggleReviewFlag(String itemId) {
    if (itemId.isEmpty) return;
    if (_flaggedReviewIds.contains(itemId)) {
      _flaggedReviewIds.remove(itemId);
    } else {
      _flaggedReviewIds.add(itemId);
    }
    notifyListeners();
  }

  Future<bool> saveToNotebook({
    required String itemId,
    required GameType gameType,
    required String question,
    required String selectedAnswer,
    required String correctAnswer,
    required String explanation,
    String? skill,
    String? vocabularyWord,
    String? vocabularyDefinition,
    String? vocabularyTranslation,
    String? difficultyLevel,
  }) async {
    try {
      final sourceType = 'game_${gameType.apiKey}';
      final sessionRef = _sessionIdFor(gameType).isNotEmpty
          ? _sessionIdFor(gameType)
          : 'local_${gameType.apiKey}';
      final entry = MistakeNotebookEntry(
        id: MistakeNotebookEntry.buildId(
          sourceType: sourceType,
          sourceId: sessionRef,
          questionId: itemId.isNotEmpty ? itemId : question,
          selectedAnswer: selectedAnswer,
        ),
        sourceType: sourceType,
        sourceId: sessionRef,
        sourceTitle: gameType.displayName,
        question: question,
        selectedAnswer: selectedAnswer,
        correctAnswer: correctAnswer,
        explanation: explanation,
        skill: skill ?? (gameType == GameType.grammarQuiz || gameType == GameType.fillBlank
            ? 'grammar'
            : 'vocabulary'),
        createdAt: DateTime.now(),
      );
      await _notebookRepository.saveMistake(entry);
      if (itemId.isNotEmpty) {
        _savedNotebookIds.add(itemId);
      }

      await _syncVocabToPersonalCollection(
        itemId: itemId,
        gameType: gameType,
        question: question,
        correctAnswer: correctAnswer,
        sessionRef: sessionRef,
        vocabularyWord: vocabularyWord,
        vocabularyDefinition: vocabularyDefinition,
        vocabularyTranslation: vocabularyTranslation,
        difficultyLevel: difficultyLevel,
      );

      notifyListeners();
      return true;
    } catch (e) {
      debugPrint('Save to mistake notebook error (non-fatal): $e');
      return false;
    }
  }

  static const Set<GameType> _vocabGameTypes = {
    GameType.wordScramble,
    GameType.hangman,
    GameType.spellingBee,
    GameType.matching,
  };

  static const Set<String> _validCefrLevels = {
    'A1',
    'A2',
    'B1',
    'B2',
    'C1',
    'C2',
  };

  bool isSyncedToVocabulary(String itemId) =>
      _syncedVocabularyIds.contains(itemId);

  Future<void> _syncVocabToPersonalCollection({
    required String itemId,
    required GameType gameType,
    required String question,
    required String correctAnswer,
    required String sessionRef,
    String? vocabularyWord,
    String? vocabularyDefinition,
    String? vocabularyTranslation,
    String? difficultyLevel,
  }) async {
    final quickSave = _quickSaveVocabularyService;
    if (quickSave == null || !_vocabGameTypes.contains(gameType)) {
      return;
    }

    final rawWord =
        (vocabularyWord ??
                (gameType == GameType.matching ? question : correctAnswer))
            .trim();
    if (rawWord.isEmpty ||
        !RegExp(r'[A-Za-z]').hasMatch(rawWord) ||
        rawWord.split(RegExp(r'\s+')).length > 4) {
      return;
    }

    final rawCefr = (difficultyLevel ?? _selectedLevel).trim().toUpperCase();
    final cefr = _validCefrLevels.contains(rawCefr) ? rawCefr : null;
    final cleanDef = vocabularyDefinition?.trim();
    final safeDef = (cleanDef != null && cleanDef.isNotEmpty)
        ? (cleanDef.length > 2000 ? cleanDef.substring(0, 2000) : cleanDef)
        : null;
    final cleanTrans = vocabularyTranslation?.trim();
    final safeTrans = (cleanTrans != null && cleanTrans.isNotEmpty)
        ? (cleanTrans.length > 255 ? cleanTrans.substring(0, 255) : cleanTrans)
        : null;

    try {
      await quickSave.quickSaveWord(
        word: rawWord,
        sourceType: 'game_${gameType.apiKey}',
        sourceReference: sessionRef,
        definition: safeDef,
        translation: safeTrans,
        difficultyLevel: cefr,
      );
      if (itemId.isNotEmpty) {
        _syncedVocabularyIds.add(itemId);
      }
    } catch (e) {
      debugPrint('Non-fatal vocabulary quick-save sync error: $e');
    }
  }

  // ── Load XP Profile ───────────────────────────────────────────────────────

  Future<void> loadXPProfile() async {
    _setLoading(true);
    try {
      _xpProfile = await _repository.getXPProfile();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // ── Load Leaderboard ──────────────────────────────────────────────────────

  Future<void> loadLeaderboard() async {
    try {
      final result = await _repository.getLeaderboard();
      _leaderboard = (result['entries'] as List<dynamic>? ?? [])
          .map((e) => LeaderboardUser.fromJson(e as Map<String, dynamic>))
          .toList();
      _currentUserLeaderboard = result['current_user'] as Map<String, dynamic>?;
      notifyListeners();
    } catch (e) {
      // Non-critical — just log
      debugPrint('Leaderboard load error: $e');
    }
  }

  // ── Game Loading ──────────────────────────────────────────────────────────

  String _filterSignature({
    String? topic,
    String? difficulty,
    String? variant,
  }) =>
      '$_selectedLevel|${topic ?? ''}|${difficulty ?? ''}|${variant ?? ''}';

  Iterable<String> _currentRoundExclusionKeys(GameType gameType) =>
      switch (gameType) {
        GameType.wordScramble =>
          (_wordScramble?.words ?? const [])
              .map((w) => w.wordId.isNotEmpty ? w.wordId : w.word)
              .where((s) => s.isNotEmpty),
        GameType.matching =>
          (_matching?.pairs ?? const [])
              .map((p) => p.wordId.isNotEmpty ? p.wordId : p.word)
              .where((s) => s.isNotEmpty),
        GameType.spellingBee =>
          (_spellingBee?.words ?? const [])
              .map((w) => w.wordId.isNotEmpty ? w.wordId : w.word)
              .where((s) => s.isNotEmpty),
        GameType.hangman =>
          _hangman == null
              ? const <String>[]
              : [
                  if (_hangman!.wordId.isNotEmpty)
                    _hangman!.wordId
                  else if (_hangman!.word.isNotEmpty)
                    _hangman!.word,
                ],
        GameType.fillBlank =>
          (_fillBlank?.questions ?? const [])
              .map(
                (q) => (q.questionKey != null && q.questionKey!.isNotEmpty)
                    ? q.questionKey!
                    : q.sentence,
              )
              .where((s) => s.isNotEmpty),
        GameType.grammarQuiz =>
          (_grammarQuiz?.questions ?? const [])
              .map(
                (q) => (q.questionKey != null && q.questionKey!.isNotEmpty)
                    ? q.questionKey!
                    : q.question,
              )
              .where((s) => s.isNotEmpty),
      };

  /// Records the finished round's items so the next `mode='new'` round excludes them.
  void prepareNextNewRound(GameType gameType, {List<String>? excludeIds}) {
    final existing = _recentExcludedIdsByGame[gameType] ?? const <String>[];
    final merged = <String>[];
    final seen = <String>{};
    for (final raw in [
      ...existing,
      ..._currentRoundExclusionKeys(gameType),
      ...(excludeIds ?? const <String>[]),
    ]) {
      final clean = raw.trim();
      if (clean.isEmpty) continue;
      final norm = clean.toLowerCase();
      if (seen.add(norm)) {
        merged.add(clean);
      }
    }
    if (merged.length > 80) {
      _recentExcludedIdsByGame[gameType] =
          merged.sublist(merged.length - 80);
    } else if (merged.isNotEmpty) {
      _recentExcludedIdsByGame[gameType] = merged;
    }
    _forceNextFreshRound.add(gameType);
  }

  List<String>? _resolveExcludeIds({
    required GameType gameType,
    required String mode,
    required List<String>? explicitExcludeIds,
    required String filterSignature,
  }) {
    if (_recentFilterSignatureByGame[gameType] != filterSignature) {
      _recentExcludedIdsByGame.remove(gameType);
      _recentFilterSignatureByGame[gameType] = filterSignature;
    }
    if (mode != 'new') {
      return explicitExcludeIds;
    }
    final recent = _recentExcludedIdsByGame[gameType] ?? const <String>[];
    final merged = <String>[];
    final seen = <String>{};
    for (final raw in [...recent, ...(explicitExcludeIds ?? const <String>[])]) {
      final clean = raw.trim();
      if (clean.isEmpty) continue;
      if (seen.add(clean.toLowerCase())) {
        merged.add(clean);
      }
    }
    return merged.isEmpty ? null : merged;
  }

  bool _consumeForceFresh(GameType gameType, bool forceNew) =>
      _forceNextFreshRound.remove(gameType) || forceNew;

  bool _shouldBypassResume({
    required String mode,
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    required bool forceNew,
  }) =>
      forceNew ||
      mode != 'new' ||
      (sourceSessionId != null && sourceSessionId.isNotEmpty) ||
      (wordIds != null && wordIds.isNotEmpty) ||
      (excludeIds != null && excludeIds.isNotEmpty) ||
      (topic != null && topic.isNotEmpty && topic != 'all') ||
      (difficulty != null && difficulty.isNotEmpty && difficulty != 'mixed');

  bool _progressMatchesFilters(
    GameSessionProgress progress, {
    String? topic,
    String? difficulty,
    String? variant,
  }) {
    final normalizedTopic =
        (topic == null || topic.trim().isEmpty || topic.trim() == 'all')
            ? null
            : topic.trim();
    if (normalizedTopic != null &&
        progress.content['topic'] != normalizedTopic) {
      return false;
    }
    final normalizedDiff =
        (difficulty == null ||
                difficulty.trim().isEmpty ||
                difficulty.trim() == 'mixed')
            ? null
            : difficulty.trim();
    if (normalizedDiff != null &&
        progress.content['difficulty_tier'] != normalizedDiff) {
      return false;
    }
    if (variant != null &&
        variant.isNotEmpty &&
        progress.content['variant'] != variant) {
      return false;
    }
    return true;
  }

  void _prepareRoundState({
    required GameType gameType,
    required String mode,
    String? sourceSessionId,
    String? topic,
    String? difficulty,
    String? level,
  }) {
    _resetAwardState();
    _flaggedReviewIds.clear();
    _savedNotebookIds.clear();
    _isLocalReplayClone = false;
    if (level != null && level.isNotEmpty) {
      _selectedLevel = level;
    }
    if (difficulty != null) {
      if (difficulty.isEmpty || difficulty == 'mixed') {
        _selectedDifficulty = null;
      } else if (const ['easy', 'medium', 'hard'].contains(difficulty)) {
        _selectedDifficulty = difficulty;
        _selectedGrammarDifficulty = difficulty;
      }
    }
    _currentGame = gameType;
    _currentRoundMode = mode;
    _currentSourceSessionId = sourceSessionId;
    final cleanTopic = topic?.trim();
    _selectedTopic =
        (cleanTopic == null || cleanTopic.isEmpty || cleanTopic == 'all')
            ? null
            : cleanTopic;
  }

  String _newCompletionKey(String sessionId) =>
      '${sessionId}_${DateTime.now().microsecondsSinceEpoch}';

  Future<void> loadWordScramble({
    int count = 10,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    String? level,
    bool forceNew = false,
  }) async {
    _prepareRoundState(
      gameType: GameType.wordScramble,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic,
      difficulty: difficulty,
      level: level,
    );
    final effectiveDifficulty = difficulty ?? _selectedDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.wordScramble,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: effectiveDifficulty,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.wordScramble, forceNew);
    _wordScramble = null;
    _setLoading(true);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic,
        difficulty: effectiveDifficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.wordScramble,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.wordScramble);
      if (progress != null &&
          _progressMatchesFilters(
            progress,
            topic: topic,
            difficulty: effectiveDifficulty,
          )) {
        _wordScramble = WordScrambleGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.wordScramble,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _wordScramble = await _repository.startWordScrambleRound(
          level: _selectedLevel,
          count: count,
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: effectiveExcludeIds,
          topic: _selectedTopic,
          difficulty: effectiveDifficulty,
        );
        await _rememberSession(GameType.wordScramble, _wordScramble!.sessionId);
      }
      _lastWordScrambleSnapshot = _wordScramble;
      _roundCompletionKey = _newCompletionKey(_wordScramble!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastWordScrambleSnapshot != null) {
        _wordScramble = _lastWordScrambleSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastWordScrambleSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  Future<void> loadFillBlank({
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    String? level,
    bool forceNew = false,
  }) async {
    _prepareRoundState(
      gameType: GameType.fillBlank,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic,
      difficulty: difficulty,
      level: level,
    );
    final effectiveDifficulty = difficulty ?? _selectedDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.fillBlank,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: effectiveDifficulty,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.fillBlank, forceNew);
    _fillBlank = null;
    _setLoading(true);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic,
        difficulty: effectiveDifficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.fillBlank,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.fillBlank);
      if (progress != null &&
          _progressMatchesFilters(
            progress,
            topic: topic,
            difficulty: effectiveDifficulty,
          )) {
        _fillBlank = FillBlankGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.fillBlank,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _fillBlank = await _repository.startFillBlankRound(
          level: _selectedLevel,
          count: count,
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: effectiveExcludeIds,
          topic: _selectedTopic,
          difficulty: effectiveDifficulty,
        );
        await _rememberSession(GameType.fillBlank, _fillBlank!.sessionId);
      }
      _lastFillBlankSnapshot = _fillBlank;
      _roundCompletionKey = _newCompletionKey(_fillBlank!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastFillBlankSnapshot != null) {
        _fillBlank = _lastFillBlankSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastFillBlankSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  Future<void> loadMatchingGame({
    String? variant,
    int count = 6,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    String? level,
    bool forceNew = false,
  }) async {
    final effectiveVariant = variant ?? _selectedMatchingVariant;
    _selectedMatchingVariant = effectiveVariant;
    _prepareRoundState(
      gameType: GameType.matching,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic,
      difficulty: difficulty,
      level: level,
    );
    final effectiveDifficulty = difficulty ?? _selectedDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.matching,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: effectiveDifficulty,
        variant: effectiveVariant,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.matching, forceNew);
    _matching = null;
    _setLoading(true);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic,
        difficulty: effectiveDifficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.matching,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.matching);
      if (progress != null &&
          _progressMatchesFilters(
            progress,
            topic: topic,
            difficulty: effectiveDifficulty,
            variant: effectiveVariant,
          )) {
        _matching = MatchingGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.matching,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _matching = await _repository.startMatchingRound(
          level: _selectedLevel,
          variant: effectiveVariant,
          count: count,
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: effectiveExcludeIds,
          topic: _selectedTopic,
          difficulty: effectiveDifficulty,
        );
        await _rememberSession(GameType.matching, _matching!.sessionId);
      }
      _lastMatchingSnapshot = _matching;
      _roundCompletionKey = _newCompletionKey(_matching!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastMatchingSnapshot != null) {
        _matching = _lastMatchingSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastMatchingSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  Future<void> loadSpellingBee({
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    String? level,
    bool forceNew = false,
  }) async {
    _prepareRoundState(
      gameType: GameType.spellingBee,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic,
      difficulty: difficulty,
      level: level,
    );
    final effectiveDifficulty = difficulty ?? _selectedDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.spellingBee,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: effectiveDifficulty,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.spellingBee, forceNew);
    _spellingBee = null;
    _setLoading(true);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic,
        difficulty: effectiveDifficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.spellingBee,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.spellingBee);
      if (progress != null &&
          _progressMatchesFilters(
            progress,
            topic: topic,
            difficulty: effectiveDifficulty,
          )) {
        _spellingBee = SpellingBeeGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.spellingBee,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _spellingBee = await _repository.startSpellingBeeRound(
          level: _selectedLevel,
          count: count,
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: effectiveExcludeIds,
          topic: _selectedTopic,
          difficulty: effectiveDifficulty,
        );
        await _rememberSession(GameType.spellingBee, _spellingBee!.sessionId);
      }
      _lastSpellingBeeSnapshot = _spellingBee;
      _roundCompletionKey = _newCompletionKey(_spellingBee!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastSpellingBeeSnapshot != null) {
        _spellingBee = _lastSpellingBeeSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastSpellingBeeSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  Future<void> loadGrammarQuiz({
    String? topic,
    String? difficulty,
    int count = 10,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? level,
    bool forceNew = false,
  }) async {
    _prepareRoundState(
      gameType: GameType.grammarQuiz,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic,
      difficulty: difficulty,
      level: level,
    );
    _grammarQuiz = null;
    _setLoading(true);
    if (difficulty != null &&
        const ['easy', 'medium', 'hard'].contains(difficulty)) {
      _selectedGrammarDifficulty = difficulty;
    }
    final requestedDifficulty = _selectedGrammarDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.grammarQuiz,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: requestedDifficulty,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.grammarQuiz, forceNew);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic,
        difficulty: difficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.grammarQuiz,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.grammarQuiz);
      final requestedTopic = _selectedTopic ?? 'mixed';
      if (progress != null &&
          progress.content['topic'] == requestedTopic &&
          progress.content['difficulty_tier'] == requestedDifficulty) {
        _grammarQuiz = GrammarQuizGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.grammarQuiz,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _grammarQuiz = await _repository.runWithExcludedIds(
          effectiveExcludeIds,
          () => _repository.startGrammarQuizRound(
            level: _selectedLevel,
            topic: _selectedTopic,
            difficulty: requestedDifficulty,
            count: count,
            mode: mode,
            sourceSessionId: sourceSessionId,
            wordIds: wordIds,
          ),
        );
        await _rememberSession(GameType.grammarQuiz, _grammarQuiz!.sessionId);
      }
      _lastGrammarQuizSnapshot = _grammarQuiz;
      _roundCompletionKey = _newCompletionKey(_grammarQuiz!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastGrammarQuizSnapshot != null) {
        _grammarQuiz = _lastGrammarQuizSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastGrammarQuizSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  Future<void> loadHangman({
    String? category,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
    String? level,
    bool forceNew = false,
  }) async {
    _prepareRoundState(
      gameType: GameType.hangman,
      mode: mode,
      sourceSessionId: sourceSessionId,
      topic: topic ?? category,
      difficulty: difficulty,
      level: level,
    );
    final effectiveDifficulty = difficulty ?? _selectedDifficulty;
    final effectiveExcludeIds = _resolveExcludeIds(
      gameType: GameType.hangman,
      mode: mode,
      explicitExcludeIds: excludeIds,
      filterSignature: _filterSignature(
        topic: _selectedTopic,
        difficulty: effectiveDifficulty,
      ),
    );
    final effectiveForceNew = _consumeForceFresh(GameType.hangman, forceNew);
    _hangman = null;
    _setLoading(true);
    try {
      final bypass = _shouldBypassResume(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: effectiveExcludeIds,
        topic: topic ?? category,
        difficulty: effectiveDifficulty,
        forceNew: effectiveForceNew,
      );
      if (bypass) {
        await _repository.clearSavedSession(
          gameType: GameType.hangman,
          level: _selectedLevel,
        );
        _sessionAnswers.clear();
      }
      final progress = bypass ? null : await _resume(GameType.hangman);
      if (progress != null &&
          _progressMatchesFilters(
            progress,
            topic: topic ?? category,
            difficulty: effectiveDifficulty,
          )) {
        _hangman = HangmanGame.fromJson(_resumedContent(progress));
      } else {
        if (progress != null) {
          await _repository.clearSavedSession(
            gameType: GameType.hangman,
            level: _selectedLevel,
          );
          _sessionAnswers.clear();
        }
        _hangman = await _repository.startHangmanRound(
          level: _selectedLevel,
          category: category,
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: effectiveExcludeIds,
          topic: _selectedTopic,
          difficulty: effectiveDifficulty,
        );
        await _rememberSession(GameType.hangman, _hangman!.sessionId);
      }
      _lastHangmanSnapshot = _hangman;
      _roundCompletionKey = _newCompletionKey(_hangman!.sessionId);
      _gameStartTime = DateTime.now();
      _error = null;
    } catch (e) {
      if (mode == 'replay' && _lastHangmanSnapshot != null) {
        _hangman = _lastHangmanSnapshot!.copyWith(
          sessionId: '',
          roundMode: 'replay',
          sourceSessionId: sourceSessionId ?? _lastHangmanSnapshot!.sessionId,
        );
        _isLocalReplayClone = true;
        _sessionAnswers.clear();
        _gameStartTime = DateTime.now();
        _error = null;
      } else {
        _error = e.toString();
      }
    } finally {
      _setLoading(false);
    }
  }

  // ── Game Completion & XP Award ────────────────────────────────────────────

  /// Called when a game session ends. Awards XP and records result.
  Future<XPAwardResult?> completeGame({
    required GameType gameType,
    required int score,
    required int totalQuestions,
    required int correctAnswers,
    required List<Map<String, String>> answers,
    String? sessionId,
    int hintsUsed = 0,
  }) async {
    if (_awardStatus == GameAwardStatus.submitting) return null;
    if (_awardStatus == GameAwardStatus.awarded && _lastXPResult != null) {
      _awardStatus = GameAwardStatus.alreadyAwarded;
      notifyListeners();
      return _lastXPResult;
    }

    final durationSeconds = _gameStartTime != null
        ? DateTime.now().difference(_gameStartTime!).inSeconds
        : null;

    // Record local result
    _lastGameResult = GameResult(
      gameType: gameType,
      cefrLevel: _selectedLevel,
      score: score,
      totalQuestions: totalQuestions,
      correctAnswers: correctAnswers,
      xpEarned: 0,
      durationSeconds: durationSeconds ?? 0,
      sessionId: sessionId ?? _sessionIdFor(gameType),
      roundMode: _currentRoundMode,
      topic: _selectedTopic,
      variant: gameType == GameType.matching ? _selectedMatchingVariant : null,
      difficultyTier: _selectedDifficulty ??
          (gameType == GameType.grammarQuiz
              ? _selectedGrammarDifficulty
              : null),
    );

    if (_isLocalReplayClone) {
      final localReplayResult = XPAwardResult(
        xpAwarded: 0,
        baseXp: 0,
        newTotalXp: _xpProfile?.totalXp ?? 0,
        oldLevel: _xpProfile?.numericLevel ?? 1,
        newLevel: _xpProfile?.numericLevel ?? 1,
        dailyXpToday: _xpProfile?.dailyXpToday ?? 0,
        dailyCapRemaining: _xpProfile?.dailyCapRemaining ?? 500,
        streakDays: _xpProfile?.streakDays ?? 0,
        gemsAwarded: 0,
        awardStatus: 'replay_no_reward',
        roundMode: 'replay',
        sessionId: _currentSourceSessionId,
      );
      _lastXPResult = localReplayResult;
      _awardStatus = GameAwardStatus.awarded;
      _lastGameResult = _lastGameResult!.copyWith(
        xpResult: localReplayResult,
        roundMode: 'replay',
      );
      notifyListeners();
      return localReplayResult;
    }

    final resolvedSessionId = sessionId ?? _sessionIdFor(gameType);
    if (resolvedSessionId.isEmpty) {
      _awardStatus = GameAwardStatus.failed;
      _awardError = 'Missing game session ID for ${gameType.apiKey}';
      notifyListeners();
      return null;
    }

    _pendingCompletion = _PendingGameCompletion(
      sessionId: resolvedSessionId,
      answers: answers
          .map((answer) => Map<String, String>.from(answer))
          .toList(),
      durationSeconds: durationSeconds,
      hintsUsed: hintsUsed,
      roundCompletionKey: _roundCompletionKey,
    );
    return _submitPendingCompletion();
  }

  Future<XPAwardResult?> retryLastCompletion() async {
    if (_pendingCompletion == null ||
        _awardStatus == GameAwardStatus.submitting ||
        _awardStatus == GameAwardStatus.awarded) {
      return _lastXPResult;
    }
    return _submitPendingCompletion();
  }

  Future<GameAnswerFeedback?> saveAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    try {
      final feedback = await _repository.saveGameAnswer(
        sessionId: sessionId,
        itemId: itemId,
        answer: answer,
      );
      _sessionAnswers[itemId] = feedback;
      _awardError = null;
      notifyListeners();
      return feedback;
    } catch (error) {
      _awardError = error.toString();
      notifyListeners();
      return null;
    }
  }

  Future<XPAwardResult?> _submitPendingCompletion() async {
    final pending = _pendingCompletion;
    if (pending == null) return null;

    _awardStatus = GameAwardStatus.submitting;
    _awardError = null;
    notifyListeners();
    try {
      final result = await _repository.completeGameRound(
        sessionId: pending.sessionId,
        answers: pending.answers,
        clientDurationSeconds: pending.durationSeconds,
        hintsUsed: pending.hintsUsed,
        roundCompletionKey: pending.roundCompletionKey,
      );
      _lastXPResult = result;
      _awardStatus = result.isAlreadyAwarded
          ? GameAwardStatus.alreadyAwarded
          : GameAwardStatus.awarded;
      final completedGame = _lastGameResult?.gameType;
      if (completedGame != null) {
        prepareNextNewRound(completedGame);
        await _repository.clearSavedSession(
          gameType: completedGame,
          level: _selectedLevel,
        );
      }
      if (_lastGameResult != null) {
        _lastGameResult = _lastGameResult!.copyWith(
          xpEarned: result.xpAwarded,
          gemsEarned: result.gemsAwarded,
          roundMode: result.roundMode,
          xpResult: result,
          encounteredWords: result.encounteredWords,
          reviewWords: result.reviewWords,
        );
      }
      if (_xpProfile != null && !result.isReplayNoReward) {
        _xpProfile = _xpProfile!.copyWith(
          totalXp: result.newTotalXp > 0
              ? result.newTotalXp
              : _xpProfile!.totalXp,
          numericLevel: result.newLevel > 0
              ? result.newLevel
              : _xpProfile!.numericLevel,
          levelProgressPercent: result.levelProgressPercent,
          xpForNextLevel: result.xpForNextLevel,
          currentXpInLevel: result.currentXpInLevel,
          dailyXpToday: result.dailyXpToday,
          dailyCapRemaining: result.dailyCapRemaining,
          streakDays: result.streakDays,
        );
      }
      return result;
    } catch (e) {
      _awardStatus = GameAwardStatus.failed;
      _awardError = e.toString();
      debugPrint('XP award error: $e');
      return null;
    } finally {
      notifyListeners();
    }
  }

  // ── Helpers ───────────────────────────────────────────────────────────────

  String _sessionIdFor(GameType gameType) => switch (gameType) {
    GameType.wordScramble => _wordScramble?.sessionId ?? '',
    GameType.fillBlank => _fillBlank?.sessionId ?? '',
    GameType.matching => _matching?.sessionId ?? '',
    GameType.spellingBee => _spellingBee?.sessionId ?? '',
    GameType.grammarQuiz => _grammarQuiz?.sessionId ?? '',
    GameType.hangman => _hangman?.sessionId ?? '',
  };

  Future<GameSessionProgress?> _resume(GameType gameType) async {
    _sessionAnswers.clear();
    final sessionId = await _repository.getSavedSessionId(
      gameType: gameType,
      level: _selectedLevel,
    );
    if (sessionId == null || sessionId.isEmpty) return null;
    try {
      final progress = await _repository.getGameSessionProgress(sessionId);
      if (!progress.canResume ||
          progress.gameType != gameType.apiKey ||
          progress.cefrLevel != _selectedLevel) {
        await _repository.clearSavedSession(
          gameType: gameType,
          level: _selectedLevel,
        );
        return null;
      }
      _sessionAnswers.addEntries(
        progress.answers.map((answer) => MapEntry(answer.itemId, answer)),
      );
      return progress;
    } catch (error) {
      debugPrint('Game session resume failed: $error');
      final invalidReference =
          error is ApiErrorException &&
              {
                ErrorCodes.notFound,
                ErrorCodes.authForbidden,
                ErrorCodes.permissionDenied,
              }.contains(error.code) ||
          error is ServerException &&
              (error.message.contains('status 404') ||
                  error.message.contains('status 403'));
      if (invalidReference) {
        await _repository.clearSavedSession(
          gameType: gameType,
          level: _selectedLevel,
        );
        return null;
      }
      rethrow;
    }
  }

  Map<String, dynamic> _resumedContent(GameSessionProgress progress) => {
    ...progress.content,
    'session_id': progress.sessionId,
    'cefr_level': progress.cefrLevel ?? _selectedLevel,
    'round_mode': progress.roundMode,
    if (progress.sourceSessionId != null &&
        progress.sourceSessionId!.isNotEmpty)
      'source_session_id': progress.sourceSessionId,
  };

  Future<void> _rememberSession(GameType gameType, String sessionId) async {
    _sessionAnswers.clear();
    await _repository.saveSessionId(
      gameType: gameType,
      level: _selectedLevel,
      sessionId: sessionId,
    );
  }

  void _setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  void _resetAwardState() {
    _lastXPResult = null;
    _awardStatus = GameAwardStatus.idle;
    _awardError = null;
    _pendingCompletion = null;
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }

  void clearLastResult() {
    _lastGameResult = null;
    _lastXPResult = null;
    _awardStatus = GameAwardStatus.idle;
    _awardError = null;
    _pendingCompletion = null;
    notifyListeners();
  }
}
