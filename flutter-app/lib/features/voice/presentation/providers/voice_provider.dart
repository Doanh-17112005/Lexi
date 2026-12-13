import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/services/content_bank_service.dart';
import 'package:lexilingo_app/core/services/skill_event_recorder.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/voice/domain/entities/audio_synthesis.dart';
import 'package:lexilingo_app/features/voice/domain/entities/pronunciation_score.dart';
import 'package:lexilingo_app/features/voice/domain/entities/transcription.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/assess_pronunciation_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/synthesize_speech_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/transcribe_audio_usecase.dart';

enum VoiceState { idle, recording, processing, playing, error }

/// Voice Provider
/// Manages state for voice recording, playback, and honest speaking evaluation
class VoiceProvider extends ChangeNotifier {
  final TranscribeAudioUseCase transcribeAudioUseCase;
  final SynthesizeSpeechUseCase synthesizeSpeechUseCase;
  final AssessPronunciationUseCase assessPronunciationUseCase;
  final SkillEventRecorder skillRecorder;
  final ContentBankService? contentBankService;

  VoiceProvider({
    this.skillRecorder = const SkillEventRecorder(),
    this.contentBankService,
    required this.transcribeAudioUseCase,
    required this.synthesizeSpeechUseCase,
    required this.assessPronunciationUseCase,
  });

  ContentBankService get _contentBank =>
      contentBankService ?? ContentBankService();

  VoiceState _state = VoiceState.idle;
  String? _errorMessage;
  Transcription? _lastTranscription;
  AudioSynthesis? _lastAudioSynthesis;
  PronunciationScore? _lastPronunciationScore;
  Duration _recordingDuration = Duration.zero;

  // Getters
  VoiceState get state => _state;
  String? get errorMessage => _errorMessage;
  Transcription? get lastTranscription => _lastTranscription;
  AudioSynthesis? get lastAudioSynthesis => _lastAudioSynthesis;
  PronunciationScore? get lastPronunciationScore => _lastPronunciationScore;
  Duration get recordingDuration => _recordingDuration;

  bool get isIdle => _state == VoiceState.idle;
  bool get isRecording => _state == VoiceState.recording;
  bool get isProcessing => _state == VoiceState.processing;
  bool get isPlaying => _state == VoiceState.playing;
  bool get hasError => _state == VoiceState.error;

  /// Start recording audio
  void startRecording() {
    _state = VoiceState.recording;
    _recordingDuration = Duration.zero;
    _errorMessage = null;
    notifyListeners();
  }

  /// Update recording duration (called periodically during recording)
  void updateRecordingDuration(Duration duration) {
    _recordingDuration = duration;
    notifyListeners();
  }

  /// Stop recording and transcribe audio
  Future<Transcription?> stopRecordingAndTranscribe({
    required Uint8List audioData,
    required String filename,
    String? language,
  }) async {
    _state = VoiceState.processing;
    notifyListeners();

    final result = await transcribeAudioUseCase(
      TranscribeParams(
        audioData: audioData,
        filename: filename,
        language: language,
      ),
    );

    return result.fold(
      (failure) {
        _errorMessage = _getFailureMessage(failure);
        _state = VoiceState.error;
        notifyListeners();
        return null;
      },
      (transcription) {
        _lastTranscription = transcription;
        _state = VoiceState.idle;
        notifyListeners();
        return transcription;
      },
    );
  }

  /// Synthesize text to speech and play
  Future<AudioSynthesis?> synthesizeAndPlay({required String text}) async {
    if (text.isEmpty) {
      _errorMessage = 'Text cannot be empty';
      _state = VoiceState.error;
      notifyListeners();
      return null;
    }

    _state = VoiceState.processing;
    _errorMessage = null;
    notifyListeners();

    final result = await synthesizeSpeechUseCase(SynthesizeParams(text: text));

    return result.fold(
      (failure) {
        _errorMessage = _getFailureMessage(failure);
        _state = VoiceState.error;
        notifyListeners();
        return null;
      },
      (audioSynthesis) {
        _lastAudioSynthesis = audioSynthesis;
        _state = VoiceState.playing;
        notifyListeners();
        return audioSynthesis;
      },
    );
  }

