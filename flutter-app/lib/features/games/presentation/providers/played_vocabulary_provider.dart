import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:lexilingo_app/features/games/data/repositories/played_vocabulary_repository.dart';

/// All 9 required filter categories for Played Vocabulary ("Từ vựng đã từng chơi").
enum PlayedVocabularyCategory {
  all,
  wrong,
  unknown,
  known,
  needsReview,
  recent,
  byGame,
  byCefr,
  byTopic;

  String get apiValue => switch (this) {
    PlayedVocabularyCategory.all => 'all',
    PlayedVocabularyCategory.wrong => 'wrong',
    PlayedVocabularyCategory.unknown => 'unknown',
    PlayedVocabularyCategory.known => 'known',
    PlayedVocabularyCategory.needsReview => 'needs_review',
    PlayedVocabularyCategory.recent => 'recent',
    PlayedVocabularyCategory.byGame => 'all',
    PlayedVocabularyCategory.byCefr => 'all',
    PlayedVocabularyCategory.byTopic => 'all',
  };
}

/// Sort modes for Played Vocabulary.
enum PlayedVocabularySort {
  recent,
  mostMissed,
  alpha;

  String get apiValue => switch (this) {
    PlayedVocabularySort.recent => 'recent',
    PlayedVocabularySort.mostMissed => 'most_missed',
    PlayedVocabularySort.alpha => 'alpha',
  };
}

/// State manager for "Từ vựng đã từng chơi" / "My Played Vocabulary".
class PlayedVocabularyProvider extends ChangeNotifier {
  final PlayedVocabularyRepository _repository;
  static const int pageSize = 20;

  PlayedVocabularyProvider({PlayedVocabularyRepository? repository})
    : _repository = repository ?? PlayedVocabularyRepository();

  // ── Loading & Error State ─────────────────────────────────────────────────
  bool _isLoading = false;
  bool _isLoadingMore = false;
  String? _errorMessage;
  final Set<String> _mutatingEntryIds = {};

  // ── Data State ────────────────────────────────────────────────────────────
  List<PlayedVocabularyEntry> _items = [];
  int _total = 0;
  Map<String, int> _countsByCategory = {};
  List<String> _availableTopics = [];
  List<String> _availableCefrLevels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
  List<String> _availableGameTypes = [
    'word_scramble',
    'matching',
    'spelling_bee',
    'hangman',
    'fill_blank',
    'grammar_quiz',
  ];

  // ── Filter & Sort State ───────────────────────────────────────────────────
  PlayedVocabularyCategory _activeCategory = PlayedVocabularyCategory.all;
  String? _selectedGameType;
  String? _selectedCefrLevel;
  String? _selectedTopic;
  String _searchQuery = '';
  PlayedVocabularySort _sort = PlayedVocabularySort.recent;

  // ── Multi-Select Replay State ─────────────────────────────────────────────
  bool _isSelectionMode = false;
  final Set<String> _selectedEntryIds = {};

  int _requestSequence = 0;

  // ── Getters ───────────────────────────────────────────────────────────────
  bool get isLoading => _isLoading;
  bool get isLoadingMore => _isLoadingMore;
  String? get errorMessage => _errorMessage;
  bool isMutating(String entryId) => _mutatingEntryIds.contains(entryId);

  List<PlayedVocabularyEntry> get items => List.unmodifiable(_items);
  int get total => _total;
  bool get hasMore => _items.length < _total;
  Map<String, int> get countsByCategory => Map.unmodifiable(_countsByCategory);
  List<String> get availableTopics => List.unmodifiable(_availableTopics);
  List<String> get availableCefrLevels =>
      List.unmodifiable(_availableCefrLevels);
  List<String> get availableGameTypes => List.unmodifiable(_availableGameTypes);

  PlayedVocabularyCategory get activeCategory => _activeCategory;
  String? get selectedGameType => _selectedGameType;
  String? get selectedCefrLevel => _selectedCefrLevel;
  String? get selectedTopic => _selectedTopic;
  String get searchQuery => _searchQuery;
  PlayedVocabularySort get sort => _sort;

