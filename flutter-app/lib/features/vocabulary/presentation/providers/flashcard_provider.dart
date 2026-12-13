import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:lexilingo_app/core/di/service_locator.dart' show sl;
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/services/analytics_service.dart';
import 'package:lexilingo_app/features/vocabulary/data/models/vocabulary_tags.dart';
import 'package:lexilingo_app/features/vocabulary/data/services/flashcard_status_service.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/review_session_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/user_vocabulary_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/get_due_vocabulary_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/usecases/submit_review_usecase.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';

/// Flashcard Provider (Presentation Layer)
/// Manages flashcard review session state
/// Clean Architecture: Presentation layer orchestrates use cases
class FlashcardProvider extends ChangeNotifier {
  static const int _collectionCompatibilityPageSize = 100;
  static const int _initialBatchSize = 10;
  static const int _batchSize = 10;
  // Trigger background preload when this many loaded cards remain unreviewed
  static const int _preloadThreshold = 5;

  final GetDueVocabularyUseCase getDueVocabularyUseCase;
  final SubmitReviewUseCase submitReviewUseCase;
  final VocabularyRepository vocabularyRepository;

  FlashcardProvider({
    required this.getDueVocabularyUseCase,
    required this.submitReviewUseCase,
    required this.vocabularyRepository,
  });

  // Session state
  ReviewSessionEntity? _currentSession;
  bool _isLoading = false;
  String? _errorMessage;
  bool _isCardFlipped = false;
  DateTime? _cardStartTime;

  // Lazy loading state (review / deck sessions)
  List<UserVocabularyEntity> _pendingUserVocabs = [];
  int _loadedVocabCount = 0;
  bool _isLoadingMore = false;
  Map<String, SavedFlashcardRecord> _statusMap = {};
  int _dailyFreshBatchIndex = 0;
  final Map<String, int> _topicBatchIndex = {};

  // Getters
  ReviewSessionEntity? get currentSession => _currentSession;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  bool get isCardFlipped => _isCardFlipped;
  bool get hasSession => _currentSession != null;
  bool get isLoadingMore => _isLoadingMore;
  int get dueCount => _currentSession?.remainingCards ?? 0;
  Map<String, SavedFlashcardRecord> get statusMap => _statusMap;

  FlashcardMasteryStatus getCardStatus(String vocabularyId) =>
      _statusMap[vocabularyId]?.status ?? FlashcardMasteryStatus.unknown;

  List<SavedFlashcardRecord> get masteredCards => _statusMap.values
      .where((r) => r.status == FlashcardMasteryStatus.mastered)
      .toList()
    ..sort((a, b) => b.updatedAt.compareTo(a.updatedAt));

  List<SavedFlashcardRecord> get learningCards => _statusMap.values
      .where((r) => r.status == FlashcardMasteryStatus.learning)
      .toList()
    ..sort((a, b) => b.updatedAt.compareTo(a.updatedAt));

  Future<void> loadSavedStatuses() async {
    try {
      _statusMap = await FlashcardStatusService.loadAllStatuses();
    } catch (_) {
      _statusMap = {};
    }
    // Merge server-persisted Known/Unknown statuses for cross-device/profile sync
    try {
      final collectionRes = await vocabularyRepository.getUserCollection(
        limit: _collectionCompatibilityPageSize,
      );
      await collectionRes.fold((_) async {}, (items) async {
        for (final uv in items) {
          if (uv.status == VocabularyStatus.mastered ||
              uv.status == VocabularyStatus.learning) {
            final mapped = uv.status == VocabularyStatus.mastered
                ? FlashcardMasteryStatus.mastered
                : FlashcardMasteryStatus.learning;
            final resolvedMeaning =
                (uv.vietnameseTranslation != null &&
                        uv.vietnameseTranslation!.trim().isNotEmpty)
                    ? uv.vietnameseTranslation!.trim()
                    : (uv.definition?.trim() ?? '');
            final existing = _statusMap[uv.vocabularyId];
            final shouldEnrichEmptyMeaning =
                existing != null &&
                existing.meaning.trim().isEmpty &&
                resolvedMeaning.isNotEmpty;
            if (existing == null || shouldEnrichEmptyMeaning) {
              try {
                await FlashcardStatusService.setStatus(
                  vocabularyId: uv.vocabularyId,
                  word: uv.word ?? uv.vocabularyId,
                  meaning: resolvedMeaning,
                  pronunciation: uv.pronunciation,
                  status: existing?.status ?? mapped,
                );
              } catch (_) {}
            }
          }
        }
        try {
          _statusMap = await FlashcardStatusService.loadAllStatuses();
        } catch (_) {}
      });
    } catch (_) {}
    notifyListeners();
  }

