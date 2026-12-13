import 'dart:async';

import '../../../../core/network/api_client.dart';
import '../../../../core/services/local_cache_service.dart';
import '../../../../core/services/user_scope_service.dart';
import '../../domain/entities/game_entities.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Repository for the Games feature — word games, XP system, and leaderboard.
///
/// Uses [ApiClient] for authenticated requests. The client handles JWT bearer
/// tokens, logging, and network error mapping automatically.
///
/// Two styles of methods are provided:
///   • Session methods  — return game container objects (WordScrambleGame,
///     MatchingGame, etc.) which include timer/XP config from the backend.
///   • Word-list methods — return plain lists of entity objects
///     (List{ScrambleWord}, MatchingGameData, etc.) for use when only the
///     word data is needed.
///
/// XP methods always bypass the cache (mutate server state).
class GamesRepository {
  final ApiClient _apiClient;
  final LocalCacheService _cache;

  GamesRepository({ApiClient? apiClient})
    : _apiClient = apiClient ?? ApiClient(),
      _cache = LocalCacheService.instance;

  String _buildQueryPath(String path, Map<String, String?> params) {
    final cleaned = <String, String>{};
    for (final entry in params.entries) {
      final value = entry.value?.trim();
      if (value != null && value.isNotEmpty) {
        cleaned[entry.key] = value;
      }
    }
    return Uri(path: path, queryParameters: cleaned).toString();
  }