  bool get isSelectionMode => _isSelectionMode;
  Set<String> get selectedEntryIds => Set.unmodifiable(_selectedEntryIds);
  int get selectedCount => _selectedEntryIds.length;

  List<PlayedVocabularyEntry> get selectedEntries => _items
      .where((entry) => _selectedEntryIds.contains(entry.entryId))
      .toList(growable: false);

  List<String> get selectedWordIds {
    final ids = <String>[];
    for (final entry in _items) {
      if (_selectedEntryIds.contains(entry.entryId)) {
        final id = entry.stableWordId;
        if (id.isNotEmpty && !ids.contains(id)) {
          ids.add(id);
        }
      }
    }
    return ids;
  }

  bool get hasActiveSecondaryFilters =>
      (_selectedGameType != null && _selectedGameType!.isNotEmpty) ||
      (_selectedCefrLevel != null && _selectedCefrLevel!.isNotEmpty) ||
      (_selectedTopic != null && _selectedTopic!.isNotEmpty) ||
      _searchQuery.trim().isNotEmpty;

  int countForCategory(PlayedVocabularyCategory category) {
    return switch (category) {
      PlayedVocabularyCategory.all => _countsByCategory['all'] ?? _total,
      PlayedVocabularyCategory.wrong => _countsByCategory['wrong'] ?? 0,
      PlayedVocabularyCategory.unknown => _countsByCategory['unknown'] ?? 0,
      PlayedVocabularyCategory.known => _countsByCategory['known'] ?? 0,
      PlayedVocabularyCategory.needsReview =>
        _countsByCategory['needs_review'] ?? 0,
      PlayedVocabularyCategory.recent => _countsByCategory['recent'] ?? 0,
      PlayedVocabularyCategory.byGame =>
        _selectedGameType != null ? _total : (_countsByCategory['all'] ?? 0),
      PlayedVocabularyCategory.byCefr =>
        _selectedCefrLevel != null ? _total : (_countsByCategory['all'] ?? 0),
      PlayedVocabularyCategory.byTopic =>
        _selectedTopic != null ? _total : (_countsByCategory['all'] ?? 0),
    };
  }

  // ── Loading & Pagination ──────────────────────────────────────────────────

  Future<void> loadHistory({bool reset = true}) async {
    final seq = ++_requestSequence;
    if (reset) {
      _isLoading = true;
      _errorMessage = null;
      notifyListeners();
    } else {
      if (_isLoading || _isLoadingMore || !hasMore) return;
      _isLoadingMore = true;
      notifyListeners();
    }

    try {
      final offset = reset ? 0 : _items.length;
      final page = await _repository.getVocabularyHistory(
        category: _activeCategory.apiValue,
        gameType: _selectedGameType,
        cefrLevel: _selectedCefrLevel,
        topic: _selectedTopic,
        search: _searchQuery,
        sort: _sort.apiValue,
        limit: pageSize,
        offset: offset,
      );

      if (seq != _requestSequence) return;

      if (reset) {
        _items = List<PlayedVocabularyEntry>.from(page.items);
      } else {
        final existingIds = _items.map((e) => e.entryId).toSet();
        for (final item in page.items) {
          if (!existingIds.contains(item.entryId)) {
            _items.add(item);
          }
        }
      }

      _total = page.total;
      if (page.countsByCategory.isNotEmpty) {
        _countsByCategory = Map<String, int>.from(page.countsByCategory);
      }
      _mergeDiscoveredFacets(page);
      _errorMessage = null;
    } catch (e) {
      if (seq != _requestSequence) return;
      _errorMessage = e.toString();
    } finally {
      if (seq == _requestSequence) {
        _isLoading = false;
        _isLoadingMore = false;
        notifyListeners();
      }
    }
  }

  Future<void> loadMore() => loadHistory(reset: false);

