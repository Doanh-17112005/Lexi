import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/network/api_client.dart';

class SpeakingModeInfo {
  final String id;
  final String labelEn;
  final String labelVi;
  final String descriptionVi;
  final bool isScripted;

  const SpeakingModeInfo({
    required this.id,
    required this.labelEn,
    required this.labelVi,
    required this.descriptionVi,
    required this.isScripted,
  });
}

const List<SpeakingModeInfo> kSpeakingStudioModes = [
  SpeakingModeInfo(
    id: 'read_aloud',
    labelEn: 'Read Aloud',
    labelVi: 'Đọc thành tiếng',
    descriptionVi: 'Đọc rõ câu hoặc đoạn mẫu theo đúng trọng âm và nối âm.',
    isScripted: true,
  ),
  SpeakingModeInfo(
    id: 'repeat_after_audio',
    labelEn: 'Repeat After Audio',
    labelVi: 'Nghe & nhắc lại',
    descriptionVi: 'Nghe câu mẫu rồi lặp lại tự nhiên đúng ngữ điệu.',
    isScripted: true,
  ),
  SpeakingModeInfo(
    id: 'shadowing',
    labelEn: 'Shadowing',
    labelVi: 'Nói đuổi theo mẫu',
    descriptionVi: 'Bám sát nhịp độ, ngắt nghỉ và cụm từ nối của bản mẫu.',
    isScripted: true,
  ),
  SpeakingModeInfo(
    id: 'answer_questions',
    labelEn: 'Answer Questions',
    labelVi: 'Trả lời câu hỏi',
    descriptionVi: 'Trả lời trực tiếp câu hỏi mở kèm lý do hoặc ví dụ.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'describe_pictures',
    labelEn: 'Describe Pictures',
    labelVi: 'Mô tả hình ảnh',
    descriptionVi: 'Miêu tả bối cảnh, hành động và chi tiết xung quanh.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'story_retelling',
    labelEn: 'Story Retelling',
    labelVi: 'Kể lại câu chuyện',
    descriptionVi: 'Tóm tắt và kể lại tình huống bằng vốn từ của riêng bạn.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'situational_conversation',
    labelEn: 'Situational Conversation',
    labelVi: 'Hội thoại tình huống',
    descriptionVi: 'Ứng xử giao tiếp đời thực tại quán ăn, nhà thuốc, sân bay.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'free_speaking',
    labelEn: 'Free Speaking',
    labelVi: 'Nói tự do',
    descriptionVi: 'Diễn đạt quan điểm và trải nghiệm cá nhân trong 45–60 giây.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'roleplay',
    labelEn: 'Roleplay',
    labelVi: 'Nhập vai',
    descriptionVi: 'Nhập vai thương lượng hoặc xử lý tình huống nghề nghiệp.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'interview',
    labelEn: 'Interview',
    labelVi: 'Phỏng vấn',
    descriptionVi: 'Trả lời câu hỏi phỏng vấn theo cấu trúc STAR mạch lạc.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'presentation',
    labelEn: 'Presentation',
    labelVi: 'Thuyết trình',
    descriptionVi: 'Mở bài, dẫn dắt luận điểm và nhấn mạnh thông điệp chính.',
    isScripted: false,
  ),
  SpeakingModeInfo(
    id: 'debate',
    labelEn: 'Debate',
    labelVi: 'Tranh luận',
    descriptionVi: 'Bảo vệ lập trường đa chiều với từ nối nhượng bộ và dẫn chứng.',
    isScripted: false,
  ),
];

const List<String> kCefrLevels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];

const List<String> kContentTopics = [
  'All',
  'daily',
  'travel',
  'business',
  'technology',
  'science',
  'health',
  'education',
  'general',
];

class ContentQuestion {
  final String question;
  final List<String> options;
  final String correctAnswer;
  final String explanationVi;

  const ContentQuestion({
    required this.question,
    required this.options,
    required this.correctAnswer,
    required this.explanationVi,
  });

  factory ContentQuestion.fromJson(Map<String, dynamic> json) {
    final rawOptions = json['options'];
    return ContentQuestion(
      question: json['question']?.toString() ?? '',
      options: rawOptions is List
          ? rawOptions.map((e) => e.toString()).toList()
          : const [],
      correctAnswer: json['correct_answer']?.toString() ?? '',
      explanationVi: json['explanation_vi']?.toString() ?? '',
    );
  }
}

class ContextualVocabItem {
  final String word;
  final String ipa;
  final String meaningVi;
  final String example;

  const ContextualVocabItem({
    required this.word,
    required this.ipa,
    required this.meaningVi,
    required this.example,
  });

  factory ContextualVocabItem.fromJson(Map<String, dynamic> json) {
    return ContextualVocabItem(
      word: json['word']?.toString() ?? '',
      ipa: json['ipa']?.toString() ?? '',
      meaningVi: json['meaning_vi']?.toString() ?? '',
      example: json['example']?.toString() ?? '',
    );
  }
}

class ContentBankItem {
  final String id;
  final String slug;
  final String contentType;
  final String skill;
  final String? subMode;
  final String cefrLevel;
  final String topic;
  final int difficulty;
  final String title;
  final String promptEn;
  final String? promptVi;
  final String? ipa;
  final Map<String, dynamic> payload;
  final String sourceTier;
  final String masteryState;
  final int seenCount;

  const ContentBankItem({
    required this.id,
    required this.slug,
    required this.contentType,
    required this.skill,
    this.subMode,
    required this.cefrLevel,
    required this.topic,
    this.difficulty = 1,
    required this.title,
    required this.promptEn,
    this.promptVi,
    this.ipa,
    this.payload = const {},
    this.sourceTier = 'db_published',
    this.masteryState = 'new',
    this.seenCount = 0,
  });

  factory ContentBankItem.fromJson(Map<String, dynamic> json) {
    final rawPayload = json['payload'];
    return ContentBankItem(
      id: json['id']?.toString() ?? json['slug']?.toString() ?? '',
      slug: json['slug']?.toString() ?? json['id']?.toString() ?? '',
      contentType: json['content_type']?.toString() ?? 'speaking',
      skill: json['skill']?.toString() ?? 'speaking',
      subMode: json['sub_mode']?.toString(),
      cefrLevel: (json['cefr_level']?.toString() ?? 'B1').toUpperCase(),
      topic: json['topic']?.toString() ?? 'general',
      difficulty: (json['difficulty'] as num?)?.toInt() ?? 1,
      title: json['title']?.toString() ?? '',
      promptEn: json['prompt_en']?.toString() ?? '',
      promptVi: json['prompt_vi']?.toString(),
      ipa: json['ipa']?.toString(),
      payload: rawPayload is Map<String, dynamic>
          ? rawPayload
          : (rawPayload is Map
                ? Map<String, dynamic>.from(rawPayload)
                : const {}),
      sourceTier: json['source_tier']?.toString() ?? 'db_published',
      masteryState: json['mastery_state']?.toString() ?? 'new',
      seenCount: (json['seen_count'] as num?)?.toInt() ?? 0,
    );
  }

  List<String> _stringList(String key) {
    final raw = payload[key];
    if (raw is List) {
      return raw.map((e) => e.toString()).where((s) => s.isNotEmpty).toList();
    }
    return const [];
  }

  // Speaking getters
  String get sampleResponse => payload['sample_response']?.toString() ?? '';
  List<String> get alternativeExpressions =>
      _stringList('alternative_expressions');
  List<String> get focusCriteria => _stringList('focus_criteria');
  String get cueNotes => payload['cue_notes']?.toString() ?? (promptVi ?? '');

  // Vocabulary getters
  String get word => payload['word']?.toString() ?? title;
  String get partOfSpeech => payload['part_of_speech']?.toString() ?? 'word';
  String get definition => payload['definition']?.toString() ?? promptEn;
  String get vietnameseMeaning =>
      payload['vietnamese_meaning']?.toString() ?? (promptVi ?? '');
  List<String> get collocations => _stringList('collocations');
  List<String> get synonyms => _stringList('synonyms');
  List<String> get antonyms => _stringList('antonyms');
  List<String> get commonMistakes => _stringList('common_mistakes');
  String get memoryTip => payload['memory_tip']?.toString() ?? '';

  List<Map<String, String>> get senses {
    final raw = payload['senses'];
    if (raw is! List) return const [];
    return raw
        .whereType<Map>()
        .map((m) => m.map((k, v) => MapEntry(k.toString(), v.toString())))
        .toList();
  }

  List<Map<String, String>> get bilingualExamples {
    final raw = payload['examples'];
    if (raw is! List) return const [];
    return raw.map((e) {
      if (e is Map) {
        return {
          'en': e['en']?.toString() ?? '',
          'vi': e['vi']?.toString() ?? '',
        };
      }
      return {'en': e.toString(), 'vi': ''};
    }).toList();
  }

  // Grammar getters
  String get theory => payload['theory']?.toString() ?? '';
  String get grammarForm => payload['form']?.toString() ?? '';
  String get grammarUsage => payload['usage']?.toString() ?? '';
  String get exerciseType =>
      payload['exercise_type']?.toString() ?? subMode ?? 'mcq';
  List<String> get options => _stringList('options');
  String get correctAnswer => payload['correct_answer']?.toString() ?? '';
  Map<String, dynamic> get explanationMap {
    final raw = payload['explanation'];
    if (raw is Map<String, dynamic>) return raw;
    if (raw is Map) return Map<String, dynamic>.from(raw);
    return const {};
  }

  // Listening & Reading getters
  String get transcript => payload['transcript']?.toString() ?? promptEn;
  String get transcriptVi =>
      payload['transcript_vi']?.toString() ?? (promptVi ?? '');
  String get dictationTarget =>
      payload['dictation_target']?.toString() ?? promptEn;
  String get passage => payload['passage']?.toString() ?? promptEn;
  String get passageVi =>
      payload['passage_vi']?.toString() ?? (promptVi ?? '');

  List<ContentQuestion> get questions {
    final raw = payload['questions'];
    if (raw is! List) return const [];
    return raw
        .whereType<Map>()
        .map((m) => ContentQuestion.fromJson(Map<String, dynamic>.from(m)))
        .toList();
  }

  List<ContextualVocabItem> get contextualVocabulary {
    final raw = payload['contextual_vocabulary'];
    if (raw is! List) return const [];
    return raw
        .whereType<Map>()
        .map((m) => ContextualVocabItem.fromJson(Map<String, dynamic>.from(m)))
        .toList();
  }

  // Writing getters
  String get writingType =>
      payload['writing_type']?.toString() ?? subMode ?? 'paragraph';
  int get minWords => (payload['min_words'] as num?)?.toInt() ?? 25;
  int get maxWords => (payload['max_words'] as num?)?.toInt() ?? 140;
  List<String> get checklist => _stringList('checklist');
  List<String> get usefulPhrases => _stringList('useful_phrases');
  String get modelOutline => payload['model_outline']?.toString() ?? '';
}

class AdaptiveSessionResponse {
  final String sessionId;
  final List<ContentBankItem> items;
  final Map<String, int> mixBreakdown;
  final int eligiblePoolCount;
  final int unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final double repetitionRate;
  final int topicDiversity;
  final String sourceTier;
  final bool usedFallback;

  const AdaptiveSessionResponse({
    required this.sessionId,
    required this.items,
    this.mixBreakdown = const {'new': 0, 'review': 0, 'mastered': 0},
    this.eligiblePoolCount = 0,
    this.unseenPoolCount = 0,
    this.poolExhausted = false,
    this.poolNotice,
    this.repetitionRate = 0.0,
    this.topicDiversity = 0,
    this.sourceTier = 'curated_starter',
    this.usedFallback = false,
  });

  factory AdaptiveSessionResponse.fromJson(Map<String, dynamic> json) {
    final rawItems = json['items'];
    final rawMix = json['mix_breakdown'];
    return AdaptiveSessionResponse(
      sessionId: json['session_id']?.toString() ?? '',
      items: rawItems is List
          ? rawItems
                .whereType<Map>()
                .map(
                  (m) => ContentBankItem.fromJson(Map<String, dynamic>.from(m)),
                )
                .toList()
          : const [],
      mixBreakdown: rawMix is Map
          ? rawMix.map(
              (k, v) => MapEntry(k.toString(), (v as num?)?.toInt() ?? 0),
            )
          : const {'new': 0, 'review': 0, 'mastered': 0},
      eligiblePoolCount: (json['eligible_pool_count'] as num?)?.toInt() ?? 0,
      unseenPoolCount: (json['unseen_pool_count'] as num?)?.toInt() ?? 0,
      poolExhausted: json['pool_exhausted'] as bool? ?? false,
      poolNotice: json['pool_notice']?.toString(),
      repetitionRate: (json['repetition_rate'] as num?)?.toDouble() ?? 0.0,
      topicDiversity: (json['topic_diversity'] as num?)?.toInt() ?? 0,
      sourceTier: json['source_tier']?.toString() ?? 'db_published',
      usedFallback: false,
    );
  }
}