  Map<String, String?> _roundParams({
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) {
    final cleanedWordIds = (wordIds ?? const [])
        .map((id) => id.trim())
        .where((id) => id.isNotEmpty)
        .toList();
    final cleanedExcludeIds = (excludeIds ?? const [])
        .map((id) => id.trim())
        .where((id) => id.isNotEmpty)
        .toList();
    return {
      if (mode.isNotEmpty) 'mode': mode,
      if (sourceSessionId != null && sourceSessionId.isNotEmpty)
        'source_session_id': sourceSessionId,
      if (cleanedWordIds.isNotEmpty) 'word_ids': cleanedWordIds.join(','),
      if (cleanedExcludeIds.isNotEmpty)
        'exclude_ids': cleanedExcludeIds.join(','),
      if (topic != null && topic.isNotEmpty && topic != 'all') 'topic': topic,
      if (difficulty != null &&
          difficulty.isNotEmpty &&
          difficulty != 'mixed')
        'difficulty': difficulty,
    };
  }

  bool _isDefaultNewRound({
    required String mode,
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) =>
      mode == 'new' &&
      (sourceSessionId == null || sourceSessionId.isEmpty) &&
      (wordIds == null || wordIds.isEmpty) &&
      (excludeIds == null || excludeIds.isEmpty) &&
      (topic == null || topic.isEmpty) &&
      (difficulty == null || difficulty.isEmpty || difficulty == 'mixed');

  // ── Word Scramble ─────────────────────────────────────────────────────────

  /// Full session — POST /games/word-scramble (creates persistent game session).
  Future<WordScrambleGame> getWordScramble({
    String level = 'A2',
    int count = 10,
  }) async {
    final data = await _apiClient.post(
      '/games/word-scramble?level=$level&count=$count',
    );
    return WordScrambleGame.fromJson(data);
  }

  /// Continuous-round Word Scramble loader supporting mode/sourceSessionId/wordIds/topic/difficulty.
  Future<WordScrambleGame> startWordScrambleRound({
    String level = 'A2',
    int count = 10,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    if (runtimeType != GamesRepository &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getWordScramble(level: level, count: count);
    }
    final path = _buildQueryPath('/games/word-scramble', {
      'level': level,
      'count': '$count',
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return WordScrambleGame.fromJson(data);
  }

  /// Read-only word list preview — lightweight alternative to [getWordScramble].
  ///
  /// GET /games/scramble?level=A1&count=10
  Future<List<ScrambleWord>> getScrambleWords({
    String level = 'A1',
    int count = 10,
  }) async {
    final data = await _apiClient.get(
      '/games/scramble?level=$level&count=$count',
    );
    return (data['words'] as List<dynamic>? ?? [])
        .map((w) => ScrambleWord.fromJson(w as Map<String, dynamic>))
        .toList();
  }

  // ── Fill in the Blank ─────────────────────────────────────────────────────

  /// Full session — POST /games/fill-blank (creates persistent game session).
  Future<FillBlankGame> getFillBlank({
    String level = 'B1',
    int count = 8,
  }) async {
    final data = await _apiClient.post(
      '/games/fill-blank?level=$level&count=$count',
    );
    return FillBlankGame.fromJson(data);
  }

  /// Continuous-round Fill Blank loader supporting mode/sourceSessionId/wordIds/topic/difficulty.
  Future<FillBlankGame> startFillBlankRound({
    String level = 'B1',
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    if (runtimeType != GamesRepository &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getFillBlank(level: level, count: count);
    }
    final path = _buildQueryPath('/games/fill-blank', {
      'level': level,
      'count': '$count',
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return FillBlankGame.fromJson(data);
  }

  /// Read-only question list preview — lightweight alternative to [getFillBlank].
  ///
  /// GET /games/fill-blank?level=A1&count=8
  Future<List<FillBlankQuestion>> getFillBlankQuestions({
    String level = 'A1',
    int count = 8,
  }) async {
    final data = await _apiClient.get(
      '/games/fill-blank?level=$level&count=$count',
    );
    return (data['questions'] as List<dynamic>? ?? [])
        .map((q) => FillBlankQuestion.fromJson(q as Map<String, dynamic>))
        .toList();
  }

  // ── Matching Game ─────────────────────────────────────────────────────────

  /// Full session — POST /games/matching (creates persistent game session).
  Future<MatchingGame> getMatchingGame({
    String level = 'B1',
    String variant = 'definition',
  }) async {
    final data = await _apiClient.post(
      '/games/matching?level=$level&variant=$variant',
    );
    return MatchingGame.fromJson(data);
  }

  /// Continuous-round Matching loader supporting mode/sourceSessionId/wordIds/topic/difficulty.
  Future<MatchingGame> startMatchingRound({
    String level = 'B1',
    String variant = 'definition',
    int count = 6,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    if (runtimeType != GamesRepository &&
        count == 6 &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getMatchingGame(level: level, variant: variant);
    }
    final path = _buildQueryPath('/games/matching', {
      'level': level,
      'variant': variant,
      'count': '$count',
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return MatchingGame.fromJson(data);
  }

  /// Read-only two-column preview — lightweight alternative to [getMatchingGame].
  ///
  /// GET /games/matching?level=A1&count=6&variant=definition
  Future<MatchingGameData> getMatchingPairs({
    String level = 'A1',
    int count = 6,
    String variant = 'definition',
  }) async {
    final data = await _apiClient.get(
      '/games/matching?level=$level&count=$count&variant=$variant',
    );
    return MatchingGameData.fromJson(data);
  }

  // ── Spelling Bee ──────────────────────────────────────────────────────────

  /// Full session — POST /games/spelling-bee (creates persistent game session).
  Future<SpellingBeeGame> getSpellingBee({
    String level = 'B1',
    int count = 8,
  }) async {
    final data = await _apiClient.post(
      '/games/spelling-bee?level=$level&count=$count',
    );
    return SpellingBeeGame.fromJson(data);
  }

  /// Continuous-round Spelling Bee loader supporting mode/sourceSessionId/wordIds/topic/difficulty.
  Future<SpellingBeeGame> startSpellingBeeRound({
    String level = 'B1',
    int count = 8,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    if (runtimeType != GamesRepository &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getSpellingBee(level: level, count: count);
    }
    final path = _buildQueryPath('/games/spelling-bee', {
      'level': level,
      'count': '$count',
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return SpellingBeeGame.fromJson(data);
  }

  /// Read-only word list preview — lightweight alternative to [getSpellingBee].
  ///
  /// GET /games/spelling-bee?level=A1&count=8
  Future<List<SpellingBeeWord>> getSpellingBeeWords({
    String level = 'A1',
    int count = 8,
  }) async {
    final data = await _apiClient.get(
      '/games/spelling-bee?level=$level&count=$count',
    );
    return (data['words'] as List<dynamic>? ?? [])
        .map((w) => SpellingBeeWord.fromJson(w as Map<String, dynamic>))
        .toList();
  }

  // ── Grammar Quiz ──────────────────────────────────────────────────────────

  /// Full session — POST /games/grammar-quiz (creates persistent game session).
  Future<GrammarQuizGame> getGrammarQuiz({
    String level = 'B1',
    String? topic,
    String? difficulty,
    int count = 10,
  }) async {
    final query = StringBuffer('/games/grammar-quiz?level=$level&count=$count');
    if (topic != null) query.write('&topic=$topic');
    if (difficulty != null && difficulty.isNotEmpty) {
      query.write('&difficulty=$difficulty');
    }
    final data = await _apiClient.post(query.toString());
    return GrammarQuizGame.fromJson(data);
  }

  static final Object _excludedIdsZoneKey = Object();

  /// Returns `exclude_ids` bound to the active [Zone] when invoked via
  /// [runWithExcludedIds], preserving legacy `startGrammarQuizRound` overrides.
  static List<String>? get scopedExcludedIds {
    final value = Zone.current[_excludedIdsZoneKey];
    if (value is List<String> && value.isNotEmpty) {
      return value;
    }
    return null;
  }

  /// Executes [action] with [excludeIds] attached to the current [Zone].
  Future<T> runWithExcludedIds<T>(
    List<String>? excludeIds,
    Future<T> Function() action,
  ) {
    if (excludeIds == null || excludeIds.isEmpty) {
      return action();
    }
    return runZoned(
      action,
      zoneValues: <Object?, Object?>{
        _excludedIdsZoneKey: List<String>.unmodifiable(excludeIds),
      },
    );
  }

  /// Continuous-round Grammar Quiz loader supporting mode/sourceSessionId/wordIds/topic/difficulty.
  Future<GrammarQuizGame> startGrammarQuizRound({
    String level = 'B1',
    String? topic,
    String? difficulty,
    int count = 10,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
  }) async {
    final excludeIds = scopedExcludedIds;
    if (runtimeType != GamesRepository &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getGrammarQuiz(
        level: level,
        topic: topic,
        difficulty: difficulty,
        count: count,
      );
    }
    final path = _buildQueryPath('/games/grammar-quiz', {
      'level': level,
      'count': '$count',
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return GrammarQuizGame.fromJson(data);
  }

  /// Read-only question list preview — lightweight alternative to [getGrammarQuiz].
  ///
  /// GET /games/grammar-quiz?level=A1[&topic=tenses]&count=10
  Future<List<GrammarQuizQuestion>> getGrammarQuizQuestions({
    String level = 'A1',
    String? topic,
    int count = 10,
  }) async {
    final query = StringBuffer('/games/grammar-quiz?level=$level&count=$count');
    if (topic != null) query.write('&topic=$topic');
    final data = await _apiClient.get(query.toString());
    return (data['questions'] as List<dynamic>? ?? [])
        .map((q) => GrammarQuizQuestion.fromJson(q as Map<String, dynamic>))
        .toList();
  }

  // ── Hangman ───────────────────────────────────────────────────────────────

  /// Full session — POST /games/hangman (creates persistent game session).
  Future<HangmanGame> getHangmanGame({
    String level = 'A2',
    String? category,
  }) async {
    final query = StringBuffer('/games/hangman?level=$level');
    if (category != null) query.write('&category=$category');
    final data = await _apiClient.post(query.toString());
    return HangmanGame.fromJson(data);
  }

  /// Continuous-round Hangman loader supporting mode/sourceSessionId/wordIds/topic/category/difficulty.
  Future<HangmanGame> startHangmanRound({
    String level = 'A2',
    String? category,
    String mode = 'new',
    String? sourceSessionId,
    List<String>? wordIds,
    List<String>? excludeIds,
    String? topic,
    String? difficulty,
  }) async {
    if (runtimeType != GamesRepository &&
        _isDefaultNewRound(
          mode: mode,
          sourceSessionId: sourceSessionId,
          wordIds: wordIds,
          excludeIds: excludeIds,
          topic: topic,
          difficulty: difficulty,
        )) {
      return getHangmanGame(level: level, category: category);
    }
    final path = _buildQueryPath('/games/hangman', {
      'level': level,
      if (category != null && category.isNotEmpty) 'category': category,
      ..._roundParams(
        mode: mode,
        sourceSessionId: sourceSessionId,
        wordIds: wordIds,
        excludeIds: excludeIds,
        topic: topic,
        difficulty: difficulty,
      ),
    });
    final data = await _apiClient.post(path);
    return HangmanGame.fromJson(data);
  }

  /// Single word only (flat entity) — lightweight alternative to
  /// [getHangmanGame].
  ///
  /// GET /games/hangman?level=A1[&category=animals]
  Future<HangmanWord> getHangmanWord({
    String level = 'A1',
    String? category,
  }) async {
    final query = StringBuffer('/games/hangman?level=$level');
    if (category != null) query.write('&category=$category');
    final data = await _apiClient.get(query.toString());
    // Backend may wrap the word under a 'word' key or return it at root.
    final wordData = data['word'] as Map<String, dynamic>? ?? data;
    return HangmanWord.fromJson(wordData);
  }

  Map<String, dynamic> _mergeCompletionPayload(Map<String, dynamic> data) {
    final xpNested = data['xp_result'] as Map<String, dynamic>?;
    return <String, dynamic>{
      if (xpNested != null) ...xpNested,
      if (data.containsKey('xp_awarded')) 'xp_awarded': data['xp_awarded'],
      if (data.containsKey('gems_awarded')) 'gems_awarded': data['gems_awarded'],
      if (data.containsKey('award_status')) 'award_status': data['award_status'],
      if (data.containsKey('round_mode')) 'round_mode': data['round_mode'],
      if (data.containsKey('session_id')) 'session_id': data['session_id'],
      if (data.containsKey('encountered_words'))
        'encountered_words': data['encountered_words'],
      if (data.containsKey('review_words')) 'review_words': data['review_words'],
      if (xpNested == null) ...data,
    };
  }

  Future<XPAwardResult> completeGameSession({
    required String sessionId,
    required List<Map<String, String>> answers,
    int? clientDurationSeconds,
    int hintsUsed = 0,
  }) async {
    final data = await _apiClient.post(
      '/games/sessions/$sessionId/complete',
      body: {
        'answers': answers,
        if (clientDurationSeconds != null)
          'client_duration_seconds': clientDurationSeconds,
        'hints_used': hintsUsed,
      },
    );
    await _cache.invalidate('xp:profile:v1');
    await _cache.invalidate('xp:leaderboard:limit:20');
    return XPAwardResult.fromJson(_mergeCompletionPayload(data));
  }

  Future<XPAwardResult> completeGameRound({
    required String sessionId,
    required List<Map<String, String>> answers,
    int? clientDurationSeconds,
    int hintsUsed = 0,
    String? roundCompletionKey,
  }) async {
    if (runtimeType != GamesRepository) {
      return completeGameSession(
        sessionId: sessionId,
        answers: answers,
        clientDurationSeconds: clientDurationSeconds,
        hintsUsed: hintsUsed,
      );
    }
    final data = await _apiClient.post(
      '/games/sessions/$sessionId/complete',
      body: {
        'answers': answers,
        if (clientDurationSeconds != null)
          'client_duration_seconds': clientDurationSeconds,
        'hints_used': hintsUsed,
        if (roundCompletionKey != null && roundCompletionKey.isNotEmpty)
          'round_completion_key': roundCompletionKey,
      },
    );
    await _cache.invalidate('xp:profile:v1');
    await _cache.invalidate('xp:leaderboard:limit:20');
    return XPAwardResult.fromJson(_mergeCompletionPayload(data));
  }

  Future<GameAnswerFeedback> saveGameAnswer({
    required String sessionId,
    required String itemId,
    required String answer,
  }) async {
    final encodedItemId = Uri.encodeComponent(itemId);
    final data = await _apiClient.post(
      '/games/sessions/$sessionId/answers/$encodedItemId',
      body: {'answer': answer},
    );
    return GameAnswerFeedback.fromJson(data);
  }

  Future<GameSessionProgress> getGameSessionProgress(String sessionId) async {
    final data = await _apiClient.get('/games/sessions/$sessionId');
    return GameSessionProgress.fromJson(data);
  }

  Future<String?> getSavedSessionId({
    required GameType gameType,
    required String level,
  }) async {
    final preferences = await SharedPreferences.getInstance();
    return preferences.getString(await _sessionKey(gameType, level));
  }

  Future<void> saveSessionId({
    required GameType gameType,
    required String level,
    required String sessionId,
  }) async {
    if (sessionId.isEmpty) return;
    final preferences = await SharedPreferences.getInstance();
    await preferences.setString(await _sessionKey(gameType, level), sessionId);
  }

  Future<void> clearSavedSession({
    required GameType gameType,
    required String level,
  }) async {
    final preferences = await SharedPreferences.getInstance();
    await preferences.remove(await _sessionKey(gameType, level));
  }

  Future<String> _sessionKey(GameType gameType, String level) async {
    final userScope = await UserScopeService.getScopeOrDefault();
    return 'game_session:v1:$userScope:${gameType.apiKey}:$level';
  }

  // ── XP System ─────────────────────────────────────────────────────────────

  /// Award XP to the current user after completing a game.
  ///
  /// POST /xp/award — always hits the network (mutates server state).
  ///
  /// [source] should match GameType.apiKey, e.g. 'word_scramble'.
  Future<XPAwardResult> awardXP({
    required String source,
    required int baseXp,
    String? sourceId,
    String? sourceDetail,
    int? durationSeconds,
    int? score,
    int? totalQuestions,
  }) async {
    final body = <String, dynamic>{
      'source': source,
      'base_xp': baseXp,
      if (sourceId != null) 'source_id': sourceId,
      if (sourceDetail != null) 'source_detail': sourceDetail,
      if (durationSeconds != null) 'duration_seconds': durationSeconds,
      if (score != null) 'score': score,
      if (totalQuestions != null) 'total_questions': totalQuestions,
    };
    final data = await _apiClient.post('/xp/award', body: body);
    await _cache.invalidate('xp:profile:v1');
    await _cache.invalidate('xp:leaderboard:limit:20');
    return XPAwardResult.fromJson(data);
  }

  /// Fetch the current user's XP profile.
  ///
  /// GET /xp/profile — local-first with short TTL to reduce repeated load.
  Future<XPProfile> getXPProfile() async {
    final cached = await _cache.getOrFetch(
      key: 'xp:profile:v1',
      type: 'game',
      fetchFn: () => _apiClient.get('/xp/profile'),
    );
    final data = cached ?? await _apiClient.get('/xp/profile');
    // Backend may wrap the profile under a 'profile' key or return it at root.
    final profileData = data['profile'] as Map<String, dynamic>? ?? data;
    return XPProfile.fromJson(profileData);
  }

  /// Fetch the XP leaderboard.
  ///
  /// GET /xp/leaderboard?limit=20
  ///
  /// Returns the raw JSON map. Parse entries with [LeaderboardEntry.fromJson]
  /// (new, includes isCurrentUser) or [LeaderboardUser.fromJson] (legacy).
  Future<Map<String, dynamic>> getLeaderboard({int limit = 20}) async {
    final cacheKey = 'xp:leaderboard:limit:$limit';
    final cached = await _cache.getOrFetch(
      key: cacheKey,
      type: 'game',
      fetchFn: () => _apiClient.get('/xp/leaderboard?limit=$limit'),
    );
    return cached ?? await _apiClient.get('/xp/leaderboard?limit=$limit');
  }
}
