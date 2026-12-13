/// Game domain entities for the Games feature — XP System & mini-games.
///
/// All entities are plain Dart classes with copyWith, fromJson, and toJson.
library;

// ignore: depend_on_referenced_packages
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/utils/vietnamese_explanation_helper.dart';

// ── Game Types ────────────────────────────────────────────────────────────────

enum GameType {
  wordScramble,
  fillBlank,
  matching,
  spellingBee,
  grammarQuiz,
  hangman;

  String get apiKey => switch (this) {
    GameType.wordScramble => 'word_scramble',
    GameType.fillBlank => 'fill_blank',
    GameType.matching => 'matching',
    GameType.spellingBee => 'spelling_bee',
    GameType.grammarQuiz => 'grammar_quiz',
    GameType.hangman => 'hangman',
  };

  String get displayName => switch (this) {
    GameType.wordScramble => 'Word Scramble',
    GameType.fillBlank => 'Fill in the Blank',
    GameType.matching => 'Matching Game',
    GameType.spellingBee => 'Spelling Bee',
    GameType.grammarQuiz => 'Grammar Quiz',
    GameType.hangman => 'Hangman',
  };

  IconData get icon => switch (this) {
    GameType.wordScramble => Icons.sort_by_alpha_rounded,
    GameType.fillBlank => Icons.edit_note_rounded,
    GameType.matching => Icons.compare_arrows_rounded,
    GameType.spellingBee => Icons.volume_up_rounded,
    GameType.grammarQuiz => Icons.menu_book_rounded,
    GameType.hangman => Icons.extension_rounded,
  };

  String get description => switch (this) {
    GameType.wordScramble => 'Arrange scrambled letters to form words',
    GameType.fillBlank => 'Choose the correct word to complete the sentence',
    GameType.matching => 'Match words with their definitions',
    GameType.spellingBee => 'Listen and type the word you hear',
    GameType.grammarQuiz => 'Test your grammar knowledge',
    GameType.hangman => 'Guess the word letter by letter',
  };
}

class GameExampleItem {
  final String en;
  final String vi;

  const GameExampleItem({required this.en, this.vi = ''});

  factory GameExampleItem.fromJson(dynamic raw) {
    if (raw is Map) {
      return GameExampleItem(
        en: (raw['en'] ?? raw['example'] ?? raw['sentence'] ?? '').toString(),
        vi: (raw['vi'] ?? raw['translation'] ?? '').toString(),
      );
    }
    return GameExampleItem(en: raw?.toString() ?? '');
  }

  Map<String, dynamic> toJson() => {'en': en, 'vi': vi};
}

class GameEncounterWord {
  final String id;
  final String word;
  final String? vietnameseTranslation;
  final String? cefrLevel;
  final String? definition;
  final String? ipaPronunciation;
  final bool isCorrect;
  final bool needsReview;

  const GameEncounterWord({
    required this.id,
    required this.word,
    this.vietnameseTranslation,
    this.cefrLevel,
    this.definition,
    this.ipaPronunciation,
    this.isCorrect = true,
    this.needsReview = false,
  });

  factory GameEncounterWord.fromJson(dynamic raw) {
    if (raw is Map) {
      return GameEncounterWord(
        id: (raw['id'] ?? raw['word_id'] ?? raw['entry_id'] ?? '').toString(),
        word: (raw['word'] ?? raw['text'] ?? raw['label'] ?? '').toString(),
        vietnameseTranslation:
            raw['vietnamese_translation'] as String? ?? raw['vi'] as String?,
        cefrLevel: raw['cefr_level'] as String?,
        definition: raw['definition'] as String?,
        ipaPronunciation:
            raw['ipa_pronunciation'] as String? ?? raw['ipa'] as String?,
        isCorrect: raw['is_correct'] as bool? ?? true,
        needsReview:
            raw['needs_review'] as bool? ?? !(raw['is_correct'] as bool? ?? true),
      );
    }
    final text = raw?.toString() ?? '';
    return GameEncounterWord(id: text, word: text);
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'word': word,
    if (vietnameseTranslation != null)
      'vietnamese_translation': vietnameseTranslation,
    if (cefrLevel != null) 'cefr_level': cefrLevel,
    if (definition != null) 'definition': definition,
    if (ipaPronunciation != null) 'ipa_pronunciation': ipaPronunciation,
    'is_correct': isCorrect,
    'needs_review': needsReview,
  };
}

