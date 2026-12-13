import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/error/exceptions.dart';
import 'package:lexilingo_app/core/network/api_client.dart';

/// Bilingual example sentence pair attached to a played vocabulary entry.
class PlayedVocabularyExample {
  final String en;
  final String vi;

  const PlayedVocabularyExample({required this.en, this.vi = ''});

  factory PlayedVocabularyExample.fromDynamic(dynamic raw) {
    if (raw is PlayedVocabularyExample) return raw;
    if (raw is Map) {
      return PlayedVocabularyExample(
        en: (raw['en'] ?? raw['english'] ?? raw['sentence'] ?? '').toString(),
        vi: (raw['vi'] ?? raw['vietnamese'] ?? raw['translation'] ?? '')
            .toString(),
      );
    }
    return PlayedVocabularyExample(en: raw?.toString() ?? '');
  }

  Map<String, dynamic> toJson() => {'en': en, 'vi': vi};
}

/// Persistent vocabulary encounter entry from games history.
class PlayedVocabularyEntry {
  final String entryId;
  final String? gameWordId;
  final String? vocabularyId;
  final String word;
  final String ipa;
  final String partOfSpeech;
  final String cefrLevel;
  final String definition;
  final String vietnameseTranslation;
  final List<PlayedVocabularyExample> examples;
  final List<String> topics;
  final String knowledgeState; // 'unknown' | 'learning' | 'known'
  final String? lastResult; // 'correct' | 'incorrect'
  final int totalEncounters;
  final int correctAttempts;
  final int incorrectAttempts;
  final DateTime? firstEncounteredAt;
  final DateTime? lastEncounteredAt;
  final String? lastGameType;
  final List<String> gameTypesPlayed;
  final String? sm2Status;
  final DateTime? nextReviewAt;
  final bool inReviewQueue;
  final String? audioUrl;
  final bool needsReviewFlag;

  const PlayedVocabularyEntry({
    required this.entryId,
    this.gameWordId,
    this.vocabularyId,
    required this.word,
    this.ipa = '',
    this.partOfSpeech = '',
    this.cefrLevel = 'A1',
    this.definition = '',
    this.vietnameseTranslation = '',
    this.examples = const [],
    this.topics = const [],
    this.knowledgeState = 'unknown',
    this.lastResult,
    this.totalEncounters = 0,
    this.correctAttempts = 0,
    this.incorrectAttempts = 0,
    this.firstEncounteredAt,
    this.lastEncounteredAt,
    this.lastGameType,
    this.gameTypesPlayed = const [],
    this.sm2Status,
    this.nextReviewAt,
    this.inReviewQueue = false,
    this.audioUrl,
    this.needsReviewFlag = false,
  });

  bool get isKnown => knowledgeState == 'known';
  bool get isUnknown => knowledgeState == 'unknown';
  bool get isLearning => knowledgeState == 'learning';
  bool get hasWrongAttempts =>
      incorrectAttempts > 0 || lastResult == 'incorrect';

  bool get needsReview {
    if (needsReviewFlag) return true;
    if (lastResult == 'incorrect' || incorrectAttempts > correctAttempts) {
      return true;
    }
    if (nextReviewAt != null && !nextReviewAt!.isAfter(DateTime.now())) {
      return true;
    }
    return false;
  }

  /// Stable word ID passed back to game launch `word_ids` for replay/review.
  String get stableWordId {
    if (gameWordId != null && gameWordId!.isNotEmpty) return gameWordId!;
    if (vocabularyId != null && vocabularyId!.isNotEmpty) return vocabularyId!;
    return entryId;
  }

  double get accuracyPercent =>
      totalEncounters > 0 ? (correctAttempts / totalEncounters) * 100 : 0.0;

