import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/practice/domain/entities/writing_diff_entities.dart';

enum WritingDiffViewMode { inline, sideBySide }

/// Interactive two-layer AI Writing Diff viewer:
/// - Inline mode: red strikethrough original + green bold upgrade inline
/// - Side-by-Side mode: Original essay vs upgraded B2/C1 comparison
/// - Tappable segments with Vietnamese explanation & "Lưu vào Sổ lỗi sai"
class WritingDiffViewWidget extends StatefulWidget {
  final WritingDiffReviewResult? result;
  final bool isLoading;
  final String? errorMessage;
  final String targetLevel;
  final ValueChanged<String>? onTargetLevelChanged;
  final VoidCallback? onRetry;
  final Future<bool> Function(WritingDiffItem item)? onSaveMistake;

  const WritingDiffViewWidget({
    super.key,
    required this.result,
    this.isLoading = false,
    this.errorMessage,
    this.targetLevel = 'B2',
    this.onTargetLevelChanged,
    this.onRetry,
    this.onSaveMistake,
  });

  @override
  State<WritingDiffViewWidget> createState() => _WritingDiffViewWidgetState();
}

class _WritingDiffViewWidgetState extends State<WritingDiffViewWidget> {
  WritingDiffViewMode _viewMode = WritingDiffViewMode.inline;
  int? _selectedDiffIndex;
  final Set<int> _savingIndices = {};
  final Set<int> _savedIndices = {};

  @override
  void initState() {
    super.initState();
    if (widget.result != null && widget.result!.diffs.isNotEmpty) {
      _selectedDiffIndex = 0;
    }
  }