  /// Mark playback as complete
  void onPlaybackComplete() {
    _state = VoiceState.idle;
    notifyListeners();
  }

  /// Assess speaking attempt via audio STT + Unified Content Bank rubric evaluation.
  Future<PronunciationScore?> assessPronunciation({
    required Uint8List audioData,
    required String filename,
    required String targetText,
    String? language,
    String subMode = 'read_aloud',
    String cefrLevel = 'B1',
    String? targetIpa,
    String? contentItemId,
    String? sessionId,
  }) async {
    if (targetText.isEmpty) {
      _errorMessage = 'Target text cannot be empty';
      _state = VoiceState.error;
      notifyListeners();
      return null;
    }

    _state = VoiceState.processing;
    _errorMessage = null;
    notifyListeners();

    final result = await assessPronunciationUseCase(
      AssessPronunciationParams(
        audioData: audioData,
        filename: filename,
        targetText: targetText,
        language: language,
      ),
    );

    return result.fold(
      (failure) {
        _errorMessage = _getFailureMessage(failure);
        _state = VoiceState.error;
        notifyListeners();
        return null;
      },
      (rawScore) async {
        // When remote STT has no phoneme acoustic alignment, route transcript
        // through the honest rubric evaluator rather than displaying naive
        // word-overlap percentages as phonetic pronunciation.
        final enriched = rawScore.acousticPronunciationAvailable
            ? rawScore
            : await _evaluateAndBuildScore(
                userTranscript: rawScore.userTranscript,
                targetText: targetText,
                subMode: subMode,
                cefrLevel: cefrLevel,
                targetIpa: targetIpa,
              );

        _lastPronunciationScore = enriched;
        _state = VoiceState.idle;
        notifyListeners();
        if (contentItemId != null && contentItemId.isNotEmpty) {
          unawaited(
            _contentBank.recordEncounter(
              contentItemId: contentItemId,
              isCorrect: enriched.overallScore >= 65,
              score: enriched.overallScore.toDouble(),
              sessionId: sessionId,
              userAnswer: enriched.userTranscript,
              correctAnswer: targetText,
            ),
          );
        }
        unawaited(_recordSpeakingEvidence(enriched, cefrLevel: cefrLevel));
        return enriched;
      },
    );
  }

  /// Evaluate a recognized Web Speech API transcript honestly using the backend
  /// `/content-bank/speaking/evaluate` rubric (no fake 95/75/35 phonetic scores).
  Future<PronunciationScore?> assessPronunciationFromTranscript({
    required String userTranscript,
    required String targetText,
    String subMode = 'read_aloud',
    String cefrLevel = 'B1',
    String? targetIpa,
    String? contentItemId,
    String? sessionId,
  }) async {
    final cleanTarget = targetText.trim();
    if (cleanTarget.isEmpty) return null;

    _state = VoiceState.processing;
    _errorMessage = null;
    notifyListeners();

    final score = await _evaluateAndBuildScore(
      userTranscript: userTranscript,
      targetText: cleanTarget,
      subMode: subMode,
      cefrLevel: cefrLevel,
      targetIpa: targetIpa,
    );

    _lastPronunciationScore = score;
    _errorMessage = null;
    _state = VoiceState.idle;
    notifyListeners();

    if (contentItemId != null && contentItemId.isNotEmpty) {
      unawaited(
        _contentBank.recordEncounter(
          contentItemId: contentItemId,
          isCorrect: score.overallScore >= 65,
          score: score.overallScore.toDouble(),
          sessionId: sessionId,
          userAnswer: score.userTranscript,
          correctAnswer: cleanTarget,
        ),
      );
    }
    unawaited(_recordSpeakingEvidence(score, cefrLevel: cefrLevel));
    return score;
  }

