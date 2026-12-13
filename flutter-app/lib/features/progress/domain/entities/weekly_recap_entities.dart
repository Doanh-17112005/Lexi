class WeeklySkillDelta {
  final String skill;
  final String labelVi;
  final double currentScore;
  final double previousScore;
  final double delta;
  final String comparisonSource;

  const WeeklySkillDelta({
    required this.skill,
    required this.labelVi,
    required this.currentScore,
    required this.previousScore,
    required this.delta,
    required this.comparisonSource,
  });

  factory WeeklySkillDelta.fromJson(Map<String, dynamic> json) {
    return WeeklySkillDelta(
      skill: json['skill']?.toString() ?? '',
      labelVi: json['label_vi']?.toString() ?? '',
      currentScore: (json['current_score'] as num?)?.toDouble() ?? 0.0,
      previousScore: (json['previous_score'] as num?)?.toDouble() ?? 0.0,
      delta: (json['delta'] as num?)?.toDouble() ?? 0.0,
      comparisonSource: json['comparison_source']?.toString() ?? 'baseline_same',
    );
  }
}

class WeeklyMostImprovedSkill {
  final String skill;
  final String labelVi;
  final double currentScore;
  final double previousScore;
  final double delta;
  final bool hasHistory;
  final String comparisonSource;
  final String summaryVi;

  const WeeklyMostImprovedSkill({
    required this.skill,
    required this.labelVi,
    required this.currentScore,
    required this.previousScore,
    required this.delta,
    required this.hasHistory,
    required this.comparisonSource,
    required this.summaryVi,
  });

  factory WeeklyMostImprovedSkill.fromJson(Map<String, dynamic> json) {
    return WeeklyMostImprovedSkill(
      skill: json['skill']?.toString() ?? 'vocabulary',
      labelVi: json['label_vi']?.toString() ?? 'Từ vựng',
      currentScore: (json['current_score'] as num?)?.toDouble() ?? 0.0,
      previousScore: (json['previous_score'] as num?)?.toDouble() ?? 0.0,
      delta: (json['delta'] as num?)?.toDouble() ?? 0.0,
      hasHistory: json['has_history'] == true,
      comparisonSource: json['comparison_source']?.toString() ?? 'baseline_same',
      summaryVi: json['summary_vi']?.toString() ?? '',
    );
  }
}

class WeeklyErrorItem {
  final String errorKey;
  final String titleVi;
  final int count;
  final String sampleMistake;
  final String quickTipVi;
  final List<String> mistakeIds;
  final bool fromCurrentWeek;

  const WeeklyErrorItem({
    required this.errorKey,
    required this.titleVi,
    required this.count,
    required this.sampleMistake,
    required this.quickTipVi,
    required this.mistakeIds,
    this.fromCurrentWeek = true,
  });

  factory WeeklyErrorItem.fromJson(Map<String, dynamic> json) {
    final rawIds = json['mistake_ids'];
    return WeeklyErrorItem(
      errorKey: json['error_key']?.toString() ?? '',
      titleVi: json['title_vi']?.toString() ?? '',
      count: (json['count'] as num?)?.toInt() ?? 1,
      sampleMistake: json['sample_mistake']?.toString() ?? '',
      quickTipVi: json['quick_tip_vi']?.toString() ?? '',
      mistakeIds: rawIds is List
          ? rawIds.map((e) => e.toString()).toList()
          : const [],
      fromCurrentWeek: json['from_current_week'] != false,
    );
  }
}

class WeeklyCompactStats {
  final int weeklyXp;
  final int streakDays;
  final int wordsReviewed;
  final int activeDays;

  const WeeklyCompactStats({
    required this.weeklyXp,
    required this.streakDays,
    required this.wordsReviewed,
    required this.activeDays,
  });

  factory WeeklyCompactStats.fromJson(Map<String, dynamic> json) {
    return WeeklyCompactStats(
      weeklyXp: (json['weekly_xp'] as num?)?.toInt() ?? 0,
      streakDays: (json['streak_days'] as num?)?.toInt() ?? 0,
      wordsReviewed: (json['words_reviewed'] as num?)?.toInt() ?? 0,
      activeDays: (json['active_days'] as num?)?.toInt() ?? 0,
    );
  }
}