  @override
  void didUpdateWidget(covariant WritingDiffViewWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.result != widget.result) {
      _selectedDiffIndex = widget.result != null && widget.result!.diffs.isNotEmpty
          ? 0
          : null;
      _savingIndices.clear();
      _savedIndices.clear();
    }
  }

  String _categoryLabel(String category) {
    switch (category) {
      case 'vietlish':
        return 'writingDiff.categoryVietlish'.tr();
      case 'word_choice':
        return 'writingDiff.categoryWordChoice'.tr();
      case 'cohesion':
        return 'writingDiff.categoryCohesion'.tr();
      case 'grammar':
      default:
        return 'writingDiff.categoryGrammar'.tr();
    }
  }

  Color _categoryColor(String category, bool isDark) {
    switch (category) {
      case 'vietlish':
        return isDark ? const Color(0xFFFF8A65) : const Color(0xFFD84315);
      case 'word_choice':
        return isDark ? const Color(0xFF81C784) : const Color(0xFF15803D);
      case 'cohesion':
        return isDark ? const Color(0xFF90CAF9) : const Color(0xFF1D4ED8);
      case 'grammar':
      default:
        return isDark ? const Color(0xFFCE93D8) : const Color(0xFF7E22CE);
    }
  }

  Future<void> _handleSaveMistake(int index, WritingDiffItem item) async {
    if (_savingIndices.contains(index) || _savedIndices.contains(index)) return;
    final onSave = widget.onSaveMistake;
    if (onSave == null) return;

    setState(() => _savingIndices.add(index));
    try {
      final ok = await onSave(item);
      if (!mounted) return;
      setState(() {
        _savingIndices.remove(index);
        if (ok) {
          _savedIndices.add(index);
        }
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            ok
                ? 'writingDiff.saveSuccess'.tr()
                : 'writingDiff.saveError'.tr(),
          ),
        ),
      );
    } catch (_) {
      if (!mounted) return;
      setState(() => _savingIndices.remove(index));
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('writingDiff.saveError'.tr())),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final borderColor = isDark
        ? Colors.white.withValues(alpha: 0.14)
        : AppColors.primary.withValues(alpha: 0.22);
    final surfaceColor = isDark
        ? theme.colorScheme.surfaceContainerHigh
        : Colors.white;

    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: borderColor),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(context, isDark),
          const SizedBox(height: 10),
          if (widget.isLoading)
            _buildLoadingState(context)
          else if (widget.errorMessage != null && widget.result == null)
            _buildErrorState(context)
          else if (widget.result != null)
            _buildDiffBody(context, widget.result!, isDark),
        ],
      ),
    );
  }

  Widget _buildHeader(BuildContext context, bool isDark) {
    final theme = Theme.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(10),
              ),
              child: const Icon(
                Icons.compare_arrows_rounded,
                size: 20,
                color: AppColors.primary,
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'writingDiff.title'.tr(),
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    'writingDiff.subtitle'.tr(),
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: theme.colorScheme.onSurfaceVariant,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            _ModeToggleButton(
              key: const Key('writing_diff_mode_inline'),
              label: 'writingDiff.inlineMode'.tr(),
              icon: Icons.view_headline_rounded,
              selected: _viewMode == WritingDiffViewMode.inline,
              onTap: () =>
                  setState(() => _viewMode = WritingDiffViewMode.inline),
            ),
            _ModeToggleButton(
              key: const Key('writing_diff_mode_side_by_side'),
              label: 'writingDiff.sideBySideMode'.tr(),
              icon: Icons.view_column_rounded,
              selected: _viewMode == WritingDiffViewMode.sideBySide,
              onTap: () =>
                  setState(() => _viewMode = WritingDiffViewMode.sideBySide),
            ),
            if (widget.onTargetLevelChanged != null) ...[
              Text(
                'writingDiff.targetLevelLabel'.tr(),
                style: theme.textTheme.labelMedium?.copyWith(
                  fontWeight: FontWeight.w700,
                ),
              ),
              for (final lvl in const ['B2', 'C1'])
                ChoiceChip(
                  key: Key('writing_diff_level_$lvl'),
                  label: Text(lvl),
                  selected: widget.targetLevel == lvl,
                  visualDensity: VisualDensity.compact,
                  onSelected: widget.isLoading
                      ? null
                      : (_) => widget.onTargetLevelChanged?.call(lvl),
                ),
            ],
          ],
        ),
      ],
    );
  }

  Widget _buildLoadingState(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 16),
      child: Row(
        children: [
          const SizedBox(
            width: 18,
            height: 18,
            child: CircularProgressIndicator(strokeWidth: 2),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              'writingDiff.loading'.tr(),
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildErrorState(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 10),
      child: Row(
        children: [
          Icon(
            Icons.error_outline_rounded,
            color: Theme.of(context).colorScheme.error,
          ),
          const SizedBox(width: 8),
          Expanded(child: Text(widget.errorMessage ?? '')),
          if (widget.onRetry != null)
            TextButton.icon(
              onPressed: widget.onRetry,
              icon: const Icon(Icons.refresh_rounded, size: 18),
              label: Text('writingDiff.retry'.tr()),
            ),
        ],
      ),
    );
  }

  Widget _buildDiffBody(
    BuildContext context,
    WritingDiffReviewResult result,
    bool isDark,
  ) {
    final theme = Theme.of(context);
    final redBg = isDark
        ? const Color(0xFF7F1D1D).withValues(alpha: 0.45)
        : const Color(0xFFFEE2E2);
    final redFg = isDark ? const Color(0xFFFCA5A5) : const Color(0xFFB91C1C);
    final greenBg = isDark
        ? const Color(0xFF14532D).withValues(alpha: 0.5)
        : const Color(0xFFDCFCE7);
    final greenFg = isDark ? const Color(0xFF86EFAC) : const Color(0xFF15803D);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (result.diffs.isNotEmpty)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(
              'writingDiff.tapHint'.tr(),
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
                fontStyle: FontStyle.italic,
              ),
            ),
          ),
        if (_viewMode == WritingDiffViewMode.inline)
          _buildInlineComparison(
            context,
            result,
            redBg: redBg,
            redFg: redFg,
            greenBg: greenBg,
            greenFg: greenFg,
            isDark: isDark,
          )
        else
          _buildSideBySideComparison(
            context,
            result,
            redBg: redBg,
            redFg: redFg,
            greenBg: greenBg,
            greenFg: greenFg,
            isDark: isDark,
          ),
        const SizedBox(height: 14),
        if (result.diffs.isEmpty)
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: greenBg,
              borderRadius: BorderRadius.circular(12),
            ),
            child: Row(
              children: [
                Icon(Icons.verified_rounded, color: greenFg, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'writingDiff.emptyNoIssues'.tr(),
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: greenFg,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ],
            ),
          )
        else ...[
          Text(
            'writingDiff.explanationsTitle'.tr(),
            style: theme.textTheme.titleSmall?.copyWith(
              fontWeight: FontWeight.w800,
            ),
          ),
          const SizedBox(height: 8),
          ...List.generate(result.diffs.length, (i) {
            final item = result.diffs[i];
            final isSelected = _selectedDiffIndex == i;
            final isSaving = _savingIndices.contains(i);
            final isSaved = _savedIndices.contains(i);
            final catColor = _categoryColor(item.category, isDark);

            return GestureDetector(
              onTap: () => setState(() => _selectedDiffIndex = i),
              child: AnimatedContainer(
                key: Key('writing_diff_card_$i'),
                duration: const Duration(milliseconds: 180),
                margin: const EdgeInsets.only(bottom: 10),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: isSelected
                      ? AppColors.primary.withValues(alpha: isDark ? 0.16 : 0.08)
                      : (isDark
                            ? theme.colorScheme.surfaceContainer
                            : const Color(0xFFF8FAFC)),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                    color: isSelected
                        ? AppColors.primary
                        : theme.colorScheme.outlineVariant,
                    width: isSelected ? 1.5 : 1.0,
                  ),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 3,
                          ),
                          decoration: BoxDecoration(
                            color: catColor.withValues(alpha: 0.14),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            _categoryLabel(item.category),
                            style: theme.textTheme.labelSmall?.copyWith(
                              color: catColor,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ),
                        const Spacer(),
                        Text(
                          '#${i + 1}',
                          style: theme.textTheme.labelSmall?.copyWith(
                            color: theme.colorScheme.onSurfaceVariant,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 6,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: redBg,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            item.originalSegment,
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: redFg,
                              decoration: TextDecoration.lineThrough,
                              decorationColor: redFg,
                            ),
                          ),
                        ),
                        const Icon(Icons.arrow_forward_rounded, size: 16),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: greenBg,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            item.upgradedSegment,
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: greenFg,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      item.explanationVi,
                      style: theme.textTheme.bodySmall?.copyWith(height: 1.45),
                    ),
                    if (widget.onSaveMistake != null) ...[
                      const SizedBox(height: 8),
                      Align(
                        alignment: Alignment.centerRight,
                        child: OutlinedButton.icon(
                          key: Key('writing_diff_save_btn_$i'),
                          onPressed: isSaved || isSaving
                              ? null
                              : () => _handleSaveMistake(i, item),
                          icon: isSaving
                              ? const SizedBox(
                                  width: 14,
                                  height: 14,
                                  child: CircularProgressIndicator(
                                    strokeWidth: 2,
                                  ),
                                )
                              : Icon(
                                  isSaved
                                      ? Icons.bookmark_added_rounded
                                      : Icons.bookmark_add_outlined,
                                  size: 16,
                                ),
                          label: Text(
                            isSaved
                                ? 'writingDiff.savedToMistakeNotebook'.tr()
                                : 'writingDiff.saveToMistakeNotebook'.tr(),
                          ),
                          style: OutlinedButton.styleFrom(
                            visualDensity: VisualDensity.compact,
                          ),
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            );
          }),
        ],
      ],
    );
  }

  Widget _buildInlineComparison(
    BuildContext context,
    WritingDiffReviewResult result, {
    required Color redBg,
    required Color redFg,
    required Color greenBg,
    required Color greenFg,
    required bool isDark,
  }) {
    final theme = Theme.of(context);
    final original = result.originalText;
    final spans = <InlineSpan>[];

    // Match diff segments non-overlappingly left-to-right (exact first, then whitespace-tolerant)
    final occurrences = <({int start, int end, int diffIdx})>[];
    var searchCursor = 0;
    for (var i = 0; i < result.diffs.length; i++) {
      final seg = result.diffs[i].originalSegment;
      if (seg.isEmpty) continue;
      final match = _findNextSegmentMatch(original, seg, searchCursor);
      if (match != null) {
        final overlaps = occurrences.any(
          (o) => match.start < o.end && match.end > o.start,
        );
        if (!overlaps) {
          occurrences.add((start: match.start, end: match.end, diffIdx: i));
          searchCursor = match.end;
        }
      }
    }
    occurrences.sort((a, b) => a.start.compareTo(b.start));

    final baseStyle = theme.textTheme.bodyMedium?.copyWith(height: 1.65);

    // If the LLM returned upgraded text without verbatim matching substrings,
    // still render a clear two-layer inline visual comparison instead of plain text.
    if (occurrences.isEmpty &&
        result.upgradedText.trim().isNotEmpty &&
        result.upgradedText.trim() != original.trim()) {
      return Container(
        key: const Key('writing_diff_inline_fallback'),
        width: double.infinity,
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: isDark
              ? theme.colorScheme.surfaceContainerLow
              : const Color(0xFFF8FAFC),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: theme.colorScheme.outlineVariant),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: redBg,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                original,
                style: baseStyle?.copyWith(
                  color: redFg,
                  decoration: TextDecoration.lineThrough,
                  decorationColor: redFg,
                ),
              ),
            ),
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: greenBg,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                result.upgradedText,
                style: baseStyle?.copyWith(
                  color: greenFg,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ],
        ),
      );
    }

    var pos = 0;
    for (final occ in occurrences) {
      if (occ.start > pos) {
        spans.add(
          TextSpan(
            text: original.substring(pos, occ.start),
            style: baseStyle,
          ),
        );
      }
      final diff = result.diffs[occ.diffIdx];
      final selected = _selectedDiffIndex == occ.diffIdx;
      spans.add(
        WidgetSpan(
          alignment: PlaceholderAlignment.middle,
          child: GestureDetector(
            key: Key('writing_diff_inline_span_${occ.diffIdx}'),
            onTap: () => setState(() => _selectedDiffIndex = occ.diffIdx),
            child: Container(
              margin: const EdgeInsets.symmetric(horizontal: 2, vertical: 2),
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
              decoration: BoxDecoration(
                color: selected
                    ? AppColors.primary.withValues(alpha: 0.12)
                    : (isDark
                          ? Colors.white.withValues(alpha: 0.05)
                          : const Color(0xFFF1F5F9)),
                borderRadius: BorderRadius.circular(8),
                border: selected
                    ? Border.all(color: AppColors.primary, width: 1.2)
                    : null,
              ),
              child: Wrap(
                spacing: 4,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 5,
                      vertical: 1,
                    ),
                    decoration: BoxDecoration(
                      color: redBg,
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: Text(
                      original.substring(occ.start, occ.end),
                      style: baseStyle?.copyWith(
                        color: redFg,
                        decoration: TextDecoration.lineThrough,
                        decorationColor: redFg,
                      ),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 5,
                      vertical: 1,
                    ),
                    decoration: BoxDecoration(
                      color: greenBg,
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: Text(
                      diff.upgradedSegment,
                      style: baseStyle?.copyWith(
                        color: greenFg,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      );
      pos = occ.end;
    }
    if (pos < original.length) {
      spans.add(TextSpan(text: original.substring(pos), style: baseStyle));
    }

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: isDark
            ? theme.colorScheme.surfaceContainerLow
            : const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: theme.colorScheme.outlineVariant),
      ),
      child: Text.rich(TextSpan(children: spans)),
    );
  }

  Widget _buildSideBySideComparison(
    BuildContext context,
    WritingDiffReviewResult result, {
    required Color redBg,
    required Color redFg,
    required Color greenBg,
    required Color greenFg,
    required bool isDark,
  }) {
    final originalCard = _SideTextPanel(
      title: 'writingDiff.originalLabel'.tr(),
      text: result.originalText,
      highlightSegments: result.diffs.map((d) => d.originalSegment).toList(),
      highlightBg: redBg,
      highlightFg: redFg,
      strikethrough: true,
      accentBorder: redFg.withValues(alpha: 0.35),
      isDark: isDark,
    );

    final upgradedCard = _SideTextPanel(
      title: 'writingDiff.upgradedLabel'.tr(
        namedArgs: {'level': result.targetLevel},
      ),
      text: result.upgradedText,
      highlightSegments: result.diffs.map((d) => d.upgradedSegment).toList(),
      highlightBg: greenBg,
      highlightFg: greenFg,
      strikethrough: false,
      accentBorder: greenFg.withValues(alpha: 0.35),
      isDark: isDark,
    );

    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth >= 640) {
          return Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(child: originalCard),
              const SizedBox(width: 12),
              Expanded(child: upgradedCard),
            ],
          );
        }
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            originalCard,
            const SizedBox(height: 10),
            upgradedCard,
          ],
        );
      },
    );
  }
}