  void _mergeDiscoveredFacets(PlayedVocabularyPage page) {
    final topics = <String>{..._availableTopics, ...page.availableTopics};
    final levels = <String>{..._availableCefrLevels, ...page.availableCefrLevels};
    final games = <String>{..._availableGameTypes, ...page.availableGameTypes};
    for (final entry in _items) {
      for (final topic in entry.topics) {
        if (topic.trim().isNotEmpty) topics.add(topic.trim());
      }
      if (entry.cefrLevel.trim().isNotEmpty) {
        levels.add(entry.cefrLevel.trim().toUpperCase());
      }
      for (final game in entry.gameTypesPlayed) {
        if (game.trim().isNotEmpty) games.add(game.trim());
      }
    }
    const cefrOrder = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
    _availableTopics = topics.toList()..sort();
    _availableCefrLevels = levels.toList()
      ..sort((a, b) {
        final ia = cefrOrder.indexOf(a);
        final ib = cefrOrder.indexOf(b);
        if (ia != -1 && ib != -1) return ia.compareTo(ib);
        return a.compareTo(b);
      });
    _availableGameTypes = games.toList();
  }

  // ── Filter & Sort Setters ─────────────────────────────────────────────────

  Future<void> selectCategory(PlayedVocabularyCategory category) async {
    _activeCategory = category;
    if (category == PlayedVocabularyCategory.all) {
      _selectedGameType = null;
      _selectedCefrLevel = null;
      _selectedTopic = null;
    }
    await loadHistory(reset: true);
  }

  Future<void> setGameTypeFilter(String? gameType) async {
    _selectedGameType =
        (gameType != null && gameType.trim().isNotEmpty) ? gameType.trim() : null;
    if (_selectedGameType != null) {
      _activeCategory = PlayedVocabularyCategory.byGame;
    } else if (_activeCategory == PlayedVocabularyCategory.byGame) {
      _activeCategory = PlayedVocabularyCategory.all;
    }
    await loadHistory(reset: true);
  }

  Future<void> setCefrLevelFilter(String? cefrLevel) async {
    _selectedCefrLevel = (cefrLevel != null && cefrLevel.trim().isNotEmpty)
        ? cefrLevel.trim().toUpperCase()
        : null;
    if (_selectedCefrLevel != null) {
      _activeCategory = PlayedVocabularyCategory.byCefr;
    } else if (_activeCategory == PlayedVocabularyCategory.byCefr) {
      _activeCategory = PlayedVocabularyCategory.all;
    }
    await loadHistory(reset: true);
  }

  Future<void> setTopicFilter(String? topic) async {
    _selectedTopic =
        (topic != null && topic.trim().isNotEmpty) ? topic.trim() : null;
    if (_selectedTopic != null) {
      _activeCategory = PlayedVocabularyCategory.byTopic;
    } else if (_activeCategory == PlayedVocabularyCategory.byTopic) {
      _activeCategory = PlayedVocabularyCategory.all;
    }
    await loadHistory(reset: true);
  }

  Future<void> setSearchQuery(String query) async {
    final normalized = query.trim();
    if (_searchQuery == normalized) return;
    _searchQuery = normalized;
    await loadHistory(reset: true);
  }

  Future<void> setSort(PlayedVocabularySort sort) async {
    if (_sort == sort) return;
    _sort = sort;
    await loadHistory(reset: true);
  }

  Future<void> clearAllFilters() async {
    _activeCategory = PlayedVocabularyCategory.all;
    _selectedGameType = null;
    _selectedCefrLevel = null;
    _selectedTopic = null;
    _searchQuery = '';
    await loadHistory(reset: true);
  }

  // ── Detail Refresh & Mutations ────────────────────────────────────────────

  Future<PlayedVocabularyEntry?> fetchEntryDetail(String entryId) async {
    try {
      final detail = await _repository.getVocabularyEntryDetail(entryId);
      if (detail != null) {
        _replaceEntry(detail);
        notifyListeners();
      }
      return detail;
    } catch (_) {
      return null;
    }
  }

