import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';

enum _MistakeFilter { all, unreviewed, reviewed }

class MistakeNotebookPage extends StatefulWidget {
  final MistakeNotebookRepository repository;

  const MistakeNotebookPage({
    super.key,
    this.repository = const MistakeNotebookRepository(),
  });

  @override
  State<MistakeNotebookPage> createState() => _MistakeNotebookPageState();
}

class _MistakeNotebookPageState extends State<MistakeNotebookPage> {
  List<MistakeNotebookEntry> _entries = const [];
  _MistakeFilter _filter = _MistakeFilter.all;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadEntries();
  }

  Future<void> _loadEntries() async {
    setState(() => _isLoading = true);
    var entries = _entries;
    try {
      entries = await widget.repository.getEntries();
    } catch (_) {
      entries = const [];
    }
    if (!mounted) return;
    setState(() {
      _entries = entries;
      _isLoading = false;
    });
  }

  Future<void> _markReviewed(String id) async {
    await widget.repository.markReviewed(id);
    await _loadEntries();
  }

  Future<void> _startReviewSession() async {
    final due = _entries.where((e) => !e.isReviewed).toList(growable: false);
    if (due.isEmpty) return;
    await showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (_) => _MistakeReviewDialog(
        entries: due,
        repository: widget.repository,
      ),
    );
    if (mounted) {
      await _loadEntries();
    }
  }

  Future<void> _deleteEntry(MistakeNotebookEntry entry) async {
    final shouldDelete = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('mistakeNotebook.deleteTitle'.tr()),
        content: Text('mistakeNotebook.deleteMessage'.tr()),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: Text('common.cancel'.tr()),
          ),
          FilledButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: Text('mistakeNotebook.delete'.tr()),
          ),
        ],
      ),
    );
    if (shouldDelete != true) return;

    await widget.repository.delete(entry.id);
    await _loadEntries();
  }

  List<MistakeNotebookEntry> get _filteredEntries {
    return switch (_filter) {
      _MistakeFilter.all => _entries,
      _MistakeFilter.unreviewed =>
        _entries.where((entry) => !entry.isReviewed).toList(growable: false),
      _MistakeFilter.reviewed =>
        _entries.where((entry) => entry.isReviewed).toList(growable: false),
    };
  }

  int get _unreviewedCount =>
      _entries.where((entry) => !entry.isReviewed).length;

  int get _reviewedCount => _entries.where((entry) => entry.isReviewed).length;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;

    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
      appBar: AppBar(
        title: Text('mistakeNotebook.title'.tr()),
        actions: [
          IconButton(
            tooltip: 'common.refresh'.tr(),
            onPressed: _loadEntries,
            icon: const Icon(Icons.refresh_rounded),
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _loadEntries,
              child: Align(
                alignment: Alignment.topCenter,
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 920),
                  child: ListView(
                    physics: const AlwaysScrollableScrollPhysics(),
                    padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
                    children: [
                      _NotebookHeader(
                        total: _entries.length,
                        unreviewed: _unreviewedCount,
                        reviewed: _reviewedCount,
                      ),
                      if (_unreviewedCount > 0) ...[
                        const SizedBox(height: 12),
                        SizedBox(
                          width: double.infinity,
                          child: FilledButton.icon(
                            onPressed: _startReviewSession,
                            icon: const Icon(Icons.replay_rounded),
                            label: Text(
                              'mistakeNotebook.practiceCount'.tr(
                                namedArgs: {'count': '$_unreviewedCount'},
                              ),
                            ),
                          ),
                        ),
                      ],
                      const SizedBox(height: 14),
                      _FilterRow(
                        selected: _filter,
                        onChanged: (filter) => setState(() => _filter = filter),
                      ),
                      const SizedBox(height: 14),
                      if (_filteredEntries.isEmpty)
                        _NotebookEmptyState(hasAnyEntry: _entries.isNotEmpty)
                      else
                        for (final entry in _filteredEntries) ...[
                          _MistakeCard(
                            entry: entry,
                            onMarkReviewed: () => _markReviewed(entry.id),
                            onDelete: () => _deleteEntry(entry),
                          ),
                          const SizedBox(height: 12),
                        ],
                    ],
                  ),
                ),
              ),
            ),
    );
  }
}

class _NotebookHeader extends StatelessWidget {
  const _NotebookHeader({
    required this.total,
    required this.unreviewed,
    required this.reviewed,
  });

  final int total;
  final int unreviewed;
  final int reviewed;