  PlayedVocabularyEntry copyWith({
    String? entryId,
    String? gameWordId,
    String? vocabularyId,
    String? word,
    String? ipa,
    String? partOfSpeech,
    String? cefrLevel,
    String? definition,
    String? vietnameseTranslation,
    List<PlayedVocabularyExample>? examples,
    List<String>? topics,
    String? knowledgeState,
    String? lastResult,
    int? totalEncounters,
    int? correctAttempts,
    int? incorrectAttempts,
    DateTime? firstEncounteredAt,
    DateTime? lastEncounteredAt,
    String? lastGameType,
    List<String>? gameTypesPlayed,
    String? sm2Status,
    DateTime? nextReviewAt,
    bool? inReviewQueue,
    String? audioUrl,
    bool? needsReviewFlag,
  }) {
    return PlayedVocabularyEntry(
      entryId: entryId ?? this.entryId,
      gameWordId: gameWordId ?? this.gameWordId,
      vocabularyId: vocabularyId ?? this.vocabularyId,
      word: word ?? this.word,
      ipa: ipa ?? this.ipa,
      partOfSpeech: partOfSpeech ?? this.partOfSpeech,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      definition: definition ?? this.definition,
      vietnameseTranslation:
          vietnameseTranslation ?? this.vietnameseTranslation,
      examples: examples ?? this.examples,
      topics: topics ?? this.topics,
      knowledgeState: knowledgeState ?? this.knowledgeState,
      lastResult: lastResult ?? this.lastResult,
      totalEncounters: totalEncounters ?? this.totalEncounters,
      correctAttempts: correctAttempts ?? this.correctAttempts,
      incorrectAttempts: incorrectAttempts ?? this.incorrectAttempts,
      firstEncounteredAt: firstEncounteredAt ?? this.firstEncounteredAt,
      lastEncounteredAt: lastEncounteredAt ?? this.lastEncounteredAt,
      lastGameType: lastGameType ?? this.lastGameType,
      gameTypesPlayed: gameTypesPlayed ?? this.gameTypesPlayed,
      sm2Status: sm2Status ?? this.sm2Status,
      nextReviewAt: nextReviewAt ?? this.nextReviewAt,
      inReviewQueue: inReviewQueue ?? this.inReviewQueue,
      audioUrl: audioUrl ?? this.audioUrl,
      needsReviewFlag: needsReviewFlag ?? this.needsReviewFlag,
    );
  }

  factory PlayedVocabularyEntry.fromJson(Map<String, dynamic> json) {
    final stats = json['encounter_stats'] is Map
        ? Map<String, dynamic>.from(json['encounter_stats'] as Map)
        : const <String, dynamic>{};

    final rawEntryId =
        json['entry_id'] ??
        json['id'] ??
        json['item_id'] ??
        json['game_word_id'] ??
        json['vocabulary_id'] ??
        '';
    final rawGameWordId = json['game_word_id']?.toString();
    final rawVocabularyId = json['vocabulary_id']?.toString();

    final parsedExamples = <PlayedVocabularyExample>[];
    final rawExamples = json['examples'];
    if (rawExamples is List) {
      for (final item in rawExamples) {
        final parsed = PlayedVocabularyExample.fromDynamic(item);
        if (parsed.en.trim().isNotEmpty || parsed.vi.trim().isNotEmpty) {
          parsedExamples.add(parsed);
        }
      }
    } else if (json['example_sentence'] != null ||
        json['example_translation'] != null) {
      final en = (json['example_sentence'] ?? '').toString().trim();
      final vi = (json['example_translation'] ?? '').toString().trim();
      if (en.isNotEmpty || vi.isNotEmpty) {
        parsedExamples.add(PlayedVocabularyExample(en: en, vi: vi));
      }
    } else if (json['examples_en'] is List) {
      final enList = json['examples_en'] as List;
      final viList = json['examples_vi'] is List
          ? json['examples_vi'] as List
          : const [];
      for (var i = 0; i < enList.length; i++) {
        final en = enList[i].toString().trim();
        final vi = i < viList.length ? viList[i].toString().trim() : '';
        if (en.isNotEmpty) {
          parsedExamples.add(PlayedVocabularyExample(en: en, vi: vi));
        }
      }
    }

    final parsedTopics = <String>[];
    final rawTopics = json['topics'] ?? json['topic_tags'];
    if (rawTopics is List) {
      for (final t in rawTopics) {
        final normalized = t.toString().trim();
        if (normalized.isNotEmpty && !parsedTopics.contains(normalized)) {
          parsedTopics.add(normalized);
        }
      }
    } else if (json['topic'] != null &&
        json['topic'].toString().trim().isNotEmpty) {
      parsedTopics.add(json['topic'].toString().trim());
    }

    final lastGame =
        (json['last_game_type'] ?? stats['last_game_type'])?.toString();
    final parsedGames = <String>[];
    final rawGames = json['game_types_played'] ?? json['games_played'];
    if (rawGames is List) {
      for (final g in rawGames) {
        final normalized = g.toString().trim();
        if (normalized.isNotEmpty && !parsedGames.contains(normalized)) {
          parsedGames.add(normalized);
        }
      }
    }
    if (lastGame != null &&
        lastGame.isNotEmpty &&
        !parsedGames.contains(lastGame)) {
      parsedGames.add(lastGame);
    }

    final sm2Status = json['sm2_status']?.toString();
    final nextReviewAt = _parseDateTime(json['next_review_at']);
    final explicitInReview = json['in_review_queue'] as bool?;
    final inReview =
        explicitInReview ??
        ((sm2Status != null && sm2Status.isNotEmpty) || nextReviewAt != null);

    return PlayedVocabularyEntry(
      entryId: rawEntryId.toString(),
      gameWordId: (rawGameWordId != null && rawGameWordId.isNotEmpty)
          ? rawGameWordId
          : null,
      vocabularyId: (rawVocabularyId != null && rawVocabularyId.isNotEmpty)
          ? rawVocabularyId
          : null,
      word: (json['word'] ?? '').toString(),
      ipa:
          (json['ipa'] ??
                  json['ipa_pronunciation'] ??
                  json['pronunciation'] ??
                  '')
              .toString(),
      partOfSpeech: (json['part_of_speech'] ?? json['pos'] ?? '').toString(),
      cefrLevel: (json['cefr_level'] ?? json['level'] ?? 'A1')
          .toString()
          .toUpperCase(),
      definition: (json['definition'] ?? json['english_meaning'] ?? '')
          .toString(),
      vietnameseTranslation:
          (json['vietnamese_translation'] ??
                  json['vietnamese_meaning'] ??
                  json['translation'] ??
                  '')
              .toString(),
      examples: parsedExamples,
      topics: parsedTopics,
      knowledgeState: (json['knowledge_state'] ?? 'unknown')
          .toString()
          .toLowerCase(),
      lastResult: (json['last_result'] ?? stats['last_result'])?.toString(),
      totalEncounters: _parseInt(
        json['total_encounters'] ?? stats['total_encounters'],
      ),
      correctAttempts: _parseInt(
        json['correct_attempts'] ?? stats['correct_attempts'],
      ),
      incorrectAttempts: _parseInt(
        json['incorrect_attempts'] ?? stats['incorrect_attempts'],
      ),
      firstEncounteredAt: _parseDateTime(
        json['first_encountered_at'] ?? stats['first_encountered_at'],
      ),
      lastEncounteredAt: _parseDateTime(
        json['last_encountered_at'] ?? stats['last_encountered_at'],
      ),
      lastGameType: (lastGame != null && lastGame.isNotEmpty) ? lastGame : null,
      gameTypesPlayed: parsedGames,
      sm2Status: (sm2Status != null && sm2Status.isNotEmpty) ? sm2Status : null,
      nextReviewAt: nextReviewAt,
      inReviewQueue: inReview,
      audioUrl: json['audio_url']?.toString(),
      needsReviewFlag: json['needs_review'] as bool? ?? false,
    );
  }