class SpeakingEvaluationResult {
  final String subMode;
  final String cefrLevel;
  final String transcript;
  final int wordCount;
  final String assessmentMode;
  final bool acousticPronunciationAvailable;
  final double? pronunciationScore;
  final double contentScore;
  final double grammarScore;
  final double vocabularyScore;
  final double clarityScore;
  final double fluencyScore;
  final double naturalnessScore;
  final double lexicalCoverage;
  final bool passed;
  final List<Map<String, dynamic>> wordComparison;
  final List<Map<String, String>> grammarSuggestions;
  final List<String> alternativeExpressions;
  final List<String> strengths;
  final List<String> improvements;
  final List<String> evaluationNotes;
  final String honestyDisclaimer;

  const SpeakingEvaluationResult({
    required this.subMode,
    required this.cefrLevel,
    required this.transcript,
    required this.wordCount,
    required this.assessmentMode,
    required this.acousticPronunciationAvailable,
    this.pronunciationScore,
    required this.contentScore,
    required this.grammarScore,
    required this.vocabularyScore,
    required this.clarityScore,
    required this.fluencyScore,
    required this.naturalnessScore,
    required this.lexicalCoverage,
    required this.passed,
    this.wordComparison = const [],
    this.grammarSuggestions = const [],
    this.alternativeExpressions = const [],
    this.strengths = const [],
    this.improvements = const [],
    this.evaluationNotes = const [],
    required this.honestyDisclaimer,
  });

  factory SpeakingEvaluationResult.fromJson(Map<String, dynamic> json) {
    List<String> strList(String key) {
      final raw = json[key];
      if (raw is List) return raw.map((e) => e.toString()).toList();
      return const [];
    }

    final rawPron = json['pronunciation_score'];
    final hasAcoustic =
        json['acoustic_pronunciation_available'] as bool? ?? false;

    return SpeakingEvaluationResult(
      subMode: json['sub_mode']?.toString() ?? 'read_aloud',
      cefrLevel: json['cefr_level']?.toString() ?? 'B1',
      transcript: json['transcript']?.toString() ?? '',
      wordCount: (json['word_count'] as num?)?.toInt() ?? 0,
      assessmentMode: json['assessment_mode']?.toString() ?? 'transcript_only',
      acousticPronunciationAvailable: hasAcoustic,
      pronunciationScore: hasAcoustic && rawPron is num
          ? rawPron.toDouble()
          : null,
      contentScore: (json['content_score'] as num?)?.toDouble() ?? 0.0,
      grammarScore: (json['grammar_score'] as num?)?.toDouble() ?? 0.0,
      vocabularyScore: (json['vocabulary_score'] as num?)?.toDouble() ?? 0.0,
      clarityScore: (json['clarity_score'] as num?)?.toDouble() ?? 0.0,
      fluencyScore: (json['fluency_score'] as num?)?.toDouble() ?? 0.0,
      naturalnessScore: (json['naturalness_score'] as num?)?.toDouble() ?? 0.0,
      lexicalCoverage: (json['lexical_coverage'] as num?)?.toDouble() ?? 0.0,
      passed: json['passed'] as bool? ?? false,
      wordComparison: json['word_comparison'] is List
          ? (json['word_comparison'] as List)
                .whereType<Map>()
                .map((m) => Map<String, dynamic>.from(m))
                .toList()
          : const [],
      grammarSuggestions: json['grammar_suggestions'] is List
          ? (json['grammar_suggestions'] as List)
                .whereType<Map>()
                .map(
                  (m) => m.map((k, v) => MapEntry(k.toString(), v.toString())),
                )
                .toList()
          : const [],
      alternativeExpressions: strList('alternative_expressions'),
      strengths: strList('strengths'),
      improvements: strList('improvements'),
      evaluationNotes: strList('evaluation_notes'),
      honestyDisclaimer:
          json['honesty_disclaimer']?.toString() ??
          'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
    );
  }
}

class WritingEvaluationResult {
  final String writingType;
  final String cefrLevel;
  final int wordCount;
  final int sentenceCount;
  final int minWords;
  final int maxWords;
  final String wordCountStatus;
  final String wordCountFeedbackVi;
  final double overallScore;
  final double grammarScore;
  final double vocabularyScore;
  final double coherenceScore;
  final double taskAchievementScore;
  final double lexicalDiversity;
  final double checklistCoverage;
  final List<Map<String, dynamic>> checklistResults;
  final List<Map<String, String>> corrections;
  final List<String> strengths;
  final List<String> nextStepsVi;
  final String upgradedSample;
  final String summaryVi;

  const WritingEvaluationResult({
    required this.writingType,
    required this.cefrLevel,
    required this.wordCount,
    required this.sentenceCount,
    required this.minWords,
    required this.maxWords,
    required this.wordCountStatus,
    required this.wordCountFeedbackVi,
    required this.overallScore,
    required this.grammarScore,
    required this.vocabularyScore,
    required this.coherenceScore,
    required this.taskAchievementScore,
    required this.lexicalDiversity,
    required this.checklistCoverage,
    this.checklistResults = const [],
    this.corrections = const [],
    this.strengths = const [],
    this.nextStepsVi = const [],
    required this.upgradedSample,
    required this.summaryVi,
  });

  factory WritingEvaluationResult.fromJson(Map<String, dynamic> json) {
    List<String> strList(String key) {
      final raw = json[key];
      if (raw is List) return raw.map((e) => e.toString()).toList();
      return const [];
    }

    return WritingEvaluationResult(
      writingType: json['writing_type']?.toString() ?? 'paragraph',
      cefrLevel: json['cefr_level']?.toString() ?? 'B1',
      wordCount: (json['word_count'] as num?)?.toInt() ?? 0,
      sentenceCount: (json['sentence_count'] as num?)?.toInt() ?? 0,
      minWords: (json['min_words'] as num?)?.toInt() ?? 25,
      maxWords: (json['max_words'] as num?)?.toInt() ?? 150,
      wordCountStatus: json['word_count_status']?.toString() ?? 'within_range',
      wordCountFeedbackVi: json['word_count_feedback_vi']?.toString() ?? '',
      overallScore: (json['overall_score'] as num?)?.toDouble() ?? 0.0,
      grammarScore: (json['grammar_score'] as num?)?.toDouble() ?? 0.0,
      vocabularyScore: (json['vocabulary_score'] as num?)?.toDouble() ?? 0.0,
      coherenceScore: (json['coherence_score'] as num?)?.toDouble() ?? 0.0,
      taskAchievementScore:
          (json['task_achievement_score'] as num?)?.toDouble() ?? 0.0,
      lexicalDiversity: (json['lexical_diversity'] as num?)?.toDouble() ?? 0.0,
      checklistCoverage:
          (json['checklist_coverage'] as num?)?.toDouble() ?? 0.0,
      checklistResults: json['checklist_results'] is List
          ? (json['checklist_results'] as List)
                .whereType<Map>()
                .map((m) => Map<String, dynamic>.from(m))
                .toList()
          : const [],
      corrections: json['corrections'] is List
          ? (json['corrections'] as List)
                .whereType<Map>()
                .map(
                  (m) => m.map((k, v) => MapEntry(k.toString(), v.toString())),
                )
                .toList()
          : const [],
      strengths: strList('strengths'),
      nextStepsVi: strList('next_steps_vi'),
      upgradedSample: json['upgraded_sample']?.toString() ?? '',
      summaryVi: json['summary_vi']?.toString() ?? '',
    );
  }
}

/// Unified Content Engine client with offline curated starter fallback.
///
/// Accepts optional [ApiClient] for direct test injection or falls back to
/// `sl<ApiClient>()` when registered in GetIt.
class ContentBankService {
  final ApiClient? _injectedClient;

  ContentBankService({ApiClient? apiClient}) : _injectedClient = apiClient;

  ApiClient? get _client {
    if (_injectedClient != null) return _injectedClient;
    if (sl.isRegistered<ApiClient>()) return sl<ApiClient>();
    return null;
  }

  String _buildQuery(Map<String, String?> params) {
    final clean = <String, String>{};
    params.forEach((key, value) {
      if (value != null &&
          value.trim().isNotEmpty &&
          value.trim().toLowerCase() != 'all') {
        clean[key] = value.trim();
      }
    });
    if (clean.isEmpty) return '';
    return '?${Uri(queryParameters: clean).query}';
  }

  Future<List<ContentBankItem>> fetchItems({
    String? cefr,
    String? topic,
    String? skill,
    String? contentType,
    String? subMode,
    int? difficulty,
    int limit = 50,
    int offset = 0,
  }) async {
    final client = _client;
    if (client != null) {
      try {
        final qs = _buildQuery({
          'cefr': cefr,
          'topic': topic,
          'skill': skill,
          'content_type': contentType,
          'sub_mode': subMode,
          'difficulty': difficulty?.toString(),
          'limit': '$limit',
          'offset': '$offset',
        });
        final resp = await client.get('/content-bank/items$qs');
        final rawItems = resp['items'];
        if (rawItems is List) {
          return rawItems
              .whereType<Map>()
              .map(
                (m) => ContentBankItem.fromJson(Map<String, dynamic>.from(m)),
              )
              .toList();
        }
      } catch (e) {
        debugPrint('ContentBankService.fetchItems fallback: $e');
      }
    }

    return _filterStarterItems(
      cefr: cefr,
      topic: topic,
      skill: skill,
      contentType: contentType,
      subMode: subMode,
    ).skip(offset).take(limit).toList();
  }

  Future<AdaptiveSessionResponse> fetchAdaptiveSession({
    int count = 8,
    String? skill,
    String? contentType,
    String? subMode,
    String? cefr,
    String? topic,
    List<String> excludeIds = const [],
    String? sessionId,
  }) async {
    final client = _client;
    if (client != null) {
      try {
        final qs = _buildQuery({
          'count': '$count',
          'skill': skill,
          'content_type': contentType,
          'sub_mode': subMode,
          'cefr': cefr,
          'topic': topic,
          'exclude_ids': excludeIds.isNotEmpty ? excludeIds.join(',') : null,
          'session_id': sessionId,
        });
        final resp = await client.get('/content-bank/adaptive-session$qs');
        if (resp.containsKey('items')) {
          return AdaptiveSessionResponse.fromJson(resp);
        }
      } catch (e) {
        debugPrint('ContentBankService.fetchAdaptiveSession fallback: $e');
      }
    }

    final pool = _filterStarterItems(
      skill: skill,
      contentType: contentType,
      subMode: subMode,
      cefr: cefr,
      topic: topic,
    );
    final excludedSet = excludeIds.toSet();
    final unseen = pool
        .where((item) => !excludedSet.contains(item.id))
        .toList();
    final exhausted = pool.isNotEmpty && unseen.isEmpty;
    final working = unseen.isNotEmpty ? unseen : pool;
    final selected = working.take(count).toList();
    final topicsPresent = selected.map((e) => e.topic).toSet();

    return AdaptiveSessionResponse(
      sessionId: sessionId ?? 'local-${DateTime.now().millisecondsSinceEpoch}',
      items: selected,
      mixBreakdown: {'new': selected.length, 'review': 0, 'mastered': 0},
      eligiblePoolCount: pool.length,
      unseenPoolCount: unseen.length,
      poolExhausted: pool.isEmpty || exhausted,
      poolNotice: pool.isEmpty
          ? 'Chưa có bài mẫu đúng bộ lọc CEFR/chủ đề đang chọn trong kho cục bộ.'
          : (exhausted
                ? 'Đã xoay hết các câu hiện có cho bộ lọc này — mở vòng ôn tập lại.'
                : null),
      repetitionRate: 0.0,
      topicDiversity: topicsPresent.length,
      sourceTier: 'curated_starter',
      usedFallback: true,
    );
  }