  @override
  Widget build(BuildContext context) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;

    return LexiIllustratedBanner(
      scene: unreviewed > 0
          ? LexiIllustrationSceneType.writingPractice
          : LexiIllustrationSceneType.dailyPlanReview,
      compact: true,
      badgeLabel: isVi ? 'Ôn tập lỗi sai' : 'Mistake Recovery',
      badgeIcon: Icons.rule_folder_rounded,
      title: 'mistakeNotebook.heroTitle'.tr(),
      description: 'mistakeNotebook.heroSubtitle'.tr(),
      trailing: u.isChristmasWinter
          ? OtterMascotWidget(
              expression: unreviewed > 0
                  ? OtterExpression.encouraging
                  : OtterExpression.celebrating,
              santaCostume: true,
              size: 44,
            )
          : null,
      cues: [
        LexiIllustrationCue(
          label: isVi ? '$unreviewed cần ôn' : '$unreviewed due',
          icon: Icons.edit_note_rounded,
          tone: unreviewed > 0 ? LexiCueTone.coral : LexiCueTone.teal,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: isVi ? '$reviewed đã nhớ' : '$reviewed mastered',
          icon: Icons.verified_rounded,
          tone: LexiCueTone.teal,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        _HeaderMetric(
          value: '$total',
          label: 'mistakeNotebook.total'.tr(),
        ),
        _HeaderMetric(
          value: '$unreviewed',
          label: 'mistakeNotebook.toReview'.tr(),
        ),
        _HeaderMetric(
          value: '$reviewed',
          label: 'mistakeNotebook.reviewed'.tr(),
        ),
      ],
    );
  }
}

class _HeaderMetric extends StatelessWidget {
  const _HeaderMetric({required this.value, required this.label});

  final String value;
  final String label;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: u.borderSubtle),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            value,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: Theme.of(context).textTheme.titleSmall?.copyWith(
              fontWeight: FontWeight.w900,
              color: u.textPrimary,
            ),
          ),
          const SizedBox(width: 6),
          Text(
            label,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: u.textSecondary,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
class _FilterRow extends StatelessWidget {
  const _FilterRow({required this.selected, required this.onChanged});

  final _MistakeFilter selected;
  final ValueChanged<_MistakeFilter> onChanged;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: [
        _FilterChipButton(
          label: 'mistakeNotebook.filterAll'.tr(),
          selected: selected == _MistakeFilter.all,
          onSelected: () => onChanged(_MistakeFilter.all),
        ),
        _FilterChipButton(
          label: 'mistakeNotebook.filterToReview'.tr(),
          selected: selected == _MistakeFilter.unreviewed,
          onSelected: () => onChanged(_MistakeFilter.unreviewed),
        ),
        _FilterChipButton(
          label: 'mistakeNotebook.filterReviewed'.tr(),
          selected: selected == _MistakeFilter.reviewed,
          onSelected: () => onChanged(_MistakeFilter.reviewed),
        ),
      ],
    );
  }
}

class _FilterChipButton extends StatelessWidget {
  const _FilterChipButton({
    required this.label,
    required this.selected,
    required this.onSelected,
  });

  final String label;
  final bool selected;
  final VoidCallback onSelected;

  @override
  Widget build(BuildContext context) {
    return ChoiceChip(
      label: Text(label),
      selected: selected,
      onSelected: (_) => onSelected(),
      labelStyle: TextStyle(
        fontWeight: FontWeight.w700,
        color: selected ? Colors.white : null,
      ),
      selectedColor: AppColorRoles.primary(
        Theme.of(context).brightness == Brightness.dark,
      ),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
    );
  }
}

class _NotebookEmptyState extends StatelessWidget {
  const _NotebookEmptyState({required this.hasAnyEntry});