  Future<PronunciationScore> _evaluateAndBuildScore({
    required String userTranscript,
    required String targetText,
    required String subMode,
    required String cefrLevel,
    String? targetIpa,
  }) async {
    final eval = await _contentBank.evaluateSpeaking(
      promptEn: targetText,
      transcript: userTranscript,
      subMode: subMode,
      cefrLevel: cefrLevel,
      targetIpa: targetIpa,
      hasAcousticAlignment: false,
    );

    final mappedWords = eval.wordComparison.map((entry) {
      final status = entry['status']?.toString() ?? 'used';
      final word = entry['word']?.toString() ?? '';
      final spoken = entry['spoken']?.toString();
      final isMatch = status == 'matched' || status == 'relevant';
      final isPartial = status == 'reordered' || status == 'used';
      final wordScore = isMatch ? 100 : (isPartial ? 70 : 0);
      String? issue;
      if (status == 'missing') {
        issue = 'omission';
      } else if (status == 'substituted') {
        issue = spoken != null && spoken.isNotEmpty
            ? 'STT ghi nhận "$spoken"'
            : 'mispronunciation';
      } else if (status == 'reordered') {
        issue = 'Lệch vị trí trong câu';
      }
      return WordScore(
        word: word,
        score: wordScore,
        issue: issue,
        status: status,
      );
    }).toList();

    final contentRound = eval.contentScore.round().clamp(0, 100);
    final coverageRound = (eval.lexicalCoverage * 100).round().clamp(0, 100);
    final fluencyRound = eval.fluencyScore.round().clamp(0, 100);

    final feedback = eval.wordCount == 0
        ? 'Chưa nhận diện được lời nói — vui lòng nói gần micro và thử lại.'
        : (eval.strengths.isNotEmpty
              ? eval.strengths.first
              : (eval.improvements.isNotEmpty
                    ? eval.improvements.first
                    : eval.honestyDisclaimer));

    return PronunciationScore(
      overallScore: contentRound,
      accuracyScore: coverageRound,
      fluencyScore: fluencyRound,
      completenessScore: coverageRound,
      userTranscript: eval.transcript,
      targetText: targetText,
      wordScores: mappedWords,
      feedback: feedback,
      acousticPronunciationAvailable: eval.acousticPronunciationAvailable,
      assessmentMode: eval.assessmentMode,
      pronunciationScore: eval.pronunciationScore,
      contentScore: eval.contentScore,
      grammarScore: eval.grammarScore,
      vocabularyScore: eval.vocabularyScore,
      clarityScore: eval.clarityScore,
      naturalnessScore: eval.naturalnessScore,
      lexicalCoverage: eval.lexicalCoverage,
      evaluationNotes: eval.evaluationNotes,
      grammarSuggestions: eval.grammarSuggestions,
      alternativeExpressions: eval.alternativeExpressions,
      honestyDisclaimer: eval.honestyDisclaimer,
    );
  }

  Future<void> _recordSpeakingEvidence(
    PronunciationScore score, {
    String cefrLevel = _assessmentLevel,
  }) async {
    if (score.overallScore <= 0) return;
    const passMark = 70;
    final normLevel = normalizeCefrLevel(cefrLevel);

    final results = <ExerciseResultData>[
      ExerciseResultData(
        exerciseType: score.isTranscriptOnly
            ? 'speaking_content'
            : 'pronunciation',
        skill: SkillType.speaking,
        difficultyLevel: normLevel,
        isCorrect: score.overallScore >= passMark,
        score: score.overallScore.toDouble(),
      ),
    ];

    for (final word in score.wordScores) {
      if (word.score >= passMark && !word.hasIssue) continue;
      final conceptId = vocabConceptId(word.word);
      if (conceptId == null) continue;
      results.add(
        ExerciseResultData(
          exerciseType: 'pronunciation_word',
          skill: SkillType.speaking,
          difficultyLevel: normLevel,
          isCorrect: false,
          score: word.score.toDouble(),
          conceptId: conceptId,
        ),
      );
    }

    await skillRecorder.record(results);
  }

  static const String _assessmentLevel = 'B1';

  /// Clear last result
  void clearResults() {
    _lastTranscription = null;
    _lastAudioSynthesis = null;
    _lastPronunciationScore = null;
    _errorMessage = null;
    _state = VoiceState.idle;
    notifyListeners();
  }

  /// Reset state to idle
  void resetState() {
    _state = VoiceState.idle;
    _errorMessage = null;
    notifyListeners();
  }

  String _getFailureMessage(Failure failure) {
    if (failure is ServerFailure) {
      return failure.message;
    } else if (failure is NetworkFailure) {
      return 'Network error. Please check your connection.';
    } else {
      return 'An unexpected error occurred.';
    }
  }
}