  /// Toggle between `known` and `unknown` (or explicitly set a state).
  Future<PlayedVocabularyEntry?> updateKnowledgeState(
    PlayedVocabularyEntry entry,
    String targetState,
  ) async {
    final previousState = entry.knowledgeState;
    if (previousState == targetState) return entry;

    _mutatingEntryIds.add(entry.entryId);
    final optimistic = entry.copyWith(knowledgeState: targetState);
    _replaceEntry(optimistic);
    _adjustKnowledgeCount(from: previousState, to: targetState);
    notifyListeners();

    try {
      final serverEntry = await _repository.updateKnowledgeState(
        entry.entryId,
        targetState,
      );
      final resolved = serverEntry ?? optimistic;
      _replaceEntry(resolved);
      if (_activeCategory == PlayedVocabularyCategory.known &&
          resolved.knowledgeState != 'known') {
        _items.removeWhere((e) => e.entryId == resolved.entryId);
        _total = (_total - 1).clamp(0, 1 << 30);
      } else if (_activeCategory == PlayedVocabularyCategory.unknown &&
          resolved.knowledgeState != 'unknown') {
        _items.removeWhere((e) => e.entryId == resolved.entryId);
        _total = (_total - 1).clamp(0, 1 << 30);
      }
      return resolved;
    } catch (e) {
      // Roll back optimistic state on error
      _replaceEntry(entry);
      _adjustKnowledgeCount(from: targetState, to: previousState);
      _errorMessage = e.toString();
      return null;
    } finally {
      _mutatingEntryIds.remove(entry.entryId);
      notifyListeners();
    }
  }

  Future<PlayedVocabularyEntry?> toggleKnownState(
    PlayedVocabularyEntry entry,
  ) {
    final nextState = entry.isKnown ? 'unknown' : 'known';
    return updateKnowledgeState(entry, nextState);
  }

  /// Safely add word to SM-2 review queue without overwriting existing schedule.
  Future<AddToReviewResult?> addToReview(PlayedVocabularyEntry entry) async {
    _mutatingEntryIds.add(entry.entryId);
    notifyListeners();
    try {
      final result = await _repository.addToReview(entry.entryId);
      final updated =
          result.updatedEntry ??
          entry.copyWith(
            inReviewQueue: true,
            sm2Status: result.sm2Status ?? entry.sm2Status ?? 'learning',
            nextReviewAt: result.nextReviewAt ?? entry.nextReviewAt,
          );
      _replaceEntry(updated);
      return result;
    } catch (e) {
      _errorMessage = e.toString();
      return null;
    } finally {
      _mutatingEntryIds.remove(entry.entryId);
      notifyListeners();
    }
  }

  void _replaceEntry(PlayedVocabularyEntry updated) {
    final index = _items.indexWhere((e) => e.entryId == updated.entryId);
    if (index != -1) {
      _items[index] = updated;
    }
  }

  void _adjustKnowledgeCount({required String from, required String to}) {
    if (_countsByCategory.isEmpty) return;
    if (from == 'known' || from == 'unknown') {
      final current = _countsByCategory[from] ?? 0;
      _countsByCategory[from] = (current - 1).clamp(0, 1 << 30);
    }
    if (to == 'known' || to == 'unknown') {
      final current = _countsByCategory[to] ?? 0;
      _countsByCategory[to] = current + 1;
    }
  }

  // ── Multi-Select Mode for Game Replay ─────────────────────────────────────

  void toggleSelectionMode([bool? enabled]) {
    _isSelectionMode = enabled ?? !_isSelectionMode;
    if (!_isSelectionMode) {
      _selectedEntryIds.clear();
    }
    notifyListeners();
  }

  void toggleSelected(String entryId) {
    if (!_isSelectionMode) {
      _isSelectionMode = true;
    }
    if (_selectedEntryIds.contains(entryId)) {
      _selectedEntryIds.remove(entryId);
    } else {
      _selectedEntryIds.add(entryId);
    }
    notifyListeners();
  }

  void selectAllLoaded() {
    _isSelectionMode = true;
    for (final item in _items) {
      _selectedEntryIds.add(item.entryId);
    }
    notifyListeners();
  }

  void clearSelection() {
    _selectedEntryIds.clear();
    notifyListeners();
  }
}