  final bool hasAnyEntry;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: u.isChristmasWinter
              ? u.frostBorder
              : (isDark ? AppColors.borderDarkSoft : u.borderSubtle),
        ),
      ),
      child: u.isChristmasWinter
          ? WinterEmptyState(
              title: hasAnyEntry
                  ? 'mistakeNotebook.emptyFilterTitle'.tr()
                  : 'mistakeNotebook.emptyTitle'.tr(),
              description: hasAnyEntry
                  ? 'mistakeNotebook.emptyFilterSubtitle'.tr()
                  : 'mistakeNotebook.emptySubtitle'.tr(),
              mascotExpression: hasAnyEntry
                  ? OtterExpression.happy
                  : OtterExpression.celebrating,
              santaCostume: true,
            )
          : Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 320),
            child: LexiLearningIllustration(
              scene: LexiIllustrationSceneType.emptyOrbit,
              height: 144,
              cues: [
                LexiIllustrationCue(
                  label: hasAnyEntry
                      ? (isVi ? 'Đã hoàn tất' : 'All Clear')
                      : (isVi ? 'Sẵn sàng' : 'Observatory'),
                  icon: hasAnyEntry
                      ? Icons.check_circle_rounded
                      : Icons.auto_awesome_rounded,
                  tone: LexiCueTone.teal,
                  alignment: Alignment.topRight,
                ),
              ],
            ),
          ),
          const SizedBox(height: 14),
          Text(
            hasAnyEntry
                ? 'mistakeNotebook.emptyFilterTitle'.tr()
                : 'mistakeNotebook.emptyTitle'.tr(),
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w900,
              color: u.textPrimary,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            hasAnyEntry
                ? 'mistakeNotebook.emptyFilterSubtitle'.tr()
                : 'mistakeNotebook.emptySubtitle'.tr(),
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: AppColorRoles.textSecondary(isDark),
              height: 1.35,
            ),
          ),
        ],
      ),
    );
  }
}
class _MistakeCard extends StatelessWidget {
  const _MistakeCard({
    required this.entry,
    required this.onMarkReviewed,
    required this.onDelete,
  });

  final MistakeNotebookEntry entry;
  final VoidCallback onMarkReviewed;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final sourceLabel = _sourceLabel(entry.sourceType);
    final dateText = DateFormat.yMMMd().format(entry.createdAt);

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isDark ? AppColors.surfaceDarkMuted : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: entry.isReviewed
              ? AppColors.greenSuccessBright.withValues(alpha: 0.4)
              : AppColors.errorBright.withValues(alpha: isDark ? 0.45 : 0.3),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      sourceLabel,
                      style: Theme.of(context).textTheme.labelMedium?.copyWith(
                        color: AppColorRoles.primary(isDark),
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      entry.sourceTitle.isEmpty
                          ? sourceLabel
                          : entry.sourceTitle,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: AppColorRoles.textSecondary(isDark),
                      ),
                    ),
                  ],
                ),
              ),
              Text(
                dateText,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: AppColorRoles.textSecondary(isDark),
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          Text(
            entry.question,
            style: Theme.of(
              context,
            ).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 14),
          _AnswerLine(
            icon: Icons.close_rounded,
            iconColor: AppColors.errorBright,
            label: 'mistakeNotebook.yourAnswer'.tr(),
            value: entry.selectedAnswer,
          ),
          const SizedBox(height: 8),
          _AnswerLine(
            icon: Icons.check_rounded,
            iconColor: AppColors.greenSuccessBright,
            label: 'mistakeNotebook.correctAnswer'.tr(),
            value: entry.correctAnswer,
          ),
          if (entry.explanation.isNotEmpty) ...[
            const SizedBox(height: 12),
            Text(
              'mistakeNotebook.explanation'.tr(),
              style: Theme.of(
                context,
              ).textTheme.labelMedium?.copyWith(fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: 4),
            Text(
              entry.explanation,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: AppColorRoles.textSecondary(isDark),
                height: 1.35,
              ),
            ),
          ],
          const SizedBox(height: 14),
          Row(
            children: [
              if (entry.isReviewed)
                _ReviewedPill(reviewCount: entry.reviewCount)
              else
                OutlinedButton.icon(
                  onPressed: onMarkReviewed,
                  icon: const Icon(Icons.done_rounded, size: 18),
                  label: Text('mistakeNotebook.markReviewed'.tr()),
                ),
              const Spacer(),
              IconButton(
                tooltip: 'mistakeNotebook.delete'.tr(),
                onPressed: onDelete,
                icon: const Icon(Icons.delete_outline_rounded),
              ),
            ],
          ),
        ],
      ),
    );
  }

  String _sourceLabel(String sourceType) {
    return switch (sourceType) {
      'book_quiz' => 'mistakeNotebook.sourceBookQuiz'.tr(),
      'news_quiz' => 'mistakeNotebook.sourceNewsQuiz'.tr(),
      'game_fill_blank' => 'mistakeNotebook.sourceFillBlank'.tr(),
      'game_grammar_quiz' => 'mistakeNotebook.sourceGrammarQuiz'.tr(),
      _ => 'mistakeNotebook.sourceQuiz'.tr(),
    };
  }
}

