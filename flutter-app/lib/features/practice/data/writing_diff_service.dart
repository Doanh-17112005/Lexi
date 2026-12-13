import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';
import 'package:lexilingo_app/features/practice/domain/entities/writing_diff_entities.dart';

class WritingDiffService {
  final ApiClient? _apiClient;
  final MistakeNotebookRepository _mistakeRepository;

  WritingDiffService({
    ApiClient? apiClient,
    MistakeNotebookRepository mistakeRepository = const MistakeNotebookRepository(),
  }) : _apiClient = apiClient,
       _mistakeRepository = mistakeRepository;

  ApiClient? get _client {
    if (_apiClient != null) return _apiClient;
    if (sl.isRegistered<ApiClient>()) return sl<ApiClient>();
    return null;
  }

  Future<WritingDiffReviewResult> reviewWriting({
    required String text,
    String promptEn = '',
    String targetLevel = 'B2',
    String writingType = 'paragraph',
  }) async {
    final client = _client;
    if (client == null) {
      throw StateError('ApiClient is not registered');
    }

    final response = await client.post(
      '/writing/diff-review',
      body: {
        'text': text,
        'prompt_en': promptEn,
        'target_level': targetLevel,
        'writing_type': writingType,
      },
      timeout: const Duration(seconds: 25),
    );
    return WritingDiffReviewResult.fromJson(response);
  }

  static const Map<String, String> _categoryViLabels = {
    'vietlish': 'Vietlish',
    'grammar': 'Ngữ pháp',
    'word_choice': 'Từ vựng',
    'cohesion': 'Liên kết câu',
  };

  Future<bool> saveDiffToMistakeNotebook(
    WritingDiffItem item, {
    String sourceTitle = 'AI Writing Diff',
    String sourceId = 'writing_diff',
    String promptEn = '',
    String targetLevel = 'B2',
  }) async {
    MistakeNotebookEntry? remoteEntry;
    String? remoteSavedId;
    final client = _client;
    if (client != null) {
      try {
        final res = await client.post(
          '/writing/diff-review/save-mistake',
          body: {
            'original_segment': item.originalSegment,
            'upgraded_segment': item.upgradedSegment,
            'category': item.category,
            'explanation_vi': item.explanationVi,
            'source_title': sourceTitle,
            'source_id': sourceId,
            'prompt_en': promptEn,
            'target_level': targetLevel,
          },
        );
        final rawData = res['data'] is Map
            ? Map<String, dynamic>.from(res['data'] as Map)
            : Map<String, dynamic>.from(res);
        final idStr = rawData['id']?.toString() ?? '';
        if (idStr.isNotEmpty) {
          remoteSavedId = idStr;
          if ((rawData['question']?.toString() ?? '').isNotEmpty) {
            remoteEntry = MistakeNotebookEntry.fromJson(rawData);
          }
        }
      } catch (_) {
        // Fall through to offline save + sync queue below.
      }
    }

    final categoryLabel = _categoryViLabels[item.category] ?? item.category;
    final fallbackEntry = MistakeNotebookEntry(
      id:
          remoteSavedId ??
          MistakeNotebookEntry.buildId(
            sourceType: 'writing_diff',
            sourceId: sourceId,
            questionId: '${item.category}_${item.originalSegment.hashCode}',
            selectedAnswer: item.originalSegment,
          ),
      sourceType: 'writing_diff',
      sourceId: sourceId,
      sourceTitle: sourceTitle,
      question:
          'Nâng cấp câu ($categoryLabel • $targetLevel): "${item.originalSegment}"',
      selectedAnswer: item.originalSegment,
      correctAnswer: item.upgradedSegment,
      explanation: item.explanationVi,
      skill: 'writing',
      createdAt: DateTime.now(),
    );

    if (remoteSavedId != null) {
      await _mistakeRepository.cacheLocalEntry(remoteEntry ?? fallbackEntry);
    } else {
      await _mistakeRepository.saveMistake(fallbackEntry);
    }
    return true;
  }
}
