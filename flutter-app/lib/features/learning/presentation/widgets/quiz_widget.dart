import 'package:flutter/material.dart';
import '../../domain/entities/lesson_entity.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/utils/vietnamese_explanation_helper.dart';
import 'package:lexilingo_app/core/widgets/quick_save_selection_area.dart';

/// Quiz Widget for Multiple Choice and True/False exercises
class QuizWidget extends StatefulWidget {
  final Exercise exercise;
  final Function(String) onAnswer;
  final bool isAnswered;
  final String? userAnswer;
  final bool? isCorrect;
  final GameExplanation? explanationDetail;
  final bool isFlaggedForReview;
  final VoidCallback? onToggleReviewFlag;

  const QuizWidget({
    super.key,
    required this.exercise,
    required this.onAnswer,
    this.isAnswered = false,
    this.userAnswer,
    this.isCorrect,
    this.explanationDetail,
    this.isFlaggedForReview = false,
    this.onToggleReviewFlag,
  });

  @override
  State<QuizWidget> createState() => _QuizWidgetState();
}

class _QuizWidgetState extends State<QuizWidget>
    with SingleTickerProviderStateMixin {
  String? _selectedAnswer;
  late AnimationController _animationController;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _selectedAnswer = widget.userAnswer;
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    );
    _animation = CurvedAnimation(
      parent: _animationController,
      curve: Curves.easeInOut,
    );
  }

  @override
  void didUpdateWidget(QuizWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.isAnswered && !oldWidget.isAnswered) {
      _animationController.forward();
    }
    if (widget.exercise != oldWidget.exercise) {
      _selectedAnswer = null;
      _animationController.reset();
    }
  }

  @override
  void dispose() {
    _animationController.dispose();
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
          // Question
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
                    _getQuestionTypeLabel(),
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

          // Options
          ...widget.exercise.options!.map((option) {
            final isSelected = _selectedAnswer == option;
            final isCorrectAnswer = widget.exercise.correctAnswer == option;
            final showResult = widget.isAnswered;

            Color? backgroundColor;
            Color? borderColor;
            IconData? icon;

            if (showResult) {
              if (isCorrectAnswer) {
                backgroundColor = Colors.green.withValues(alpha: 0.1);
                borderColor = AppColors.greenSuccessBright;
                icon = Icons.check_circle;
              } else if (isSelected && !isCorrectAnswer) {
                backgroundColor = Colors.red.withValues(alpha: 0.1);
                borderColor = AppColors.errorBright;
                icon = Icons.cancel;
              }
            } else if (isSelected) {
              backgroundColor = Theme.of(
                context,
              ).primaryColor.withValues(alpha: 0.1);
              borderColor = Theme.of(context).primaryColor;
            }

            return Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: InkWell(
                onTap: widget.isAnswered
                    ? null
                    : () {
                        setState(() => _selectedAnswer = option);
                        widget.onAnswer(option);
                      },
                borderRadius: BorderRadius.circular(12),
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 200),
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: backgroundColor ?? Colors.grey[50],
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(
                      color: borderColor ?? Colors.grey[300]!,
                      width: 2,
                    ),
                  ),
                  child: Row(
                    children: [
                      Expanded(
                        child: Text(
                          option,
                          style: TextStyle(
                            fontSize: 16,
                            fontWeight: isSelected
                                ? FontWeight.w600
                                : FontWeight.normal,
                          ),
                        ),
                      ),
                      if (showResult && icon != null)
                        Icon(
                          icon,
                          color: isCorrectAnswer
                              ? AppColors.greenSuccessBright
                              : AppColors.errorBright,
                        ),
                    ],
                  ),
                ),
              ),
            );
          }),

          // Explanation & Correct Answer (always shown after answering)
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
                      userAnswer: widget.userAnswer ?? _selectedAnswer ?? '',
                      isCorrect: isCorrect,
                      rawExplanation: widget.exercise.explanation ?? '',
                      options: widget.exercise.options ?? const <String>[],
                      cefrLevel:
                          widget.exercise.metadata?['cefr_level']?.toString() ??
                          'B1',
                    );

                return FadeTransition(
                  opacity: _animation,
                  child: QuickSaveSelectionArea(
                    sourceType: 'course_lesson',
                    sourceReference: widget.exercise.id,
                    contextSentence: explanationText,
                    child: GameAnswerExplanationCard(
                      isCorrect: isCorrect,
                      selectedAnswer:
                          widget.userAnswer ?? _selectedAnswer ?? '',
                      correctAnswer: widget.exercise.correctAnswer,
                      explanation: structuredExplanation,
                      fallbackRule: explanationText,
                      fallbackExample: completeSentence ?? '',
                      questionPrompt: widget.exercise.question,
                      isFlaggedForReview: widget.isFlaggedForReview,
                      onToggleReviewFlag: widget.onToggleReviewFlag,
                    ),
                  ),
                );
              },
            ),
          ],
        ],
      ),
    );
  }

  String _getQuestionTypeLabel() {
    switch (widget.exercise.type) {
      case ExerciseType.multipleChoice:
        return 'TRẮC NGHIỆM';
      case ExerciseType.trueFalse:
        return 'ĐÚNG / SAI';
      default:
        return 'CÂU HỎI';
    }
  }
}