class WeeklyRecapData {
  final String isoWeek;
  final String periodStart;
  final String periodEnd;
  final bool hasEnoughData;
  final List<WeeklySkillDelta> skills;
  final WeeklyMostImprovedSkill mostImprovedSkill;
  final List<WeeklyErrorItem> topErrors;
  final String emptyErrorsMessageVi;
  final WeeklyCompactStats weeklyStats;

  const WeeklyRecapData({
    required this.isoWeek,
    required this.periodStart,
    required this.periodEnd,
    required this.hasEnoughData,
    required this.skills,
    required this.mostImprovedSkill,
    required this.topErrors,
    required this.emptyErrorsMessageVi,
    required this.weeklyStats,
  });

  factory WeeklyRecapData.fromJson(Map<String, dynamic> json) {
    final payload = json['data'] is Map
        ? Map<String, dynamic>.from(json['data'] as Map)
        : json;
    final rawSkills = payload['skills'];
    final rawErrors = payload['top_errors'];
    return WeeklyRecapData(
      isoWeek: payload['iso_week']?.toString() ?? '',
      periodStart: payload['period_start']?.toString() ?? '',
      periodEnd: payload['period_end']?.toString() ?? '',
      hasEnoughData: payload['has_enough_data'] == true,
      skills: rawSkills is List
          ? rawSkills
                .whereType<Map>()
                .map((e) => WeeklySkillDelta.fromJson(Map<String, dynamic>.from(e)))
                .toList()
          : const [],
      mostImprovedSkill: WeeklyMostImprovedSkill.fromJson(
        payload['most_improved_skill'] is Map
            ? Map<String, dynamic>.from(payload['most_improved_skill'] as Map)
            : const <String, dynamic>{},
      ),
      topErrors: rawErrors is List
          ? rawErrors
                .whereType<Map>()
                .map((e) => WeeklyErrorItem.fromJson(Map<String, dynamic>.from(e)))
                .toList()
          : const [],
      emptyErrorsMessageVi: payload['empty_errors_message_vi']?.toString() ?? '',
      weeklyStats: WeeklyCompactStats.fromJson(
        payload['weekly_stats'] is Map
            ? Map<String, dynamic>.from(payload['weekly_stats'] as Map)
            : const <String, dynamic>{},
      ),
    );
  }
}

class WeeklyQuickQuizQuestion {
  final String questionId;
  final int index;
  final String errorKey;
  final String errorTitleVi;
  final String questionType;
  final String prompt;
  final List<String> options;
  final String? hintVi;

  const WeeklyQuickQuizQuestion({
    required this.questionId,
    required this.index,
    required this.errorKey,
    required this.errorTitleVi,
    required this.questionType,
    required this.prompt,
    this.options = const [],
    this.hintVi,
  });

  factory WeeklyQuickQuizQuestion.fromJson(Map<String, dynamic> json) {
    final rawOpts = json['options'];
    return WeeklyQuickQuizQuestion(
      questionId: json['question_id']?.toString() ?? '',
      index: (json['index'] as num?)?.toInt() ?? 1,
      errorKey: json['error_key']?.toString() ?? '',
      errorTitleVi: json['error_title_vi']?.toString() ?? '',
      questionType: json['question_type']?.toString() ?? 'multiple_choice',
      prompt: json['prompt']?.toString() ?? '',
      options: rawOpts is List
          ? rawOpts.map((e) => e.toString()).toList()
          : const [],
      hintVi: json['hint_vi']?.toString(),
    );
  }
}

class WeeklyQuickQuizSession {
  final String quizSessionId;
  final List<String> errorKeys;
  final int totalQuestions;
  final List<WeeklyQuickQuizQuestion> questions;

  const WeeklyQuickQuizSession({
    required this.quizSessionId,
    required this.errorKeys,
    required this.totalQuestions,
    required this.questions,
  });