  Future<void> markCardStatus(
    ReviewCardEntity card,
    FlashcardMasteryStatus status,
  ) async {
    await FlashcardStatusService.setStatus(
      vocabularyId: card.vocabularyItem.id,
      word: card.vocabularyItem.word,
      meaning: card.vocabularyItem.vietnameseTranslation ??
          card.vocabularyItem.definition,
      pronunciation: card.vocabularyItem.pronunciation,
      status: status,
    );
    _statusMap = await FlashcardStatusService.loadAllStatuses();
    notifyListeners();

    // Sync manual status to Backend without altering SM-2 schedule or awarding duplicate XP
    if (sl.isRegistered<ApiClient>() &&
        (status == FlashcardMasteryStatus.mastered ||
            status == FlashcardMasteryStatus.learning)) {
      final backendStatus = status == FlashcardMasteryStatus.mastered
          ? 'mastered'
          : 'learning';
      unawaited(
        sl<ApiClient>()
            .patch(
              '/vocabulary/collection/${card.userVocabulary.id}/status',
              body: {'status': backendStatus},
            )
            .catchError((_) => <String, dynamic>{}),
      );
    }
  }

  void _resetLazyState() {
    _pendingUserVocabs = [];
    _loadedVocabCount = 0;
    _isLoadingMore = false;
  }

  /// Fetch vocabulary item details in parallel for a batch of user vocabs
  Future<List<ReviewCardEntity>> _loadVocabCards(
    List<UserVocabularyEntity> userVocabs,
  ) async {
    final futures = userVocabs.map((userVocab) async {
      final result = await vocabularyRepository.getVocabularyItem(
        userVocab.vocabularyId,
      );
      return result.fold<ReviewCardEntity?>(
        (failure) {
          debugPrint('Failed to load vocabulary: ${userVocab.vocabularyId}');
          return null;
        },
        (vocabItem) => ReviewCardEntity(
          userVocabulary: userVocab,
          vocabularyItem: vocabItem,
        ),
      );
    });
    final results = await Future.wait(futures);
    return results.whereType<ReviewCardEntity>().toList();
  }

  /// Background preload of the next batch — silently appends to session cards
  Future<void> _loadMoreCards() async {
    if (_isLoadingMore) return;
    if (_loadedVocabCount >= _pendingUserVocabs.length) return;

    _isLoadingMore = true;

    try {
      final nextBatch = _pendingUserVocabs
          .skip(_loadedVocabCount)
          .take(_batchSize)
          .toList();

      final newCards = await _loadVocabCards(nextBatch);
      _loadedVocabCount += nextBatch.length;

      if (_currentSession != null && newCards.isNotEmpty) {
        _currentSession = _currentSession!.copyWith(
          cards: [..._currentSession!.cards, ...newCards],
        );
        notifyListeners();
      }
    } catch (e) {
      debugPrint('Error preloading cards: $e');
    } finally {
      _isLoadingMore = false;
    }
  }