  static int _parseInt(dynamic value) {
    if (value is int) return value;
    if (value is num) return value.toInt();
    return int.tryParse(value?.toString() ?? '') ?? 0;
  }

  static DateTime? _parseDateTime(dynamic value) {
    if (value == null) return null;
    if (value is DateTime) return value;
    return DateTime.tryParse(value.toString());
  }
}

/// Paginated response for `GET /games/vocabulary-history`.
class PlayedVocabularyPage {
  final List<PlayedVocabularyEntry> items;
  final int total;
  final Map<String, int> countsByCategory;
  final List<String> availableTopics;
  final List<String> availableCefrLevels;
  final List<String> availableGameTypes;

  const PlayedVocabularyPage({
    required this.items,
    required this.total,
    this.countsByCategory = const {},
    this.availableTopics = const [],
    this.availableCefrLevels = const [],
    this.availableGameTypes = const [],
  });

  factory PlayedVocabularyPage.empty() =>
      const PlayedVocabularyPage(items: [], total: 0);

  factory PlayedVocabularyPage.fromJson(Map<String, dynamic> json) {
    final rawItems = json['items'] as List<dynamic>? ?? const [];
    final items = rawItems
        .whereType<Map>()
        .map((e) => PlayedVocabularyEntry.fromJson(Map<String, dynamic>.from(e)))
        .toList();

    final rawCounts = json['counts_by_category'];
    final counts = <String, int>{};
    if (rawCounts is Map) {
      rawCounts.forEach((key, value) {
        counts[key.toString()] = PlayedVocabularyEntry._parseInt(value);
      });
    }

    List<String> parseStringList(dynamic raw) {
      if (raw is! List) return const [];
      return raw
          .map((e) => e.toString().trim())
          .where((e) => e.isNotEmpty)
          .toSet()
          .toList();
    }

    return PlayedVocabularyPage(
      items: items,
      total: PlayedVocabularyEntry._parseInt(json['total'] ?? items.length),
      countsByCategory: counts,
      availableTopics: parseStringList(json['available_topics']),
      availableCefrLevels: parseStringList(json['available_cefr_levels']),
      availableGameTypes: parseStringList(json['available_game_types']),
    );
  }
}

/// Response from `POST /games/vocabulary-history/{entry_id}/add-to-review`.
class AddToReviewResult {
  final String entryId;
  final bool added;
  final bool alreadyInReview;
  final bool preservedExistingSchedule;
  final String? sm2Status;
  final DateTime? nextReviewAt;
  final String? message;
  final PlayedVocabularyEntry? updatedEntry;

