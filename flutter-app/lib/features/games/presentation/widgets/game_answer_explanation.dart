import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/utils/vietnamese_explanation_helper.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/deep_explanation_sheet.dart';

class GameAnswerExplanationCard extends StatefulWidget {
  final bool isCorrect;
  final String selectedAnswer;
  final String correctAnswer;
  final GameExplanation explanation;
  final String fallbackRule;
  final String fallbackExample;
  final String questionPrompt;
  final bool isSavedToNotebook;
  final bool isFlaggedForReview;
  final bool alsoSavesVocabulary;
  final VoidCallback? onSaveToNotebook;
  final VoidCallback? onToggleReviewFlag;

  const GameAnswerExplanationCard({
    super.key,
    required this.isCorrect,
    required this.selectedAnswer,
    required this.correctAnswer,
    required this.explanation,
    this.fallbackRule = '',
    this.fallbackExample = '',
    this.questionPrompt = '',
    this.isSavedToNotebook = false,
    this.isFlaggedForReview = false,
    this.alsoSavesVocabulary = false,
    this.onSaveToNotebook,
    this.onToggleReviewFlag,
  });

  @override
  State<GameAnswerExplanationCard> createState() =>
      _GameAnswerExplanationCardState();
}

class _GameAnswerExplanationCardState extends State<GameAnswerExplanationCard> {
  bool _showDeepExplanation = false;
  bool _showMoreExamples = false;
  bool _localSaved = false;
  bool _localFlagged = false;