  Future<bool> recordEncounter({
    required String contentItemId,
    required bool isCorrect,
    double? score,
    String? sessionId,
    String userAnswer = '',
    String correctAnswer = '',
    String explanation = '',
  }) async {
    final client = _client;
    if (client == null || contentItemId.trim().isEmpty) return false;
    try {
      final resp = await client.post(
        '/content-bank/encounters',
        body: {
          'content_item_id': contentItemId,
          'is_correct': isCorrect,
          if (score != null) 'score': score,
          if (sessionId != null) 'session_id': sessionId,
          if (userAnswer.isNotEmpty) 'user_answer': userAnswer,
          if (correctAnswer.isNotEmpty) 'correct_answer': correctAnswer,
          if (explanation.isNotEmpty) 'explanation': explanation,
        },
      );
      return resp['recorded'] as bool? ?? false;
    } catch (e) {
      debugPrint('ContentBankService.recordEncounter skipped: $e');
      return false;
    }
  }

  Future<ContentBankItem?> fetchWordOfTheDay({String? cefr}) async {
    final client = _client;
    if (client != null) {
      try {
        final qs = _buildQuery({'cefr': cefr});
        final resp = await client.get('/content-bank/word-of-the-day$qs');
        final rawItem = resp['item'];
        if (rawItem is Map) {
          return ContentBankItem.fromJson(Map<String, dynamic>.from(rawItem));
        }
      } catch (e) {
        debugPrint('ContentBankService.fetchWordOfTheDay fallback: $e');
      }
    }

    final vocab = _filterStarterItems(
      skill: 'vocabulary',
      contentType: 'vocabulary',
      cefr: cefr,
    );
    if (vocab.isEmpty) return null;
    final dayIdx = DateTime.now().day % vocab.length;
    return vocab[dayIdx];
  }

  Future<AdaptiveSessionResponse> fetchDailyMix({
    int count = 8,
    String? cefr,
    String? topic,
  }) async {
    final client = _client;
    if (client != null) {
      try {
        final qs = _buildQuery({
          'count': '$count',
          'cefr': cefr,
          'topic': topic,
        });
        final resp = await client.get('/content-bank/daily-mix$qs');
        if (resp.containsKey('items')) {
          return AdaptiveSessionResponse.fromJson(resp);
        }
      } catch (e) {
        debugPrint('ContentBankService.fetchDailyMix fallback: $e');
      }
    }
    return fetchAdaptiveSession(count: count, cefr: cefr, topic: topic);
  }

  Future<SpeakingEvaluationResult> evaluateSpeaking({
    required String promptEn,
    required String transcript,
    String subMode = 'read_aloud',
    String cefrLevel = 'B1',
    String? targetIpa,
    bool hasAcousticAlignment = false,
    Map<String, dynamic>? acousticScores,
  }) async {
    final client = _client;
    if (client != null) {
      try {
        final resp = await client.post(
          '/content-bank/speaking/evaluate',
          body: {
            'prompt_en': promptEn,
            'transcript': transcript,
            'sub_mode': subMode,
            'cefr_level': cefrLevel,
            if (targetIpa != null && targetIpa.isNotEmpty)
              'target_ipa': targetIpa,
            'has_acoustic_alignment': hasAcousticAlignment,
            if (acousticScores != null) 'acoustic_scores': acousticScores,
          },
        );
        if (resp.containsKey('content_score')) {
          return SpeakingEvaluationResult.fromJson(resp);
        }
      } catch (e) {
        debugPrint('ContentBankService.evaluateSpeaking local fallback: $e');
      }
    }

    return _evaluateSpeakingLocally(
      promptEn: promptEn,
      transcript: transcript,
      subMode: subMode,
      cefrLevel: cefrLevel,
      hasAcousticAlignment: hasAcousticAlignment,
      acousticScores: acousticScores,
    );
  }

  Future<WritingEvaluationResult> evaluateWriting({
    required String promptEn,
    required String responseText,
    String writingType = 'paragraph',
    String cefrLevel = 'B1',
    int? minWords,
    int? maxWords,
    List<String>? checklist,
  }) async {
    final client = _client;
    if (client != null) {
      try {
        final resp = await client.post(
          '/content-bank/writing/evaluate',
          body: {
            'prompt_en': promptEn,
            'response_text': responseText,
            'writing_type': writingType,
            'cefr_level': cefrLevel,
            if (minWords != null) 'min_words': minWords,
            if (maxWords != null) 'max_words': maxWords,
            if (checklist != null) 'checklist': checklist,
          },
        );
        if (resp.containsKey('overall_score')) {
          return WritingEvaluationResult.fromJson(resp);
        }
      } catch (e) {
        debugPrint('ContentBankService.evaluateWriting local fallback: $e');
      }
    }

    return _evaluateWritingLocally(
      promptEn: promptEn,
      responseText: responseText,
      writingType: writingType,
      cefrLevel: cefrLevel,
      minWords: minWords ?? 25,
      maxWords: maxWords ?? 150,
      checklist: checklist ?? const [],
    );
  }

  SpeakingEvaluationResult _evaluateSpeakingLocally({
    required String promptEn,
    required String transcript,
    required String subMode,
    required String cefrLevel,
    required bool hasAcousticAlignment,
    Map<String, dynamic>? acousticScores,
  }) {
    final words = transcript
        .trim()
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty)
        .toList();
    final promptWords = promptEn
        .toLowerCase()
        .replaceAll(RegExp(r'[^\w\s]'), '')
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty)
        .toList();
    final userNorm = words
        .map((w) => w.toLowerCase().replaceAll(RegExp(r'[^\w]'), ''))
        .where((w) => w.isNotEmpty)
        .toList();

    if (userNorm.isEmpty) {
      return SpeakingEvaluationResult(
        subMode: subMode,
        cefrLevel: cefrLevel,
        transcript: transcript.trim(),
        wordCount: 0,
        assessmentMode: 'transcript_only',
        acousticPronunciationAvailable: false,
        pronunciationScore: null,
        contentScore: 0,
        grammarScore: 0,
        vocabularyScore: 0,
        clarityScore: 0,
        fluencyScore: 0,
        naturalnessScore: 0,
        lexicalCoverage: 0,
        passed: false,
        improvements: const [
          'Chưa ghi nhận được lời nói — hãy nói rõ gần micro và thử lại.',
        ],
        evaluationNotes: const [
          'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
        ],
        honestyDisclaimer:
            'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
      );
    }

    final isScripted = const {
      'read_aloud',
      'repeat_after_audio',
      'shadowing',
    }.contains(subMode);

    double coverage = 0.0;
    final comparisons = <Map<String, dynamic>>[];
    if (isScripted && promptWords.isNotEmpty) {
      var hits = 0;
      for (var i = 0; i < promptWords.length; i++) {
        final target = promptWords[i];
        final spoken = i < userNorm.length ? userNorm[i] : '';
        if (spoken == target) {
          hits++;
          comparisons.add({'word': target, 'status': 'matched'});
        } else if (userNorm.contains(target)) {
          hits++;
          comparisons.add({'word': target, 'status': 'reordered'});
        } else {
          comparisons.add({
            'word': target,
            'status': spoken.isEmpty ? 'missing' : 'substituted',
            if (spoken.isNotEmpty) 'spoken': spoken,
          });
        }
      }
      coverage = hits / promptWords.length;
    } else {
      coverage = math.min(1.0, userNorm.toSet().length / 10.0);
    }

    final vocab = (42 + coverage * 52).clamp(30.0, 96.0).toDouble();
    final fluency = (45 + math.min(1.0, userNorm.length / 12.0) * 45)
        .clamp(30.0, 94.0)
        .toDouble();
    final clarity = (42 + coverage * 50).clamp(30.0, 94.0).toDouble();
    const grammar = 80.0;
    const naturalness = 78.0;
    final contentScore =
        ((grammar * 0.24) +
                (vocab * 0.24) +
                (clarity * 0.18) +
                (fluency * 0.18) +
                (naturalness * 0.16))
            .roundToDouble();

    final rawAcoustic = acousticScores?['overall_score'];
    final acousticReady = hasAcousticAlignment && rawAcoustic is num;

    return SpeakingEvaluationResult(
      subMode: subMode,
      cefrLevel: cefrLevel,
      transcript: transcript.trim(),
      wordCount: userNorm.length,
      assessmentMode: acousticReady ? 'acoustic_and_text' : 'transcript_only',
      acousticPronunciationAvailable: acousticReady,
      pronunciationScore: acousticReady ? rawAcoustic.toDouble() : null,
      contentScore: contentScore,
      grammarScore: grammar,
      vocabularyScore: vocab.roundToDouble(),
      clarityScore: clarity.roundToDouble(),
      fluencyScore: fluency.roundToDouble(),
      naturalnessScore: naturalness,
      lexicalCoverage: double.parse(coverage.toStringAsFixed(2)),
      passed: contentScore >= 65,
      wordComparison: comparisons,
      alternativeExpressions: const [
        'To be honest, practicing short sentences daily improves speaking rhythm.',
        'From my perspective, staying consistent matters most.',
      ],
      strengths: [
        if (coverage >= 0.7) 'Bao phủ tốt từ khóa và nội dung câu mục tiêu.',
      ],
      improvements: [
        if (coverage < 0.7)
          'Hãy nghe lại câu mẫu ở tốc độ 0.75x và nói rõ đủ các cụm từ.',
      ],
      evaluationNotes: const [
        'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
      ],
      honestyDisclaimer:
          'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
    );
  }

  WritingEvaluationResult _evaluateWritingLocally({
    required String promptEn,
    required String responseText,
    required String writingType,
    required String cefrLevel,
    required int minWords,
    required int maxWords,
    required List<String> checklist,
  }) {
    final words = responseText
        .trim()
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty)
        .toList();
    final wc = words.length;
    final wcStatus = wc == 0
        ? 'empty'
        : (wc < minWords
              ? 'too_short'
              : (wc > maxWords ? 'too_long' : 'within_range'));
    final lower = responseText.toLowerCase();
    final checklistResults = checklist.map((item) {
      final hasWord =
          wc >= 5 &&
          (item.toLowerCase().contains('greeting')
              ? (lower.contains('hi') ||
                    lower.contains('hello') ||
                    lower.contains('dear'))
              : item.toLowerCase().contains('closing')
              ? (lower.contains('best') ||
                    lower.contains('regards') ||
                    lower.contains('thanks'))
              : true);
      return {
        'item': item,
        'covered': hasWord,
        'evidence': hasWord ? 'Đã đề cập trong bài.' : 'Cần bổ sung ý này.',
      };
    }).toList();
    final covered = checklistResults.where((e) => e['covered'] == true).length;
    final covRatio = checklistResults.isEmpty
        ? 1.0
        : covered / checklistResults.length;

    final overall = wc == 0
        ? 0.0
        : ((wcStatus == 'within_range' ? 86.0 : 68.0) * 0.5 + covRatio * 44.0)
              .clamp(35.0, 95.0)
              .roundToDouble();

    return WritingEvaluationResult(
      writingType: writingType,
      cefrLevel: cefrLevel,
      wordCount: wc,
      sentenceCount: math.max(1, responseText.split(RegExp(r'[.!?]+')).length),
      minWords: minWords,
      maxWords: maxWords,
      wordCountStatus: wcStatus,
      wordCountFeedbackVi: wc == 0
          ? 'Bạn chưa nhập bài viết.'
          : 'Bài viết có $wc từ (khung $minWords–$maxWords từ).',
      overallScore: overall,
      grammarScore: wc == 0 ? 0 : 80,
      vocabularyScore: wc == 0 ? 0 : 78,
      coherenceScore: wc == 0 ? 0 : 79,
      taskAchievementScore: wc == 0 ? 0 : (covRatio * 90).roundToDouble(),
      lexicalDiversity: wc == 0 ? 0 : words.toSet().length / wc,
      checklistCoverage: covRatio,
      checklistResults: checklistResults,
      corrections: const [],
      strengths: [if (wc >= minWords) 'Độ dài đáp ứng yêu cầu cơ bản.'],
      nextStepsVi: [
        if (wc < minWords) 'Mở rộng thêm chi tiết để đạt tối thiểu $minWords từ.',
      ],
      upgradedSample: responseText.trim().isNotEmpty
          ? responseText.trim()
          : 'Hi Minh, could we reschedule our study session to tomorrow at 7:30 PM? Best, Lan.',
      summaryVi: 'Điểm đánh giá cục bộ: $overall/100 ($wc từ).',
    );
  }

  List<ContentBankItem> _filterStarterItems({
    String? cefr,
    String? topic,
    String? skill,
    String? contentType,
    String? subMode,
  }) {
    final normCefr =
        (cefr == null || cefr.trim().isEmpty || cefr.toLowerCase() == 'all')
        ? null
        : cefr.trim().toUpperCase();
    final normTopic =
        (topic == null || topic.trim().isEmpty || topic.toLowerCase() == 'all')
        ? null
        : topic.trim().toLowerCase();
    final normSkill = skill?.trim().toLowerCase();
    final normType = contentType?.trim().toLowerCase();
    final normSub = subMode?.trim().toLowerCase();

    return _curatedStarterBank.where((item) {
      if (normSkill != null &&
          normSkill.isNotEmpty &&
          item.skill != normSkill) {
        return false;
      }
      if (normType != null &&
          normType.isNotEmpty &&
          item.contentType != normType) {
        return false;
      }
      if (normSub != null &&
          normSub.isNotEmpty &&
          normSub != 'all' &&
          item.subMode != normSub) {
        return false;
      }
      if (normCefr != null && item.cefrLevel != normCefr) return false;
      if (normTopic != null && item.topic.toLowerCase() != normTopic) {
        return false;
      }
      return true;
    }).toList();
  }
}

