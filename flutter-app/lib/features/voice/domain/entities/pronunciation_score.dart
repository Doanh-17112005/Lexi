import 'package:equatable/equatable.dart';

/// Pronunciation and Speaking Evaluation result.
///
/// Preserves [overallScore], [accuracyScore], [fluencyScore], and
/// [completenessScore] for backward compatibility across callers while exposing
/// honest acoustic-vs-transcript metadata so pure Speech-to-Text NEVER
/// masquerades as phoneme-level acoustic pronunciation accuracy.
class PronunciationScore extends Equatable {
  final int overallScore; // 0-100 (content score when transcript-only)
  final int accuracyScore; // 0-100
  final int fluencyScore; // 0-100
  final int completenessScore; // 0-100
  final String userTranscript;
  final String targetText;
  final List<WordScore> wordScores;
  final String? feedback;

  // Honest evaluation metadata
  final bool acousticPronunciationAvailable;
  final String assessmentMode; // 'transcript_only' | 'acoustic_and_text'
  final double? pronunciationScore; // null when acousticPronunciationAvailable is false
  final double? contentScore;
  final double? grammarScore;
  final double? vocabularyScore;
  final double? clarityScore;
  final double? naturalnessScore;
  final double? lexicalCoverage;
  final List<String> evaluationNotes;
  final List<Map<String, String>> grammarSuggestions;
  final List<String> alternativeExpressions;
  final String? honestyDisclaimer;

  const PronunciationScore({
    required this.overallScore,
    required this.accuracyScore,
    required this.fluencyScore,
    required this.completenessScore,
    required this.userTranscript,
    required this.targetText,
    this.wordScores = const [],
    this.feedback,
    this.acousticPronunciationAvailable = false,
    this.assessmentMode = 'transcript_only',
    this.pronunciationScore,
    this.contentScore,
    this.grammarScore,
    this.vocabularyScore,
    this.clarityScore,
    this.naturalnessScore,
    this.lexicalCoverage,
    this.evaluationNotes = const [],
    this.grammarSuggestions = const [],
    this.alternativeExpressions = const [],
    this.honestyDisclaimer,
  });

  bool get isTranscriptOnly => !acousticPronunciationAvailable;

  int? get effectiveAcousticScore =>
      acousticPronunciationAvailable && pronunciationScore != null
          ? pronunciationScore!.round()
          : null;

  bool get isExcellent => overallScore >= 90;
  bool get isGood => overallScore >= 70 && overallScore < 90;
  bool get isNeedsWork => overallScore < 70;

  String get grade {
    if (overallScore >= 90) return 'A';
    if (overallScore >= 80) return 'B';
    if (overallScore >= 70) return 'C';
    if (overallScore >= 60) return 'D';
    return 'F';
  }

  @override
  List<Object?> get props => [
        overallScore,
        accuracyScore,
        fluencyScore,
        completenessScore,
        userTranscript,
        targetText,
        wordScores,
        feedback,
        acousticPronunciationAvailable,
        assessmentMode,
        pronunciationScore,
        contentScore,
        grammarScore,
        vocabularyScore,
        clarityScore,
        naturalnessScore,
        lexicalCoverage,
        evaluationNotes,
        grammarSuggestions,
        alternativeExpressions,
        honestyDisclaimer,
      ];
}

/// Individual word comparison / pronunciation score.
class WordScore extends Equatable {
  final String word;
  final int score;
  final String? phonemes;
  final String? issue; // e.g., "mispronunciation", "omission", "insertion", "reordered"
  final String? status; // 'matched', 'reordered', 'missing', 'substituted', 'relevant', 'used'

  const WordScore({
    required this.word,
    required this.score,
    this.phonemes,
    this.issue,
    this.status,
  });

  bool get hasIssue => issue != null && issue!.isNotEmpty;

  @override
  List<Object?> get props => [word, score, phonemes, issue, status];
}