class _ModeToggleButton extends StatelessWidget {
  final String label;
  final IconData icon;
  final bool selected;
  final VoidCallback onTap;

  const _ModeToggleButton({
    super.key,
    required this.label,
    required this.icon,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(999),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
        decoration: BoxDecoration(
          color: selected
              ? AppColors.primary
              : theme.colorScheme.surfaceContainerHighest.withValues(alpha: 0.6),
          borderRadius: BorderRadius.circular(999),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              icon,
              size: 16,
              color: selected ? Colors.white : theme.colorScheme.onSurface,
            ),
            const SizedBox(width: 6),
            Text(
              label,
              style: theme.textTheme.labelMedium?.copyWith(
                color: selected ? Colors.white : theme.colorScheme.onSurface,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SideTextPanel extends StatelessWidget {
  final String title;
  final String text;
  final List<String> highlightSegments;
  final Color highlightBg;
  final Color highlightFg;
  final bool strikethrough;
  final Color accentBorder;
  final bool isDark;

  const _SideTextPanel({
    required this.title,
    required this.text,
    required this.highlightSegments,
    required this.highlightBg,
    required this.highlightFg,
    required this.strikethrough,
    required this.accentBorder,
    required this.isDark,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: isDark
            ? theme.colorScheme.surfaceContainerLow
            : const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: accentBorder),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: theme.textTheme.labelLarge?.copyWith(
              color: highlightFg,
              fontWeight: FontWeight.w800,
            ),
          ),
          const SizedBox(height: 6),
          Text.rich(
            TextSpan(children: _buildHighlightedSpans(context)),
          ),
        ],
      ),
    );
  }

  List<InlineSpan> _buildHighlightedSpans(BuildContext context) {
    final baseStyle = Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.6);
    if (highlightSegments.isEmpty) {
      return [TextSpan(text: text, style: baseStyle)];
    }

    final ranges = <({int start, int end})>[];
    var cursorHint = 0;
    for (final seg in highlightSegments) {
      if (seg.isEmpty) continue;
      final match = _findNextSegmentMatch(text, seg, cursorHint);
      if (match != null) {
        final overlaps = ranges.any((r) => match.start < r.end && match.end > r.start);
        if (!overlaps) {
          ranges.add(match);
          cursorHint = match.end;
        }
      }
    }
    ranges.sort((a, b) => a.start.compareTo(b.start));

    final spans = <InlineSpan>[];
    var cursor = 0;
    for (final r in ranges) {
      if (r.start > cursor) {
        spans.add(TextSpan(text: text.substring(cursor, r.start), style: baseStyle));
      }
      spans.add(
        TextSpan(
          text: text.substring(r.start, r.end),
          style: baseStyle?.copyWith(
            backgroundColor: highlightBg,
            color: highlightFg,
            fontWeight: strikethrough ? FontWeight.w500 : FontWeight.w700,
            decoration: strikethrough ? TextDecoration.lineThrough : null,
            decorationColor: highlightFg,
          ),
        ),
      );
      cursor = r.end;
    }
    if (cursor < text.length) {
      spans.add(TextSpan(text: text.substring(cursor), style: baseStyle));
    }
    return spans;
  }
}