  const AddToReviewResult({
    required this.entryId,
    required this.added,
    this.alreadyInReview = false,
    this.preservedExistingSchedule = false,
    this.sm2Status,
    this.nextReviewAt,
    this.message,
    this.updatedEntry,
  });

  factory AddToReviewResult.fromJson(
    Map<String, dynamic> json, {
    required String fallbackEntryId,
  }) {
    final entryMap = json['entry'] is Map
        ? Map<String, dynamic>.from(json['entry'] as Map)
        : null;
    final parsedEntry = entryMap != null
        ? PlayedVocabularyEntry.fromJson(entryMap)
        : null;
    final already =
        (json['already_in_review'] as bool?) ??
        (json['already_exists'] as bool?) ??
        false;
    final preserved =
        (json['sm2_preserved'] as bool?) ??
        (json['preserved_existing_schedule'] as bool?) ??
        (json['preserved_schedule'] as bool?) ??
        already;
    return AddToReviewResult(
      entryId: (json['entry_id'] ?? parsedEntry?.entryId ?? fallbackEntryId)
          .toString(),
      added: (json['added'] as bool?) ?? !already,
      alreadyInReview: already,
      preservedExistingSchedule: preserved,
      sm2Status: json['sm2_status']?.toString() ?? parsedEntry?.sm2Status,
      nextReviewAt:
          PlayedVocabularyEntry._parseDateTime(json['next_review_at']) ??
          parsedEntry?.nextReviewAt,
      message: json['message']?.toString(),
      updatedEntry: parsedEntry,
    );
  }
}

/// Repository for `/games/vocabulary-history` endpoints.
class PlayedVocabularyRepository {
  final ApiClient _apiClient;

  PlayedVocabularyRepository({ApiClient? apiClient})
    : _apiClient = apiClient ?? _resolveApiClient();

  static ApiClient _resolveApiClient() {
    if (sl.isRegistered<ApiClient>()) {
      return sl<ApiClient>();
    }
    return ApiClient();
  }

  /// Fetch paginated vocabulary encounter history with category, filters, search, and sort.
  Future<PlayedVocabularyPage> getVocabularyHistory({
    String category = 'all',
    String? gameType,
    String? cefrLevel,
    String? topic,
    String? search,
    String sort = 'recent',
    int limit = 20,
    int offset = 0,
  }) async {
    final params = <String, String>{
      'category': category,
      'sort': sort,
      'limit': limit.toString(),
      'offset': offset.toString(),
    };
    if (gameType != null && gameType.trim().isNotEmpty) {
      params['game_type'] = gameType.trim();
    }
    if (cefrLevel != null && cefrLevel.trim().isNotEmpty) {
      params['cefr_level'] = cefrLevel.trim();
    }
    if (topic != null && topic.trim().isNotEmpty) {
      params['topic'] = topic.trim();
    }
    if (search != null && search.trim().isNotEmpty) {
      params['search'] = search.trim();
    }

    final uri = Uri(path: '/games/vocabulary-history', queryParameters: params);
    try {
      final data = await _apiClient.get(uri.toString());
      return PlayedVocabularyPage.fromJson(data);
    } on NotFoundException {
      return PlayedVocabularyPage.empty();
    }
  }

  /// Fetch single played vocabulary entry detail.
  Future<PlayedVocabularyEntry?> getVocabularyEntryDetail(
    String entryId,
  ) async {
    try {
      final data = await _apiClient.get('/games/vocabulary-history/$entryId');
      final payload = data['entry'] is Map
          ? Map<String, dynamic>.from(data['entry'] as Map)
          : data['item'] is Map
          ? Map<String, dynamic>.from(data['item'] as Map)
          : data;
      if (payload.isEmpty) return null;
      return PlayedVocabularyEntry.fromJson(payload);
    } on NotFoundException {
      return null;
    }
  }

  /// Update learner-marked knowledge state (`known`, `unknown`, or `learning`).
  Future<PlayedVocabularyEntry?> updateKnowledgeState(
    String entryId,
    String knowledgeState,
  ) async {
    final data = await _apiClient.patch(
      '/games/vocabulary-history/$entryId/state',
      body: {'knowledge_state': knowledgeState},
    );
    final payload = data['entry'] is Map
        ? Map<String, dynamic>.from(data['entry'] as Map)
        : data['item'] is Map
        ? Map<String, dynamic>.from(data['item'] as Map)
        : data;
    if (payload.containsKey('word') || payload.containsKey('entry_id')) {
      return PlayedVocabularyEntry.fromJson(payload);
    }
    return null;
  }

  /// Add word to SM-2 review queue safely without overwriting existing schedules.
  Future<AddToReviewResult> addToReview(String entryId) async {
    final data = await _apiClient.post(
      '/games/vocabulary-history/$entryId/add-to-review',
      body: const <String, dynamic>{},
    );
    return AddToReviewResult.fromJson(data, fallbackEntryId: entryId);
  }
}