final List<ContentBankItem> _curatedStarterBank = [
  // ── Speaking Studio: all 12 modes covered with starter items ──
  const ContentBankItem(
    id: 'spk-read-aloud-a1-daily-1',
    slug: 'spk-read-aloud-a1-daily-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'read_aloud',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Morning Coffee Routine',
    promptEn:
        'I wake up at six thirty, open the window, and make a warm cup of coffee before work.',
    promptVi:
        'Tôi thức dậy lúc sáu giờ rưỡi, mở cửa sổ và pha một tách cà phê ấm trước giờ làm.',
    ipa:
        '/aɪ weɪk ʌp æt sɪks ˈθɜːrti, ˈoʊpən ðə ˈwɪndoʊ, ænd meɪk ə wɔːrm kʌp ʌv ˈkɔːfi/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'read_aloud',
      'sample_response':
          'I wake up at six thirty, open the window, and make a warm cup of coffee before work.',
      'alternative_expressions': [
        'I usually start my morning at 6:30 with fresh coffee.',
        'First thing in the morning, I brew coffee by the window.',
      ],
      'focus_criteria': ['word_stress', 'linking_sounds', 'clear_endings'],
    },
  ),
  const ContentBankItem(
    id: 'spk-read-aloud-b1-tech-2',
    slug: 'spk-read-aloud-b1-tech-2',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'read_aloud',
    cefrLevel: 'B1',
    topic: 'technology',
    difficulty: 3,
    title: 'Team Release Note',
    promptEn:
        'After fixing the cache bug overnight, the web application loads twice as fast on mobile browsers.',
    promptVi:
        'Sau khi sửa lỗi bộ nhớ đệm qua đêm, ứng dụng web tải nhanh gấp đôi trên trình duyệt di động.',
    ipa:
        '/ˈæftər ˈfɪksɪŋ ðə kæʃ bʌɡ ˌoʊvərˈnaɪt, ðə wɛb ˌæplɪˈkeɪʃən loʊdz twaɪs æz fæst/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'read_aloud',
      'sample_response':
          'After fixing the cache bug overnight, the web application loads twice as fast on mobile browsers.',
      'alternative_expressions': [
        'Now that we resolved the caching issue, mobile load times dropped by half.',
        'Fixing the cache made the mobile web app noticeably faster.',
      ],
      'focus_criteria': ['rhythm', 'technical_terms', 'pauses'],
    },
  ),
  const ContentBankItem(
    id: 'spk-repeat-a1-daily-1',
    slug: 'spk-repeat-a1-daily-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'repeat_after_audio',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Asking for the Bill',
    promptEn:
        'Excuse me, could we have the check when you have a moment, please?',
    promptVi: 'Xin lỗi, bạn có thể cho chúng tôi xin hóa đơn khi tiện không ạ?',
    ipa: '/ɪkˈskjuːz miː, kʊd wiː hæv ðə tʃɛk wɛn juː hæv ə ˈmoʊmənt pliːz/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'repeat_after_audio',
      'sample_response':
          'Excuse me, could we have the check when you have a moment, please?',
      'alternative_expressions': [
        "Could we get the bill whenever you're ready?",
        "Sorry to bother you, we're ready for the check.",
      ],
      'focus_criteria': ['rising_polite_tone', 'linking_could_we'],
    },
  ),
  const ContentBankItem(
    id: 'spk-shadow-b1-daily-1',
    slug: 'spk-shadow-b1-daily-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'shadowing',
    cefrLevel: 'B1',
    topic: 'daily',
    difficulty: 3,
    title: 'Connected Speech Flow',
    promptEn:
        "To be honest, I've been meaning to call you all week, but work kept piling up.",
    promptVi:
        'Thật lòng mà nói, tôi định gọi cho bạn cả tuần nay rồi nhưng công việc cứ chất đống lên.',
    ipa:
        '/tuː biː ˈɑːnɪst, aɪv bɪn ˈmiːnɪŋ tuː kɔːl juː ɔːl wiːk bʌt wɜːrk kɛpt ˈpaɪlɪŋ ʌp/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'shadowing',
      'sample_response':
          "To be honest, I've been meaning to call you all week, but work kept piling up.",
      'alternative_expressions': [
        'Honestly, I meant to call earlier this week, yet deadlines got in the way.',
      ],
      'focus_criteria': ['contractions', 'thought_groups', 'natural_pace'],
    },
  ),
  const ContentBankItem(
    id: 'spk-answer-a1-general-1',
    slug: 'spk-answer-a1-general-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'answer_questions',
    cefrLevel: 'A1',
    topic: 'general',
    difficulty: 1,
    title: 'Weekend Hobbies',
    promptEn:
        'What do you usually enjoy doing on Saturday mornings, and why do you like it?',
    promptVi:
        'Bạn thường thích làm gì vào sáng thứ Bảy và vì sao bạn thích hoạt động đó?',
    ipa: '/wʌt duː juː ˈjuːʒuəli ɪnˈdʒɔɪ ˈduːɪŋ ɑːn ˈsætərdeɪ ˈmɔːrnɪŋz/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'answer_questions',
      'sample_response':
          'On Saturday mornings, I usually ride my bike around the park because the air feels fresh and calm.',
      'alternative_expressions': [
        'I love sleeping in a bit, then grabbing breakfast with friends.',
      ],
      'focus_criteria': ['direct_answer', 'reason_connector_because'],
    },
  ),
  const ContentBankItem(
    id: 'spk-picture-a2-daily-1',
    slug: 'spk-picture-a2-daily-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'describe_pictures',
    cefrLevel: 'A2',
    topic: 'daily',
    difficulty: 2,
    title: 'Neighborhood Farmers Market',
    promptEn:
        'Imagine a sunny Saturday farmers market with wooden stalls, colorful vegetables, and a baker handing fresh bread to a smiling customer. Describe the scene in 3-4 sentences.',
    promptVi:
        'Hãy tưởng tượng khu chợ nông sản sáng thứ Bảy đầy nắng với quầy gỗ, rau củ tươi và bác thợ bánh đưa ổ bánh mì nóng cho khách. Mô tả khung cảnh bằng 3-4 câu.',
    ipa: '/ɪˈmædʒɪn ə ˈsʌni ˈsætərdeɪ ˈfɑːrmərz ˈmɑːrkɪt/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'describe_pictures',
      'sample_response':
          'In this lively morning scene, wooden stalls display bright tomatoes and fresh greens. A friendly baker hands a warm loaf to a customer carrying a canvas bag.',
      'alternative_expressions': [
        'People are browsing fresh produce while chatting with local vendors.',
      ],
      'focus_criteria': ['present_continuous', 'spatial_prepositions'],
    },
  ),
  const ContentBankItem(
    id: 'spk-story-b1-travel-1',
    slug: 'spk-story-b1-travel-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'story_retelling',
    cefrLevel: 'B1',
    topic: 'travel',
    difficulty: 3,
    title: 'The Missed Train Turned Lucky',
    promptEn:
        'Linh missed the 8 AM train to Hue by two minutes. While waiting at a nearby cafe, she met an old classmate who offered her a ride along a scenic coastal road. Retell this story in your own words.',
    promptVi:
        'Linh lỡ chuyến tàu 8 giờ đi Huế đúng 2 phút. Trong lúc đợi ở quán cà phê gần ga, cô gặp lại bạn học cũ và được đi nhờ xe qua cung đường biển tuyệt đẹp. Kể lại theo cách của bạn.',
    ipa: '/lɪŋ mɪst ðə eɪt eɪ-ɛm treɪn tuː hweɪ/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'story_retelling',
      'sample_response':
          'Although missing her morning train annoyed Linh at first, stepping into a quiet cafe changed her trip. She bumped into an old friend and enjoyed a scenic ride along the coast.',
      'alternative_expressions': [
        'Missing the train turned out to be a blessing in disguise for Linh.',
      ],
      'focus_criteria': ['past_tense_consistency', 'narrative_connectors'],
    },
  ),
  const ContentBankItem(
    id: 'spk-situation-a2-health-1',
    slug: 'spk-situation-a2-health-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'situational_conversation',
    cefrLevel: 'A2',
    topic: 'health',
    difficulty: 2,
    title: 'At the Pharmacy',
    promptEn:
        'You have had a mild sore throat since yesterday and need non-drowsy medicine because you still need to drive home. Ask the pharmacist for advice.',
    promptVi:
        'Bạn bị đau họng nhẹ từ hôm qua và cần thuốc không gây buồn ngủ vì còn phải lái xe về. Hãy hỏi dược sĩ tư vấn.',
    ipa: '/aɪv hæd ə maɪld sɔːr θroʊt sɪns ˈjɛstərdeɪ/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'situational_conversation',
      'sample_response':
          "Hi, I've had a mild sore throat since yesterday, and I need something non-drowsy because I'm driving later. What would you recommend?",
      'alternative_expressions': [
        "Could you suggest a sore-throat remedy that doesn't cause sleepiness?",
      ],
      'focus_criteria': ['present_perfect_duration', 'polite_request'],
    },
  ),
  const ContentBankItem(
    id: 'spk-free-b1-general-1',
    slug: 'spk-free-b1-general-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'free_speaking',
    cefrLevel: 'B1',
    topic: 'general',
    difficulty: 3,
    title: 'A Skill You Recently Learned',
    promptEn:
        'Talk freely for 45 seconds about one practical skill you learned recently, what felt hardest at the start, and how it helps you now.',
    promptVi:
        'Nói tự do 45 giây về một kỹ năng thực tế bạn mới học gần đây, điều khó nhất lúc đầu và lợi ích hiện tại.',
    ipa: '/tɔːk ˈfriːli əˈbaʊt wʌn ˈpræktɪkəl skɪl/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'free_speaking',
      'sample_response':
          'Recently I started cooking simple meals at home instead of ordering takeout. Timing ingredients felt tricky at first, yet now I save money and eat healthier.',
      'alternative_expressions': [
        'One useful habit I picked up lately is organizing study notes weekly.',
      ],
      'focus_criteria': ['fluency_flow', 'past_to_present_contrast'],
    },
  ),
  const ContentBankItem(
    id: 'spk-roleplay-b1-travel-1',
    slug: 'spk-roleplay-b1-travel-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'roleplay',
    cefrLevel: 'B1',
    topic: 'travel',
    difficulty: 3,
    title: 'Resolving a Double Booking',
    promptEn:
        'Roleplay: You arrive at a hotel and discover your reserved sea-view room was assigned to another guest. Calmly negotiate a fair upgrade or solution.',
    promptVi:
        'Nhập vai: Bạn tới khách sạn nhận phòng thì phòng view biển đặt trước đã bị xếp nhầm cho khách khác. Bình tĩnh thương lượng hướng xử lý.',
    ipa: '/kʊd wiː tʃɛk ɪf ə ˈkɑːmpərəbəl swiːt ɪz ˈoʊpən/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'roleplay',
      'sample_response':
          "I understand mix-ups happen, though I reserved the sea-view room three weeks ago. Since it isn't available, could you move me to an upgraded suite at no extra charge?",
      'alternative_expressions': [
        "Since the booking error wasn't on my end, I'd appreciate a complimentary upgrade.",
      ],
      'focus_criteria': ['diplomatic_tone', 'conditional_requests'],
    },
  ),
  const ContentBankItem(
    id: 'spk-interview-b2-business-1',
    slug: 'spk-interview-b2-business-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'interview',
    cefrLevel: 'B2',
    topic: 'business',
    difficulty: 4,
    title: 'Explaining a Technical Mistake',
    promptEn:
        'Interview question: Tell me about a time a project plan went wrong and what concrete change you introduced afterward.',
    promptVi:
        'Phỏng vấn: Kể một lần kế hoạch dự án gặp sự cố và thay đổi cụ thể bạn đã áp dụng sau đó.',
    ipa: '/tɛl miː əˈbaʊt ə taɪm ə ˈprɑːdʒɛkt plæn wɛnt rɔːŋ/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'interview',
      'sample_response':
          'Last semester our demo stalled because we skipped early data validation. I took ownership, fixed the seed script, and added a pre-release checklist that prevented future regressions.',
      'alternative_expressions': [
        'We underestimated integration risks, so I instituted a staging dry-run step.',
      ],
      'focus_criteria': ['STAR_method', 'ownership_language'],
    },
  ),
  const ContentBankItem(
    id: 'spk-presentation-c1-tech-1',
    slug: 'spk-presentation-c1-tech-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'presentation',
    cefrLevel: 'C1',
    topic: 'technology',
    difficulty: 5,
    title: 'Opening an Adaptive Learning Pitch',
    promptEn:
        'Deliver a crisp 40-second pitch opening explaining why adaptive spaced repetition outperforms static flashcard decks.',
    promptVi:
        'Trình bày phần mở đầu 40 giây giải thích vì sao lặp lại ngắt quãng thích ứng hiệu quả hơn thẻ từ tĩnh.',
    ipa: '/əˈdæptɪv speɪst ˌrɛpɪˈtɪʃən ˌaʊtpərˈfɔːrmz ˈstætɪk ˈflæʃkɑːrdz/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'presentation',
      'sample_response':
          'Static decks treat every learner identically, wasting time on mastered words while neglecting weak ones. Our adaptive engine prioritizes sixty percent fresh items and resurfaces due concepts right before memory fades.',
      'alternative_expressions': [
        'By matching each review to the forgetting curve, learners double recall per study minute.',
      ],
      'focus_criteria': ['rhetorical_contrast', 'signposting'],
    },
  ),
  const ContentBankItem(
    id: 'spk-debate-c1-tech-1',
    slug: 'spk-debate-c1-tech-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'debate',
    cefrLevel: 'C1',
    topic: 'education',
    difficulty: 5,
    title: 'AI Tutors vs Human Teachers',
    promptEn:
        'Debate stance: Should schools integrate AI speaking companions into daily homework, or risk over-reliance? Argue a balanced position.',
    promptVi:
        'Tranh luận: Trường học có nên tích hợp AI luyện nói vào bài tập hằng ngày hay lo ngại phụ thuộc? Nêu lập luận cân bằng.',
    ipa: '/waɪl ˈaɪ-aɪ kəmˈpænjənz ɪkˈspænd ˈæksɛs/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'debate',
      'sample_response':
          'While AI companions give shy students low-stakes daily speaking practice, they work best as a supplement rather than a substitute. Human teachers remain essential for empathy and nuanced feedback.',
      'alternative_expressions': [
        'A hybrid model maximizes frequent practice without sacrificing authentic mentorship.',
      ],
      'focus_criteria': ['concession_structures', 'balanced_argument'],
    },
  ),
  const ContentBankItem(
    id: 'spk-debate-c2-science-1',
    slug: 'spk-debate-c2-science-1',
    contentType: 'speaking',
    skill: 'speaking',
    subMode: 'debate',
    cefrLevel: 'C2',
    topic: 'science',
    difficulty: 5,
    title: 'Precision Ethics in Genomic Editing',
    promptEn:
        'Deliver a nuanced two-part argument balancing therapeutic promise against long-term societal governance in emerging biotechnology.',
    promptVi:
        'Trình bày lập luận hai chiều tinh tế cân bằng giữa tiềm năng điều trị và quản trị xã hội dài hạn trong công nghệ sinh học.',
    ipa: '/ˌbaɪoʊtɛkˈnɑːlədʒi ˈɡʌvərnəns/',
    sourceTier: 'curated_starter',
    payload: {
      'mode': 'debate',
      'sample_response':
          'Notwithstanding remarkable therapeutic breakthroughs, regulatory frameworks must evolve alongside clinical capability so equity and transparency are never treated as afterthoughts.',
      'alternative_expressions': [
        'Proportional oversight ensures innovation advances responsibly without eroding public trust.',
      ],
      'focus_criteria': ['concessive_register', 'lexical_precision'],
    },
  ),

  // ── Vocabulary starter items across CEFR ──
  const ContentBankItem(
    id: 'voc-a1-commute-1',
    slug: 'voc-a1-commute-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'commute',
    promptEn: 'to travel regularly between home and work or school',
    promptVi: 'đi lại hằng ngày giữa nhà và nơi làm việc/trường học',
    ipa: '/kəˈmjuːt/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'commute',
      'part_of_speech': 'verb / noun',
      'definition':
          'to travel regularly between your home and your workplace or school',
      'vietnamese_meaning':
          'đi làm/đi học hằng ngày (động từ) hoặc chặng đường đi làm (danh từ)',
      'senses': [
        {
          'pos': 'verb',
          'en': 'travel regularly between home and work',
          'vi': 'di chuyển đi làm/học hằng ngày',
        },
        {
          'pos': 'noun',
          'en': 'the regular journey between home and work',
          'vi': 'chặng đường đi làm hằng ngày',
        },
      ],
      'examples': [
        {
          'en': 'She commutes forty minutes by bus every morning.',
          'vi': 'Cô ấy đi làm bốn mươi phút bằng xe buýt mỗi sáng.',
        },
        {
          'en': 'Podcasts make my daily commute much more enjoyable.',
          'vi': 'Podcast giúp chặng đường đi làm của tôi thú vị hơn.',
        },
      ],
      'collocations': ['daily commute', 'commute to work', 'morning commute'],
      'synonyms': ['travel daily', 'ride to work'],
      'antonyms': ['work remotely', 'stay home'],
      'common_mistakes': [
        "Không dùng 'commute' cho chuyến du lịch một lần — chỉ dùng cho tuyến đi làm/học lặp lại.",
      ],
      'memory_tip': 'Com- (cùng) + mute → chặng đường đi làm lặp lại mỗi ngày.',
    },
  ),
  const ContentBankItem(
    id: 'voc-b1-resilient-1',
    slug: 'voc-b1-resilient-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'B1',
    topic: 'business',
    difficulty: 3,
    title: 'resilient',
    promptEn:
        'able to recover quickly after difficult situations or setbacks',
    promptVi: 'kiên cường, nhanh chóng phục hồi sau khó khăn',
    ipa: '/rɪˈzɪliənt/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'resilient',
      'part_of_speech': 'adjective',
      'definition':
          'able to bounce back and adapt effectively after challenges or failure',
      'vietnamese_meaning': 'kiên cường, vững vàng, phục hồi nhanh sau trở ngại',
      'senses': [
        {
          'pos': 'adjective',
          'en': 'emotionally strong after setbacks',
          'vi': 'bền bỉ tinh thần sau vấp ngã',
        },
        {
          'pos': 'adjective',
          'en': 'withstanding system faults or shocks',
          'vi': 'chịu lỗi tốt (hệ thống/vật liệu)',
        },
      ],
      'examples': [
        {
          'en': 'Resilient teams treat small bugs as fast learning signals.',
          'vi': 'Những nhóm vững vàng xem lỗi nhỏ là tín hiệu học nhanh.',
        },
        {
          'en': 'Daily reflection builds a resilient mindset for exams.',
          'vi': 'Tự nhìn nhận mỗi ngày rèn tư duy bền bỉ khi thi cử.',
        },
      ],
      'collocations': ['resilient mindset', 'highly resilient', 'remain resilient'],
      'synonyms': ['adaptable', 'tough', 'steady'],
      'antonyms': ['fragile', 'brittle', 'defeated'],
      'common_mistakes': [
        'Chú ý trọng âm rơi vào âm tiết thứ hai: re-ZIL-ient.',
      ],
      'memory_tip': 'Re- (bật lại) + silient → bật nảy trở lại sau áp lực.',
    },
  ),

  // ── Grammar starter items ──
  const ContentBankItem(
    id: 'gram-a1-present-simple-1',
    slug: 'gram-a1-present-simple-1',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Present Simple Third Person Singular',
    promptEn: 'Lan ___ English with Lexi for twenty minutes every evening.',
    promptVi: 'Lan ___ tiếng Anh cùng Lexi hai mươi phút mỗi tối.',
    ipa: '/ˈpræktɪsɪz/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory':
          'Thì Hiện tại đơn diễn tả thói quen lặp lại hằng ngày. Với chủ ngữ ngôi thứ 3 số ít (he, she, it, tên riêng số ít), động từ thêm -s/-es.',
      'form': 'S (He/She/It) + V-s/es',
      'usage': 'Đi với every evening, usually, always.',
      'common_mistakes': ['Quên thêm -s/-es sau tên riêng số ít.'],
      'options': ['practice', 'practices', 'practicing', 'practiced'],
      'correct_answer': 'practices',
      'explanation': {
        'correct_answer': 'practices',
        'vietnamese_meaning': 'luyện tập (thì hiện tại đơn, ngôi thứ 3 số ít)',
        'why_correct':
            "Chủ ngữ 'Lan' là số ít và 'every evening' chỉ thói quen hiện tại → chia practices.",
        'why_others_wrong': {
          'practice': 'Sai vì nguyên mẫu dùng cho I/you/we/they.',
          'practicing': 'Sai vì thiếu trợ động từ to be.',
          'practiced': 'Sai thì vì không phải quá khứ đã chấm dứt.',
        },
        'grammar_rule': 'Present Simple: He/She/It + V-s/es.',
        'memory_tip': 'Every day + 1 người → gắn đuôi -s/-es.',
      },
    },
  ),
  const ContentBankItem(
    id: 'gram-b1-conditional-2',
    slug: 'gram-b1-conditional-2',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'B1',
    topic: 'business',
    difficulty: 3,
    title: 'Second Conditional (Hypothetical Present)',
    promptEn:
        'If I ___ more fluent in business English, I would apply for the Singapore role.',
    promptVi:
        'Nếu tôi ___ tiếng Anh thương mại trôi chảy hơn, tôi sẽ ứng tuyển vị trí ở Singapore.',
    ipa: '/wɜːr/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory':
          'Câu điều kiện loại 2 diễn tả giả định trái với thực tế ở hiện tại.',
      'form': 'If + S + V2/were, S + would + V-inf',
      'usage': 'Đặt giả thiết ở hiện tại và nêu kết quả tưởng tượng.',
      'common_mistakes': ["Dùng 'would' ngay bên trong mệnh đề If."],
      'options': ['am', 'were', 'will be', 'would be'],
      'correct_answer': 'were',
      'explanation': {
        'correct_answer': 'were',
        'vietnamese_meaning': 'là / ở trình độ (giả định hiện tại)',
        'why_correct':
            "Mệnh đề chính dùng 'would apply' → loại 2; to be trong mệnh đề If chia chuẩn là 'were'.",
        'why_others_wrong': {
          'am': 'Sai vì thì hiện tại không khớp giả định would.',
          'will be': 'Không dùng will trong mệnh đề If.',
          'would be': 'Không lặp would ngay trong mệnh đề If.',
        },
        'grammar_rule': 'Type 2 Conditional: If + S + V2/were, S + would + V.',
        'memory_tip': "Thấy 'would' vế sau → vế If lùi thì về V2/were.",
      },
    },
  ),

  // ── Listening starter items ──
  const ContentBankItem(
    id: 'list-a2-announcement-1',
    slug: 'list-a2-announcement-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'announcement',
    cefrLevel: 'A2',
    topic: 'travel',
    difficulty: 2,
    title: 'Train Platform Change Announcement',
    promptEn:
        'Attention passengers traveling on the 9:15 express train to Da Nang: the train will now depart from Platform 4 instead of Platform 2 due to track maintenance.',
    promptVi:
        'Thông báo hành khách chuyến tàu nhanh 9:15 đi Đà Nẵng: tàu sẽ khởi hành từ Sân ga số 4 thay vì Sân ga số 2 do bảo trì đường ray.',
    ipa: '/əˈtɛnʃən ˈpæsəndʒərz/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'announcement',
      'transcript':
          'Attention passengers traveling on the 9:15 express train to Da Nang: the train will now depart from Platform 4 instead of Platform 2 due to track maintenance.',
      'transcript_vi':
          'Lưu ý hành khách đi chuyến tàu nhanh 9:15 tới Đà Nẵng: tàu sẽ khởi hành tại Sân ga số 4 thay vì Sân ga số 2 do bảo trì đường ray.',
      'dictation_target':
          'The train will now depart from Platform 4 instead of Platform 2.',
      'questions': [
        {
          'question': 'Which platform will the 9:15 Da Nang train leave from?',
          'options': ['Platform 2', 'Platform 4', 'Platform 5', 'Platform 9'],
          'correct_answer': 'Platform 4',
          'explanation_vi':
              "Thông báo nói rõ 'depart from Platform 4 instead of Platform 2'.",
        },
        {
          'question': 'Why was the platform changed?',
          'options': [
            'Bad weather',
            'Track maintenance',
            'Late driver',
            'Too many passengers',
          ],
          'correct_answer': 'Track maintenance',
          'explanation_vi': "Lý do là 'due to track maintenance'.",
        },
      ],
    },
  ),

  // ── Reading starter items ──
  const ContentBankItem(
    id: 'read-b1-email-1',
    slug: 'read-b1-email-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'email',
    cefrLevel: 'B1',
    topic: 'business',
    difficulty: 3,
    title: 'Project Milestone Update Email',
    promptEn:
        "Hi Team, Thanks for shipping the audio recorder fix ahead of schedule. Before Friday's private beta review, please verify that microphone permissions show a helpful recovery message when blocked. Best, An",
    promptVi:
        'Chào cả nhóm, cảm ơn mọi người đã hoàn thành bản vá ghi âm sớm hơn dự kiến. Trước buổi rà soát beta vào thứ Sáu, vui lòng kiểm tra quyền micro có hiện thông báo hướng dẫn khắc phục khi bị chặn hay không.',
    ipa: '/ˈmaɪlstoʊn/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'email',
      'passage':
          "Hi Team,\n\nThanks for shipping the audio recorder fix ahead of schedule. Before Friday's private beta review, please verify that microphone permissions show a helpful recovery message when blocked.\n\nBest,\nAn",
      'passage_vi':
          'Chào cả nhóm,\nCảm ơn mọi người đã hoàn thành bản vá ghi âm sớm hơn dự kiến. Trước buổi rà soát beta vào thứ Sáu, vui lòng kiểm tra quyền micro có hiện thông báo hướng dẫn khắc phục khi bị chặn.\nTrân trọng,\nAn',
      'contextual_vocabulary': [
        {
          'word': 'ahead of schedule',
          'ipa': '/əˈhɛd əv ˈskɛdʒuːl/',
          'meaning_vi': 'sớm hơn kế hoạch',
          'example': 'We shipped the feature ahead of schedule.',
        },
        {
          'word': 'recovery message',
          'ipa': '/rɪˈkʌvəri ˈmɛsɪdʒ/',
          'meaning_vi': 'thông báo hướng dẫn khắc phục',
          'example': 'Show a clear recovery message when blocked.',
        },
      ],
      'questions': [
        {
          'question': 'When is the private beta review happening?',
          'options': ['Monday', 'Wednesday', 'Friday', 'Saturday'],
          'correct_answer': 'Friday',
          'explanation_vi': "Email ghi rõ 'Before Friday's private beta review'.",
        },
      ],
    },
  ),

  // ── Writing starter items ──
  const ContentBankItem(
    id: 'writ-a2-email-1',
    slug: 'writ-a2-email-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'email',
    cefrLevel: 'A2',
    topic: 'business',
    difficulty: 2,
    title: 'Rescheduling a Study Group Call',
    promptEn:
        'Write a short polite email (35-120 words) to your study partner explaining that you have a family dinner tonight, and suggest moving your call to tomorrow at 7:30 PM.',
    promptVi:
        'Viết email ngắn lịch sự (35-120 từ) báo bạn học cùng rằng tối nay bạn bận ăn tối gia đình và đề xuất dời buổi học sang 19:30 ngày mai.',
    ipa: '/ˌriːˈskɛdʒuːl/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'email',
      'min_words': 35,
      'max_words': 120,
      'checklist': [
        'Friendly greeting + reason why you cannot join tonight',
        'Clear new time proposal (tomorrow at 7:30 PM)',
        'Polite closing asking for confirmation',
      ],
      'useful_phrases': [
        'Something urgent came up with my family tonight.',
        'Would tomorrow at 7:30 PM work for you instead?',
        'Let me know if that new time suits you!',
      ],
      'model_outline':
          "Hi Minh, Sorry for the short notice! My family has dinner tonight, so I won't be free at 8 PM. Could we reschedule our call to tomorrow at 7:30 PM? Let me know if that works. Best, Lan",
    },
  ),
  // Additional CEFR A1..C2 coverage across all non-speaking skills
  const ContentBankItem(
    id: 'voc-a2-itinerary-1',
    slug: 'voc-a2-itinerary-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'A2',
    topic: 'travel',
    difficulty: 2,
    title: 'itinerary',
    promptEn: 'a planned route or schedule of places to visit on a trip',
    promptVi: 'lịch trình chi tiết cho một chuyến đi',
    ipa: '/aɪˈtɪnəreri/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'itinerary',
      'part_of_speech': 'noun',
      'definition': 'a detailed plan or schedule for a journey or trip',
      'vietnamese_meaning': 'lịch trình, hành trình dự kiến của chuyến đi',
      'senses': [
        {
          'pos': 'noun',
          'en': 'a written travel schedule with times and places',
          'vi': 'bản kế hoạch ngày giờ các điểm đến',
        },
      ],
      'examples': [
        {
          'en': 'We added a museum visit to our weekend itinerary.',
          'vi': 'Chúng tôi thêm một buổi tham quan bảo tàng vào lịch trình cuối tuần.',
        },
      ],
      'collocations': ['travel itinerary', 'tight itinerary', 'plan an itinerary'],
      'synonyms': ['schedule', 'route plan', 'agenda'],
      'antonyms': ['improvisation', 'spontaneous trip'],
      'common_mistakes': ['Chú ý trọng âm rơi vào âm thứ 2: i-TIN-er-a-ry.'],
      'memory_tip': 'I-tin-er-ary nghe giống "đi từng nơi" — danh sách các chặng dừng.',
    },
  ),
  const ContentBankItem(
    id: 'voc-b2-mitigate-1',
    slug: 'voc-b2-mitigate-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'B2',
    topic: 'technology',
    difficulty: 4,
    title: 'mitigate',
    promptEn: 'to make something harmful, unpleasant, or bad less severe',
    promptVi: 'giảm nhẹ, làm dịu bớt mức độ rủi ro hoặc tác động xấu',
    ipa: '/ˈmɪtɪɡeɪt/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'mitigate',
      'part_of_speech': 'verb',
      'definition':
          'to reduce the severity, seriousness, or painfulness of a risk or problem',
      'vietnamese_meaning': 'giảm nhẹ, làm dịu bớt (rủi ro, thiệt hại)',
      'senses': [
        {
          'pos': 'verb',
          'en': 'reduce risk or impact',
          'vi': 'giảm thiểu tác động tiêu cực',
        },
      ],
      'examples': [
        {
          'en': 'Automated backups mitigate the risk of accidental data loss.',
          'vi': 'Sao lưu tự động giảm thiểu rủi ro mất dữ liệu ngoài ý muốn.',
        },
      ],
      'collocations': ['mitigate risk', 'mitigate the impact', 'mitigate damage'],
      'synonyms': ['alleviate', 'lessen', 'cushion'],
      'antonyms': ['aggravate', 'intensify', 'worsen'],
      'common_mistakes': ["Không dùng 'mitigate against' với tân ngữ trực tiếp."],
      'memory_tip': 'Miti- (mềm/dịu) + -gate → làm dịu nhẹ vấn đề.',
    },
  ),
  const ContentBankItem(
    id: 'voc-c1-pragmatic-1',
    slug: 'voc-c1-pragmatic-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'C1',
    topic: 'business',
    difficulty: 5,
    title: 'pragmatic',
    promptEn:
        'dealing with things sensibly and realistically based on practical outcomes',
    promptVi: 'thực tế, thực dụng theo hướng giải quyết hiệu quả vấn đề',
    ipa: '/præɡˈmætɪk/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'pragmatic',
      'part_of_speech': 'adjective',
      'definition':
          'solving problems in a realistic, practical way rather than rigid theory',
      'vietnamese_meaning': 'thực tế, hướng vào tính khả thi và hiệu quả cụ thể',
      'senses': [
        {
          'pos': 'adjective',
          'en': 'focused on workable results',
          'vi': 'chú trọng giải pháp khả thi ngoài thực tế',
        },
      ],
      'examples': [
        {
          'en': 'She took a pragmatic approach by shipping the core fix first.',
          'vi': 'Cô ấy chọn hướng đi thực tế: xử lý phần lõi trước.',
        },
      ],
      'collocations': ['pragmatic approach', 'pragmatic solution', 'remain pragmatic'],
      'synonyms': ['practical', 'realistic', 'grounded'],
      'antonyms': ['idealistic', 'dogmatic', 'impractical'],
      'common_mistakes': ['Pragmatic mang nghĩa tích cực (thực tế, sáng suốt).'],
      'memory_tip': 'Prag- (hành động thực tiễn) → ưu tiên giải pháp chạy được.',
    },
  ),
  const ContentBankItem(
    id: 'voc-c2-ubiquitous-1',
    slug: 'voc-c2-ubiquitous-1',
    contentType: 'vocabulary',
    skill: 'vocabulary',
    subMode: 'flashcard',
    cefrLevel: 'C2',
    topic: 'technology',
    difficulty: 5,
    title: 'ubiquitous',
    promptEn: 'present, appearing, or found everywhere at the same time',
    promptVi: 'có mặt ở khắp mọi nơi, phổ biến rộng khắp',
    ipa: '/juːˈbɪkwɪtəs/',
    sourceTier: 'curated_starter',
    payload: {
      'word': 'ubiquitous',
      'part_of_speech': 'adjective',
      'definition': 'seeming to exist or be encountered everywhere simultaneously',
      'vietnamese_meaning': 'hiện diện khắp mọi nơi, phổ cập toàn diện',
      'senses': [
        {
          'pos': 'adjective',
          'en': 'found everywhere in modern life',
          'vi': 'xuất hiện phổ biến khắp nơi',
        },
      ],
      'examples': [
        {
          'en': 'QR code payments have become ubiquitous across local cafes.',
          'vi': 'Thanh toán QR đã trở nên phổ biến khắp các quán cà phê.',
        },
      ],
      'collocations': ['become ubiquitous', 'ubiquitous presence'],
      'synonyms': ['omnipresent', 'pervasive', 'widespread'],
      'antonyms': ['scarce', 'rare', 'localized'],
      'common_mistakes': ['Phát âm /juː/ nên đi với mạo từ "a ubiquitous", KHÔNG phải "an".'],
      'memory_tip': 'Ubi (ở đâu cũng có) → đi đâu cũng gặp.',
    },
  ),
  const ContentBankItem(
    id: 'gram-a2-past-simple-1',
    slug: 'gram-a2-past-simple-1',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'A2',
    topic: 'travel',
    difficulty: 2,
    title: "Past Simple Negative with Didn't",
    promptEn:
        "Minh didn't ___ the early bus yesterday because his alarm failed.",
    promptVi:
        'Hôm qua Minh đã không ___ chuyến xe buýt sớm vì đồng hồ báo thức hỏng.',
    ipa: '/kætʃ/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory': "Sau trợ động từ quá khứ didn't, động từ chính giữ nguyên mẫu V-inf.",
      'form': "S + didn't + V-inf",
      'usage': 'Diễn tả hành động đã không xảy ra trong quá khứ.',
      'common_mistakes': ["Chia quá khứ 'caught' sau 'didn't'."],
      'options': ['catch', 'caught', 'catches', 'catching'],
      'correct_answer': 'catch',
      'explanation': {
        'correct_answer': 'catch',
        'vietnamese_meaning': "bắt kịp (nguyên mẫu sau didn't)",
        'why_correct': "Đã có trợ động từ 'didn't' mang thì quá khứ nên động từ theo sau là nguyên mẫu 'catch'.",
        'why_others_wrong': {
          'caught': "Sai vì chia quá khứ 2 lần sau didn't.",
          'catches': 'Sai thì và ngôi.',
          'catching': "Sai dạng V-ing sau didn't.",
        },
        'grammar_rule': "Past Simple phủ định: S + didn't + V-inf.",
        'memory_tip': "Thấy did / didn't là trả động từ về nguyên mẫu ngay.",
      },
    },
  ),
  const ContentBankItem(
    id: 'gram-b2-passive-1',
    slug: 'gram-b2-passive-1',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'B2',
    topic: 'technology',
    difficulty: 4,
    title: 'Present Perfect Passive',
    promptEn:
        'All reported microphone bugs ___ by the engineering team before beta launch.',
    promptVi:
        'Mọi lỗi micro được báo cáo ___ bởi đội kỹ thuật trước khi mở bản beta.',
    ipa: '/hæv biːn rɪˈzɑːlvd/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory': 'Bị động Hiện tại hoàn thành: S + have/has + been + V3/ed.',
      'form': 'S + have/has + been + V3/ed',
      'usage': 'Dùng khi chủ ngữ chịu tác động của hành động đã hoàn tất.',
      'common_mistakes': ['Thiếu trợ động từ "been" giữa have/has và V3.'],
      'options': ['have resolved', 'have been resolved', 'has been resolved', 'resolved'],
      'correct_answer': 'have been resolved',
      'explanation': {
        'correct_answer': 'have been resolved',
        'vietnamese_meaning': 'đã được xử lý xong',
        'why_correct': "Chủ ngữ số nhiều 'bugs' chịu tác động ('by the engineering team') → dùng 'have been resolved'.",
        'why_others_wrong': {
          'have resolved': 'Sai vì câu chủ động không khớp ngữ nghĩa bị động.',
          'has been resolved': 'Sai hòa hợp số nhiều của bugs.',
          'resolved': 'Thiếu trợ động từ bị động.',
        },
        'grammar_rule': 'Present Perfect Passive: S(plural) + have been + V3.',
        'memory_tip': 'Vật làm chủ ngữ + by tác nhân → nhớ công thức be + V3.',
      },
    },
  ),
  const ContentBankItem(
    id: 'gram-c1-inversion-1',
    slug: 'gram-c1-inversion-1',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'C1',
    topic: 'science',
    difficulty: 5,
    title: 'Negative Adverbial Inversion',
    promptEn:
        'Seldom ___ such consistent retention gains across all six CEFR levels.',
    promptVi:
        'Hiếm khi ___ mức cải thiện ghi nhớ ổn định như vậy trên cả sáu cấp độ CEFR.',
    ipa: '/hæv rɪˈsɜːrtʃərz ˈwɪtnəst/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory': 'Trạng từ phủ định (Seldom, Rarely, Never) đứng đầu câu → đảo trợ động từ lên trước chủ ngữ.',
      'form': 'Seldom + Aux + S + V',
      'usage': 'Nhấn mạnh trong văn viết trang trọng và học thuật C1-C2.',
      'common_mistakes': ['Quên đảo trợ động từ khi Seldom đứng đầu câu.'],
      'options': [
        'researchers have witnessed',
        'have researchers witnessed',
        'did researchers witnessed',
        'researchers witnessed',
      ],
      'correct_answer': 'have researchers witnessed',
      'explanation': {
        'correct_answer': 'have researchers witnessed',
        'vietnamese_meaning': 'các nhà nghiên cứu từng chứng kiến (đảo ngữ)',
        'why_correct': "'Seldom' đầu câu bắt buộc đảo trợ động từ 'have' lên trước 'researchers'.",
        'why_others_wrong': {
          'researchers have witnessed': 'Không đảo ngữ sau trạng từ phủ định.',
          'did researchers witnessed': 'Dư -ed sau trợ động từ did.',
          'researchers witnessed': 'Thiếu đảo ngữ.',
        },
        'grammar_rule': 'Đảo ngữ phủ định: Seldom + have/has + S + V3.',
        'memory_tip': 'Seldom/Never đầu câu → đảo trợ động từ như câu hỏi.',
      },
    },
  ),
  const ContentBankItem(
    id: 'gram-c2-concession-1',
    slug: 'gram-c2-concession-1',
    contentType: 'grammar',
    skill: 'grammar',
    subMode: 'mcq',
    cefrLevel: 'C2',
    topic: 'business',
    difficulty: 5,
    title: 'Inverted Third Conditional',
    promptEn:
        '___ earlier about the database lock, we would have isolated the suite immediately.',
    promptVi:
        'Giá như ___ sớm hơn về khóa cơ sở dữ liệu, chúng tôi đã cô lập bộ kiểm thử ngay lập tức.',
    ipa: '/hæd wiː noʊn/',
    sourceTier: 'curated_starter',
    payload: {
      'exercise_type': 'mcq',
      'theory': 'Đảo ngữ điều kiện loại 3 lược bỏ If và đưa Had lên đầu câu.',
      'form': 'Had + S + V3/ed, S + would have + V3/ed',
      'usage': 'Giả định trái ngược quá khứ trang trọng ở cấp độ C2.',
      'common_mistakes': ['Giữ lại If khi đã đảo Had lên đầu.'],
      'options': ['If had we known', 'Had we known', 'Did we know', 'Were we known'],
      'correct_answer': 'Had we known',
      'explanation': {
        'correct_answer': 'Had we known',
        'vietnamese_meaning': 'Giá như chúng tôi biết (đảo ngữ loại 3)',
        'why_correct': 'Vế chính dùng would have isolated → đảo ngữ loại 3: Had we known.',
        'why_others_wrong': {
          'If had we known': 'Sai vì bỏ If mới đảo Had.',
          'Did we know': 'Sai cấu trúc giả định quá khứ.',
          'Were we known': 'Sai nghĩa bị động và loại điều kiện.',
        },
        'grammar_rule': 'Inverted Type 3: Had + S + V3, S + would have + V3.',
        'memory_tip': 'Bỏ If, đưa Had lên đầu: Had + S + V3.',
      },
    },
  ),
  const ContentBankItem(
    id: 'list-a1-sentence-1',
    slug: 'list-a1-sentence-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'sentence',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Ordering Breakfast',
    promptEn: 'Good morning, I would like two warm croissants and a cup of green tea, please.',
    promptVi: 'Chào buổi sáng, cho tôi hai chiếc bánh sừng bò nóng và một tách trà xanh nhé.',
    ipa: '/ɡʊd ˈmɔːrnɪŋ/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'sentence',
      'transcript': 'Good morning, I would like two warm croissants and a cup of green tea, please.',
      'transcript_vi': 'Chào buổi sáng, tôi muốn gọi hai bánh sừng bò nóng và một tách trà xanh.',
      'dictation_target': 'I would like two warm croissants and a cup of green tea.',
      'questions': [
        {
          'question': 'What drink did the speaker order?',
          'options': ['Black coffee', 'Green tea', 'Orange juice', 'Cold milk'],
          'correct_answer': 'Green tea',
          'explanation_vi': "Người nói gọi 'a cup of green tea' (một tách trà xanh).",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'list-b1-dialogue-1',
    slug: 'list-b1-dialogue-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'dialogue',
    cefrLevel: 'B1',
    topic: 'business',
    difficulty: 3,
    title: 'Sprint Standup Check-In',
    promptEn:
        'Mai: Did you finish testing the speaking studio? Nam: Yes, all twelve modes load cleanly now.',
    promptVi: 'Mai: Bạn kiểm thử xong phòng luyện nói chưa? Nam: Rồi, cả 12 chế độ đều tải ổn định.',
    ipa: '/dɪd juː ˈfɪnɪʃ ˈtɛstɪŋ/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'dialogue',
      'transcript':
          'Mai: Did you finish testing the speaking studio? Nam: Yes, all twelve modes load cleanly now.',
      'transcript_vi':
          'Mai: Bạn test xong phòng luyện nói chưa? Nam: Rồi, cả 12 chế độ tải mượt mà rồi.',
      'dictation_target': 'All twelve modes load cleanly now.',
      'questions': [
        {
          'question': 'How many speaking modes did Nam verify?',
          'options': ['Six', 'Eight', 'Ten', 'Twelve'],
          'correct_answer': 'Twelve',
          'explanation_vi': "Nam xác nhận 'all twelve modes load cleanly now'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'list-b2-interview-1',
    slug: 'list-b2-interview-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'interview',
    cefrLevel: 'B2',
    topic: 'science',
    difficulty: 4,
    title: 'Spaced Repetition Research Clip',
    promptEn:
        'Researcher: Learners retain more when they practice active retrieval over spaced intervals instead of cramming.',
    promptVi: 'Nhà nghiên cứu: Người học nhớ lâu hơn khi luyện gợi nhớ chủ động theo khoảng giãn thay vì học nhồi.',
    ipa: '/ˈæktɪv rɪˈtriːvəl/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'interview',
      'transcript':
          'Researcher: Learners retain more when they practice active retrieval over spaced intervals instead of cramming.',
      'transcript_vi':
          'Nhà nghiên cứu: Người học nhớ lâu hơn khi rèn truy xuất chủ động theo khoảng giãn thay vì học dồn.',
      'dictation_target': 'Active retrieval over spaced intervals strengthens memory.',
      'questions': [
        {
          'question': 'What improves long-term retention according to the researcher?',
          'options': ['Cramming overnight', 'Active retrieval over spaced intervals', 'Skipping practice', 'Passive reading'],
          'correct_answer': 'Active retrieval over spaced intervals',
          'explanation_vi': "Nhà nghiên cứu nhấn mạnh 'active retrieval over spaced intervals'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'list-c1-story-1',
    slug: 'list-c1-story-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'story',
    cefrLevel: 'C1',
    topic: 'education',
    difficulty: 5,
    title: 'Design Critique Lesson',
    promptEn:
        'During our first workshop, attendees gravitated toward the single guided prompt card on the left.',
    promptVi: 'Trong buổi hội thảo đầu tiên, người tham dự đều hướng vào thẻ gợi ý có dẫn dắt bên trái.',
    ipa: '/ˈɡrævɪteɪtɪd/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'story',
      'transcript':
          'During our first workshop, attendees gravitated toward the single guided prompt card on the left.',
      'transcript_vi': 'Trong buổi workshop đầu tiên, mọi người đều tập trung vào thẻ gợi ý bên trái.',
      'dictation_target': 'Attendees gravitated toward the single guided prompt card.',
      'questions': [
        {
          'question': 'Which card attracted workshop attendees?',
          'options': ['Advanced settings', 'The single guided prompt card', 'Footer menu', 'Logs tab'],
          'correct_answer': 'The single guided prompt card',
          'explanation_vi': "Bài nghe nói rõ 'attendees gravitated toward the single guided prompt card'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'list-c2-dictation-1',
    slug: 'list-c2-dictation-1',
    contentType: 'listening',
    skill: 'listening',
    subMode: 'dictation',
    cefrLevel: 'C2',
    topic: 'technology',
    difficulty: 5,
    title: 'Acoustic Evaluation Honesty',
    promptEn:
        'Unbiased speech analytics distinguish lexical accuracy from acoustic alignment to give transparent feedback.',
    promptVi: 'Phân tích giọng nói minh bạch tách bạch độ khớp từ vựng với căn chỉnh âm thanh để phản hồi trung thực.',
    ipa: '/ˌænəˈlɪtɪks/',
    sourceTier: 'curated_starter',
    payload: {
      'listening_type': 'dictation',
      'transcript':
          'Unbiased speech analytics distinguish lexical accuracy from acoustic alignment to give transparent feedback.',
      'transcript_vi':
          'Phân tích giọng nói trung thực tách bạch độ chính xác từ vựng và căn chỉnh âm thanh để phản hồi minh bạch.',
      'dictation_target':
          'Unbiased speech analytics distinguish lexical accuracy from acoustic alignment.',
      'questions': [
        {
          'question': 'Why distinguish lexical accuracy from acoustic alignment?',
          'options': ['To hide results', 'To give transparent feedback', 'To skip testing', 'To speed up uploads'],
          'correct_answer': 'To give transparent feedback',
          'explanation_vi': "Mục tiêu là 'to give transparent feedback'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'read-a1-message-1',
    slug: 'read-a1-message-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'message',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Cafe Meetup Message',
    promptEn: "Hi Hoa! I'm already at Moon Cafe near the park gate. Our table is by the window.",
    promptVi: 'Chào Hoa! Mình đã ở Moon Cafe gần cổng công viên rồi. Bàn của tụi mình ngay cạnh cửa sổ.',
    ipa: '/ˈɔːlrɛdi/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'message',
      'passage': "Hi Hoa!\nI'm already at Moon Cafe near the park gate. Our table is by the window. See you at 6:15!",
      'passage_vi': 'Chào Hoa!\nMình đã đến Moon Cafe gần cổng công viên rồi. Bàn của tụi mình ngay cạnh cửa sổ. Gặp lúc 6:15 nhé!',
      'contextual_vocabulary': [
        {
          'word': 'already',
          'ipa': '/ɔːlˈrɛdi/',
          'meaning_vi': 'đã rồi',
          'example': 'I am already at the cafe.',
        },
      ],
      'questions': [
        {
          'question': 'Where is the table?',
          'options': ['Outside', 'By the window', 'Upstairs', 'At home'],
          'correct_answer': 'By the window',
          'explanation_vi': "Tin nhắn ghi 'Our table is by the window'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'read-a2-story-1',
    slug: 'read-a2-story-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'story',
    cefrLevel: 'A2',
    topic: 'travel',
    difficulty: 2,
    title: 'Rainy Afternoon in Hoi An',
    promptEn:
        'When sudden rain started in Hoi An, Tuan stepped into a lantern workshop and painted a yellow silk lantern.',
    promptVi: 'Khi mưa bất chợt ở Hội An, Tuấn ghé xưởng đèn lồng và vẽ thử một chiếc đèn lồng lụa vàng.',
    ipa: '/ˈlæntərn/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'story',
      'passage':
          'When sudden rain started in Hoi An, Tuan stepped into a small lantern workshop. The owner invited him to paint a yellow silk lantern while waiting for the sky to clear.',
      'passage_vi':
          'Khi mưa bất chợt đổ xuống Hội An, Tuấn ghé vào một xưởng đèn lồng nhỏ và được mời vẽ thử chiếc đèn lồng lụa vàng trong lúc đợi tạnh mưa.',
      'contextual_vocabulary': [
        {
          'word': 'workshop',
          'ipa': '/ˈwɜːrkʃɑːp/',
          'meaning_vi': 'xưởng thủ công',
          'example': 'They visited a lantern workshop.',
        },
      ],
      'questions': [
        {
          'question': 'Why did Tuan step into the workshop?',
          'options': ['He worked there', 'Sudden rain started', 'He missed a flight', 'It closed early'],
          'correct_answer': 'Sudden rain started',
          'explanation_vi': "Câu đầu tiên ghi 'When sudden rain started in Hoi An...'",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'read-b2-article-1',
    slug: 'read-b2-article-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'article',
    cefrLevel: 'B2',
    topic: 'health',
    difficulty: 4,
    title: 'Micro-Breaks for Deep Focus',
    promptEn:
        'Five-minute screen-free breaks every forty-five minutes restore working memory far better than scrolling feeds.',
    promptVi: 'Nghỉ 5 phút rời màn hình sau mỗi 45 phút phục hồi trí nhớ làm việc tốt hơn hẳn lướt mạng.',
    ipa: '/ˈkɑːɡnətɪv/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'article',
      'passage':
          'Cognitive studies suggest that five-minute screen-free breaks every forty-five minutes restore working memory far better than scrolling social feeds.',
      'passage_vi':
          'Các nghiên cứu nhận thức chỉ ra nghỉ ngắn 5 phút rời màn hình sau mỗi 45 phút giúp phục hồi trí nhớ làm việc tốt hơn nhiều so với lướt mạng xã hội.',
      'contextual_vocabulary': [
        {
          'word': 'working memory',
          'ipa': '/ˈwɜːrkɪŋ ˈmɛməri/',
          'meaning_vi': 'trí nhớ làm việc ngắn hạn',
          'example': 'Short walks refresh working memory.',
        },
      ],
      'questions': [
        {
          'question': 'What restores working memory best?',
          'options': ['Scrolling feeds', 'Screen-free breaks', 'No breaks', 'Late nights'],
          'correct_answer': 'Screen-free breaks',
          'explanation_vi': "Bài đọc nêu rõ 'five-minute screen-free breaks... restore working memory'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'read-c1-news-1',
    slug: 'read-c1-news-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'news',
    cefrLevel: 'C1',
    topic: 'technology',
    difficulty: 5,
    title: 'Solar Microgrids Expand Rural Access',
    promptEn:
        'Utilities paired battery storage with modular solar microgrids, cutting coastal outage durations by seventy percent.',
    promptVi: 'Đơn vị điện lực kết hợp pin lưu trữ với lưới điện mặt trời mô-đun, giảm 70% thời gian mất điện vùng biển.',
    ipa: '/ˈsteɪbəlaɪz/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'news',
      'passage':
          'Regional utilities have paired battery storage with modular solar microgrids to stabilize power in coastal towns, cutting outage durations by seventy percent.',
      'passage_vi':
          'Các công ty điện lực khu vực kết hợp pin lưu trữ với lưới điện mặt trời mô-đun giúp ổn định điện vùng ven biển, giảm 70% thời gian mất điện.',
      'contextual_vocabulary': [
        {
          'word': 'stabilize',
          'ipa': '/ˈsteɪbəlaɪz/',
          'meaning_vi': 'ổn định hóa',
          'example': 'Batteries stabilize grid voltage.',
        },
      ],
      'questions': [
        {
          'question': 'What did the solar microgrids reduce?',
          'options': ['Ticket fees', 'Outage durations', 'Rainfall', 'Data traffic'],
          'correct_answer': 'Outage durations',
          'explanation_vi': "Bản tin nêu rõ 'cutting outage durations by seventy percent'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'read-c2-academic-1',
    slug: 'read-c2-academic-1',
    contentType: 'reading',
    skill: 'reading',
    subMode: 'academic',
    cefrLevel: 'C2',
    topic: 'science',
    difficulty: 5,
    title: 'Ecological Tipping Thresholds',
    promptEn:
        'Estuary monitoring shows nonlinear biodiversity shifts once salinity crosses critical thresholds, underscoring preventive stewardship.',
    promptVi: 'Quan trắc cửa sông cho thấy biến đổi sinh học phi tuyến tính khi độ mặn vượt ngưỡng tới hạn.',
    ipa: '/ˌlɑːndʒɪˈtuːdənəl/',
    sourceTier: 'curated_starter',
    payload: {
      'reading_type': 'academic',
      'passage':
          'Longitudinal estuary monitoring reveals nonlinear biodiversity shifts once salinity crosses critical thresholds, underscoring preventive watershed stewardship rather than reactive remediation.',
      'passage_vi':
          'Theo dõi dài hạn vùng cửa sông cho thấy biến đổi đa dạng sinh học phi tuyến tính khi độ mặn vượt ngưỡng tới hạn, nhấn mạnh quản trị phòng ngừa thay vì khắc phục bị động.',
      'contextual_vocabulary': [
        {
          'word': 'remediation',
          'ipa': '/rɪˌmiːdiˈeɪʃən/',
          'meaning_vi': 'khắc phục phục hồi môi trường',
          'example': 'Preventive action beats late remediation.',
        },
      ],
      'questions': [
        {
          'question': 'What does the study advocate instead of reactive remediation?',
          'options': ['Preventive stewardship', 'Ignoring shifts', 'Dredging', 'Overfishing'],
          'correct_answer': 'Preventive stewardship',
          'explanation_vi': "Đoạn học thuật nhấn mạnh 'preventive watershed stewardship'.",
        },
      ],
    },
  ),
  const ContentBankItem(
    id: 'writ-a1-sentence-1',
    slug: 'writ-a1-sentence-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'sentence_construction',
    cefrLevel: 'A1',
    topic: 'daily',
    difficulty: 1,
    title: 'Describing Your Morning Routine',
    promptEn:
        'Write 2 short sentences (10-35 words) describing when you wake up and what you eat or drink for breakfast.',
    promptVi: 'Viết 2 câu ngắn (10-35 từ) kể giờ thức dậy và món ăn/uống buổi sáng của bạn.',
    ipa: '/ˈmɔːrnɪŋ ruːˈtiːn/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'sentence_construction',
      'min_words': 10,
      'max_words': 35,
      'checklist': ['State wake-up time clearly', 'Mention breakfast food or drink'],
      'useful_phrases': ['I usually wake up at 6:30 AM.', 'For breakfast, I drink warm tea.'],
      'model_outline': 'I wake up at 6:30 every morning. For breakfast, I eat bread and drink warm tea.',
    },
  ),
  const ContentBankItem(
    id: 'writ-b1-message-1',
    slug: 'writ-b1-message-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'message',
    cefrLevel: 'B1',
    topic: 'travel',
    difficulty: 3,
    title: 'Hotel Late Check-In Message',
    promptEn:
        'Write a brief polite message (25-85 words) letting your hotel know your flight is delayed until 11:30 PM.',
    promptVi: 'Viết tin nhắn ngắn (25-85 từ) báo khách sạn chuyến bay bị hoãn tới 23:30.',
    ipa: '/leɪt tʃɛk-ɪn/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'message',
      'min_words': 25,
      'max_words': 85,
      'checklist': ['Polite greeting', 'Reason + arrival time 11:30 PM', 'Request to hold room'],
      'useful_phrases': ['My flight is delayed.', 'Could you please hold my room until 11:30 PM?'],
      'model_outline': 'Hello Reception, My flight is delayed, so I will arrive around 11:30 PM. Could you hold my reserved room? Thank you!',
    },
  ),
  const ContentBankItem(
    id: 'writ-b2-paragraph-1',
    slug: 'writ-b2-paragraph-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'paragraph',
    cefrLevel: 'B2',
    topic: 'education',
    difficulty: 4,
    title: 'Daily Practice vs Weekend Cramming',
    promptEn:
        'Write one cohesive paragraph (60-140 words) comparing fifteen-minute daily practice against Sunday cramming.',
    promptVi: 'Viết một đoạn văn mạch lạc (60-140 từ) so sánh luyện 15 phút mỗi ngày với học dồn Chủ nhật.',
    ipa: '/kəʊˈhiːsɪv/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'paragraph',
      'min_words': 60,
      'max_words': 140,
      'checklist': ['Clear topic sentence', 'At least two linking words', 'Concluding takeaway'],
      'useful_phrases': ['In contrast to cramming, brief daily sessions build lasting recall.'],
      'model_outline': 'Fifteen minutes of daily study beats Sunday cramming. Spaced practice keeps grammar active; however, cramming causes fatigue.',
    },
  ),
  const ContentBankItem(
    id: 'writ-c1-report-1',
    slug: 'writ-c1-report-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'report',
    cefrLevel: 'C1',
    topic: 'technology',
    difficulty: 5,
    title: 'Beta Accessibility Audit Summary',
    promptEn:
        'Draft a concise beta readiness report (90-220 words) summarizing two strengths and one prioritized fix.',
    promptVi: 'Soạn báo cáo ngắn (90-220 từ) tóm tắt hai điểm mạnh và một hạng mục cần ưu tiên sửa.',
    ipa: '/ˌæksɛsəˈbɪləti/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'report',
      'min_words': 90,
      'max_words': 220,
      'checklist': ['Executive summary', 'Two verified strengths', 'One actionable recommendation'],
      'useful_phrases': ['Overall, the adaptive engine demonstrates reliable topic diversity.'],
      'model_outline': 'Summary: The beta Speaking Studio shows strong reliability across twelve modes and honest transcript evaluation. Next, ensure denied-microphone recovery remains prominent.',
    },
  ),
  const ContentBankItem(
    id: 'writ-c2-essay-1',
    slug: 'writ-c2-essay-1',
    contentType: 'writing',
    skill: 'writing',
    subMode: 'essay',
    cefrLevel: 'C2',
    topic: 'science',
    difficulty: 5,
    title: 'Transparency in Educational AI Metrics',
    promptEn:
        'Write a structured argument (110-260 words) explaining why software must avoid fabricated confidence metrics.',
    promptVi: 'Viết bài nghị luận (110-260 từ) giải thích vì sao phần mềm giáo dục không được bịa chỉ số đánh giá khi thiếu dữ liệu.',
    ipa: '/trænsˈpærənsi/',
    sourceTier: 'curated_starter',
    payload: {
      'writing_type': 'essay',
      'min_words': 110,
      'max_words': 260,
      'checklist': ['Clear thesis on diagnostic honesty', 'Concrete STT vs acoustic example', 'Nuanced conclusion'],
      'useful_phrases': ['Fabricating precision erodes learner trust faster than admitting technical bounds.'],
      'model_outline': 'Transparent diagnostics anchor trustworthy learning software. Distinguishing text fluency from absent acoustic alignment protects learner trust.',
    },
  ),
];