/// Finds [segment] inside [haystack] preferring position >= [startFrom],
/// falling back to tolerant whitespace matching when LLMs alter spacing.
({int start, int end})? _findNextSegmentMatch(
  String haystack,
  String segment,
  int startFrom,
) {
  final trimmed = segment.trim();
  if (trimmed.isEmpty || haystack.isEmpty) return null;

  final lowerHaystack = haystack.toLowerCase();
  final segLower = trimmed.toLowerCase();
  final safeStart = startFrom.clamp(0, haystack.length);

  var found = lowerHaystack.indexOf(segLower, safeStart);
  if (found == -1 && safeStart > 0) {
    found = lowerHaystack.indexOf(segLower);
  }
  if (found >= 0) {
    return (start: found, end: found + trimmed.length);
  }

  final tokens = trimmed
      .split(RegExp(r'\s+'))
      .where((t) => t.isNotEmpty)
      .map(RegExp.escape)
      .toList();
  if (tokens.isEmpty) return null;

  final regex = RegExp(tokens.join(r'\s+'), caseSensitive: false);
  Match? firstOverall;
  for (final match in regex.allMatches(haystack)) {
    firstOverall ??= match;
    if (match.start >= safeStart) {
      return (start: match.start, end: match.end);
    }
  }
  if (firstOverall != null) {
    return (start: firstOverall.start, end: firstOverall.end);
  }
  return null;
}
