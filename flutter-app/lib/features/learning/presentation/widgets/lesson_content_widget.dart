import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import '../../domain/entities/lesson_entity.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/utils/vietnamese_explanation_helper.dart';
import 'package:lexilingo_app/core/widgets/quick_save_selection_area.dart';

/// Lesson Content Widget for Fill in Blank and Translation exercises
class LessonContentWidget extends StatefulWidget {
  final Exercise exercise;
  final Function(String) onSubmit;
  final bool isAnswered;
  final bool? isCorrect;
  final String? userAnswer;
  final GameExplanation? explanationDetail;
  final bool isFlaggedForReview;
  final VoidCallback? onToggleReviewFlag;

  const LessonContentWidget({
    super.key,
    required this.exercise,
    required this.onSubmit,
    this.isAnswered = false,
    this.isCorrect,
    this.userAnswer,
    this.explanationDetail,
    this.isFlaggedForReview = false,
    this.onToggleReviewFlag,
  });

  @override
  State<LessonContentWidget> createState() => _LessonContentWidgetState();
}

class _LessonContentWidgetState extends State<LessonContentWidget> {
  final TextEditingController _controller = TextEditingController();
  final FocusNode _focusNode = FocusNode();

  @override
  void didUpdateWidget(LessonContentWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.exercise != oldWidget.exercise) {
      _controller.clear();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    _focusNode.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final accentColor = AppColorRoles.primary(isDark);
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Question Card
          Card(
            elevation: 2,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
            ),
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _getExerciseTypeLabel(),
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey[600],
                      fontWeight: FontWeight.w600,
                      letterSpacing: 1,
                    ),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(
                        child: QuickSaveSelectionArea(
                          sourceType: 'course_lesson',
                          sourceReference: widget.exercise.id,
                          contextSentence: widget.exercise.question,
                          child: Text(
                            widget.exercise.question,
                            style: const TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.w600,
                              height: 1.4,
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      // TTS Speak Button for question
                      SpeakIconButton(
                        text: widget.exercise.question,
                        size: 24,
                        color: Theme.of(context).primaryColor,
                      ),
                    ],
                  ),

                  // Show hint if available
                  if (widget.exercise.hint != null) ...[
                    const SizedBox(height: 16),
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: accentColor.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Icon(
                            Icons.lightbulb_outline,
                            size: 20,
                            color: accentColor,
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: QuickSaveSelectionArea(
                              sourceType: 'course_lesson',
                              sourceReference: widget.exercise.id,
                              contextSentence: widget.exercise.hint!,
                              child: Text(
                                widget.exercise.hint!,
                                style: TextStyle(
                                  fontSize: 14,
                                  color: accentColor,
                                  height: 1.4,
                                ),
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),

          const SizedBox(height: 24),

          // Answer Input Field
          TextField(
            controller: _controller,
            focusNode: _focusNode,
            enabled: !widget.isAnswered,
            maxLines: widget.exercise.type == ExerciseType.translate ? 3 : 1,
            decoration: InputDecoration(
              hintText: widget.exercise.type == ExerciseType.translate
                  ? 'Type your translation here...'
                  : 'Fill in the blank...',
              filled: true,
              fillColor: widget.isAnswered
                  ? (widget.isCorrect!
                            ? AppColors.greenSuccessBright
                            : AppColors.errorBright)
                        .withValues(alpha: 0.1)
                  : Colors.grey[50],
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: BorderSide(color: Colors.grey[300]!, width: 2),
              ),
              enabledBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: BorderSide(color: Colors.grey[300]!, width: 2),
              ),
              focusedBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: BorderSide(
                  color: Theme.of(context).primaryColor,
                  width: 2,
                ),
              ),
              disabledBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: BorderSide(
                  color: widget.isAnswered
                      ? (widget.isCorrect!
                            ? AppColors.greenSuccessBright
                            : AppColors.errorBright)
                      : Colors.grey[300]!,
                  width: 2,
                ),
              ),
              suffixIcon: widget.isAnswered
                  ? Icon(
                      widget.isCorrect! ? Icons.check_circle : Icons.cancel,
                      color: widget.isCorrect!
                          ? AppColors.greenSuccessBright
                          : AppColors.errorBright,
                    )
                  : null,
            ),
            style: const TextStyle(fontSize: 16),
            textCapitalization: TextCapitalization.sentences,
            onSubmitted: (value) {
              if (!widget.isAnswered && value.trim().isNotEmpty) {
                widget.onSubmit(value.trim());
              }
            },
          ),

          const SizedBox(height: 16),

          // Submit Button
          if (!widget.isAnswered)
            ElevatedButton(
              onPressed: () {
                final answer = _controller.text.trim();
                if (answer.isNotEmpty) {
                  widget.onSubmit(answer);
                  _focusNode.unfocus();
                }
              },
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
              child: Text(
                'learning.checkAnswer'.tr(),
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),

          // Result and Explanation
          if (widget.isAnswered) ...[
            const SizedBox(height: 24),
            Builder(
              builder: (context) {
                final isCorrect = widget.isCorrect ?? false;
                final completeSentence =
                    VietnameseExplanationHelper.buildCompleteSentence(
                  widget.exercise.question,
                  widget.exercise.correctAnswer,
                );
                final explanationText =
                    VietnameseExplanationHelper.formatVietnameseExplanation(
                  correctAnswer: widget.exercise.correctAnswer,
                  rawExplanation: widget.exercise.explanation,
                  completeSentence: completeSentence,
                );

                final structuredExplanation =
                    widget.explanationDetail ??
                    buildStructuredExerciseExplanation(
                      question: widget.exercise.question,
                      correctAnswer: widget.exercise.correctAnswer,
                      userAnswer: widget.userAnswer ?? _controller.text.trim(),
                      isCorrect: isCorrect,
                      rawExplanation: widget.exercise.explanation ?? '',
                      options: widget.exercise.options ?? const <String>[],
                      cefrLevel:
                          widget.exercise.metadata?['cefr_level']?.toString() ??
                          'B1',
                    );

                return QuickSaveSelectionArea(
                  sourceType: 'course_lesson',
                  sourceReference: widget.exercise.id,
                  contextSentence: explanationText,
                  child: GameAnswerExplanationCard(
                    isCorrect: isCorrect,
                    selectedAnswer: widget.userAnswer ?? _controller.text.trim(),
                    correctAnswer: widget.exercise.correctAnswer,
                    explanation: structuredExplanation,
                    fallbackRule: explanationText,
                    fallbackExample: completeSentence ?? '',
                    questionPrompt: widget.exercise.question,
                    isFlaggedForReview: widget.isFlaggedForReview,
                    onToggleReviewFlag: widget.onToggleReviewFlag,
                  ),
                );
              },
            ),
          ],
        ],
      ),
    );
  }

  String _getExerciseTypeLabel() {
    switch (widget.exercise.type) {
      case ExerciseType.fillInBlank:
        return 'ĐIỀN VÀO CHỖ TRỐNG';
      case ExerciseType.translate:
        return 'DỊCH CÂU';
      default:
        return 'BÀI TẬP';
    }
  }
}