  factory WeeklyQuickQuizSession.fromJson(Map<String, dynamic> json) {
    final payload = json['data'] is Map
        ? Map<String, dynamic>.from(json['data'] as Map)
        : json;
    final rawKeys = payload['error_keys'];
    final rawQuestions = payload['questions'];
    return WeeklyQuickQuizSession(
      quizSessionId: payload['quiz_session_id']?.toString() ?? '',
      errorKeys: rawKeys is List
          ? rawKeys.map((e) => e.toString()).toList()
          : const [],
      totalQuestions: (payload['total_questions'] as num?)?.toInt() ?? 5,
      questions: rawQuestions is List
          ? rawQuestions
                .whereType<Map>()
                .map(
                  (e) => WeeklyQuickQuizQuestion.fromJson(
                    Map<String, dynamic>.from(e),
                  ),
                )
                .toList()
          : const [],
    );
  }
}

class WeeklyQuickQuizResultItem {
  final String questionId;
  final int index;
  final String errorKey;
  final String errorTitleVi;
  final String prompt;
  final String userAnswer;
  final String correctAnswer;
  final bool isCorrect;
  final String explanationVi;
  final String quickRuleVi;

  const WeeklyQuickQuizResultItem({
    required this.questionId,
    required this.index,
    required this.errorKey,
    required this.errorTitleVi,
    required this.prompt,
    required this.userAnswer,
    required this.correctAnswer,
    required this.isCorrect,
    required this.explanationVi,
    required this.quickRuleVi,
  });

  factory WeeklyQuickQuizResultItem.fromJson(Map<String, dynamic> json) {
    return WeeklyQuickQuizResultItem(
      questionId: json['question_id']?.toString() ?? '',
      index: (json['index'] as num?)?.toInt() ?? 1,
      errorKey: json['error_key']?.toString() ?? '',
      errorTitleVi: json['error_title_vi']?.toString() ?? '',
      prompt: json['prompt']?.toString() ?? '',
      userAnswer: json['user_answer']?.toString() ?? '',
      correctAnswer: json['correct_answer']?.toString() ?? '',
      isCorrect: json['is_correct'] == true,
      explanationVi: json['explanation_vi']?.toString() ?? '',
      quickRuleVi: json['quick_rule_vi']?.toString() ?? '',
    );
  }
}

class WeeklyQuickQuizSubmitResult {
  final String quizSessionId;
  final int correctCount;
  final int totalQuestions;
  final double scorePercent;
  final int xpAwarded;
  final bool alreadyCompleted;
  final int resolvedMistakeCount;
  final int loweredPriorityCount;
  final List<WeeklyQuickQuizResultItem> results;
  final String summaryVi;

  const WeeklyQuickQuizSubmitResult({
    required this.quizSessionId,
    required this.correctCount,
    required this.totalQuestions,
    required this.scorePercent,
    required this.xpAwarded,
    required this.alreadyCompleted,
    required this.resolvedMistakeCount,
    required this.loweredPriorityCount,
    required this.results,
    required this.summaryVi,
  });

  factory WeeklyQuickQuizSubmitResult.fromJson(Map<String, dynamic> json) {
    final payload = json['data'] is Map
        ? Map<String, dynamic>.from(json['data'] as Map)
        : json;
    final rawResults = payload['results'];
    return WeeklyQuickQuizSubmitResult(
      quizSessionId: payload['quiz_session_id']?.toString() ?? '',
      correctCount: (payload['correct_count'] as num?)?.toInt() ?? 0,
      totalQuestions: (payload['total_questions'] as num?)?.toInt() ?? 5,
      scorePercent: (payload['score_percent'] as num?)?.toDouble() ?? 0.0,
      xpAwarded: (payload['xp_awarded'] as num?)?.toInt() ?? 0,
      alreadyCompleted: payload['already_completed'] == true,
      resolvedMistakeCount:
          (payload['resolved_mistake_count'] as num?)?.toInt() ?? 0,
      loweredPriorityCount:
          (payload['lowered_priority_count'] as num?)?.toInt() ?? 0,
      results: rawResults is List
          ? rawResults
                .whereType<Map>()
                .map(
                  (e) => WeeklyQuickQuizResultItem.fromJson(
                    Map<String, dynamic>.from(e),
                  ),
                )
                .toList()
          : const [],
      summaryVi: payload['summary_vi']?.toString() ?? '',
    );
  }
}