  @override
  void didUpdateWidget(covariant GameAnswerExplanationCard oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.correctAnswer != widget.correctAnswer ||
        oldWidget.questionPrompt != widget.questionPrompt ||
        oldWidget.selectedAnswer != widget.selectedAnswer) {
      _showDeepExplanation = false;
      _showMoreExamples = false;
      _localSaved = false;
      _localFlagged = false;
    }
  }

  String _trSafe(String key, {required String en, required String vi}) {
    final translated = key.tr();
    if (translated != key) return translated;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    return isVi ? vi : en;
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    final colors = Theme.of(context).colorScheme;
    final accent = widget.isCorrect ? u.teal : u.coral;
    final accentText = widget.isCorrect ? u.tealText : u.coralText;
    final bgColor = widget.isCorrect
        ? u.tealContainer.withValues(alpha: 0.65)
        : u.coralContainer.withValues(alpha: 0.65);

    final effectiveCorrect = widget.explanation.correctAnswer.isNotEmpty
        ? widget.explanation.correctAnswer
        : widget.correctAnswer;
    final completedSentence = widget.explanation.completeSentence.isNotEmpty
        ? widget.explanation.completeSentence
        : (VietnameseExplanationHelper.buildCompleteSentence(
                widget.questionPrompt,
                effectiveCorrect,
              ) ??
              (widget.explanation.example.isNotEmpty
                  ? widget.explanation.example
                  : widget.fallbackExample));

    final effectiveMeaning = widget.explanation.effectiveVietnameseMeaning;
    final summary = widget.explanation.summary.isNotEmpty
        ? widget.explanation.summary
        : VietnameseExplanationHelper.buildConciseSummary(
            correctAnswer: effectiveCorrect,
            completeSentence: completedSentence,
            vietnameseTranslation: effectiveMeaning,
            isCorrect: widget.isCorrect,
          );

    final rawRule = widget.explanation.grammarRule.isNotEmpty
        ? widget.explanation.grammarRule
        : (widget.explanation.whyCorrect.isEmpty
              ? (widget.explanation.rule.isNotEmpty
                    ? widget.explanation.rule
                    : widget.fallbackRule)
              : '');
    final rule = rawRule.isNotEmpty
        ? VietnameseExplanationHelper.formatVietnameseExplanation(
            correctAnswer: effectiveCorrect,
            rawExplanation: rawRule,
            completeSentence: completedSentence,
          )
        : '';

    final extraExamples = widget.explanation.effectiveBilingualExamples.isNotEmpty
        ? widget.explanation.effectiveBilingualExamples
        : (widget.explanation.example.isNotEmpty
              ? [GameExampleItem(en: widget.explanation.example)]
              : (widget.fallbackExample.isNotEmpty
                    ? [GameExampleItem(en: widget.fallbackExample)]
                    : const <GameExampleItem>[]));

    final optionAnalysis = widget.explanation.effectiveOptionAnalysis;
    final saved = widget.isSavedToNotebook || _localSaved;
    final flagged = widget.isFlaggedForReview || _localFlagged;
    final isAi = widget.explanation.isAiGenerated;

    return Semantics(
      liveRegion: true,
      label: _trSafe(
        widget.isCorrect ? 'games.answerCorrect' : 'games.answerIncorrect',
        en: widget.isCorrect ? 'Correct!' : 'Incorrect',
        vi: widget.isCorrect ? 'Chính xác!' : 'Chưa chính xác',
      ),
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: bgColor,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: accent.withValues(alpha: 0.55), width: 1.4),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header + Provenance badge
            Row(
              children: [
                Icon(
                  widget.isCorrect
                      ? Icons.check_circle_rounded
                      : Icons.cancel_rounded,
                  color: accentText,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    _trSafe(
                      widget.isCorrect
                          ? 'games.answerCorrect'
                          : 'games.answerIncorrect',
                      en: widget.isCorrect ? 'Correct!' : 'Incorrect',
                      vi: widget.isCorrect ? 'Chính xác!' : 'Chưa chính xác',
                    ),
                    style: TextStyle(
                      color: accentText,
                      fontWeight: FontWeight.w800,
                      fontSize: 15.5,
                    ),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 8,
                    vertical: 3,
                  ),
                  decoration: BoxDecoration(
                    color: isAi ? u.amberContainer : u.surface,
                    borderRadius: BorderRadius.circular(999),
                    border: Border.all(
                      color: (isAi ? u.amber : u.teal).withValues(alpha: 0.35),
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        isAi
                            ? Icons.auto_awesome_rounded
                            : Icons.verified_outlined,
                        size: 12,
                        color: isAi ? u.amberText : u.tealText,
                      ),
                      const SizedBox(width: 4),
                      Text(
                        VietnameseExplanationHelper.sourceBadgeLabel(
                          widget.explanation.sourceType,
                          isVi: isVi,
                        ),
                        style: TextStyle(
                          fontSize: 10.5,
                          fontWeight: FontWeight.w700,
                          color: isAi ? u.amberText : u.tealText,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),

            // Concise Vietnamese summary
            Text(
              summary,
              style: TextStyle(color: u.textPrimary, height: 1.45, fontSize: 14),
            ),

            if (widget.selectedAnswer.isNotEmpty && !widget.isCorrect) ...[
              const SizedBox(height: 8),
              Text(
                '${_trSafe('games.yourAnswer', en: 'Your answer', vi: 'Đáp án của bạn')}: ${widget.selectedAnswer}',
                style: TextStyle(color: colors.onSurfaceVariant, fontSize: 13.5),
              ),
            ],
            if (effectiveCorrect.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(
                '${_trSafe('games.correctAnswer', en: 'Correct answer', vi: 'Đáp án đúng')}: $effectiveCorrect',
                style: TextStyle(
                  color: u.textPrimary,
                  fontWeight: FontWeight.w700,
                  fontSize: 14,
                ),
              ),
            ],
            if (widget.explanation.ipa.isNotEmpty ||
                widget.explanation.partOfSpeech.isNotEmpty ||
                widget.explanation.cefrLevel.isNotEmpty) ...[
              const SizedBox(height: 6),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [
                  if (widget.explanation.ipa.isNotEmpty)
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
                        widget.explanation.ipa,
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
                  if (widget.explanation.partOfSpeech.isNotEmpty)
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
                        widget.explanation.partOfSpeech,
                        style: TextStyle(
                          color: u.violetText,
                          fontSize: 11.5,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                  if (widget.explanation.cefrLevel.isNotEmpty)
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
                        'CEFR ${widget.explanation.cefrLevel.toUpperCase()}',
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
            if (completedSentence.isNotEmpty &&
                completedSentence != effectiveCorrect) ...[
              const SizedBox(height: 6),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 8,
                ),
                decoration: BoxDecoration(
                  color: u.surface.withValues(alpha: 0.85),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: u.borderSubtle),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      completedSentence,
                      style: TextStyle(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w600,
                        height: 1.35,
                      ),
                    ),
                    if (effectiveMeaning.isNotEmpty) ...[
                      const SizedBox(height: 3),
                      Text(
                        effectiveMeaning,
                        style: TextStyle(
                          color: u.textSecondary,
                          fontSize: 12.5,
                          fontStyle: FontStyle.italic,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ],

            const SizedBox(height: 12),

            // Action triggers: Giải thích kỹ hơn, Xem thêm ví dụ, Lưu vào sổ tay, Ôn lại câu này
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                _ActionPillButton(
                  icon: _showDeepExplanation
                      ? Icons.expand_less_rounded
                      : Icons.psychology_outlined,
                  label: _trSafe(
                    'games.deepExplainButton',
                    en: 'Explain deeper',
                    vi: 'Giải thích kỹ hơn',
                  ),
                  active: _showDeepExplanation,
                  accent: u.violet,
                  accentText: u.violetText,
                  container: u.violetContainer,
                  onTap: () => setState(
                    () => _showDeepExplanation = !_showDeepExplanation,
                  ),
                ),
                if (extraExamples.isNotEmpty)
                  _ActionPillButton(
                    icon: _showMoreExamples
                        ? Icons.lightbulb_rounded
                        : Icons.lightbulb_outline_rounded,
                    label: _trSafe(
                      'games.moreExamplesButton',
                      en: 'More examples',
                      vi: 'Xem thêm ví dụ',
                    ),
                    active: _showMoreExamples,
                    accent: u.amber,
                    accentText: u.amberText,
                    container: u.amberContainer,
                    onTap: () =>
                        setState(() => _showMoreExamples = !_showMoreExamples),
                  ),
                _ActionPillButton(
                  icon: saved
                      ? Icons.bookmark_added_rounded
                      : Icons.bookmark_add_outlined,
                  label: saved
                      ? _trSafe(
                          'games.savedToNotebook',
                          en: 'Saved',
                          vi: 'Đã lưu sổ tay',
                        )
                      : _trSafe(
                          'games.saveToNotebook',
                          en: 'Save to notebook',
                          vi: 'Lưu vào sổ tay',
                        ),
                  active: saved,
                  accent: u.teal,
                  accentText: u.tealText,
                  container: u.tealContainer,
                  onTap: saved
                      ? null
                      : () {
                          setState(() => _localSaved = true);
                          widget.onSaveToNotebook?.call();
                          final messenger = ScaffoldMessenger.maybeOf(context);
                          if (messenger != null) {
                            messenger.hideCurrentSnackBar();
                            messenger.showSnackBar(
                              SnackBar(
                                content: Text(
                                  widget.alsoSavesVocabulary
                                      ? (isVi
                                            ? 'Đã lưu vào Sổ lỗi sai & Từ vựng đã lưu'
                                            : 'Saved to Mistake Notebook & Saved Vocabulary')
                                      : (isVi
                                            ? 'Đã lưu vào Sổ lỗi sai'
                                            : 'Saved to Mistake Notebook'),
                                ),
                                duration: const Duration(seconds: 2),
                              ),
                            );
                          }
                        },
                ),
                _ActionPillButton(
                  icon: flagged
                      ? Icons.replay_circle_filled_rounded
                      : Icons.replay_rounded,
                  label: flagged
                      ? _trSafe(
                          'games.flaggedForReview',
                          en: 'Marked for review',
                          vi: 'Đã đánh dấu ôn',
                        )
                      : _trSafe(
                          'games.reviewThisItem',
                          en: 'Review this item',
                          vi: 'Ôn lại câu này',
                        ),
                  active: flagged,
                  accent: u.coral,
                  accentText: u.coralText,
                  container: u.coralContainer,
                  onTap: () {
                    setState(() => _localFlagged = !flagged);
                    widget.onToggleReviewFlag?.call();
                  },
                ),
              ],
            ),

            // Expandable Examples panel
            if (_showMoreExamples && extraExamples.isNotEmpty) ...[
              const SizedBox(height: 12),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: u.surface,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: u.borderSubtle),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(
                          Icons.lightbulb_outline_rounded,
                          size: 17,
                          color: u.amberText,
                        ),
                        const SizedBox(width: 6),
                        Text(
                          isVi ? 'Ví dụ mở rộng (EN / VI)' : 'Examples (EN / VI)',
                          style: TextStyle(
                            color: u.textPrimary,
                            fontWeight: FontWeight.w800,
                            fontSize: 13.5,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    for (final ex in extraExamples)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '• ${ex.en}',
                              style: TextStyle(
                                color: u.textPrimary,
                                fontWeight: FontWeight.w600,
                                height: 1.35,
                              ),
                            ),
                            if (ex.vi.isNotEmpty)
                              Padding(
                                padding: const EdgeInsets.only(left: 10, top: 2),
                                child: Text(
                                  ex.vi,
                                  style: TextStyle(
                                    color: u.textSecondary,
                                    fontSize: 12.5,
                                    height: 1.35,
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                  ],
                ),
              ),
            ],

            // Expandable 12-section Deep Pedagogical Explanation
            if (_showDeepExplanation) ...[
              const SizedBox(height: 12),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: u.surface,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: u.borderSubtle),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            isVi
                                ? 'Phân tích chuyên sâu'
                                : 'Deep Pedagogical Breakdown',
                            style: TextStyle(
                              color: u.textPrimary,
                              fontWeight: FontWeight.w800,
                              fontSize: 14,
                            ),
                          ),
                        ),
                        TextButton.icon(
                          onPressed: () => DeepExplanationSheet.show(
                            context,
                            isCorrect: widget.isCorrect,
                            selectedAnswer: widget.selectedAnswer,
                            correctAnswer: effectiveCorrect,
                            completeSentence: completedSentence,
                            explanation: widget.explanation,
                            fallbackRule: widget.fallbackRule,
                            fallbackExample: widget.fallbackExample,
                            isSavedToNotebook: saved,
                            isFlaggedForReview: flagged,
                            onSaveToNotebook: () {
                              setState(() => _localSaved = true);
                              widget.onSaveToNotebook?.call();
                            },
                            onToggleReviewFlag: () {
                              setState(() => _localFlagged = !flagged);
                              widget.onToggleReviewFlag?.call();
                            },
                          ),
                          icon: const Icon(Icons.open_in_full_rounded, size: 15),
                          label: Text(isVi ? 'Mở rộng' : 'Full view'),
                        ),
                      ],
                    ),
                    if (rule.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      _DetailSection(
                        icon: Icons.menu_book_rounded,
                        title: _trSafe('games.rule', en: 'Rule', vi: 'Quy tắc'),
                        value: rule,
                      ),
                    ],
                    if (widget.explanation.stepByStep.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailListSection(
                        icon: Icons.format_list_numbered_rounded,
                        title: isVi ? 'Từng bước suy luận' : 'Step-by-step',
                        items: widget.explanation.stepByStep,
                        numbered: true,
                      ),
                    ],
                    if (widget.explanation.whyCorrect.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.verified_rounded,
                        title: isVi ? 'Vì sao đúng' : 'Why correct',
                        value: widget.explanation.whyCorrect,
                      ),
                    ],
                    if (optionAnalysis.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      Text(
                        _trSafe(
                          'games.choiceAnalysis',
                          en: 'Choice analysis',
                          vi: 'Phân tích các lựa chọn',
                        ),
                        style: TextStyle(
                          fontWeight: FontWeight.w700,
                          color: u.textPrimary,
                        ),
                      ),
                      const SizedBox(height: 6),
                      for (final entry in optionAnalysis.entries)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 6),
                          child: Text(
                            '• ${entry.key}: ${entry.value}',
                            style: TextStyle(
                              color: u.textSecondary,
                              height: 1.35,
                            ),
                          ),
                        ),
                    ],
                    if (!_showMoreExamples && extraExamples.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailListSection(
                        icon: Icons.lightbulb_outline_rounded,
                        title: _trSafe(
                          'games.example',
                          en: 'Examples',
                          vi: 'Ví dụ bổ sung',
                        ),
                        items: extraExamples
                            .map(
                              (e) => e.vi.isNotEmpty
                                  ? '${e.en} — ${e.vi}'
                                  : e.en,
                            )
                            .toList(),
                      ),
                    ],
                    if (widget.explanation.usageContext.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.forum_outlined,
                        title: isVi ? 'Ngữ cảnh sử dụng' : 'Usage context',
                        value: widget.explanation.usageContext,
                      ),
                    ],
                    if (widget.explanation.alternatives.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.swap_horiz_rounded,
                        title: isVi
                            ? 'Cách diễn đạt thay thế'
                            : 'Alternative expressions',
                        value: widget.explanation.alternatives.join(' • '),
                      ),
                    ],
                    if (widget.explanation.commonMistakes.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailListSection(
                        icon: Icons.warning_amber_rounded,
                        title: isVi
                            ? 'Lỗi thường gặp'
                            : 'Common learner mistakes',
                        items: widget.explanation.commonMistakes,
                      ),
                    ],
                    if (widget.explanation.relatedPatterns.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.hub_outlined,
                        title: isVi
                            ? 'Từ vựng / Mẫu câu liên quan'
                            : 'Related patterns',
                        value: widget.explanation.relatedPatterns.join(' • '),
                      ),
                    ],
                    if (widget.explanation.memoryTip.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.tips_and_updates_outlined,
                        title: isVi ? 'Mẹo ghi nhớ' : 'Memory tip',
                        value: widget.explanation.memoryTip,
                      ),
                    ],
                    if (widget.explanation.cefrNote.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.stairs_rounded,
                        title: isVi ? 'Ghi chú CEFR' : 'CEFR note',
                        value: widget.explanation.cefrNote,
                      ),
                    ],
                    if (widget.explanation.reviewRecommendation.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.auto_awesome_rounded,
                        title: isVi
                            ? 'Gợi ý ôn tập'
                            : 'Review recommendation',
                        value: widget.explanation.reviewRecommendation,
                      ),
                    ],
                    if (widget.explanation.acceptedAnswers.length > 1) ...[
                      const SizedBox(height: 10),
                      _DetailSection(
                        icon: Icons.checklist_rounded,
                        title: isVi
                            ? 'Đáp án chấp nhận'
                            : 'Accepted answers',
                        value: widget.explanation.acceptedAnswers.join(', '),
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _ActionPillButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool active;
  final Color accent;
  final Color accentText;
  final Color container;
  final VoidCallback? onTap;

  const _ActionPillButton({
    required this.icon,
    required this.label,
    required this.active,
    required this.accent,
    required this.accentText,
    required this.container,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Material(
      color: active ? container : u.surface,
      borderRadius: BorderRadius.circular(999),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(999),
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 7),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(999),
            border: Border.all(
              color: active ? accent : u.borderSubtle,
              width: active ? 1.4 : 1,
            ),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                icon,
                size: 15,
                color: active ? accentText : u.textSecondary,
              ),
              const SizedBox(width: 5),
              Text(
                label,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                  color: active ? accentText : u.textPrimary,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _DetailSection extends StatelessWidget {
  final IconData icon;
  final String title;
  final String value;

  const _DetailSection({
    required this.icon,
    required this.title,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, size: 17, color: u.teal),
        const SizedBox(width: 8),
        Expanded(
          child: Text.rich(
            TextSpan(
              children: [
                TextSpan(
                  text: '$title: ',
                  style: TextStyle(
                    fontWeight: FontWeight.w700,
                    color: u.textPrimary,
                  ),
                ),
                TextSpan(
                  text: value,
                  style: TextStyle(color: u.textSecondary),
                ),
              ],
            ),
            style: const TextStyle(height: 1.4, fontSize: 13.5),
          ),
        ),
      ],
    );
  }
}

class _DetailListSection extends StatelessWidget {
  final IconData icon;
  final String title;
  final List<String> items;
  final bool numbered;

  const _DetailListSection({
    required this.icon,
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
        Row(
          children: [
            Icon(icon, size: 17, color: u.violet),
            const SizedBox(width: 8),
            Text(
              title,
              style: TextStyle(
                fontWeight: FontWeight.w700,
                color: u.textPrimary,
                fontSize: 13.5,
              ),
            ),
          ],
        ),
        const SizedBox(height: 4),
        for (var i = 0; i < items.length; i++)
          Padding(
            padding: const EdgeInsets.only(left: 25, bottom: 4),
            child: Text(
              numbered ? '${i + 1}. ${items[i]}' : '• ${items[i]}',
              style: TextStyle(
                color: u.textSecondary,
                height: 1.35,
                fontSize: 13,
              ),
            ),
          ),
      ],
    );
  }
}

class GameAnswerSaveStatus extends StatelessWidget {
  final bool isSaving;
  final String? error;
  final VoidCallback? onRetry;

  const GameAnswerSaveStatus({
    super.key,
    required this.isSaving,
    required this.error,
    this.onRetry,
  });

  @override
  Widget build(BuildContext context) {
    if (!isSaving && error == null) return const SizedBox.shrink();
    if (isSaving) {
      return Semantics(
        liveRegion: true,
        label: 'games.savingAnswer'.tr(),
        child: const Padding(
          padding: EdgeInsets.only(top: 12),
          child: LinearProgressIndicator(),
        ),
      );
    }
    return Padding(
      padding: const EdgeInsets.only(top: 12),
      child: Row(
        children: [
          Icon(
            Icons.cloud_off_rounded,
            color: Theme.of(context).colorScheme.error,
          ),
          const SizedBox(width: 8),
          Expanded(child: Text('games.answerSaveFailed'.tr())),
          TextButton(onPressed: onRetry, child: Text('games.retrySave'.tr())),
        ],
      ),
    );
  }
}

/// Honest banner shown when a game's eligible word/question pool is exhausted
/// or running low, or when playing in replay/review mode.
class GamePoolNoticeBanner extends StatelessWidget {
  final GamePoolMetadata poolMeta;
  final VoidCallback? onSwitchMode;

  const GamePoolNoticeBanner({
    super.key,
    required this.poolMeta,
    this.onSwitchMode,
  });

  @override
  Widget build(BuildContext context) {
    final mixNew = poolMeta.mixBreakdown['new'] ?? 0;
    final mixReview = poolMeta.mixBreakdown['review'] ?? 0;
    final mixMastered = poolMeta.mixBreakdown['mastered'] ?? 0;
    final hasMixSummary = mixReview > 0 || mixMastered > 0;
    final hasNotice =
        poolMeta.poolExhausted ||
        hasMixSummary ||
        (poolMeta.poolNotice != null && poolMeta.poolNotice!.trim().isNotEmpty);
    if (!hasNotice) return const SizedBox.shrink();

    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode != 'en';
    final message =
        (poolMeta.poolNotice != null && poolMeta.poolNotice!.trim().isNotEmpty)
        ? poolMeta.poolNotice!.trim()
        : (hasMixSummary
              ? (isVi
                    ? 'Vòng học thích ứng (60/30/10): $mixNew từ mới · $mixReview ôn tập · $mixMastered thành thạo.'
                    : 'Adaptive mix: $mixNew new · $mixReview review · $mixMastered mastered.')
              : (isVi
                    ? 'Bạn đã hoàn thành hết các từ mới ở cấp độ này; hệ thống đang trộn thêm từ đã học để bạn ôn tập.'
                    : 'You have seen all new items at this level; rotating earlier items for review.'));

    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
      decoration: BoxDecoration(
        color: u.amberContainer,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: u.amber.withValues(alpha: 0.45)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              Icon(Icons.info_outline_rounded, size: 18, color: u.amberText),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  message,
                  style: TextStyle(
                    color: u.amberText,
                    fontSize: 12.5,
                    fontWeight: FontWeight.w600,
                    height: 1.35,
                  ),
                ),
              ),
              if (onSwitchMode != null) ...[
                const SizedBox(width: 6),
                TextButton(
                  onPressed: onSwitchMode,
                  style: TextButton.styleFrom(
                    foregroundColor: u.amberText,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 8,
                      vertical: 4,
                    ),
                    minimumSize: Size.zero,
                    tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                  ),
                  child: Text(
                    isVi ? 'Đổi cấp độ' : 'Switch',
                    style: const TextStyle(
                      fontWeight: FontWeight.w800,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ],
          ),
          if (hasMixSummary) ...[
            const SizedBox(height: 6),
            Wrap(
              spacing: 6,
              runSpacing: 4,
              children: [
                _MixStatPill(
                  label: isVi ? 'Mới: $mixNew' : 'New: $mixNew',
                  bg: u.tealContainer,
                  fg: u.tealText,
                ),
                _MixStatPill(
                  label: isVi ? 'Ôn tập: $mixReview' : 'Review: $mixReview',
                  bg: u.coralContainer,
                  fg: u.coralText,
                ),
                _MixStatPill(
                  label: isVi
                      ? 'Thành thạo: $mixMastered'
                      : 'Mastered: $mixMastered',
                  bg: u.violetContainer,
                  fg: u.violetText,
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }
}

class _MixStatPill extends StatelessWidget {
  final String label;
  final Color bg;
  final Color fg;

  const _MixStatPill({required this.label, required this.bg, required this.fg});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: TextStyle(color: fg, fontSize: 11, fontWeight: FontWeight.w700),
      ),
    );
  }
}

/// Shared in-game mode & CEFR level switcher bottom sheet used by all 6 games.
Future<({String level, String? difficulty, String? variant, String? topic})?>
showGameModeSwitcherSheet(
  BuildContext context, {
  required GameType gameType,
  required String currentLevel,
  String? currentDifficulty,
  String? currentVariant,
  String? currentTopic,
}) async {
  final u = context.universe;
  final isVi = Localizations.localeOf(context).languageCode != 'en';
  var selectedLevel = currentLevel;
  final isGrammar = gameType == GameType.grammarQuiz;
  final isMatching = gameType == GameType.matching;
  var selectedDifficulty =
      (currentDifficulty != null && currentDifficulty.isNotEmpty)
          ? currentDifficulty
          : (isGrammar ? 'medium' : 'mixed');
  var selectedVariant = currentVariant ?? 'definition';
  var selectedTopic =
      (currentTopic == null || currentTopic.isEmpty || currentTopic == 'mixed')
          ? 'all'
          : currentTopic;

  final confirmed = await showModalBottomSheet<bool>(
    context: context,
    isScrollControlled: true,
    backgroundColor: u.surface,
    shape: const RoundedRectangleBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
    ),
    builder: (ctx) {
      return StatefulBuilder(
        builder: (ctx, setSheetState) {
          return SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(Icons.tune_rounded, color: u.teal),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          isVi
                              ? 'Đổi chế độ & Trình độ'
                              : 'Switch Mode & Level',
                          style: Theme.of(ctx).textTheme.titleMedium?.copyWith(
                            color: u.textPrimary,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ),
                      IconButton(
                        onPressed: () => Navigator.pop(ctx, false),
                        icon: Icon(Icons.close_rounded, color: u.textMuted),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text(
                    isVi ? 'Cấp độ CEFR' : 'CEFR Level',
                    style: TextStyle(
                      color: u.textSecondary,
                      fontWeight: FontWeight.w700,
                      fontSize: 13,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final lvl in const [
                        'A1',
                        'A2',
                        'B1',
                        'B2',
                        'C1',
                        'C2',
                      ])
                        ChoiceChip(
                          label: Text(lvl),
                          selected: selectedLevel == lvl,
                          selectedColor: u.teal,
                          labelStyle: TextStyle(
                            color: selectedLevel == lvl
                                ? u.onTeal
                                : u.textPrimary,
                            fontWeight: FontWeight.w700,
                          ),
                          onSelected: (_) =>
                              setSheetState(() => selectedLevel = lvl),
                        ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Text(
                    isGrammar
                        ? (isVi ? 'Độ khó ngữ pháp' : 'Grammar Tier')
                        : (isVi ? 'Độ khó câu hỏi' : 'Difficulty'),
                    style: TextStyle(
                      color: u.textSecondary,
                      fontWeight: FontWeight.w700,
                      fontSize: 13,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final tier in [
                        if (!isGrammar)
                          ('mixed', isVi ? 'Mọi độ khó' : 'Mixed'),
                        ('easy', isVi ? 'Dễ' : 'Easy'),
                        ('medium', isVi ? 'Trung bình' : 'Medium'),
                        ('hard', isVi ? 'Khó' : 'Hard'),
                      ])
                        ChoiceChip(
                          label: Text(tier.$2),
                          selected: selectedDifficulty == tier.$1,
                          selectedColor: u.violet,
                          labelStyle: TextStyle(
                            color: selectedDifficulty == tier.$1
                                ? Colors.white
                                : u.textPrimary,
                            fontWeight: FontWeight.w700,
                          ),
                          onSelected: (_) =>
                              setSheetState(() => selectedDifficulty = tier.$1),
                        ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Text(
                    isVi ? 'Chủ đề luyện tập' : 'Topic',
                    style: TextStyle(
                      color: u.textSecondary,
                      fontWeight: FontWeight.w700,
                      fontSize: 13,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final topicOption in [
                        ('all', isVi ? 'Mọi chủ đề' : 'All topics'),
                        ('daily', isVi ? 'Hằng ngày' : 'Daily'),
                        ('travel', isVi ? 'Du lịch' : 'Travel'),
                        ('business', isVi ? 'Công việc' : 'Business'),
                        ('technology', isVi ? 'Công nghệ' : 'Technology'),
                        ('science', isVi ? 'Khoa học' : 'Science'),
                        ('general', isVi ? 'Tổng quát' : 'General'),
                      ])
                        ChoiceChip(
                          label: Text(topicOption.$2),
                          selected: selectedTopic == topicOption.$1,
                          selectedColor: u.teal,
                          labelStyle: TextStyle(
                            color: selectedTopic == topicOption.$1
                                ? u.onTeal
                                : u.textPrimary,
                            fontWeight: FontWeight.w700,
                          ),
                          onSelected: (_) => setSheetState(
                            () => selectedTopic = topicOption.$1,
                          ),
                        ),
                    ],
                  ),
                  if (isMatching) ...[
                    const SizedBox(height: 16),
                    Text(
                      isVi ? 'Kiểu ghép cặp' : 'Matching Variant',
                      style: TextStyle(
                        color: u.textSecondary,
                        fontWeight: FontWeight.w700,
                        fontSize: 13,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        for (final v in [
                          ('definition', isVi ? 'Định nghĩa' : 'Definition'),
                          ('synonym', isVi ? 'Đồng nghĩa' : 'Synonym'),
                          ('vietnamese', isVi ? 'Tiếng Việt' : 'Vietnamese'),
                        ])
                          ChoiceChip(
                            label: Text(v.$2),
                            selected: selectedVariant == v.$1,
                            selectedColor: u.violet,
                            labelStyle: TextStyle(
                              color: selectedVariant == v.$1
                                  ? Colors.white
                                  : u.textPrimary,
                              fontWeight: FontWeight.w700,
                            ),
                            onSelected: (_) =>
                                setSheetState(() => selectedVariant = v.$1),
                          ),
                      ],
                    ),
                  ],
                  const SizedBox(height: 20),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton.icon(
                      onPressed: () => Navigator.pop(ctx, true),
                      style: FilledButton.styleFrom(
                        backgroundColor: u.teal,
                        foregroundColor: u.onTeal,
                        padding: const EdgeInsets.symmetric(vertical: 14),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      icon: const Icon(Icons.play_arrow_rounded),
                      label: Text(
                        isVi ? 'Bắt đầu ngay' : 'Start immediately',
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          );
        },
      );
    },
  );

  if (confirmed != true) return null;
  return (
    level: selectedLevel,
    difficulty: selectedDifficulty == 'mixed' ? null : selectedDifficulty,
    variant: isMatching ? selectedVariant : null,
    topic: selectedTopic == 'all' ? null : selectedTopic,
  );
}