class _AnswerLine extends StatelessWidget {
  const _AnswerLine({
    required this.icon,
    required this.iconColor,
    required this.label,
    required this.value,
  });

  final IconData icon;
  final Color iconColor;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, color: iconColor, size: 18),
        const SizedBox(width: 8),
        Expanded(
          child: RichText(
            text: TextSpan(
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: AppColorRoles.textSecondary(isDark),
                height: 1.35,
              ),
              children: [
                TextSpan(
                  text: '$label: ',
                  style: TextStyle(
                    color: AppColorRoles.textPrimary(isDark),
                    fontWeight: FontWeight.w800,
                  ),
                ),
                TextSpan(text: value.isEmpty ? '-' : value),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _ReviewedPill extends StatelessWidget {
  const _ReviewedPill({required this.reviewCount});

  final int reviewCount;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
      decoration: BoxDecoration(
        color: AppColors.greenSuccessBright.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(
            Icons.check_circle_rounded,
            color: AppColors.greenSuccessBright,
            size: 16,
          ),
          const SizedBox(width: 6),
          Text(
            reviewCount > 1
                ? 'mistakeNotebook.reviewedTimes'.tr(
                    namedArgs: {'count': '$reviewCount'},
                  )
                : 'mistakeNotebook.reviewed'.tr(),
            style: const TextStyle(
              color: AppColors.greenSuccessBright,
              fontWeight: FontWeight.w800,
              fontSize: 12,
            ),
          ),
        ],
      ),
    );
  }
}

class _MistakeReviewDialog extends StatefulWidget {
  const _MistakeReviewDialog({
    required this.entries,
    required this.repository,
  });

  final List<MistakeNotebookEntry> entries;
  final MistakeNotebookRepository repository;

  @override
  State<_MistakeReviewDialog> createState() => _MistakeReviewDialogState();
}

class _MistakeReviewDialogState extends State<_MistakeReviewDialog> {
  final TextEditingController _controller = TextEditingController();
  int _index = 0;
  bool _checked = false;
  bool _isCorrect = false;
  bool _isSaving = false;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _checkAnswer() async {
    if (_checked || _isSaving) return;
    final entry = widget.entries[_index];
    final typed = _controller.text.trim().toLowerCase();
    final expected = entry.correctAnswer.trim().toLowerCase();
    final correct = typed.isNotEmpty && typed == expected;

    setState(() {
      _isSaving = true;
      _checked = true;
      _isCorrect = correct;
    });

    if (correct) {
      await widget.repository.markReviewed(entry.id);
    } else {
      await widget.repository.reopen(entry.id);
    }

    if (mounted) {
      setState(() => _isSaving = false);
    }
  }

  void _next() {
    if (_index + 1 >= widget.entries.length) {
      Navigator.of(context).pop();
      return;
    }
    _controller.clear();
    setState(() {
      _index++;
      _checked = false;
      _isCorrect = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final entry = widget.entries[_index];
    final isLast = _index + 1 >= widget.entries.length;
    return AlertDialog(
      title: Text('Review (${_index + 1}/${widget.entries.length})'),
      content: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              entry.sourceTitle,
              style: Theme.of(context).textTheme.labelMedium,
            ),
            const SizedBox(height: 8),
            Text(
              entry.question,
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _controller,
              enabled: !_checked,
              decoration: const InputDecoration(
                labelText: 'Your answer',
                border: OutlineInputBorder(),
              ),
              onSubmitted: (_) => _checkAnswer(),
            ),
            if (_checked) ...[
              const SizedBox(height: 12),
              Text(
                _isCorrect
                    ? 'Correct! Marked as reviewed.'
                    : 'Incorrect. Correct answer: ${entry.correctAnswer}',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: _isCorrect
                      ? AppColors.greenSuccessBright
                      : AppColors.errorBright,
                ),
              ),
              if (entry.explanation.trim().isNotEmpty) ...[
                const SizedBox(height: 6),
                Text(entry.explanation),
              ],
            ],
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(context).pop(),
          child: Text('common.cancel'.tr()),
        ),
        if (!_checked)
          FilledButton(
            onPressed: _isSaving ? null : _checkAnswer,
            child: const Text('Check'),
          )
        else
          FilledButton(
            onPressed: _isSaving ? null : _next,
            child: Text(isLast ? 'Finish' : 'Next'),
          ),
      ],
    );
  }
}