  /// Start a new review session with daily rotation and lazy loading.
  ///
  /// Prioritizes due cards not yet seen today; when due cards are empty or
  /// already reviewed today, rotates in fresh vocabulary items using a
  /// day-of-year offset so learners see new words every day.
  Future<void> startReviewSession({
    int limit = 50,
    bool forceDailyFresh = false,
  }) async {
    _resetLazyState();
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    await loadSavedStatuses();
    final seenToday = await FlashcardStatusService.getTodaySeenIds();

    try {
      List<UserVocabularyEntity> candidateList = [];
      if (!forceDailyFresh) {
        final result = await getDueVocabularyUseCase(
          GetDueVocabularyParams(limit: limit),
        );
        result.fold((_) {}, (dueList) {
          final unseenDue = dueList
              .where((v) => !seenToday.contains(v.vocabularyId))
              .toList();
          candidateList = unseenDue.isNotEmpty ? unseenDue : dueList;
        });
      }

      if (candidateList.isEmpty || forceDailyFresh) {
        if (forceDailyFresh) {
          _dailyFreshBatchIndex++;
        }
        final now = DateTime.now();
        final dayOfYear = now.difference(DateTime(now.year, 1, 1)).inDays;
        const pageSize = 20;
        var dailyOffset = ((dayOfYear * pageSize) + (_dailyFreshBatchIndex * pageSize)) % 1500;
        var chosenItems = <dynamic>[];
        for (var hop = 0; hop < 4; hop++) {
          final freshResult = await vocabularyRepository.getVocabularyItems(
            limit: pageSize,
            offset: dailyOffset,
          );
          var pageItems = <dynamic>[];
          freshResult.fold((_) {}, (items) => pageItems = items);
          if (pageItems.isEmpty && dailyOffset > 0) {
            dailyOffset = 0;
            continue;
          }
          if (pageItems.isEmpty) break;
          chosenItems = pageItems;
          final hasUnseen = pageItems.any(
            (item) =>
                !seenToday.contains(item.id) &&
                getCardStatus(item.id) != FlashcardMasteryStatus.mastered,
          );
          if (hasUnseen || hop == 3) break;
          dailyOffset = (dailyOffset + pageSize) % 1500;
        }

        if (chosenItems.isNotEmpty) {
          final collectionMap = <String, UserVocabularyEntity>{};
          var colOffset = 0;
          while (true) {
            final collectionResult = await vocabularyRepository.getUserCollection(
              limit: _collectionCompatibilityPageSize,
              offset: colOffset,
            );
            var pageLen = 0;
            collectionResult.fold((_) {}, (ucList) {
              pageLen = ucList.length;
              for (final uc in ucList) {
                collectionMap[uc.vocabularyId] = uc;
              }
            });
            if (pageLen < _collectionCompatibilityPageSize || colOffset >= 400) break;
            colOffset += pageLen;
          }

          // Prefer words not yet mastered and not seen today
          final rotatedItems = [
            ...chosenItems.where(
              (item) =>
                  !seenToday.contains(item.id) &&
                  getCardStatus(item.id) != FlashcardMasteryStatus.mastered,
            ),
            ...chosenItems.where(
              (item) =>
                  seenToday.contains(item.id) ||
                  getCardStatus(item.id) == FlashcardMasteryStatus.mastered,
            ),
          ];

          final freshCards = <ReviewCardEntity>[];
          for (final item in rotatedItems.take(15)) {
            var userVocab = collectionMap[item.id];
            if (userVocab == null) {
              final addRes = await vocabularyRepository.addToCollection(item.id);
              addRes.fold((_) {}, (added) => userVocab = added);
            }
            if (userVocab != null) {
              freshCards.add(
                ReviewCardEntity(
                  userVocabulary: userVocab!,
                  vocabularyItem: item,
                ),
              );
            }
          }

          if (freshCards.isNotEmpty) {
            await FlashcardStatusService.markTodaySeen(
              freshCards.map((c) => c.vocabularyItem.id),
            );
            _currentSession = ReviewSessionEntity(
              cards: freshCards,
              startedAt: DateTime.now(),
              totalCards: freshCards.length,
            );
            _cardStartTime = DateTime.now();
            _isLoading = false;
            _isCardFlipped = false;
            notifyListeners();
            return;
          }
        }
        if (_currentSession != null) return;
      }

      if (candidateList.isEmpty) {
        _errorMessage = 'Hôm nay chưa có từ vựng mới. Hãy thử lại sau!';
        _isLoading = false;
        notifyListeners();
        return;
      }

      _pendingUserVocabs = candidateList;
      final firstBatch = _pendingUserVocabs.take(_initialBatchSize).toList();
      final cards = await _loadVocabCards(firstBatch);
      _loadedVocabCount = firstBatch.length;

      if (cards.isEmpty) {
        _errorMessage = 'Không thể tải danh sách thẻ từ vựng.';
        _isLoading = false;
        notifyListeners();
        return;
      }

      await FlashcardStatusService.markTodaySeen(
        cards.map((c) => c.vocabularyItem.id),
      );

      _currentSession = ReviewSessionEntity(
        cards: cards,
        startedAt: DateTime.now(),
        totalCards: _pendingUserVocabs.length,
      );

      _cardStartTime = DateTime.now();
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Unexpected error: $e';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Start a new review session for a specific topic (tag)
  Future<void> startTopicSession({required String tag, int limit = 20}) async {
    _resetLazyState();
    _isLoading = true;
    _errorMessage = null;
    _currentSession = null;
    notifyListeners();

    await loadSavedStatuses();

    try {
      final canonicalTag = normalizeVocabularyTopic(tag) ?? tag;
      final batchIdx = _topicBatchIndex[canonicalTag] ?? 0;
      _topicBatchIndex[canonicalTag] = batchIdx + 1;
      var itemsResult = await vocabularyRepository.getVocabularyItems(
        tag: canonicalTag,
        limit: limit,
        offset: batchIdx * limit,
      );
      itemsResult.fold((_) {}, (items) {
        if (items.isEmpty && batchIdx > 0) {
          _topicBatchIndex[canonicalTag] = 1;
        }
      });
      final needsWrap = itemsResult.fold(
        (_) => false,
        (items) => items.isEmpty && batchIdx > 0,
      );
      if (needsWrap) {
        itemsResult = await vocabularyRepository.getVocabularyItems(
          tag: canonicalTag,
          limit: limit,
          offset: 0,
        );
      }

      await itemsResult.fold(
        (failure) async {
          _errorMessage = _getFailureMessage(failure);
          _isLoading = false;
          notifyListeners();
        },
        (vocabItems) async {
          var effectiveItems = vocabItems;
          if (effectiveItems.isEmpty) {
            final fallbackResult = await vocabularyRepository.getVocabularyItems(
              limit: limit,
            );
            fallbackResult.fold((_) {}, (allItems) {
              effectiveItems = allItems;
            });
          }
          if (effectiveItems.isEmpty) {
            _errorMessage = 'No vocabulary found for topic: $tag';
            _isLoading = false;
            notifyListeners();
            return;
          }

          final collectionResult = await vocabularyRepository.getUserCollection(
            limit: _collectionCompatibilityPageSize,
          );

          await collectionResult.fold(
            (failure) async {
              _errorMessage = _getFailureMessage(failure);
              _isLoading = false;
              notifyListeners();
            },
            (userCollection) async {
              final collectionMap = {
                for (var uc in userCollection) uc.vocabularyId: uc,
              };

              // Parallelize addToCollection calls for items not yet in collection
              final cardFutures = effectiveItems.map((item) async {
                var userVocab = collectionMap[item.id];
                if (userVocab == null) {
                  final addResult = await vocabularyRepository.addToCollection(
                    item.id,
                  );
                  addResult.fold(
                    (failure) => debugPrint(
                      'Failed to auto-add item to collection: ${item.id}',
                    ),
                    (added) => userVocab = added,
                  );
                }
                if (userVocab == null) return null;
                return ReviewCardEntity(
                  userVocabulary: userVocab!,
                  vocabularyItem: item,
                );
              });

              final results = await Future.wait(cardFutures);
              final cards = results.whereType<ReviewCardEntity>().toList();

              if (cards.isEmpty) {
                _errorMessage =
                    'Failed to prepare vocabulary cards for study.';
                _isLoading = false;
                notifyListeners();
                return;
              }

              _currentSession = ReviewSessionEntity(
                cards: cards,
                startedAt: DateTime.now(),
                totalCards: cards.length,
              );

              _cardStartTime = DateTime.now();
              _isLoading = false;
              _isCardFlipped = false;
              notifyListeners();
            },
          );
        },
      );
    } catch (e) {
      _errorMessage = 'Unexpected error: $e';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Start a new review session for a custom deck with lazy loading
  Future<void> startDeckSession({
    required String deckId,
    int limit = 50,
  }) async {
    _resetLazyState();
    _isLoading = true;
    _errorMessage = null;
    _currentSession = null;
    notifyListeners();

    await loadSavedStatuses();

    try {
      final result = await vocabularyRepository.getDeckItems(deckId);

      await result.fold(
        (failure) async {
          _errorMessage = _getFailureMessage(failure);
          _isLoading = false;
          notifyListeners();
        },
        (deckItems) async {
          if (deckItems.isEmpty) {
            _errorMessage = 'No vocabulary found in this deck!';
            _isLoading = false;
            notifyListeners();
            return;
          }

          _pendingUserVocabs = deckItems.take(limit).toList();

          final firstBatch =
              _pendingUserVocabs.take(_initialBatchSize).toList();
          final cards = await _loadVocabCards(firstBatch);
          _loadedVocabCount = firstBatch.length;

          if (cards.isEmpty) {
            _errorMessage = 'Failed to load vocabulary items';
            _isLoading = false;
            notifyListeners();
            return;
          }

          _currentSession = ReviewSessionEntity(
            cards: cards,
            startedAt: DateTime.now(),
            totalCards: _pendingUserVocabs.length,
          );

          _cardStartTime = DateTime.now();
          _isLoading = false;
          _isCardFlipped = false;
          notifyListeners();
        },
      );
    } catch (e) {
      _errorMessage = 'Unexpected error: $e';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Flip current card (front <-> back)
  void flipCard() {
    _isCardFlipped = !_isCardFlipped;
    notifyListeners();
  }

  final Map<int, String> _attemptIdempotencyKeys = {};

  /// Submit review for current card
  Future<void> submitReview(ReviewQuality quality) async {
    if (_isLoading || _currentSession == null) return;

    final cardIndex = _currentSession!.reviewedCards;
    final currentCard = _currentSession!.currentCard;
    if (currentCard == null) return;

    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final timeSpentMs = _cardStartTime != null
          ? DateTime.now().difference(_cardStartTime!).inMilliseconds
          : null;

      final idempotencyKey = _attemptIdempotencyKeys.putIfAbsent(
        cardIndex,
        () =>
            'fc_${currentCard.userVocabulary.id}_${cardIndex}_${_currentSession!.startedAt.millisecondsSinceEpoch}',
      );

      final tags = currentCard.vocabularyItem.tags;
      trackContentInteraction(
        itemType: 'vocab',
        itemId: currentCard.userVocabulary.vocabularyId,
        action: quality.isCorrect ? 'review_correct' : 'review_incorrect',
        topic: (tags != null && tags.isNotEmpty) ? tags.first : null,
        source: 'flashcard',
        dwellMs: timeSpentMs,
      );

      final result = await submitReviewUseCase(
        SubmitReviewParams(
          userVocabularyId: currentCard.userVocabulary.id,
          quality: quality,
          timeSpentMs: timeSpentMs,
          idempotencyKey: idempotencyKey,
        ),
      );

      result.fold(
        (failure) {
          _errorMessage = _getFailureMessage(failure);
          _isLoading = false;
          notifyListeners();
        },
        (reviewResult) {
          _attemptIdempotencyKeys.remove(cardIndex);
          final newReviewedCount = _currentSession!.reviewedCards + 1;
          final newCorrectCount =
              _currentSession!.correctCount + (quality.isCorrect ? 1 : 0);
          final newXpEarned =
              _currentSession!.totalXpEarned + reviewResult.xpEarned;

          _currentSession = _currentSession!.copyWith(
            reviewedCards: newReviewedCount,
            correctCount: newCorrectCount,
            totalXpEarned: newXpEarned,
          );

          // Trigger background preload when approaching end of loaded cards
          final loadedCards = _currentSession!.cards.length;
          if (loadedCards - newReviewedCount <= _preloadThreshold) {
            _loadMoreCards(); // fire-and-forget
          }

          if (_currentSession!.isCompleted) {
            _currentSession = _currentSession!.copyWith(
              completedAt: DateTime.now(),
            );
          }

          _isCardFlipped = false;
          _cardStartTime = DateTime.now();
          _isLoading = false;
          // Mirror backend FSRS status into local UI status cache WITHOUT sending
          // a conflicting PATCH /status call (explicit user toggles use markCardStatus).
          final resolvedMastery =
              reviewResult.newStatus == VocabularyStatus.mastered
              ? FlashcardMasteryStatus.mastered
              : FlashcardMasteryStatus.learning;
          unawaited(() async {
            try {
              await FlashcardStatusService.setStatus(
                vocabularyId: currentCard.vocabularyItem.id,
                word: currentCard.vocabularyItem.word,
                meaning:
                    currentCard.vocabularyItem.vietnameseTranslation ??
                    currentCard.vocabularyItem.definition,
                pronunciation: currentCard.vocabularyItem.pronunciation,
                status: resolvedMastery,
              );
              _statusMap = await FlashcardStatusService.loadAllStatuses();
              notifyListeners();
            } catch (_) {}
          }());
          notifyListeners();
        },
      );
    } catch (e) {
      _errorMessage = 'Failed to submit review: $e';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// End current session
  void endSession() {
    _resetLazyState();
    _attemptIdempotencyKeys.clear();
    _currentSession = null;
    _isCardFlipped = false;
    _cardStartTime = null;
    _errorMessage = null;
    notifyListeners();
  }

  /// Reset error message
  void clearError() {
    _errorMessage = null;
    notifyListeners();
  }

  String _getFailureMessage(failure) {
    return failure.message ?? 'An error occurred';
  }

  @override
  void dispose() {
    _currentSession = null;
    super.dispose();
  }
}