class GamePoolMetadata {
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const GamePoolMetadata({
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  factory GamePoolMetadata.fromJson(Map<String, dynamic> json) {
    final rawMix = json['mix_breakdown'];
    final parsedMix = <String, int>{};
    if (rawMix is Map) {
      rawMix.forEach((key, value) {
        if (value is num) {
          parsedMix[key.toString()] = value.toInt();
        }
      });
    }
    return GamePoolMetadata(
      roundMode: json['round_mode'] as String? ?? 'new',
      sourceSessionId: json['source_session_id']?.toString(),
      eligiblePoolCount: (json['eligible_pool_count'] as num?)?.toInt(),
      unseenPoolCount: (json['unseen_pool_count'] as num?)?.toInt(),
      poolExhausted: json['pool_exhausted'] as bool? ?? false,
      poolNotice: json['pool_notice'] as String?,
      mixBreakdown: parsedMix,
    );
  }

  Map<String, dynamic> toJson() => {
    'round_mode': roundMode,
    if (sourceSessionId != null) 'source_session_id': sourceSessionId,
    if (eligiblePoolCount != null) 'eligible_pool_count': eligiblePoolCount,
    if (unseenPoolCount != null) 'unseen_pool_count': unseenPoolCount,
    'pool_exhausted': poolExhausted,
    if (poolNotice != null) 'pool_notice': poolNotice,
    if (mixBreakdown.isNotEmpty) 'mix_breakdown': mixBreakdown,
  };
}

class GameExplanation {
  final String summary;
  final String rule;
  final String example;
  final Map<String, String> optionExplanations;
  final String correctAnswer;
  final String completeSentence;
  final String vietnameseTranslation;
  final String vietnameseMeaning;
  final String grammarRule;
  final List<String> stepByStep;
  final String whyCorrect;
  final Map<String, String> optionAnalysis;
  final Map<String, String> whyOthersWrong;
  final List<GameExampleItem> additionalExamples;
  final List<GameExampleItem> bilingualExamples;
  final String usageContext;
  final List<String> alternatives;
  final List<String> commonMistakes;
  final List<String> relatedPatterns;
  final String cefrNote;
  final String reviewRecommendation;
  final List<String> acceptedAnswers;
  final String sourceType;
  final String memoryTip;
  final String ipa;
  final String partOfSpeech;
  final String cefrLevel;
  final String explanationDepth;

  const GameExplanation({
    this.summary = '',
    this.rule = '',
    this.example = '',
    this.optionExplanations = const {},
    this.correctAnswer = '',
    this.completeSentence = '',
    this.vietnameseTranslation = '',
    this.vietnameseMeaning = '',
    this.grammarRule = '',
    this.stepByStep = const [],
    this.whyCorrect = '',
    this.optionAnalysis = const {},
    this.whyOthersWrong = const {},
    this.additionalExamples = const [],
    this.bilingualExamples = const [],
    this.usageContext = '',
    this.alternatives = const [],
    this.commonMistakes = const [],
    this.relatedPatterns = const [],
    this.cefrNote = '',
    this.reviewRecommendation = '',
    this.acceptedAnswers = const [],
    this.sourceType = 'verified_authored',
    this.memoryTip = '',
    this.ipa = '',
    this.partOfSpeech = '',
    this.cefrLevel = '',
    this.explanationDepth = '',
  });

  bool get isAiGenerated => sourceType == 'ai_generated';

  Map<String, String> get effectiveOptionAnalysis =>
      optionAnalysis.isNotEmpty
          ? optionAnalysis
          : (optionExplanations.isNotEmpty
              ? optionExplanations
              : whyOthersWrong);

  Map<String, String> get effectiveWhyOthersWrong {
    if (whyOthersWrong.isNotEmpty) return whyOthersWrong;
    final analysis = effectiveOptionAnalysis;
    if (analysis.isEmpty) return const {};
    final normAnswer = correctAnswer.trim().toLowerCase();
    return Map<String, String>.fromEntries(
      analysis.entries.where(
        (e) => e.key.trim().toLowerCase() != normAnswer && e.value.trim().isNotEmpty,
      ),
    );
  }

  String get effectiveVietnameseMeaning =>
      vietnameseMeaning.isNotEmpty ? vietnameseMeaning : vietnameseTranslation;

  List<GameExampleItem> get effectiveBilingualExamples =>
      bilingualExamples.isNotEmpty ? bilingualExamples : additionalExamples;

  String get effectiveRule => grammarRule.isNotEmpty ? grammarRule : rule;

  bool get hasRichDetails =>
      effectiveRule.isNotEmpty ||
      stepByStep.isNotEmpty ||
      whyCorrect.isNotEmpty ||
      effectiveOptionAnalysis.isNotEmpty ||
      effectiveWhyOthersWrong.isNotEmpty ||
      effectiveBilingualExamples.isNotEmpty ||
      usageContext.isNotEmpty ||
      alternatives.isNotEmpty ||
      commonMistakes.isNotEmpty ||
      relatedPatterns.isNotEmpty ||
      memoryTip.isNotEmpty ||
      ipa.isNotEmpty ||
      partOfSpeech.isNotEmpty ||
      cefrNote.isNotEmpty ||
      reviewRecommendation.isNotEmpty ||
      completeSentence.isNotEmpty ||
      effectiveVietnameseMeaning.isNotEmpty;

  static List<String> _parseStringList(dynamic raw) {
    if (raw is List) {
      return raw
          .map((e) => e?.toString().trim() ?? '')
          .where((e) => e.isNotEmpty)
          .toList();
    }
    if (raw is String && raw.trim().isNotEmpty) {
      return [raw.trim()];
    }
    return const [];
  }

  static Map<String, String> _parseStringMap(dynamic raw) {
    if (raw is Map) {
      return raw.map(
        (key, value) => MapEntry(key.toString(), value?.toString() ?? ''),
      );
    }
    return const {};
  }

  factory GameExplanation.fromJson(Map<String, dynamic>? json) {
    final data = json ?? const <String, dynamic>{};
    final legacyOptions = _parseStringMap(data['option_explanations']);
    final richOptions = _parseStringMap(data['option_analysis']);
    final wrongOnly = _parseStringMap(data['why_others_wrong']);
    final mergedOptions = richOptions.isNotEmpty
        ? richOptions
        : (legacyOptions.isNotEmpty ? legacyOptions : wrongOnly);
    final legacyRule = data['rule'] as String? ?? '';
    final richRule = data['grammar_rule'] as String? ?? '';
    final rawAdditional = data['additional_examples'];
    final additionalExamples = rawAdditional is List
        ? rawAdditional
              .map(GameExampleItem.fromJson)
              .where((item) => item.en.isNotEmpty || item.vi.isNotEmpty)
              .toList()
        : const <GameExampleItem>[];
    final rawBilingual = data['bilingual_examples'];
    final bilingualExamples = rawBilingual is List
        ? rawBilingual
              .map(GameExampleItem.fromJson)
              .where((item) => item.en.isNotEmpty || item.vi.isNotEmpty)
              .toList()
        : additionalExamples;

    final viTrans = (data['vietnamese_translation'] as String? ?? '').trim();
    final viMean = (data['vietnamese_meaning'] as String? ?? '').trim();

    return GameExplanation(
      summary: data['summary'] as String? ?? '',
      rule: legacyRule.isNotEmpty ? legacyRule : richRule,
      example: data['example'] as String? ?? '',
      optionExplanations: legacyOptions.isNotEmpty
          ? legacyOptions
          : mergedOptions,
      correctAnswer: data['correct_answer'] as String? ?? '',
      completeSentence: data['complete_sentence'] as String? ?? '',
      vietnameseTranslation: viTrans.isNotEmpty ? viTrans : viMean,
      vietnameseMeaning: viMean.isNotEmpty ? viMean : viTrans,
      grammarRule: richRule,
      stepByStep: _parseStringList(data['step_by_step']),
      whyCorrect: data['why_correct'] as String? ?? '',
      optionAnalysis: mergedOptions,
      whyOthersWrong: wrongOnly,
      additionalExamples: additionalExamples,
      bilingualExamples: bilingualExamples,
      usageContext: data['usage_context'] as String? ?? '',
      alternatives: _parseStringList(data['alternatives']),
      commonMistakes: _parseStringList(data['common_mistakes']),
      relatedPatterns: _parseStringList(
        data['related_patterns'] ?? data['related_vocabulary'],
      ),
      cefrNote: data['cefr_note'] as String? ?? '',
      reviewRecommendation: data['review_recommendation'] as String? ?? '',
      acceptedAnswers: _parseStringList(data['accepted_answers']),
      sourceType: data['source_type'] as String? ?? 'verified_authored',
      memoryTip: data['memory_tip'] as String? ?? '',
      ipa: (data['ipa'] ?? data['ipa_pronunciation'] ?? '') as String? ?? '',
      partOfSpeech: data['part_of_speech'] as String? ?? '',
      cefrLevel: data['cefr_level'] as String? ?? '',
      explanationDepth: data['explanation_depth'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
    'summary': summary,
    'rule': rule,
    'example': example,
    'option_explanations': optionExplanations,
    if (correctAnswer.isNotEmpty) 'correct_answer': correctAnswer,
    if (completeSentence.isNotEmpty) 'complete_sentence': completeSentence,
    if (vietnameseTranslation.isNotEmpty)
      'vietnamese_translation': vietnameseTranslation,
    if (vietnameseMeaning.isNotEmpty) 'vietnamese_meaning': vietnameseMeaning,
    if (grammarRule.isNotEmpty) 'grammar_rule': grammarRule,
    if (stepByStep.isNotEmpty) 'step_by_step': stepByStep,
    if (whyCorrect.isNotEmpty) 'why_correct': whyCorrect,
    if (optionAnalysis.isNotEmpty) 'option_analysis': optionAnalysis,
    if (whyOthersWrong.isNotEmpty) 'why_others_wrong': whyOthersWrong,
    if (additionalExamples.isNotEmpty)
      'additional_examples': additionalExamples.map((e) => e.toJson()).toList(),
    if (bilingualExamples.isNotEmpty)
      'bilingual_examples': bilingualExamples.map((e) => e.toJson()).toList(),
    if (usageContext.isNotEmpty) 'usage_context': usageContext,
    if (alternatives.isNotEmpty) 'alternatives': alternatives,
    if (commonMistakes.isNotEmpty) 'common_mistakes': commonMistakes,
    if (relatedPatterns.isNotEmpty) 'related_patterns': relatedPatterns,
    if (cefrNote.isNotEmpty) 'cefr_note': cefrNote,
    if (reviewRecommendation.isNotEmpty)
      'review_recommendation': reviewRecommendation,
    if (acceptedAnswers.isNotEmpty) 'accepted_answers': acceptedAnswers,
    'source_type': sourceType,
    if (memoryTip.isNotEmpty) 'memory_tip': memoryTip,
    if (ipa.isNotEmpty) 'ipa': ipa,
    if (partOfSpeech.isNotEmpty) 'part_of_speech': partOfSpeech,
    if (cefrLevel.isNotEmpty) 'cefr_level': cefrLevel,
    if (explanationDepth.isNotEmpty) 'explanation_depth': explanationDepth,
  };
}

/// Builds a full 9-point CEFR-adaptive pedagogical [GameExplanation] for lessons
/// and quizzes when only partial metadata is present locally or offline.
GameExplanation buildStructuredExerciseExplanation({
  required String question,
  required String correctAnswer,
  String userAnswer = '',
  bool isCorrect = false,
  String rawExplanation = '',
  String grammarTopic = '',
  String grammarRuleText = '',
  List<String> options = const [],
  String cefrLevel = 'B1',
  String sourceContextLabel = 'Lesson',
}) {
  final cleanCorrect = correctAnswer.trim();
  final cleanRaw = rawExplanation.trim();
  final cleanCefr = cefrLevel.trim().isEmpty ? 'B1' : cefrLevel.trim().toUpperCase();
  final depth = (cleanCefr == 'A1' || cleanCefr == 'A2')
      ? 'foundational'
      : ((cleanCefr == 'C1' || cleanCefr == 'C2') ? 'advanced' : 'intermediate');

  final String completed = cleanCorrect.isNotEmpty
      ? (VietnameseExplanationHelper.buildCompleteSentence(
              question,
              cleanCorrect,
            ) ??
            question.trim())
      : question.trim();
  final String effectiveSentence = completed.isNotEmpty
      ? completed
      : (cleanCorrect.isNotEmpty ? cleanCorrect : question.trim());

  final formattedVi = VietnameseExplanationHelper.formatVietnameseExplanation(
    correctAnswer: cleanCorrect,
    rawExplanation: cleanRaw,
    completeSentence: effectiveSentence,
  );
  final resolvedSentenceVi = cleanRaw.isNotEmpty &&
          VietnameseExplanationHelper.containsVietnamese(cleanRaw)
      ? cleanRaw
      : '';

  final summaryText = cleanRaw.isNotEmpty
      ? cleanRaw
      : VietnameseExplanationHelper.buildConciseSummary(
          isCorrect: isCorrect,
          correctAnswer: cleanCorrect,
          completeSentence: effectiveSentence,
        );

  final optionAnalysis = <String, String>{};
  for (final rawOption in options) {
    final option = rawOption.trim();
    if (option.isEmpty) continue;
    if (option.toLowerCase() == cleanCorrect.toLowerCase()) {
      optionAnalysis[option] = depth == 'advanced'
          ? 'Chính xác ($cleanCefr) — khớp cả sắc thái ngữ nghĩa, kết hợp từ và cấu trúc ngữ pháp trong câu.'
          : 'Đúng — "$option" phù hợp với nghĩa và cấu trúc ngữ pháp của câu.';
    } else {
      optionAnalysis[option] = depth == 'advanced'
          ? 'Chưa đạt ($cleanCefr) — "$option" lệch về sắc thái ngữ nghĩa, kết hợp từ hoặc yêu cầu hình thái câu.'
          : 'Chưa đúng — "$option" không khớp thì, chủ ngữ hoặc nghĩa cần diễn đạt trong ngữ cảnh này.';
    }
  }

  final ruleBody = grammarRuleText.trim().isNotEmpty
      ? grammarRuleText.trim()
      : (cleanRaw.isNotEmpty
            ? formattedVi
            : (grammarTopic.trim().isNotEmpty
                  ? 'Trọng tâm "$grammarTopic" ($cleanCefr): kiểm tra vai trò từ loại, thì động từ và ngữ cảnh giao tiếp quanh "$cleanCorrect".'
                  : (depth == 'foundational'
                        ? 'Xác định từ khóa chủ ngữ và dấu hiệu thời gian/ngữ cảnh trước khi chốt đáp án "$cleanCorrect".'
                        : depth == 'advanced'
                        ? 'Ở mức $cleanCefr, chú ý sắc thái văn phong, đảo ngữ/giả định và sự kết hợp từ tự nhiên (collocation) quanh "$cleanCorrect".'
                        : 'Liên kết cấu trúc ngữ pháp với ý nghĩa cả câu để xác nhận "$cleanCorrect" là lựa chọn tự nhiên nhất.')));

  final whyCorrectText = cleanRaw.isNotEmpty
      ? cleanRaw
      : (depth == 'foundational'
          ? '"$cleanCorrect" giúp câu "$effectiveSentence" đúng ngữ pháp cơ bản và dễ hiểu.'
          : depth == 'advanced'
              ? '"$cleanCorrect" đảm bảo tính chính xác về cấu trúc lẫn sắc thái học thuật ở trình độ $cleanCefr.'
              : '"$cleanCorrect" hoàn chỉnh nghĩa và đúng cấu trúc câu trong ngữ cảnh "$sourceContextLabel".');

  final mistakeNote = userAnswer.trim().isNotEmpty &&
          userAnswer.trim().toLowerCase() != cleanCorrect.toLowerCase()
      ? 'Không nhầm "$cleanCorrect" với "${userAnswer.trim()}"; luôn kiểm tra lại cả câu sau khi điền.'
      : 'Tránh chọn vội theo nghĩa rời từng từ mà bỏ qua chủ ngữ hoặc giới từ đi kèm.';

  final memoryTipText = depth == 'foundational'
      ? 'Mẹo nhớ ($cleanCefr): Đọc to trọn câu "$effectiveSentence" 2 lần để tai quen với nhịp "$cleanCorrect".'
      : depth == 'advanced'
          ? 'Mẹo nhớ ($cleanCefr): Ghi nhận cụm "$cleanCorrect" kèm cấu trúc trước/sau nó để dùng lại trong bài viết & nói.'
          : 'Mẹo nhớ ($cleanCefr): Gắn "$cleanCorrect" với từ khóa chính trong câu hỏi để nhận diện nhanh khi gặp lại.';

  return GameExplanation(
    summary: summaryText,
    rule: grammarTopic.trim(),
    example: effectiveSentence,
    correctAnswer: cleanCorrect,
    completeSentence: effectiveSentence,
    vietnameseTranslation: resolvedSentenceVi,
    grammarRule: ruleBody,
    stepByStep: [
      'Bước 1: Đọc câu hỏi và gạch chân từ khóa về nghĩa hoặc dấu hiệu ngữ pháp.',
      'Bước 2: Đặt "$cleanCorrect" vào ngữ cảnh để kiểm tra chủ ngữ, thì và kết hợp từ.',
      'Bước 3: Đọc lại câu hoàn chỉnh "$effectiveSentence" để xác nhận sự tự nhiên.',
    ],
    whyCorrect: whyCorrectText,
    optionAnalysis: optionAnalysis,
    additionalExamples: [
      if (effectiveSentence.isNotEmpty)
        GameExampleItem(
          en: effectiveSentence,
          vi: resolvedSentenceVi,
        ),
    ],
    commonMistakes: [mistakeNote],
    memoryTip: memoryTipText,
    cefrLevel: cleanCefr,
    explanationDepth: depth,
    cefrNote:
        'Giải thích được điều chỉnh ở mức $depth cho trình độ CEFR $cleanCefr.',
    reviewRecommendation:
        'Đánh dấu "Ôn lại câu này" hoặc lưu vào Sổ tay nếu bạn cần luyện lại cấu trúc "$cleanCorrect".',
  );
}

class GameAnswerFeedback {
  final String sessionId;
  final String itemId;
  final String answer;
  final bool isCorrect;
  final String correctAnswer;
  final GameExplanation explanation;
  final bool alreadySubmitted;
  final List<String> acceptedAnswers;

  const GameAnswerFeedback({
    required this.sessionId,
    required this.itemId,
    required this.answer,
    required this.isCorrect,
    required this.correctAnswer,
    required this.explanation,
    this.alreadySubmitted = false,
    this.acceptedAnswers = const [],
  });

  factory GameAnswerFeedback.fromJson(Map<String, dynamic> json) {
    final explanation = GameExplanation.fromJson(
      json['explanation'] as Map<String, dynamic>?,
    );
    final rawAccepted = json['accepted_answers'];
    final accepted = rawAccepted is List
        ? rawAccepted.map((e) => e.toString()).toList()
        : explanation.acceptedAnswers;
    return GameAnswerFeedback(
      sessionId: json['session_id'] as String? ?? '',
      itemId: json['item_id'] as String? ?? '',
      answer: json['answer'] as String? ?? '',
      isCorrect: json['is_correct'] as bool? ?? false,
      correctAnswer: json['correct_answer'] as String? ?? '',
      explanation: explanation,
      alreadySubmitted: json['already_submitted'] as bool? ?? false,
      acceptedAnswers: accepted,
    );
  }
}

class GameSessionProgress {
  final String sessionId;
  final String gameType;
  final String? cefrLevel;
  final String roundMode;
  final String? sourceSessionId;
  final String status;
  final Map<String, dynamic> content;
  final List<GameAnswerFeedback> answers;

  const GameSessionProgress({
    required this.sessionId,
    required this.gameType,
    required this.cefrLevel,
    this.roundMode = 'new',
    this.sourceSessionId,
    required this.status,
    required this.content,
    required this.answers,
  });

  bool get canResume => status == 'in_progress' && content.isNotEmpty;

  factory GameSessionProgress.fromJson(Map<String, dynamic> json) {
    return GameSessionProgress(
      sessionId: json['session_id'] as String? ?? '',
      gameType: json['game_type'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String?,
      roundMode: json['round_mode'] as String? ?? 'new',
      sourceSessionId: json['source_session_id'] as String?,
      status: json['status'] as String? ?? 'in_progress',
      content: Map<String, dynamic>.from(
        json['content'] as Map? ?? const <String, dynamic>{},
      ),
      answers: (json['answers'] as List<dynamic>? ?? const [])
          .whereType<Map>()
          .map(
            (answer) =>
                GameAnswerFeedback.fromJson(Map<String, dynamic>.from(answer)),
          )
          .toList(),
    );
  }
}

// ── GameWord ──────────────────────────────────────────────────────────────────

/// A vocabulary word fetched from the database for use in any game.
class GameWord {
  final String wordId;
  final String word;
  final String definition;
  final String? hint;
  final String? exampleSentence;
  final String? ipaPronunciation;
  final String cefrLevel;
  final String category;
  final int xpValue;
  final String? vietnameseTranslation;
  final List<String>? synonyms;

  const GameWord({
    required this.wordId,
    required this.word,
    required this.definition,
    this.hint,
    this.exampleSentence,
    this.ipaPronunciation,
    this.cefrLevel = 'A1',
    this.category = 'general',
    this.xpValue = 5,
    this.vietnameseTranslation,
    this.synonyms,
  });

  factory GameWord.fromJson(Map<String, dynamic> json) {
    return GameWord(
      wordId: json['word_id'] as String? ?? json['id'] as String? ?? '',
      word: json['word'] as String? ?? '',
      definition: json['definition'] as String? ?? '',
      hint: json['hint'] as String?,
      exampleSentence: json['example_sentence'] as String?,
      ipaPronunciation: json['ipa_pronunciation'] as String?,
      cefrLevel: json['cefr_level'] as String? ?? 'A1',
      category: json['category'] as String? ?? 'general',
      xpValue: json['xp_value'] as int? ?? 5,
      vietnameseTranslation: json['vietnamese_translation'] as String?,
      synonyms: (json['synonyms'] as List<dynamic>?)
          ?.map((s) => s as String)
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
    'word_id': wordId,
    'word': word,
    'definition': definition,
    if (hint != null) 'hint': hint,
    if (exampleSentence != null) 'example_sentence': exampleSentence,
    if (ipaPronunciation != null) 'ipa_pronunciation': ipaPronunciation,
    'cefr_level': cefrLevel,
    'category': category,
    'xp_value': xpValue,
    if (vietnameseTranslation != null)
      'vietnamese_translation': vietnameseTranslation,
    if (synonyms != null) 'synonyms': synonyms,
  };

  GameWord copyWith({
    String? wordId,
    String? word,
    String? definition,
    String? hint,
    String? exampleSentence,
    String? ipaPronunciation,
    String? cefrLevel,
    String? category,
    int? xpValue,
    String? vietnameseTranslation,
    List<String>? synonyms,
  }) {
    return GameWord(
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      definition: definition ?? this.definition,
      hint: hint ?? this.hint,
      exampleSentence: exampleSentence ?? this.exampleSentence,
      ipaPronunciation: ipaPronunciation ?? this.ipaPronunciation,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      category: category ?? this.category,
      xpValue: xpValue ?? this.xpValue,
      vietnameseTranslation:
          vietnameseTranslation ?? this.vietnameseTranslation,
      synonyms: synonyms ?? this.synonyms,
    );
  }
}

// ── Word Scramble ─────────────────────────────────────────────────────────────

/// A word used in the word-scramble game, with pre-shuffled letters.
class ScrambleWord {
  final String wordId;
  final String word;

  /// Shuffled letters the player rearranges (field: shuffled_letters | letters).
  final List<String> shuffledLetters;

  /// Correct letter order — present when the backend sends it.
  final List<String> correctOrder;
  final String hint;
  final String definition;
  final String? exampleSentence;

  /// IPA pronunciation (field: ipa_pronunciation | ipa).
  final String? ipaPronunciation;
  final int xpValue;
  final int letterCount;
  final String cefrLevel;
  final String? vietnameseTranslation;

  const ScrambleWord({
    required this.wordId,
    required this.word,
    required this.shuffledLetters,
    this.correctOrder = const [],
    this.hint = '',
    this.definition = '',
    this.exampleSentence,
    this.ipaPronunciation,
    this.xpValue = 10,
    this.letterCount = 0,
    this.cefrLevel = 'A1',
    this.vietnameseTranslation,
  });

  factory ScrambleWord.fromJson(Map<String, dynamic> json) {
    // Accept both 'shuffled_letters' (new API) and 'letters' (legacy).
    final rawLetters =
        json['shuffled_letters'] as List<dynamic>? ??
        json['letters'] as List<dynamic>? ??
        const [];
    final word = json['word'] as String? ?? '';
    return ScrambleWord(
      wordId: json['word_id'] as String? ?? json['id'] as String? ?? '',
      word: word,
      shuffledLetters: rawLetters.map((l) => l as String).toList(),
      correctOrder:
          (json['correct_order'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      hint: json['hint'] as String? ?? '',
      definition: json['definition'] as String? ?? '',
      exampleSentence: json['example_sentence'] as String?,
      ipaPronunciation:
          json['ipa_pronunciation'] as String? ?? json['ipa'] as String?,
      xpValue: json['xp_value'] as int? ?? 10,
      letterCount: json['letter_count'] as int? ?? word.length,
      cefrLevel: json['cefr_level'] as String? ?? 'A1',
      vietnameseTranslation: json['vietnamese_translation'] as String?,
    );
  }

  Map<String, dynamic> toJson() => {
    'word_id': wordId,
    'word': word,
    'shuffled_letters': shuffledLetters,
    'correct_order': correctOrder,
    'hint': hint,
    'definition': definition,
    if (exampleSentence != null) 'example_sentence': exampleSentence,
    if (ipaPronunciation != null) 'ipa_pronunciation': ipaPronunciation,
    'xp_value': xpValue,
    'letter_count': letterCount,
    'cefr_level': cefrLevel,
    if (vietnameseTranslation != null)
      'vietnamese_translation': vietnameseTranslation,
  };

  ScrambleWord copyWith({
    String? wordId,
    String? word,
    List<String>? shuffledLetters,
    List<String>? correctOrder,
    String? hint,
    String? definition,
    String? exampleSentence,
    String? ipaPronunciation,
    int? xpValue,
    int? letterCount,
    String? cefrLevel,
    String? vietnameseTranslation,
  }) {
    return ScrambleWord(
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      shuffledLetters: shuffledLetters ?? this.shuffledLetters,
      correctOrder: correctOrder ?? this.correctOrder,
      hint: hint ?? this.hint,
      definition: definition ?? this.definition,
      exampleSentence: exampleSentence ?? this.exampleSentence,
      ipaPronunciation: ipaPronunciation ?? this.ipaPronunciation,
      xpValue: xpValue ?? this.xpValue,
      letterCount: letterCount ?? this.letterCount,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      vietnameseTranslation:
          vietnameseTranslation ?? this.vietnameseTranslation,
    );
  }
}

/// Full word-scramble session returned by the backend.
class WordScrambleGame {
  final String sessionId;
  final String cefrLevel;
  final int timerSeconds;
  final int baseXpPerWord;
  final int streakBonusThreshold;
  final List<ScrambleWord> words;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const WordScrambleGame({
    this.sessionId = '',
    required this.cefrLevel,
    required this.timerSeconds,
    required this.baseXpPerWord,
    required this.streakBonusThreshold,
    required this.words,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory WordScrambleGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return WordScrambleGame(
      sessionId: json['session_id'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'A2',
      timerSeconds: json['timer_seconds'] as int? ?? 60,
      baseXpPerWord: json['base_xp_per_word'] as int? ?? 10,
      streakBonusThreshold: json['streak_bonus_threshold'] as int? ?? 3,
      words:
          (json['words'] as List<dynamic>?)
              ?.map((w) => ScrambleWord.fromJson(w as Map<String, dynamic>))
              .toList() ??
          [],
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'cefr_level': cefrLevel,
    'timer_seconds': timerSeconds,
    'base_xp_per_word': baseXpPerWord,
    'streak_bonus_threshold': streakBonusThreshold,
    'words': words.map((w) => w.toJson()).toList(),
    ...poolMetadata.toJson(),
  };

  WordScrambleGame copyWith({
    String? sessionId,
    String? cefrLevel,
    int? timerSeconds,
    int? baseXpPerWord,
    int? streakBonusThreshold,
    List<ScrambleWord>? words,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return WordScrambleGame(
      sessionId: sessionId ?? this.sessionId,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      timerSeconds: timerSeconds ?? this.timerSeconds,
      baseXpPerWord: baseXpPerWord ?? this.baseXpPerWord,
      streakBonusThreshold: streakBonusThreshold ?? this.streakBonusThreshold,
      words: words ?? this.words,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Matching Game ─────────────────────────────────────────────────────────────

/// A single word-definition (or word-synonym, word-translation) pair for the
/// matching game.
///
/// [variant] is one of: 'definition' | 'synonym' | 'vietnamese'.
/// Field aliases: word_id|id, match_text|match, variant|variation.
class MatchingPair {
  final String wordId;
  final String word;

  /// The definition, synonym, or Vietnamese text the player matches to [word].
  final String matchText;

  /// Variant type: 'definition' | 'synonym' | 'vietnamese'.
  final String variant;

  const MatchingPair({
    required this.wordId,
    required this.word,
    required this.matchText,
    this.variant = 'definition',
  });

  factory MatchingPair.fromJson(Map<String, dynamic> json) {
    return MatchingPair(
      wordId: json['word_id'] as String? ?? json['id'] as String? ?? '',
      word: json['word'] as String? ?? '',
      matchText:
          json['match_text'] as String? ?? json['match'] as String? ?? '',
      variant:
          json['variant'] as String? ??
          json['variation'] as String? ??
          'definition',
    );
  }

  Map<String, dynamic> toJson() => {
    'word_id': wordId,
    'word': word,
    'match_text': matchText,
    'variant': variant,
  };

  MatchingPair copyWith({
    String? wordId,
    String? word,
    String? matchText,
    String? variant,
  }) {
    return MatchingPair(
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      matchText: matchText ?? this.matchText,
      variant: variant ?? this.variant,
    );
  }
}

/// Full response payload from GET /games/matching.
///
/// [wordsColumn] contains the word cards; [definitionsColumn] contains
/// the shuffled match cards the player pairs with words.
class MatchingGameData {
  final List<String> wordsColumn;
  final List<String> definitionsColumn;

  const MatchingGameData({
    required this.wordsColumn,
    required this.definitionsColumn,
  });

  factory MatchingGameData.fromJson(Map<String, dynamic> json) {
    return MatchingGameData(
      wordsColumn: (json['words_column'] as List<dynamic>? ?? [])
          .map((word) => word as String)
          .toList(),
      definitionsColumn: (json['definitions_column'] as List<dynamic>? ?? [])
          .map((definition) => definition as String)
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
    'words_column': wordsColumn,
    'definitions_column': definitionsColumn,
  };

  MatchingGameData copyWith({
    List<String>? wordsColumn,
    List<String>? definitionsColumn,
  }) {
    return MatchingGameData(
      wordsColumn: wordsColumn ?? this.wordsColumn,
      definitionsColumn: definitionsColumn ?? this.definitionsColumn,
    );
  }
}

/// Full matching-game session returned by the backend (includes config).
class MatchingGame {
  final String sessionId;
  final String cefrLevel;
  final String variant;
  final int timerSeconds;
  final double timeBonusThreshold;
  final int baseXp;
  final List<MatchingPair> pairs;
  final List<String> wordsColumn;
  final List<String> definitionsColumn;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const MatchingGame({
    this.sessionId = '',
    required this.cefrLevel,
    required this.variant,
    required this.timerSeconds,
    required this.timeBonusThreshold,
    required this.baseXp,
    required this.pairs,
    required this.wordsColumn,
    required this.definitionsColumn,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory MatchingGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return MatchingGame(
      sessionId: json['session_id'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'B1',
      variant:
          json['variant'] as String? ??
          json['variation'] as String? ??
          'definition',
      timerSeconds: json['timer_seconds'] as int? ?? 45,
      timeBonusThreshold:
          (json['time_bonus_threshold'] as num?)?.toDouble() ?? 0.5,
      baseXp: json['base_xp'] as int? ?? 18,
      pairs:
          (json['pairs'] as List<dynamic>?)
              ?.map((p) => MatchingPair.fromJson(p as Map<String, dynamic>))
              .toList() ??
          [],
      wordsColumn:
          (json['words_column'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      definitionsColumn:
          (json['definitions_column'] as List<dynamic>? ??
                  json['matches_column'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'cefr_level': cefrLevel,
    'variant': variant,
    'timer_seconds': timerSeconds,
    'time_bonus_threshold': timeBonusThreshold,
    'base_xp': baseXp,
    'pairs': pairs.map((p) => p.toJson()).toList(),
    'words_column': wordsColumn,
    'definitions_column': definitionsColumn,
    ...poolMetadata.toJson(),
  };

  MatchingGame copyWith({
    String? sessionId,
    String? cefrLevel,
    String? variant,
    int? timerSeconds,
    double? timeBonusThreshold,
    int? baseXp,
    List<MatchingPair>? pairs,
    List<String>? wordsColumn,
    List<String>? definitionsColumn,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return MatchingGame(
      sessionId: sessionId ?? this.sessionId,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      variant: variant ?? this.variant,
      timerSeconds: timerSeconds ?? this.timerSeconds,
      timeBonusThreshold: timeBonusThreshold ?? this.timeBonusThreshold,
      baseXp: baseXp ?? this.baseXp,
      pairs: pairs ?? this.pairs,
      wordsColumn: wordsColumn ?? this.wordsColumn,
      definitionsColumn: definitionsColumn ?? this.definitionsColumn,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Spelling Bee ──────────────────────────────────────────────────────────────

/// A word used in the spelling bee game.
///
/// Field aliases: word_id|id, ipa_pronunciation|ipa, audio_url|tts_url.
class SpellingBeeWord {
  final String wordId;
  final String word;
  final String? ipaPronunciation;
  final String definition;
  final String? exampleSentence;
  final int xpValue;
  final String? audioUrl;

  /// Full-credit XP (when backend sends split values).
  final int? xpFull;

  /// Partial-credit XP.
  final int? xpPartial;
  final int maxReplays;
  final String? vietnameseTranslation;

  const SpellingBeeWord({
    required this.wordId,
    required this.word,
    this.ipaPronunciation,
    this.definition = '',
    this.exampleSentence,
    this.xpValue = 10,
    this.audioUrl,
    this.xpFull,
    this.xpPartial,
    this.maxReplays = 3,
    this.vietnameseTranslation,
  });

  factory SpellingBeeWord.fromJson(Map<String, dynamic> json) {
    return SpellingBeeWord(
      wordId: json['word_id'] as String? ?? json['id'] as String? ?? '',
      word: json['word'] as String? ?? '',
      ipaPronunciation:
          json['ipa_pronunciation'] as String? ?? json['ipa'] as String?,
      definition: json['definition'] as String? ?? '',
      exampleSentence: json['example_sentence'] as String?,
      xpValue: json['xp_value'] as int? ?? json['xp_full'] as int? ?? 10,
      audioUrl: json['audio_url'] as String? ?? json['tts_url'] as String?,
      xpFull: json['xp_full'] as int?,
      xpPartial: json['xp_partial'] as int?,
      maxReplays: json['max_replays'] as int? ?? 3,
      vietnameseTranslation: json['vietnamese_translation'] as String?,
    );
  }

  Map<String, dynamic> toJson() => {
    'word_id': wordId,
    'word': word,
    if (ipaPronunciation != null) 'ipa_pronunciation': ipaPronunciation,
    'definition': definition,
    if (exampleSentence != null) 'example_sentence': exampleSentence,
    'xp_value': xpValue,
    if (audioUrl != null) 'audio_url': audioUrl,
    if (xpFull != null) 'xp_full': xpFull,
    if (xpPartial != null) 'xp_partial': xpPartial,
    'max_replays': maxReplays,
    if (vietnameseTranslation != null)
      'vietnamese_translation': vietnameseTranslation,
  };

  SpellingBeeWord copyWith({
    String? wordId,
    String? word,
    String? ipaPronunciation,
    String? definition,
    String? exampleSentence,
    int? xpValue,
    String? audioUrl,
    int? xpFull,
    int? xpPartial,
    int? maxReplays,
    String? vietnameseTranslation,
  }) {
    return SpellingBeeWord(
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      ipaPronunciation: ipaPronunciation ?? this.ipaPronunciation,
      definition: definition ?? this.definition,
      exampleSentence: exampleSentence ?? this.exampleSentence,
      xpValue: xpValue ?? this.xpValue,
      audioUrl: audioUrl ?? this.audioUrl,
      xpFull: xpFull ?? this.xpFull,
      xpPartial: xpPartial ?? this.xpPartial,
      maxReplays: maxReplays ?? this.maxReplays,
      vietnameseTranslation:
          vietnameseTranslation ?? this.vietnameseTranslation,
    );
  }
}

/// Full spelling-bee session returned by the backend.
class SpellingBeeGame {
  final String sessionId;
  final String cefrLevel;
  final int timerSeconds;
  final List<SpellingBeeWord> words;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const SpellingBeeGame({
    this.sessionId = '',
    required this.cefrLevel,
    required this.timerSeconds,
    required this.words,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory SpellingBeeGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return SpellingBeeGame(
      sessionId: json['session_id'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'B1',
      timerSeconds: json['timer_seconds'] as int? ?? 90,
      words:
          (json['words'] as List<dynamic>?)
              ?.map((w) => SpellingBeeWord.fromJson(w as Map<String, dynamic>))
              .toList() ??
          [],
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'cefr_level': cefrLevel,
    'timer_seconds': timerSeconds,
    'words': words.map((w) => w.toJson()).toList(),
    ...poolMetadata.toJson(),
  };

  SpellingBeeGame copyWith({
    String? sessionId,
    String? cefrLevel,
    int? timerSeconds,
    List<SpellingBeeWord>? words,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return SpellingBeeGame(
      sessionId: sessionId ?? this.sessionId,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      timerSeconds: timerSeconds ?? this.timerSeconds,
      words: words ?? this.words,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Hangman ───────────────────────────────────────────────────────────────────

/// A simplified hangman word entity — used when only core word data is needed.
class HangmanWord {
  final String wordId;
  final String word;
  final String category;
  final String? hint;
  final String definition;
  final int letterCount;
  final int xpValue;
  final String cefrLevel;

  const HangmanWord({
    required this.wordId,
    required this.word,
    this.category = 'general',
    this.hint,
    this.definition = '',
    required this.letterCount,
    this.xpValue = 10,
    this.cefrLevel = 'A1',
  });

  factory HangmanWord.fromJson(Map<String, dynamic> json) {
    final word = json['word'] as String? ?? '';
    return HangmanWord(
      wordId: json['word_id'] as String? ?? json['id'] as String? ?? '',
      word: word,
      category: json['category'] as String? ?? 'general',
      hint: json['hint'] as String?,
      definition: json['definition'] as String? ?? '',
      letterCount:
          json['letter_count'] as int? ?? word.replaceAll(' ', '').length,
      xpValue: json['xp_value'] as int? ?? json['base_xp'] as int? ?? 10,
      cefrLevel: json['cefr_level'] as String? ?? 'A1',
    );
  }

  Map<String, dynamic> toJson() => {
    'word_id': wordId,
    'word': word,
    'category': category,
    if (hint != null) 'hint': hint,
    'definition': definition,
    'letter_count': letterCount,
    'xp_value': xpValue,
    'cefr_level': cefrLevel,
  };

  HangmanWord copyWith({
    String? wordId,
    String? word,
    String? category,
    String? hint,
    String? definition,
    int? letterCount,
    int? xpValue,
    String? cefrLevel,
  }) {
    return HangmanWord(
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      category: category ?? this.category,
      hint: hint ?? this.hint,
      definition: definition ?? this.definition,
      letterCount: letterCount ?? this.letterCount,
      xpValue: xpValue ?? this.xpValue,
      cefrLevel: cefrLevel ?? this.cefrLevel,
    );
  }
}

/// Tiered hints for the full hangman game session.
class HangmanHints {
  final String hint1Free;
  final int hint2XpCost;
  final String hint2Definition;
  final int hint3XpCost;

  const HangmanHints({
    required this.hint1Free,
    required this.hint2XpCost,
    required this.hint2Definition,
    required this.hint3XpCost,
  });

  factory HangmanHints.fromJson(Map<String, dynamic> json) {
    return HangmanHints(
      hint1Free: json['hint1_free'] as String? ?? '',
      hint2XpCost: json['hint2_xp_cost'] as int? ?? 5,
      hint2Definition: json['hint2_definition'] as String? ?? '',
      hint3XpCost: json['hint3_xp_cost'] as int? ?? 5,
    );
  }

  Map<String, dynamic> toJson() => {
    'hint1_free': hint1Free,
    'hint2_xp_cost': hint2XpCost,
    'hint2_definition': hint2Definition,
    'hint3_xp_cost': hint3XpCost,
  };

  HangmanHints copyWith({
    String? hint1Free,
    int? hint2XpCost,
    String? hint2Definition,
    int? hint3XpCost,
  }) {
    return HangmanHints(
      hint1Free: hint1Free ?? this.hint1Free,
      hint2XpCost: hint2XpCost ?? this.hint2XpCost,
      hint2Definition: hint2Definition ?? this.hint2Definition,
      hint3XpCost: hint3XpCost ?? this.hint3XpCost,
    );
  }
}

/// Full hangman game session with tiered hints and config.
class HangmanGame {
  final String sessionId;
  final String wordId;
  final String word;
  final int letterCount;
  final String category;
  final String cefrLevel;
  final HangmanHints hints;
  final int maxLives;
  final int baseXp;
  final List<String> availableCategories;
  final String? vietnameseTranslation;
  final String? exampleSentence;
  final String? ipaPronunciation;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const HangmanGame({
    this.sessionId = '',
    required this.wordId,
    required this.word,
    required this.letterCount,
    required this.category,
    required this.cefrLevel,
    required this.hints,
    required this.maxLives,
    required this.baseXp,
    this.availableCategories = const [],
    this.vietnameseTranslation,
    this.exampleSentence,
    this.ipaPronunciation,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory HangmanGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return HangmanGame(
      sessionId: json['session_id'] as String? ?? '',
      wordId: json['word_id'] as String? ?? '',
      word: json['word'] as String? ?? '',
      letterCount: json['letter_count'] as int? ?? 0,
      category: json['category'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'A2',
      hints: HangmanHints.fromJson(
        json['hints'] as Map<String, dynamic>? ?? {},
      ),
      maxLives: json['max_lives'] as int? ?? 6,
      baseXp: json['base_xp'] as int? ?? 10,
      availableCategories:
          (json['available_categories'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      vietnameseTranslation: json['vietnamese_translation'] as String?,
      exampleSentence: json['example_sentence'] as String?,
      ipaPronunciation:
          json['ipa_pronunciation'] as String? ?? json['ipa'] as String?,
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'word_id': wordId,
    'word': word,
    'letter_count': letterCount,
    'category': category,
    'cefr_level': cefrLevel,
    'hints': hints.toJson(),
    'max_lives': maxLives,
    'base_xp': baseXp,
    'available_categories': availableCategories,
    if (vietnameseTranslation != null)
      'vietnamese_translation': vietnameseTranslation,
    if (exampleSentence != null) 'example_sentence': exampleSentence,
    if (ipaPronunciation != null) 'ipa_pronunciation': ipaPronunciation,
    ...poolMetadata.toJson(),
  };

  HangmanGame copyWith({
    String? sessionId,
    String? wordId,
    String? word,
    int? letterCount,
    String? category,
    String? cefrLevel,
    HangmanHints? hints,
    int? maxLives,
    int? baseXp,
    List<String>? availableCategories,
    String? vietnameseTranslation,
    String? exampleSentence,
    String? ipaPronunciation,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return HangmanGame(
      sessionId: sessionId ?? this.sessionId,
      wordId: wordId ?? this.wordId,
      word: word ?? this.word,
      letterCount: letterCount ?? this.letterCount,
      category: category ?? this.category,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      hints: hints ?? this.hints,
      maxLives: maxLives ?? this.maxLives,
      baseXp: baseXp ?? this.baseXp,
      availableCategories: availableCategories ?? this.availableCategories,
      vietnameseTranslation:
          vietnameseTranslation ?? this.vietnameseTranslation,
      exampleSentence: exampleSentence ?? this.exampleSentence,
      ipaPronunciation: ipaPronunciation ?? this.ipaPronunciation,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Fill in the Blank ─────────────────────────────────────────────────────────

/// A fill-in-the-blank question.
///
/// [sentence] contains '___' as the blank placeholder.
/// [options] contains 4 choices; [correctAnswer] is the right one.
/// Field aliases: id (String), sentence|question, correct_answer.
class FillBlankQuestion {
  final String id;
  final String? questionKey;
  final String sentence;
  final List<String> options;
  final String correctAnswer;
  final String grammarTip;
  final String cefrLevel;
  final String explanation;
  final GameExplanation explanationDetail;

  const FillBlankQuestion({
    required this.id,
    this.questionKey,
    required this.sentence,
    required this.options,
    required this.correctAnswer,
    this.grammarTip = '',
    this.cefrLevel = 'A1',
    this.explanation = '',
    this.explanationDetail = const GameExplanation(),
  });

  factory FillBlankQuestion.fromJson(Map<String, dynamic> json) {
    return FillBlankQuestion(
      id: (json['id'] ?? '').toString(),
      questionKey: json['question_key'] as String?,
      // Accept 'sentence' (new API) or 'question' (legacy).
      sentence:
          json['sentence'] as String? ?? json['question'] as String? ?? '',
      options:
          (json['options'] as List<dynamic>?)
              ?.map((o) => o as String)
              .toList() ??
          [],
      // Accept 'correct_answer' (legacy/review API) or derive from 'correct_index'
      // (legacy). Returns '' when omitted pre-submit to avoid leaking answers.
      correctAnswer:
          json['correct_answer'] as String? ??
          (() {
            final idx = json['correct_index'] as int?;
            if (idx == null) return '';
            final opts =
                (json['options'] as List<dynamic>?)
                    ?.map((o) => o as String)
                    .toList() ??
                const [];
            return (idx >= 0 && idx < opts.length) ? opts[idx] : '';
          }()),
      grammarTip: json['grammar_tip'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'A1',
      explanation: json['explanation'] as String? ?? '',
      explanationDetail: GameExplanation.fromJson(
        json['explanation_detail'] as Map<String, dynamic>?,
      ),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    if (questionKey != null) 'question_key': questionKey,
    'sentence': sentence,
    'options': options,
    'correct_answer': correctAnswer,
    'grammar_tip': grammarTip,
    'cefr_level': cefrLevel,
    'explanation': explanation,
    'explanation_detail': explanationDetail.toJson(),
  };

  FillBlankQuestion copyWith({
    String? id,
    String? questionKey,
    String? sentence,
    List<String>? options,
    String? correctAnswer,
    String? grammarTip,
    String? cefrLevel,
    String? explanation,
    GameExplanation? explanationDetail,
  }) {
    return FillBlankQuestion(
      id: id ?? this.id,
      questionKey: questionKey ?? this.questionKey,
      sentence: sentence ?? this.sentence,
      options: options ?? this.options,
      correctAnswer: correctAnswer ?? this.correctAnswer,
      grammarTip: grammarTip ?? this.grammarTip,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      explanation: explanation ?? this.explanation,
      explanationDetail: explanationDetail ?? this.explanationDetail,
    );
  }
}

/// Full fill-in-the-blank game session returned by the backend.
class FillBlankGame {
  final String sessionId;
  final String cefrLevel;
  final int timerSecondsPerQuestion;
  final int totalXp;
  final List<FillBlankQuestion> questions;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const FillBlankGame({
    this.sessionId = '',
    required this.cefrLevel,
    required this.timerSecondsPerQuestion,
    required this.totalXp,
    required this.questions,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory FillBlankGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return FillBlankGame(
      sessionId: json['session_id'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'B1',
      timerSecondsPerQuestion: json['timer_seconds_per_question'] as int? ?? 15,
      totalXp: json['total_xp'] as int? ?? 25,
      questions:
          (json['questions'] as List<dynamic>?)
              ?.map(
                (q) => FillBlankQuestion.fromJson(q as Map<String, dynamic>),
              )
              .toList() ??
          [],
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'cefr_level': cefrLevel,
    'timer_seconds_per_question': timerSecondsPerQuestion,
    'total_xp': totalXp,
    'questions': questions.map((q) => q.toJson()).toList(),
    ...poolMetadata.toJson(),
  };

  FillBlankGame copyWith({
    String? sessionId,
    String? cefrLevel,
    int? timerSecondsPerQuestion,
    int? totalXp,
    List<FillBlankQuestion>? questions,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return FillBlankGame(
      sessionId: sessionId ?? this.sessionId,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      timerSecondsPerQuestion:
          timerSecondsPerQuestion ?? this.timerSecondsPerQuestion,
      totalXp: totalXp ?? this.totalXp,
      questions: questions ?? this.questions,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Grammar Quiz ──────────────────────────────────────────────────────────────

/// A multiple-choice grammar quiz question — API-aligned entity.
///
/// Uses String [id] and String [correctAnswer] (index-free).
/// See also [GrammarQuestion] for the legacy index-based variant.
class GrammarQuizQuestion {
  final String id;
  final String? questionKey;
  final String question;
  final List<String> options;
  final String correctAnswer;
  final String explanation;
  final String topic;
  final String cefrLevel;
  final GameExplanation explanationDetail;

  const GrammarQuizQuestion({
    required this.id,
    this.questionKey,
    required this.question,
    required this.options,
    required this.correctAnswer,
    this.explanation = '',
    this.topic = '',
    this.cefrLevel = 'A1',
    this.explanationDetail = const GameExplanation(),
  });

  factory GrammarQuizQuestion.fromJson(Map<String, dynamic> json) {
    return GrammarQuizQuestion(
      id: (json['id'] ?? '').toString(),
      questionKey: json['question_key'] as String?,
      question: json['question'] as String? ?? '',
      options:
          (json['options'] as List<dynamic>?)
              ?.map((o) => o as String)
              .toList() ??
          [],
      correctAnswer:
          json['correct_answer'] as String? ??
          (() {
            final idx = json['correct_index'] as int?;
            if (idx == null) return '';
            final opts =
                (json['options'] as List<dynamic>?)
                    ?.map((o) => o as String)
                    .toList() ??
                const [];
            return (idx >= 0 && idx < opts.length) ? opts[idx] : '';
          }()),
      explanation: json['explanation'] as String? ?? '',
      topic: json['topic'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'A1',
      explanationDetail: GameExplanation.fromJson(
        json['explanation_detail'] as Map<String, dynamic>?,
      ),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    if (questionKey != null) 'question_key': questionKey,
    'question': question,
    'options': options,
    'correct_answer': correctAnswer,
    'explanation': explanation,
    'topic': topic,
    'cefr_level': cefrLevel,
    'explanation_detail': explanationDetail.toJson(),
  };

  GrammarQuizQuestion copyWith({
    String? id,
    String? questionKey,
    String? question,
    List<String>? options,
    String? correctAnswer,
    String? explanation,
    String? topic,
    String? cefrLevel,
    GameExplanation? explanationDetail,
  }) {
    return GrammarQuizQuestion(
      id: id ?? this.id,
      questionKey: questionKey ?? this.questionKey,
      question: question ?? this.question,
      options: options ?? this.options,
      correctAnswer: correctAnswer ?? this.correctAnswer,
      explanation: explanation ?? this.explanation,
      topic: topic ?? this.topic,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      explanationDetail: explanationDetail ?? this.explanationDetail,
    );
  }
}

/// Legacy index-based grammar question (used by GrammarQuizGame container).
class GrammarQuestion {
  final int id;
  final String question;
  final List<String> options;
  final int correctIndex;
  final String explanation;
  final String grammarTip;

  const GrammarQuestion({
    required this.id,
    required this.question,
    required this.options,
    required this.correctIndex,
    this.explanation = '',
    this.grammarTip = '',
  });

  factory GrammarQuestion.fromJson(Map<String, dynamic> json) {
    return GrammarQuestion(
      id: json['id'] as int? ?? 0,
      question: json['question'] as String? ?? '',
      options:
          (json['options'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      correctIndex: json['correct_index'] as int? ?? 0,
      explanation: json['explanation'] as String? ?? '',
      grammarTip: json['grammar_tip'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'question': question,
    'options': options,
    'correct_index': correctIndex,
    'explanation': explanation,
    'grammar_tip': grammarTip,
  };

  GrammarQuestion copyWith({
    int? id,
    String? question,
    List<String>? options,
    int? correctIndex,
    String? explanation,
    String? grammarTip,
  }) {
    return GrammarQuestion(
      id: id ?? this.id,
      question: question ?? this.question,
      options: options ?? this.options,
      correctIndex: correctIndex ?? this.correctIndex,
      explanation: explanation ?? this.explanation,
      grammarTip: grammarTip ?? this.grammarTip,
    );
  }
}

/// Full grammar-quiz session returned by the backend.
class GrammarQuizGame {
  final String sessionId;
  final String cefrLevel;
  final String topic;
  final String difficultyTier;
  final int timerSecondsPerQuestion;
  final int totalXp;
  final List<GrammarQuizQuestion> questions;
  final String roundMode;
  final String? sourceSessionId;
  final int? eligiblePoolCount;
  final int? unseenPoolCount;
  final bool poolExhausted;
  final String? poolNotice;
  final Map<String, int> mixBreakdown;

  const GrammarQuizGame({
    this.sessionId = '',
    required this.cefrLevel,
    required this.topic,
    this.difficultyTier = 'medium',
    required this.timerSecondsPerQuestion,
    required this.totalXp,
    required this.questions,
    this.roundMode = 'new',
    this.sourceSessionId,
    this.eligiblePoolCount,
    this.unseenPoolCount,
    this.poolExhausted = false,
    this.poolNotice,
    this.mixBreakdown = const {},
  });

  GamePoolMetadata get poolMetadata => GamePoolMetadata(
    roundMode: roundMode,
    sourceSessionId: sourceSessionId,
    eligiblePoolCount: eligiblePoolCount,
    unseenPoolCount: unseenPoolCount,
    poolExhausted: poolExhausted,
    poolNotice: poolNotice,
    mixBreakdown: mixBreakdown,
  );

  factory GrammarQuizGame.fromJson(Map<String, dynamic> json) {
    final pool = GamePoolMetadata.fromJson(json);
    return GrammarQuizGame(
      sessionId: json['session_id'] as String? ?? '',
      cefrLevel: json['cefr_level'] as String? ?? 'B1',
      topic: json['topic'] as String? ?? 'mixed',
      difficultyTier: json['difficulty_tier'] as String? ?? 'medium',
      timerSecondsPerQuestion: json['timer_seconds_per_question'] as int? ?? 12,
      totalXp: json['total_xp'] as int? ?? 25,
      questions:
          (json['questions'] as List<dynamic>?)
              ?.map(
                (q) => GrammarQuizQuestion.fromJson(q as Map<String, dynamic>),
              )
              .toList() ??
          [],
      roundMode: pool.roundMode,
      sourceSessionId: pool.sourceSessionId,
      eligiblePoolCount: pool.eligiblePoolCount,
      unseenPoolCount: pool.unseenPoolCount,
      poolExhausted: pool.poolExhausted,
      poolNotice: pool.poolNotice,
      mixBreakdown: pool.mixBreakdown,
    );
  }

  Map<String, dynamic> toJson() => {
    'session_id': sessionId,
    'cefr_level': cefrLevel,
    'topic': topic,
    'difficulty_tier': difficultyTier,
    'timer_seconds_per_question': timerSecondsPerQuestion,
    'total_xp': totalXp,
    'questions': questions.map((q) => q.toJson()).toList(),
    ...poolMetadata.toJson(),
  };

  GrammarQuizGame copyWith({
    String? sessionId,
    String? cefrLevel,
    String? topic,
    String? difficultyTier,
    int? timerSecondsPerQuestion,
    int? totalXp,
    List<GrammarQuizQuestion>? questions,
    String? roundMode,
    String? sourceSessionId,
    int? eligiblePoolCount,
    int? unseenPoolCount,
    bool? poolExhausted,
    String? poolNotice,
  }) {
    return GrammarQuizGame(
      sessionId: sessionId ?? this.sessionId,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      topic: topic ?? this.topic,
      difficultyTier: difficultyTier ?? this.difficultyTier,
      timerSecondsPerQuestion:
          timerSecondsPerQuestion ?? this.timerSecondsPerQuestion,
      totalXp: totalXp ?? this.totalXp,
      questions: questions ?? this.questions,
      roundMode: roundMode ?? this.roundMode,
      sourceSessionId: sourceSessionId ?? this.sourceSessionId,
      eligiblePoolCount: eligiblePoolCount ?? this.eligiblePoolCount,
      unseenPoolCount: unseenPoolCount ?? this.unseenPoolCount,
      poolExhausted: poolExhausted ?? this.poolExhausted,
      poolNotice: poolNotice ?? this.poolNotice,
    );
  }
}

// ── Game Session / Result ─────────────────────────────────────────────────────

/// Payload sent via POST /xp/award after a game session completes.
class GameSessionResult {
  final String gameType;
  final int score;
  final int totalQuestions;
  final int correctAnswers;
  final int durationSeconds;
  final int baseXp;
  final String cefrLevel;

  const GameSessionResult({
    required this.gameType,
    required this.score,
    required this.totalQuestions,
    required this.correctAnswers,
    required this.durationSeconds,
    required this.baseXp,
    this.cefrLevel = 'A1',
  });

  Map<String, dynamic> toJson() => {
    'game_type': gameType,
    'score': score,
    'total_questions': totalQuestions,
    'correct_answers': correctAnswers,
    'duration_seconds': durationSeconds,
    'base_xp': baseXp,
    'cefr_level': cefrLevel,
  };

  GameSessionResult copyWith({
    String? gameType,
    int? score,
    int? totalQuestions,
    int? correctAnswers,
    int? durationSeconds,
    int? baseXp,
    String? cefrLevel,
  }) {
    return GameSessionResult(
      gameType: gameType ?? this.gameType,
      score: score ?? this.score,
      totalQuestions: totalQuestions ?? this.totalQuestions,
      correctAnswers: correctAnswers ?? this.correctAnswers,
      durationSeconds: durationSeconds ?? this.durationSeconds,
      baseXp: baseXp ?? this.baseXp,
      cefrLevel: cefrLevel ?? this.cefrLevel,
    );
  }
}

/// Local game result with computed accuracy and star rating — used in the UI.
class GameResult {
  final GameType gameType;
  final String cefrLevel;
  final int score;
  final int totalQuestions;
  final int correctAnswers;
  final int xpEarned;
  final int durationSeconds;
  final XPAwardResult? xpResult;
  final String? sessionId;
  final String roundMode;
  final int gemsEarned;
  final String? topic;
  final String? variant;
  final String? difficultyTier;
  final List<GameEncounterWord> encounteredWords;
  final List<GameEncounterWord> reviewWords;
  final List<String> missedWordIds;
  final List<String> allWordIds;

  const GameResult({
    required this.gameType,
    required this.cefrLevel,
    required this.score,
    required this.totalQuestions,
    required this.correctAnswers,
    required this.xpEarned,
    required this.durationSeconds,
    this.xpResult,
    this.sessionId,
    this.roundMode = 'new',
    this.gemsEarned = 0,
    this.topic,
    this.variant,
    this.difficultyTier,
    this.encounteredWords = const [],
    this.reviewWords = const [],
    this.missedWordIds = const [],
    this.allWordIds = const [],
  });

  double get accuracy =>
      totalQuestions > 0 ? correctAnswers / totalQuestions * 100 : 0;

  int get incorrectAnswers =>
      (totalQuestions - correctAnswers).clamp(0, totalQuestions);

  int get stars => accuracy >= 90
      ? 3
      : accuracy >= 60
      ? 2
      : 1;

  List<GameEncounterWord> get effectiveEncounteredWords =>
      encounteredWords.isNotEmpty
          ? encounteredWords
          : (xpResult?.encounteredWords ?? const []);

  List<GameEncounterWord> get effectiveReviewWords {
    if (reviewWords.isNotEmpty) return reviewWords;
    if (xpResult != null && xpResult!.reviewWords.isNotEmpty) {
      return xpResult!.reviewWords;
    }
    return effectiveEncounteredWords.where((w) => w.needsReview).toList();
  }

  GameResult copyWith({
    GameType? gameType,
    String? cefrLevel,
    int? score,
    int? totalQuestions,
    int? correctAnswers,
    int? xpEarned,
    int? durationSeconds,
    XPAwardResult? xpResult,
    String? sessionId,
    String? roundMode,
    int? gemsEarned,
    String? topic,
    String? variant,
    String? difficultyTier,
    List<GameEncounterWord>? encounteredWords,
    List<GameEncounterWord>? reviewWords,
    List<String>? missedWordIds,
    List<String>? allWordIds,
  }) {
    return GameResult(
      gameType: gameType ?? this.gameType,
      cefrLevel: cefrLevel ?? this.cefrLevel,
      score: score ?? this.score,
      totalQuestions: totalQuestions ?? this.totalQuestions,
      correctAnswers: correctAnswers ?? this.correctAnswers,
      xpEarned: xpEarned ?? this.xpEarned,
      durationSeconds: durationSeconds ?? this.durationSeconds,
      xpResult: xpResult ?? this.xpResult,
      sessionId: sessionId ?? this.sessionId,
      roundMode: roundMode ?? this.roundMode,
      gemsEarned: gemsEarned ?? this.gemsEarned,
      topic: topic ?? this.topic,
      variant: variant ?? this.variant,
      difficultyTier: difficultyTier ?? this.difficultyTier,
      encounteredWords: encounteredWords ?? this.encounteredWords,
      reviewWords: reviewWords ?? this.reviewWords,
      missedWordIds: missedWordIds ?? this.missedWordIds,
      allWordIds: allWordIds ?? this.allWordIds,
    );
  }
}

// ── XP System ─────────────────────────────────────────────────────────────────

/// A single XP transaction entry in the user's XP history.
class XPTransaction {
  final String id;
  final int amount;
  final String source;
  final String? sourceDetail;
  final bool leveledUp;
  final DateTime createdAt;

  const XPTransaction({
    required this.id,
    required this.amount,
    required this.source,
    this.sourceDetail,
    this.leveledUp = false,
    required this.createdAt,
  });

  factory XPTransaction.fromJson(Map<String, dynamic> json) {
    return XPTransaction(
      id: json['id'] as String? ?? '',
      amount: json['amount'] as int? ?? 0,
      source: json['source'] as String? ?? '',
      sourceDetail: json['source_detail'] as String?,
      leveledUp: json['leveled_up'] as bool? ?? false,
      createdAt: json['created_at'] != null
          ? DateTime.tryParse(json['created_at'] as String) ?? DateTime.now()
          : DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'amount': amount,
    'source': source,
    if (sourceDetail != null) 'source_detail': sourceDetail,
    'leveled_up': leveledUp,
    'created_at': createdAt.toIso8601String(),
  };

  XPTransaction copyWith({
    String? id,
    int? amount,
    String? source,
    String? sourceDetail,
    bool? leveledUp,
    DateTime? createdAt,
  }) {
    return XPTransaction(
      id: id ?? this.id,
      amount: amount ?? this.amount,
      source: source ?? this.source,
      sourceDetail: sourceDetail ?? this.sourceDetail,
      leveledUp: leveledUp ?? this.leveledUp,
      createdAt: createdAt ?? this.createdAt,
    );
  }
}

/// Full XP profile for a user, from GET /xp/profile.
class XPProfile {
  final String userId;
  final int totalXp;
  final int numericLevel;
  final double levelProgressPercent;
  final int xpForNextLevel;
  final int currentXpInLevel;
  final int dailyXpToday;
  final int dailyCapRemaining;
  final int streakDays;
  final int bestStreak;
  final List<XPTransaction> recentTransactions;

  const XPProfile({
    required this.userId,
    required this.totalXp,
    required this.numericLevel,
    this.levelProgressPercent = 0.0,
    this.xpForNextLevel = 100,
    this.currentXpInLevel = 0,
    this.dailyXpToday = 0,
    this.dailyCapRemaining = 500,
    this.streakDays = 0,
    this.bestStreak = 0,
    this.recentTransactions = const [],
  });

  factory XPProfile.fromJson(Map<String, dynamic> json) {
    return XPProfile(
      userId: json['user_id'] as String? ?? '',
      totalXp: json['total_xp'] as int? ?? 0,
      numericLevel: json['numeric_level'] as int? ?? 1,
      levelProgressPercent:
          (json['level_progress_percent'] as num?)?.toDouble() ?? 0.0,
      xpForNextLevel: json['xp_for_next_level'] as int? ?? 100,
      currentXpInLevel: json['current_xp_in_level'] as int? ?? 0,
      dailyXpToday: json['daily_xp_today'] as int? ?? 0,
      dailyCapRemaining: json['daily_cap_remaining'] as int? ?? 500,
      streakDays: json['streak_days'] as int? ?? 0,
      bestStreak: json['best_streak'] as int? ?? 0,
      recentTransactions: (json['recent_transactions'] as List<dynamic>? ?? [])
          .map((t) => XPTransaction.fromJson(t as Map<String, dynamic>))
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
    'user_id': userId,
    'total_xp': totalXp,
    'numeric_level': numericLevel,
    'level_progress_percent': levelProgressPercent,
    'xp_for_next_level': xpForNextLevel,
    'current_xp_in_level': currentXpInLevel,
    'daily_xp_today': dailyXpToday,
    'daily_cap_remaining': dailyCapRemaining,
    'streak_days': streakDays,
    'best_streak': bestStreak,
    'recent_transactions': recentTransactions.map((t) => t.toJson()).toList(),
  };

  XPProfile copyWith({
    String? userId,
    int? totalXp,
    int? numericLevel,
    double? levelProgressPercent,
    int? xpForNextLevel,
    int? currentXpInLevel,
    int? dailyXpToday,
    int? dailyCapRemaining,
    int? streakDays,
    int? bestStreak,
    List<XPTransaction>? recentTransactions,
  }) {
    return XPProfile(
      userId: userId ?? this.userId,
      totalXp: totalXp ?? this.totalXp,
      numericLevel: numericLevel ?? this.numericLevel,
      levelProgressPercent: levelProgressPercent ?? this.levelProgressPercent,
      xpForNextLevel: xpForNextLevel ?? this.xpForNextLevel,
      currentXpInLevel: currentXpInLevel ?? this.currentXpInLevel,
      dailyXpToday: dailyXpToday ?? this.dailyXpToday,
      dailyCapRemaining: dailyCapRemaining ?? this.dailyCapRemaining,
      streakDays: streakDays ?? this.streakDays,
      bestStreak: bestStreak ?? this.bestStreak,
      recentTransactions: recentTransactions ?? this.recentTransactions,
    );
  }
}

/// Result returned from POST /xp/award or POST /games/sessions/{id}/complete.
class XPAwardResult {
  final int xpAwarded;
  final int baseXp;
  final double multiplier;
  final int newTotalXp;
  final int dailyXpToday;
  final int dailyCapRemaining;
  final bool leveledUp;
  final int oldLevel;
  final int newLevel;
  final double levelProgressPercent;
  final int xpForNextLevel;
  final int currentXpInLevel;
  final int streakDays;
  final String message;
  final int gemsAwarded;
  final String awardStatus;
  final String roundMode;
  final String? sessionId;
  final List<GameEncounterWord> encounteredWords;
  final List<GameEncounterWord> reviewWords;

  const XPAwardResult({
    required this.xpAwarded,
    required this.baseXp,
    this.multiplier = 1.0,
    required this.newTotalXp,
    this.dailyXpToday = 0,
    this.dailyCapRemaining = 500,
    this.leveledUp = false,
    required this.oldLevel,
    required this.newLevel,
    this.levelProgressPercent = 0.0,
    this.xpForNextLevel = 100,
    this.currentXpInLevel = 0,
    this.streakDays = 0,
    this.message = '',
    this.gemsAwarded = 0,
    this.awardStatus = 'awarded',
    this.roundMode = 'new',
    this.sessionId,
    this.encounteredWords = const [],
    this.reviewWords = const [],
  });

  bool get isReplayNoReward =>
      awardStatus == 'replay_no_reward' || roundMode == 'replay';

  bool get isAlreadyAwarded => awardStatus == 'already_awarded';

  factory XPAwardResult.fromJson(Map<String, dynamic> json) {
    final rawEncountered = json['encountered_words'] as List<dynamic>? ?? const [];
    final rawReview = json['review_words'] as List<dynamic>? ?? const [];
    return XPAwardResult(
      xpAwarded: json['xp_awarded'] as int? ?? 0,
      baseXp: json['base_xp'] as int? ?? 0,
      multiplier: (json['multiplier'] as num?)?.toDouble() ?? 1.0,
      newTotalXp: json['new_total_xp'] as int? ?? 0,
      dailyXpToday: json['daily_xp_today'] as int? ?? 0,
      dailyCapRemaining: json['daily_cap_remaining'] as int? ?? 500,
      leveledUp: json['leveled_up'] as bool? ?? false,
      oldLevel: json['old_level'] as int? ?? 1,
      newLevel: json['new_level'] as int? ?? 1,
      levelProgressPercent:
          (json['level_progress_percent'] as num?)?.toDouble() ?? 0.0,
      xpForNextLevel: json['xp_for_next_level'] as int? ?? 100,
      currentXpInLevel: json['current_xp_in_level'] as int? ?? 0,
      streakDays: json['streak_days'] as int? ?? 0,
      message: json['message'] as String? ?? '',
      gemsAwarded: (json['gems_awarded'] as num?)?.toInt() ?? 0,
      awardStatus: json['award_status'] as String? ?? 'awarded',
      roundMode: json['round_mode'] as String? ?? 'new',
      sessionId: json['session_id']?.toString(),
      encounteredWords: rawEncountered
          .map(GameEncounterWord.fromJson)
          .where((w) => w.word.isNotEmpty || w.id.isNotEmpty)
          .toList(),
      reviewWords: rawReview
          .map(GameEncounterWord.fromJson)
          .where((w) => w.word.isNotEmpty || w.id.isNotEmpty)
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
    'xp_awarded': xpAwarded,
    'base_xp': baseXp,
    'multiplier': multiplier,
    'new_total_xp': newTotalXp,
    'daily_xp_today': dailyXpToday,
    'daily_cap_remaining': dailyCapRemaining,
    'leveled_up': leveledUp,
    'old_level': oldLevel,
    'new_level': newLevel,
    'level_progress_percent': levelProgressPercent,
    'xp_for_next_level': xpForNextLevel,
    'current_xp_in_level': currentXpInLevel,
    'streak_days': streakDays,
    'message': message,
    'gems_awarded': gemsAwarded,
    'award_status': awardStatus,
    'round_mode': roundMode,
    if (sessionId != null) 'session_id': sessionId,
    if (encounteredWords.isNotEmpty)
      'encountered_words': encounteredWords.map((w) => w.toJson()).toList(),
    if (reviewWords.isNotEmpty)
      'review_words': reviewWords.map((w) => w.toJson()).toList(),
  };

  XPAwardResult copyWith({
    int? xpAwarded,
    int? baseXp,
    double? multiplier,
    int? newTotalXp,
    int? dailyXpToday,
    int? dailyCapRemaining,
    bool? leveledUp,
    int? oldLevel,
    int? newLevel,
    double? levelProgressPercent,
    int? xpForNextLevel,
    int? currentXpInLevel,
    int? streakDays,
    String? message,
    int? gemsAwarded,
    String? awardStatus,
    String? roundMode,
    String? sessionId,
    List<GameEncounterWord>? encounteredWords,
    List<GameEncounterWord>? reviewWords,
  }) {
    return XPAwardResult(
      xpAwarded: xpAwarded ?? this.xpAwarded,
      baseXp: baseXp ?? this.baseXp,
      multiplier: multiplier ?? this.multiplier,
      newTotalXp: newTotalXp ?? this.newTotalXp,
      dailyXpToday: dailyXpToday ?? this.dailyXpToday,
      dailyCapRemaining: dailyCapRemaining ?? this.dailyCapRemaining,
      leveledUp: leveledUp ?? this.leveledUp,
      oldLevel: oldLevel ?? this.oldLevel,
      newLevel: newLevel ?? this.newLevel,
      levelProgressPercent: levelProgressPercent ?? this.levelProgressPercent,
      xpForNextLevel: xpForNextLevel ?? this.xpForNextLevel,
      currentXpInLevel: currentXpInLevel ?? this.currentXpInLevel,
      streakDays: streakDays ?? this.streakDays,
      message: message ?? this.message,
      gemsAwarded: gemsAwarded ?? this.gemsAwarded,
      awardStatus: awardStatus ?? this.awardStatus,
      roundMode: roundMode ?? this.roundMode,
      sessionId: sessionId ?? this.sessionId,
      encounteredWords: encounteredWords ?? this.encounteredWords,
      reviewWords: reviewWords ?? this.reviewWords,
    );
  }
}

// ── Daily Challenge ───────────────────────────────────────────────────────────

/// A daily game challenge shown on the hub screen.
class DailyChallenge {
  final String gameType;
  final String description;
  final int targetScore;
  final int bonusMultiplier;
  final bool completed;
  final DateTime resetsAt;

  const DailyChallenge({
    required this.gameType,
    required this.description,
    this.targetScore = 100,
    this.bonusMultiplier = 2,
    this.completed = false,
    required this.resetsAt,
  });

  factory DailyChallenge.fromJson(Map<String, dynamic> json) {
    return DailyChallenge(
      gameType: json['game_type'] as String? ?? '',
      description: json['description'] as String? ?? '',
      targetScore: json['target_score'] as int? ?? 100,
      bonusMultiplier: json['bonus_multiplier'] as int? ?? 2,
      completed: json['completed'] as bool? ?? false,
      resetsAt: json['resets_at'] != null
          ? DateTime.tryParse(json['resets_at'] as String) ?? DateTime.now()
          : DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() => {
    'game_type': gameType,
    'description': description,
    'target_score': targetScore,
    'bonus_multiplier': bonusMultiplier,
    'completed': completed,
    'resets_at': resetsAt.toIso8601String(),
  };

  DailyChallenge copyWith({
    String? gameType,
    String? description,
    int? targetScore,
    int? bonusMultiplier,
    bool? completed,
    DateTime? resetsAt,
  }) {
    return DailyChallenge(
      gameType: gameType ?? this.gameType,
      description: description ?? this.description,
      targetScore: targetScore ?? this.targetScore,
      bonusMultiplier: bonusMultiplier ?? this.bonusMultiplier,
      completed: completed ?? this.completed,
      resetsAt: resetsAt ?? this.resetsAt,
    );
  }
}

// ── Leaderboard ───────────────────────────────────────────────────────────────

/// A single entry in the XP leaderboard — includes [isCurrentUser] flag.
class LeaderboardEntry {
  final int rank;
  final String userId;
  final String username;
  final int totalXp;
  final int numericLevel;
  final int weeklyXp;
  final bool isCurrentUser;

  const LeaderboardEntry({
    required this.rank,
    required this.userId,
    required this.username,
    required this.totalXp,
    this.numericLevel = 1,
    this.weeklyXp = 0,
    this.isCurrentUser = false,
  });

  factory LeaderboardEntry.fromJson(Map<String, dynamic> json) {
    return LeaderboardEntry(
      rank: json['rank'] as int? ?? 0,
      userId: json['user_id'] as String? ?? '',
      username: json['username'] as String? ?? '',
      totalXp: json['total_xp'] as int? ?? 0,
      numericLevel: json['numeric_level'] as int? ?? 1,
      weeklyXp: json['weekly_xp'] as int? ?? 0,
      isCurrentUser: json['is_current_user'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() => {
    'rank': rank,
    'user_id': userId,
    'username': username,
    'total_xp': totalXp,
    'numeric_level': numericLevel,
    'weekly_xp': weeklyXp,
    'is_current_user': isCurrentUser,
  };

  LeaderboardEntry copyWith({
    int? rank,
    String? userId,
    String? username,
    int? totalXp,
    int? numericLevel,
    int? weeklyXp,
    bool? isCurrentUser,
  }) {
    return LeaderboardEntry(
      rank: rank ?? this.rank,
      userId: userId ?? this.userId,
      username: username ?? this.username,
      totalXp: totalXp ?? this.totalXp,
      numericLevel: numericLevel ?? this.numericLevel,
      weeklyXp: weeklyXp ?? this.weeklyXp,
      isCurrentUser: isCurrentUser ?? this.isCurrentUser,
    );
  }
}

/// Legacy leaderboard user without the [isCurrentUser] flag.
/// Kept for backward compatibility; prefer [LeaderboardEntry] for new code.
class LeaderboardUser {
  final int rank;
  final String userId;
  final String username;
  final int totalXp;
  final int numericLevel;
  final int weeklyXp;

  const LeaderboardUser({
    required this.rank,
    required this.userId,
    required this.username,
    required this.totalXp,
    required this.numericLevel,
    required this.weeklyXp,
  });

  factory LeaderboardUser.fromJson(Map<String, dynamic> json) {
    return LeaderboardUser(
      rank: json['rank'] as int? ?? 0,
      userId: json['user_id'] as String? ?? '',
      username: json['username'] as String? ?? '',
      totalXp: json['total_xp'] as int? ?? 0,
      numericLevel: json['numeric_level'] as int? ?? 1,
      weeklyXp: json['weekly_xp'] as int? ?? 0,
    );
  }

  Map<String, dynamic> toJson() => {
    'rank': rank,
    'user_id': userId,
    'username': username,
    'total_xp': totalXp,
    'numeric_level': numericLevel,
    'weekly_xp': weeklyXp,
  };

  LeaderboardUser copyWith({
    int? rank,
    String? userId,
    String? username,
    int? totalXp,
    int? numericLevel,
    int? weeklyXp,
  }) {
    return LeaderboardUser(
      rank: rank ?? this.rank,
      userId: userId ?? this.userId,
      username: username ?? this.username,
      totalXp: totalXp ?? this.totalXp,
      numericLevel: numericLevel ?? this.numericLevel,
      weeklyXp: weeklyXp ?? this.weeklyXp,
    );
  }
}
