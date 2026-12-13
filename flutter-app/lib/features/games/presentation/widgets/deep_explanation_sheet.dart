import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/utils/vietnamese_explanation_helper.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';

/// Responsive modal sheet (mobile) or centered dialog (tablet/desktop)
/// displaying all 12 pedagogical Deep Explanation sections with `UniverseTokens`.
class DeepExplanationSheet extends StatelessWidget {
  final bool isCorrect;
  final String selectedAnswer;
  final String correctAnswer;
  final String completeSentence;
  final GameExplanation explanation;
  final String fallbackRule;
  final String fallbackExample;
  final bool isSavedToNotebook;
  final bool isFlaggedForReview;
  final VoidCallback? onSaveToNotebook;
  final VoidCallback? onToggleReviewFlag;

  const DeepExplanationSheet({
    super.key,
    required this.isCorrect,
    required this.selectedAnswer,
    required this.correctAnswer,
    required this.completeSentence,
    required this.explanation,
    this.fallbackRule = '',
    this.fallbackExample = '',
    this.isSavedToNotebook = false,
    this.isFlaggedForReview = false,
    this.onSaveToNotebook,
    this.onToggleReviewFlag,
  });

  static Future<void> show(
    BuildContext context, {
    required bool isCorrect,
    required String selectedAnswer,
    required String correctAnswer,
    required String completeSentence,
    required GameExplanation explanation,
    String fallbackRule = '',
    String fallbackExample = '',
    bool isSavedToNotebook = false,
    bool isFlaggedForReview = false,
    VoidCallback? onSaveToNotebook,
    VoidCallback? onToggleReviewFlag,
  }) {
    final width = MediaQuery.sizeOf(context).width;
    final sheet = DeepExplanationSheet(
      isCorrect: isCorrect,
      selectedAnswer: selectedAnswer,
      correctAnswer: correctAnswer,
      completeSentence: completeSentence,
      explanation: explanation,
      fallbackRule: fallbackRule,
      fallbackExample: fallbackExample,
      isSavedToNotebook: isSavedToNotebook,
      isFlaggedForReview: isFlaggedForReview,
      onSaveToNotebook: onSaveToNotebook,
      onToggleReviewFlag: onToggleReviewFlag,
    );

    if (width >= 680) {
      return showDialog<void>(
        context: context,
        builder: (ctx) => Dialog(
          backgroundColor: ctx.universe.surface,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(24),
            side: BorderSide(color: ctx.universe.borderSubtle),
          ),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 620, maxHeight: 720),
            child: sheet,
          ),
        ),
      );
    }

    return showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: context.universe.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (ctx) => DraggableScrollableSheet(
        initialChildSize: 0.85,
        minChildSize: 0.5,
        maxChildSize: 0.95,
        expand: false,
        builder: (_, scrollController) => SingleChildScrollView(
          controller: scrollController,
          child: sheet,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    final effectiveCorrect = explanation.correctAnswer.isNotEmpty
        ? explanation.correctAnswer
        : correctAnswer;
    final effectiveSentence = explanation.completeSentence.isNotEmpty
        ? explanation.completeSentence
        : completeSentence;
    final effectiveRule = explanation.grammarRule.isNotEmpty
        ? explanation.grammarRule
        : (explanation.whyCorrect.isEmpty
              ? (explanation.rule.isNotEmpty ? explanation.rule : fallbackRule)
              : '');
    final formattedRule = effectiveRule.isNotEmpty
        ? VietnameseExplanationHelper.formatVietnameseExplanation(
            correctAnswer: effectiveCorrect,
            rawExplanation: effectiveRule,
            completeSentence: effectiveSentence,
          )
        : '';
    final effectiveMeaning = explanation.effectiveVietnameseMeaning;
    final optionEntries = explanation.effectiveOptionAnalysis.entries.toList();
    final extraExamples = explanation.effectiveBilingualExamples.isNotEmpty
        ? explanation.effectiveBilingualExamples
        : (explanation.example.isNotEmpty
              ? [GameExampleItem(en: explanation.example)]
              : (fallbackExample.isNotEmpty
                    ? [GameExampleItem(en: fallbackExample)]
                    : const <GameExampleItem>[]));

    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      isVi ? 'Giải thích chi tiết' : 'Deep Explanation',
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                  _SourceProvenanceBadge(sourceType: explanation.sourceType),
                  const SizedBox(width: 6),
                  IconButton(
                    onPressed: () => Navigator.of(context).pop(),
                    icon: Icon(Icons.close_rounded, color: u.textSecondary),
                    tooltip: isVi ? 'Đóng' : 'Close',
                  ),
                ],
              ),
              const SizedBox(height: 12),

              // 1. Correct Answer & Completed Sentence & Vietnamese Translation
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: u.tealContainer,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: u.teal.withValues(alpha: 0.35)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${isVi ? 'Đáp án đúng' : 'Correct answer'}: $effectiveCorrect',
                      style: TextStyle(
                        color: u.tealText,
                        fontWeight: FontWeight.w800,
                        fontSize: 15,
                      ),
                    ),
                    if (effectiveSentence.isNotEmpty) ...[
                      const SizedBox(height: 6),
                      Text(
                        effectiveSentence,
                        style: TextStyle(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w600,
                          height: 1.4,
                        ),
                      ),
                    ],
                    if (effectiveMeaning.isNotEmpty) ...[
                      const SizedBox(height: 4),
                      Text(
                        '${isVi ? 'Nghĩa tiếng Việt' : 'Meaning'}: $effectiveMeaning',
                        style: TextStyle(
                          color: u.textSecondary,
                          fontStyle: FontStyle.italic,
                          height: 1.35,
                        ),
                      ),
                    ],
                    if (explanation.ipa.isNotEmpty ||
                        explanation.partOfSpeech.isNotEmpty ||
                        explanation.cefrLevel.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Wrap(
                        spacing: 6,
                        runSpacing: 6,
                        children: [
                          if (explanation.ipa.isNotEmpty)
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 9,
                                vertical: 3,
                              ),
                              decoration: BoxDecoration(
                                color: u.surfaceAlt,
                                borderRadius: BorderRadius.circular(999),
                                border: Border.all(color: u.borderSubtle),
                              ),
                              child: Text(
                                explanation.ipa,
                                style: TextStyle(
                                  color: u.textPrimary,
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                  fontFamilyFallback: const [
                                    'Noto Sans',
                                    'Segoe UI',
                                    'Roboto',
                                    'Arial',
                                    'sans-serif',
                                  ],
                                ),
                              ),
                            ),
                          if (explanation.partOfSpeech.isNotEmpty)
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 9,
                                vertical: 3,
                              ),
                              decoration: BoxDecoration(
                                color: u.violetContainer,
                                borderRadius: BorderRadius.circular(999),
                              ),
                              child: Text(
                                explanation.partOfSpeech,
                                style: TextStyle(
                                  color: u.violetText,
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          if (explanation.cefrLevel.isNotEmpty)
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 9,
                                vertical: 3,
                              ),
                              decoration: BoxDecoration(
                                color: u.tealContainer,
                                borderRadius: BorderRadius.circular(999),
                              ),
                              child: Text(
                                'CEFR ${explanation.cefrLevel.toUpperCase()}',
                                style: TextStyle(
                                  color: u.tealText,
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                        ],
                      ),
                    ],
                    if (explanation.acceptedAnswers.length > 1) ...[
                      const SizedBox(height: 6),
                      Text(
                        '${isVi ? 'Đáp án hợp lệ khác' : 'Also accepted'}: ${explanation.acceptedAnswers.join(', ')}',
                        style: TextStyle(color: u.textSecondary, fontSize: 12.5),
                      ),
                    ],
                  ],
                ),
              ),

              if (formattedRule.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.menu_book_rounded,
                  accent: u.teal,
                  title: isVi ? 'Quy tắc trọng tâm' : 'Core Rule',
                  body: formattedRule,
                ),
              ],

              if (explanation.stepByStep.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetListSection(
                  icon: Icons.format_list_numbered_rounded,
                  accent: u.violet,
                  title: isVi ? 'Từng bước suy luận' : 'Step-by-step Reasoning',
                  items: explanation.stepByStep,
                  numbered: true,
                ),
              ],

              if (explanation.whyCorrect.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.verified_rounded,
                  accent: u.teal,
                  title: isVi ? 'Vì sao đáp án này đúng' : 'Why This Is Correct',
                  body: explanation.whyCorrect,
                ),
              ],

              if (optionEntries.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetHeader(
                  icon: Icons.compare_arrows_rounded,
                  accent: u.amber,
                  title: isVi ? 'Phân tích từng lựa chọn' : 'Option Analysis',
                ),
                const SizedBox(height: 8),
                for (final entry in optionEntries)
                  Container(
                    width: double.infinity,
                    margin: const EdgeInsets.only(bottom: 8),
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: entry.key.trim().toLowerCase() ==
                              effectiveCorrect.trim().toLowerCase()
                          ? u.tealContainer
                          : u.surfaceAlt,
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(
                        color: entry.key.trim().toLowerCase() ==
                                effectiveCorrect.trim().toLowerCase()
                            ? u.teal.withValues(alpha: 0.45)
                            : u.borderSubtle,
                      ),
                    ),
                    child: Text.rich(
                      TextSpan(
                        children: [
                          TextSpan(
                            text: '${entry.key}: ',
                            style: TextStyle(
                              fontWeight: FontWeight.w700,
                              color: u.textPrimary,
                            ),
                          ),
                          TextSpan(
                            text: entry.value,
                            style: TextStyle(color: u.textSecondary),
                          ),
                        ],
                      ),
                      style: const TextStyle(height: 1.4, fontSize: 13.5),
                    ),
                  ),
              ],

              if (extraExamples.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetHeader(
                  icon: Icons.lightbulb_outline_rounded,
                  accent: u.amber,
                  title: isVi ? 'Ví dụ mở rộng (EN / VI)' : 'Additional Examples',
                ),
                const SizedBox(height: 8),
                for (final ex in extraExamples)
                  Container(
                    width: double.infinity,
                    margin: const EdgeInsets.only(bottom: 8),
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: u.amberContainer.withValues(alpha: 0.55),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: u.amber.withValues(alpha: 0.3)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          ex.en,
                          style: TextStyle(
                            color: u.textPrimary,
                            fontWeight: FontWeight.w600,
                            height: 1.35,
                          ),
                        ),
                        if (ex.vi.isNotEmpty) ...[
                          const SizedBox(height: 3),
                          Text(
                            ex.vi,
                            style: TextStyle(
                              color: u.textSecondary,
                              fontSize: 13,
                              height: 1.35,
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
              ],

              if (explanation.usageContext.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.forum_outlined,
                  accent: u.teal,
                  title: isVi ? 'Ngữ cảnh sử dụng' : 'Usage Context',
                  body: explanation.usageContext,
                ),
              ],

              if (explanation.alternatives.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetHeader(
                  icon: Icons.swap_horiz_rounded,
                  accent: u.violet,
                  title: isVi
                      ? 'Cách diễn đạt thay thế'
                      : 'Alternative Expressions',
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final alt in explanation.alternatives)
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 6,
                        ),
                        decoration: BoxDecoration(
                          color: u.tealContainer,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Text(
                          alt,
                          style: TextStyle(
                            color: u.tealText,
                            fontWeight: FontWeight.w600,
                            fontSize: 12.5,
                          ),
                        ),
                      ),
                  ],
                ),
              ],

              if (explanation.commonMistakes.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetListSection(
                  icon: Icons.warning_amber_rounded,
                  accent: u.coral,
                  title: isVi ? 'Lỗi thường gặp cần tránh' : 'Common Mistakes',
                  items: explanation.commonMistakes,
                ),
              ],

              if (explanation.relatedPatterns.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetHeader(
                  icon: Icons.hub_outlined,
                  accent: u.violet,
                  title: isVi
                      ? 'Từ vựng & Mẫu câu liên quan'
                      : 'Related Vocabulary & Patterns',
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final pattern in explanation.relatedPatterns)
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 6,
                        ),
                        decoration: BoxDecoration(
                          color: u.violetContainer,
                          borderRadius: BorderRadius.circular(999),
                          border: Border.all(
                            color: u.violet.withValues(alpha: 0.3),
                          ),
                        ),
                        child: Text(
                          pattern,
                          style: TextStyle(
                            color: u.violetText,
                            fontWeight: FontWeight.w600,
                            fontSize: 12.5,
                          ),
                        ),
                      ),
                  ],
                ),
              ],

              if (explanation.memoryTip.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.tips_and_updates_outlined,
                  accent: u.amber,
                  title: isVi ? 'Mẹo ghi nhớ' : 'Memory Tip',
                  body: explanation.memoryTip,
                ),
              ],

              if (explanation.cefrNote.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.stairs_rounded,
                  accent: u.teal,
                  title: isVi ? 'Ghi chú CEFR' : 'CEFR Note',
                  body: explanation.cefrNote,
                ),
              ],

              if (explanation.reviewRecommendation.isNotEmpty) ...[
                const SizedBox(height: 14),
                _SheetSection(
                  icon: Icons.auto_awesome_rounded,
                  accent: u.violet,
                  title: isVi ? 'Gợi ý ôn tập' : 'Review Recommendation',
                  body: explanation.reviewRecommendation,
                ),
              ],

              const SizedBox(height: 18),
              Wrap(
                spacing: 10,
                runSpacing: 10,
                children: [
                  if (onSaveToNotebook != null)
                    OutlinedButton.icon(
                      onPressed: isSavedToNotebook ? null : onSaveToNotebook,
                      icon: Icon(
                        isSavedToNotebook
                            ? Icons.bookmark_added_rounded
                            : Icons.bookmark_add_outlined,
                        size: 18,
                      ),
                      label: Text(
                        isSavedToNotebook
                            ? (isVi ? 'Đã lưu sổ tay' : 'Saved')
                            : (isVi ? 'Lưu vào sổ tay' : 'Save to notebook'),
                      ),
                    ),
                  if (onToggleReviewFlag != null)
                    OutlinedButton.icon(
                      onPressed: onToggleReviewFlag,
                      icon: Icon(
                        isFlaggedForReview
                            ? Icons.replay_circle_filled_rounded
                            : Icons.replay_rounded,
                        size: 18,
                      ),
                      label: Text(
                        isFlaggedForReview
                            ? (isVi ? 'Đã đánh dấu ôn' : 'Flagged for review')
                            : (isVi ? 'Ôn lại câu này' : 'Review this item'),
                      ),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SourceProvenanceBadge extends StatelessWidget {
  final String sourceType;
  const _SourceProvenanceBadge({required this.sourceType});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    final isAi = sourceType == 'ai_generated';
    final bg = isAi ? u.amberContainer : u.tealContainer;
    final fg = isAi ? u.amberText : u.tealText;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: fg.withValues(alpha: 0.3)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            isAi ? Icons.auto_awesome_rounded : Icons.verified_outlined,
            size: 13,
            color: fg,
          ),
          const SizedBox(width: 4),
          Text(
            VietnameseExplanationHelper.sourceBadgeLabel(
              sourceType,
              isVi: isVi,
            ),
            style: TextStyle(
              color: fg,
              fontSize: 11,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _SheetHeader extends StatelessWidget {
  final IconData icon;
  final Color accent;
  final String title;

  const _SheetHeader({
    required this.icon,
    required this.accent,
    required this.title,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Row(
      children: [
        Icon(icon, size: 18, color: accent),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            title,
            style: TextStyle(
              color: u.textPrimary,
              fontWeight: FontWeight.w800,
              fontSize: 14.5,
            ),
          ),
        ),
      ],
    );
  }
}

class _SheetSection extends StatelessWidget {
  final IconData icon;
  final Color accent;
  final String title;
  final String body;

  const _SheetSection({
    required this.icon,
    required this.accent,
    required this.title,
    required this.body,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SheetHeader(icon: icon, accent: accent, title: title),
        const SizedBox(height: 6),
        Text(
          body,
          style: TextStyle(color: u.textSecondary, height: 1.45, fontSize: 13.5),
        ),
      ],
    );
  }
}

class _SheetListSection extends StatelessWidget {
  final IconData icon;
  final Color accent;
  final String title;
  final List<String> items;
  final bool numbered;

  const _SheetListSection({
    required this.icon,
    required this.accent,
    required this.title,
    required this.items,
    this.numbered = false,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SheetHeader(icon: icon, accent: accent, title: title),
        const SizedBox(height: 6),
        for (var i = 0; i < items.length; i++)
          Padding(
            padding: const EdgeInsets.only(bottom: 5),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  numbered ? '${i + 1}. ' : '• ',
                  style: TextStyle(
                    color: accent,
                    fontWeight: FontWeight.w800,
                    fontSize: 13.5,
                  ),
                ),
                Expanded(
                  child: Text(
                    items[i],
                    style: TextStyle(
                      color: u.textSecondary,
                      height: 1.4,
                      fontSize: 13.5,
                    ),
                  ),
                ),
              ],
            ),
          ),
      ],
    );
  }
}
