import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/level/presentation/widgets/proficiency_radar_chart.dart';
import 'package:lexilingo_app/features/progress/data/datasources/weekly_recap_service.dart';
import 'package:lexilingo_app/features/progress/domain/entities/weekly_recap_entities.dart';

enum _RecapStep { overview, quiz, result }

/// Weekly AI Recap screen showing:
/// - Card 1: Most improved Radar skill & 6-skill delta comparison
/// - Card 2: Top 3 frequent mistakes & quick Vietnamese tips
/// - CTA: "Diệt gọn 3 lỗi này (Mini-Quiz 5 câu)" -> full 5-question quiz + explanation flow
class WeeklyRecapScreen extends StatefulWidget {
  final WeeklyRecapService? service;
  final WeeklyRecapData? initialRecap;

  const WeeklyRecapScreen({
    super.key,
    this.service,
    this.initialRecap,
  });

  @override
  State<WeeklyRecapScreen> createState() => _WeeklyRecapScreenState();
}

class _WeeklyRecapScreenState extends State<WeeklyRecapScreen> {
  late final WeeklyRecapService _service;

  _RecapStep _step = _RecapStep.overview;
  bool _isLoading = false;
  bool _isStartingQuiz = false;
  bool _isSubmittingQuiz = false;
  String? _errorMessage;

  WeeklyRecapData? _recap;
  WeeklyQuickQuizSession? _quizSession;
  WeeklyQuickQuizSubmitResult? _quizResult;

  int _currentQuestionIdx = 0;
  final Map<String, String> _answers = {};
  final TextEditingController _fillBlankController = TextEditingController();
  DateTime? _quizStartedAt;

  @override
  void initState() {
    super.initState();
    _service = widget.service ?? WeeklyRecapService();
    if (widget.initialRecap != null) {
      _recap = widget.initialRecap;
    } else {
      _loadRecap();
    }
  }

  @override
  void dispose() {
    _fillBlankController.dispose();
    super.dispose();
  }

  Future<void> _loadRecap() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });
    try {
      final data = await _service.getWeeklyRecap();
      if (!mounted) return;
      setState(() {
        _recap = data;
        _isLoading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _isLoading = false;
        _errorMessage = 'weeklyRecap.loadError'.tr();
      });
    }
  }

  Future<void> _startQuickQuiz() async {
    final recap = _recap;
    setState(() {
      _isStartingQuiz = true;
      _errorMessage = null;
    });
    try {
      final errorKeys =
          recap?.topErrors.take(3).map((e) => e.errorKey).toList() ?? const [];
      final mistakeIds =
          recap?.topErrors.expand((e) => e.mistakeIds).toList() ?? const [];
      final session = await _service.startQuickQuiz(
        errorKeys: errorKeys,
        mistakeIds: mistakeIds,
      );
      if (!mounted) return;
      setState(() {
        _quizSession = session;
        _quizResult = null;
        _currentQuestionIdx = 0;
        _answers.clear();
        _fillBlankController.clear();
        _quizStartedAt = DateTime.now();
        _step = _RecapStep.quiz;
        _isStartingQuiz = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() => _isStartingQuiz = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('weeklyRecap.loadError'.tr())),
      );
    }
  }

  void _syncFillBlankField() {
    final session = _quizSession;
    if (session == null || session.questions.isEmpty) return;
    final q = session.questions[_currentQuestionIdx];
    _fillBlankController.text = _answers[q.questionId] ?? '';
  }

  Future<void> _submitQuickQuiz() async {
    final session = _quizSession;
    if (session == null) return;
    setState(() => _isSubmittingQuiz = true);
    try {
      final duration = _quizStartedAt != null
          ? DateTime.now().difference(_quizStartedAt!).inSeconds.clamp(1, 3600)
          : 60;
      final payloadAnswers = session.questions
          .map(
            (q) => {
              'question_id': q.questionId,
              'answer': _answers[q.questionId] ?? '',
            },
          )
          .toList();
      final result = await _service.submitQuickQuiz(
        quizSessionId: session.quizSessionId,
        answers: payloadAnswers,
        durationSeconds: duration,
      );
      if (!mounted) return;
      setState(() {
        _quizResult = result;
        _step = _RecapStep.result;
        _isSubmittingQuiz = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() => _isSubmittingQuiz = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('weeklyRecap.loadError'.tr())),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final title = switch (_step) {
      _RecapStep.overview => 'weeklyRecap.screenTitle'.tr(),
      _RecapStep.quiz => 'weeklyRecap.quizTitle'.tr(),
      _RecapStep.result => 'weeklyRecap.resultTitle'.tr(),
    };

    return Scaffold(
      backgroundColor: u.isChristmasWinter ? Colors.transparent : null,
      appBar: AppBar(
        backgroundColor: u.isChristmasWinter ? u.surface : null,
        title: Text(title),
        centerTitle: true,
        leading: _step == _RecapStep.overview
            ? null
            : IconButton(
                icon: const Icon(Icons.arrow_back_rounded),
                onPressed: () {
                  setState(() => _step = _RecapStep.overview);
                  if (widget.initialRecap == null) {
                    _loadRecap();
                  }
                },
              ),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 860),
            child: switch (_step) {
              _RecapStep.overview => _buildOverviewBody(context),
              _RecapStep.quiz => _buildQuizBody(context),
              _RecapStep.result => _buildResultBody(context),
            },
          ),
        ),
      ),
    );
  }

  Widget _buildOverviewBody(BuildContext context) {
    if (_isLoading && _recap == null) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_errorMessage != null && _recap == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                Icons.error_outline_rounded,
                size: 48,
                color: Theme.of(context).colorScheme.error,
              ),
              const SizedBox(height: 12),
              Text(_errorMessage!, textAlign: TextAlign.center),
              const SizedBox(height: 16),
              ElevatedButton.icon(
                onPressed: _loadRecap,
                icon: const Icon(Icons.refresh_rounded),
                label: Text('common.retry'.tr()),
              ),
            ],
          ),
        ),
      );
    }

    final recap = _recap;
    if (recap == null) return const SizedBox.shrink();

    final hasErrors = recap.topErrors.isNotEmpty;

    return RefreshIndicator(
      onRefresh: _loadRecap,
      child: SingleChildScrollView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildHeaderStatsCard(context, recap),
            const SizedBox(height: 16),
            _buildMostImprovedCard(context, recap),
            const SizedBox(height: 16),
            _buildTopErrorsCard(context, recap),
            const SizedBox(height: 20),
            SizedBox(
              width: double.infinity,
              height: 54,
              child: FilledButton.icon(
                key: const Key('weekly_recap_start_quiz_cta'),
                onPressed: _isStartingQuiz ? null : _startQuickQuiz,
                icon: _isStartingQuiz
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.white,
                        ),
                      )
                    : const Icon(Icons.bolt_rounded),
                label: Text(
                  hasErrors
                      ? 'weeklyRecap.ctaStartQuiz'.tr()
                      : 'weeklyRecap.ctaStartPracticeQuiz'.tr(),
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }

  Widget _buildHeaderStatsCard(BuildContext context, WeeklyRecapData recap) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final stats = recap.weeklyStats;

    return Card(
      elevation: 0,
      color: isDark ? theme.colorScheme.surfaceContainerHigh : Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18),
        side: BorderSide(color: theme.colorScheme.outlineVariant),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'weeklyRecap.periodLabel'.tr(
                namedArgs: {
                  'week': recap.isoWeek,
                  'start': recap.periodStart,
                  'end': recap.periodEnd,
                },
              ),
              style: theme.textTheme.labelLarge?.copyWith(
                color: AppColors.primary,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 12),
            LayoutBuilder(
              builder: (context, constraints) {
                final items = [
                  _MiniStatTile(
                    icon: Icons.star_rounded,
                    color: AppColors.orange,
                    label: 'weeklyRecap.weeklyXp'.tr(),
                    value: '${stats.weeklyXp} XP',
                  ),
                  _MiniStatTile(
                    icon: Icons.local_fire_department_rounded,
                    color: const Color(0xFFEF4444),
                    label: 'weeklyRecap.streakDays'.tr(),
                    value: '${stats.streakDays}',
                  ),
                  _MiniStatTile(
                    icon: Icons.style_rounded,
                    color: AppColors.teal,
                    label: 'weeklyRecap.wordsReviewed'.tr(),
                    value: '${stats.wordsReviewed}',
                  ),
                  _MiniStatTile(
                    icon: Icons.calendar_today_rounded,
                    color: AppColors.primary,
                    label: 'weeklyRecap.activeDays'.tr(),
                    value: '${stats.activeDays}/7',
                  ),
                ];

                return Wrap(
                  spacing: 10,
                  runSpacing: 10,
                  children: items
                      .map(
                        (item) => SizedBox(
                          width: constraints.maxWidth >= 560
                              ? (constraints.maxWidth - 30) / 4
                              : (constraints.maxWidth - 10) / 2,
                          child: item,
                        ),
                      )
                      .toList(),
                );
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildMostImprovedCard(BuildContext context, WeeklyRecapData recap) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final best = recap.mostImprovedSkill;
    final skillMap = <String, double>{
      for (final s in recap.skills)
        s.skill: (s.currentScore / 100.0).clamp(0.0, 1.0),
    };
    final radarScores = ProficiencyDimensionMapper.mapToDisplayDimensions(
      skillMap,
    );

    final deltaSign = best.delta > 0 ? '+' : '';
    final deltaText = '$deltaSign${best.delta.toStringAsFixed(1)}%';

    return Card(
      key: const Key('weekly_recap_skill_card'),
      elevation: 0,
      color: isDark ? theme.colorScheme.surfaceContainerHigh : Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18),
        side: BorderSide(color: AppColors.primary.withValues(alpha: 0.25)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(
                  Icons.trending_up_rounded,
                  color: AppColors.greenSuccessBright,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'weeklyRecap.card1Title'.tr(),
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 165),
                  child: Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 10,
                      vertical: 4,
                    ),
                    decoration: BoxDecoration(
                      color: AppColors.greenSuccessBright.withValues(alpha: 0.14),
                      borderRadius: BorderRadius.circular(999),
                    ),
                    child: Text(
                      best.hasHistory || best.delta > 0
                          ? deltaText
                          : 'weeklyRecap.noHistoryYet'.tr(),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: theme.textTheme.labelMedium?.copyWith(
                        color: isDark
                            ? const Color(0xFF86EFAC)
                            : const Color(0xFF15803D),
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            LayoutBuilder(
              builder: (context, constraints) {
                final details = Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 4,
                      ),
                      decoration: BoxDecoration(
                        color: AppColors.primary.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Text(
                        '${best.labelVi} • ${best.currentScore.toStringAsFixed(1)}%',
                        style: theme.textTheme.titleSmall?.copyWith(
                          color: AppColors.primary,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      best.summaryVi,
                      style: theme.textTheme.bodyMedium?.copyWith(height: 1.45),
                    ),
                    if (recap.skills.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      Text(
                        'weeklyRecap.allSkillsComparison'.tr(),
                        style: theme.textTheme.labelLarge?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 6),
                      ...recap.skills.map((s) {
                      final dSign = s.delta > 0 ? '+' : '';
                      return Padding(
                        padding: const EdgeInsets.only(bottom: 6),
                        child: Row(
                          children: [
                            SizedBox(
                              width: 82,
                              child: Text(
                                s.labelVi,
                                style: theme.textTheme.bodySmall?.copyWith(
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                            Expanded(
                              child: ClipRRect(
                                borderRadius: BorderRadius.circular(999),
                                child: LinearProgressIndicator(
                                  value: (s.currentScore / 100.0).clamp(
                                    0.0,
                                    1.0,
                                  ),
                                  minHeight: 7,
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                            SizedBox(
                              width: 88,
                              child: Text(
                                '${s.currentScore.round()}% ($dSign${s.delta.round()}%)',
                                textAlign: TextAlign.end,
                                style: theme.textTheme.labelSmall?.copyWith(
                                  color: s.delta > 0
                                      ? (isDark
                                            ? const Color(0xFF86EFAC)
                                            : const Color(0xFF15803D))
                                      : theme.colorScheme.onSurfaceVariant,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          ],
                        ),
                      );
                    }),
                    ],
                  ],
                );

                final radar = Center(
                  child: ProficiencyRadarChart(
                    scores: radarScores,
                    size: 195,
                    animate: false,
                    gridColor: theme.colorScheme.outlineVariant,
                    labelColor: theme.colorScheme.onSurfaceVariant,
                  ),
                );

                if (constraints.maxWidth >= 640) {
                  return Row(
                    crossAxisAlignment: CrossAxisAlignment.center,
                    children: [
                      SizedBox(width: 215, child: radar),
                      const SizedBox(width: 16),
                      Expanded(child: details),
                    ],
                  );
                }

                return Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [radar, const SizedBox(height: 12), details],
                );
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTopErrorsCard(BuildContext context, WeeklyRecapData recap) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;

    return Card(
      key: const Key('weekly_recap_errors_card'),
      elevation: 0,
      color: isDark ? theme.colorScheme.surfaceContainerHigh : Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18),
        side: BorderSide(color: AppColors.orange.withValues(alpha: 0.3)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.bug_report_rounded, color: AppColors.orange),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'weeklyRecap.card2Title'.tr(),
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            if (recap.topErrors.isEmpty)
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.greenSuccessBright.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'weeklyRecap.emptyErrorsTitle'.tr(),
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      recap.emptyErrorsMessageVi.isNotEmpty
                          ? recap.emptyErrorsMessageVi
                          : 'weeklyRecap.emptyErrorsSubtitle'.tr(),
                      style: theme.textTheme.bodySmall,
                    ),
                  ],
                ),
              )
            else
              ...List.generate(recap.topErrors.length, (i) {
                final err = recap.topErrors[i];
                return Container(
                  key: Key('weekly_recap_error_item_$i'),
                  margin: EdgeInsets.only(
                    bottom: i == recap.topErrors.length - 1 ? 0 : 10,
                  ),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: isDark
                        ? theme.colorScheme.surfaceContainer
                        : const Color(0xFFFFFBEB),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(
                      color: AppColors.orange.withValues(alpha: 0.25),
                    ),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          CircleAvatar(
                            radius: 12,
                            backgroundColor: AppColors.orange.withValues(
                              alpha: 0.18,
                            ),
                            child: Text(
                              '${i + 1}',
                              style: const TextStyle(
                                fontSize: 12,
                                fontWeight: FontWeight.w800,
                                color: AppColors.orange,
                              ),
                            ),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              err.titleVi,
                              style: theme.textTheme.titleSmall?.copyWith(
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                          ),
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 8,
                              vertical: 3,
                            ),
                            decoration: BoxDecoration(
                              color: AppColors.orange.withValues(alpha: 0.14),
                              borderRadius: BorderRadius.circular(999),
                            ),
                            child: Text(
                              'weeklyRecap.mistakeCountBadge'.tr(
                                namedArgs: {'count': '${err.count}'},
                              ),
                              style: theme.textTheme.labelSmall?.copyWith(
                                color: AppColors.orange,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      Text(
                        '${'weeklyRecap.sampleLabel'.tr()}: ${err.sampleMistake}',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                          fontStyle: FontStyle.italic,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        '${'weeklyRecap.quickTipLabel'.tr()}: ${err.quickTipVi}',
                        style: theme.textTheme.bodySmall?.copyWith(
                          height: 1.45,
                        ),
                      ),
                    ],
                  ),
                );
              }),
          ],
        ),
      ),
    );
  }

  Widget _buildQuizBody(BuildContext context) {
    final session = _quizSession;
    if (session == null || session.questions.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }

    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final idx = _currentQuestionIdx.clamp(0, session.questions.length - 1);
    final question = session.questions[idx];
    final selected = _answers[question.questionId] ?? '';
    final isLast = idx == session.questions.length - 1;
    final answeredCount = session.questions
        .where((q) => (_answers[q.questionId] ?? '').trim().isNotEmpty)
        .length;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        LinearProgressIndicator(
          value: (idx + 1) / session.questions.length,
          minHeight: 8,
          borderRadius: BorderRadius.circular(999),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 6,
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  'weeklyRecap.questionProgress'.tr(
                    namedArgs: {
                      'current': '${idx + 1}',
                      'total': '${session.questions.length}',
                    },
                  ),
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(width: 8),
                Text(
                  'weeklyRecap.answeredCount'.tr(
                    namedArgs: {
                      'answered': '$answeredCount',
                      'total': '${session.questions.length}',
                    },
                  ),
                  style: theme.textTheme.labelMedium?.copyWith(
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ),
              ],
            ),
            ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 280),
              child: Chip(
                label: Text(
                  question.errorTitleVi,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                visualDensity: VisualDensity.compact,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Card(
          elevation: 0,
          color: isDark ? theme.colorScheme.surfaceContainerHigh : Colors.white,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
            side: BorderSide(color: theme.colorScheme.outlineVariant),
          ),
          child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  question.prompt,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                    height: 1.45,
                  ),
                ),
                if (question.hintVi != null && question.hintVi!.isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Text(
                    question.hintVi!,
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: theme.colorScheme.onSurfaceVariant,
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ],
                const SizedBox(height: 16),
                if (question.questionType == 'fill_blank' ||
                    question.options.isEmpty)
                  TextField(
                    key: Key('weekly_quiz_fill_blank_${question.index}'),
                    controller: _fillBlankController,
                    textInputAction: TextInputAction.done,
                    onChanged: (val) =>
                        setState(() => _answers[question.questionId] = val),
                    decoration: InputDecoration(
                      hintText: 'weeklyRecap.fillBlankHint'.tr(),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                  )
                else
                  ...List.generate(question.options.length, (optIdx) {
                    final option = question.options[optIdx];
                    final isPicked = selected == option;
                    return Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: InkWell(
                        key: Key('weekly_quiz_opt_${question.index}_$optIdx'),
                        borderRadius: BorderRadius.circular(12),
                        onTap: () => setState(
                          () => _answers[question.questionId] = option,
                        ),
                        child: Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(14),
                          decoration: BoxDecoration(
                            color: isPicked
                                ? AppColors.primary.withValues(alpha: 0.14)
                                : (isDark
                                      ? theme.colorScheme.surfaceContainer
                                      : const Color(0xFFF8FAFC)),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(
                              color: isPicked
                                  ? AppColors.primary
                                  : theme.colorScheme.outlineVariant,
                              width: isPicked ? 1.8 : 1.0,
                            ),
                          ),
                          child: Row(
                            children: [
                              Icon(
                                isPicked
                                    ? Icons.radio_button_checked_rounded
                                    : Icons.radio_button_unchecked_rounded,
                                color: isPicked
                                    ? AppColors.primary
                                    : theme.colorScheme.onSurfaceVariant,
                                size: 20,
                              ),
                              const SizedBox(width: 10),
                              Expanded(
                                child: Text(
                                  option,
                                  style: theme.textTheme.bodyMedium?.copyWith(
                                    fontWeight: isPicked
                                        ? FontWeight.w700
                                        : FontWeight.w500,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                  }),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            if (idx > 0) ...[
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () {
                    setState(() => _currentQuestionIdx = idx - 1);
                    _syncFillBlankField();
                  },
                  icon: const Icon(Icons.arrow_back_rounded),
                  label: Text(
                    'weeklyRecap.previous'.tr(),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ),
              const SizedBox(width: 12),
            ],
            Expanded(
              child: !isLast
                  ? FilledButton.icon(
                      key: const Key('weekly_quiz_next_btn'),
                      onPressed: () {
                        setState(() => _currentQuestionIdx = idx + 1);
                        _syncFillBlankField();
                      },
                      icon: const Icon(Icons.arrow_forward_rounded),
                      label: Text(
                        'weeklyRecap.next'.tr(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    )
                  : FilledButton.icon(
                      key: const Key('weekly_quiz_submit_btn'),
                      onPressed: _isSubmittingQuiz ? null : _submitQuickQuiz,
                      icon: _isSubmittingQuiz
                          ? const SizedBox(
                              width: 16,
                              height: 16,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                color: Colors.white,
                              ),
                            )
                          : const Icon(Icons.check_circle_rounded),
                      label: Text(
                        _isSubmittingQuiz
                            ? 'weeklyRecap.submitting'.tr()
                            : 'weeklyRecap.submitQuiz'.tr(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildResultBody(BuildContext context) {
    final res = _quizResult;
    if (res == null) return const SizedBox.shrink();
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final greenFg = isDark ? const Color(0xFF86EFAC) : const Color(0xFF15803D);
    final redFg = isDark ? const Color(0xFFFCA5A5) : const Color(0xFFB91C1C);

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          key: const Key('weekly_quiz_result_summary_card'),
          elevation: 0,
          color: isDark ? theme.colorScheme.surfaceContainerHigh : Colors.white,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(18),
            side: BorderSide(color: AppColors.primary.withValues(alpha: 0.3)),
          ),
          child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'weeklyRecap.scoreLabel'.tr(
                    namedArgs: {
                      'correct': '${res.correctCount}',
                      'total': '${res.totalQuestions}',
                    },
                  ),
                  style: theme.textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w800,
                    color: AppColors.primary,
                  ),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    if (res.xpAwarded > 0)
                      Chip(
                        avatar: const Icon(
                          Icons.star_rounded,
                          color: AppColors.orange,
                          size: 18,
                        ),
                        label: Text(
                          'weeklyRecap.xpEarned'.tr(
                            namedArgs: {'xp': '${res.xpAwarded}'},
                          ),
                        ),
                      ),
                    if (res.loweredPriorityCount > 0)
                      Chip(
                        avatar: const Icon(
                          Icons.verified_rounded,
                          color: AppColors.greenSuccessBright,
                          size: 18,
                        ),
                        label: Text(
                          'weeklyRecap.mistakesResolved'.tr(
                            namedArgs: {'count': '${res.loweredPriorityCount}'},
                          ),
                        ),
                      ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(res.summaryVi, style: theme.textTheme.bodyMedium),
              ],
            ),
          ),
        ),
        const SizedBox(height: 14),
        ...res.results.map((item) {
          return Card(
            elevation: 0,
            margin: const EdgeInsets.only(bottom: 12),
            color: isDark
                ? theme.colorScheme.surfaceContainerHigh
                : Colors.white,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
              side: BorderSide(
                color: (item.isCorrect ? greenFg : redFg).withValues(
                  alpha: 0.35,
                ),
              ),
            ),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(
                        item.isCorrect
                            ? Icons.check_circle_rounded
                            : Icons.cancel_rounded,
                        color: item.isCorrect ? greenFg : redFg,
                        size: 20,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          '${'weeklyRecap.questionProgress'.tr(namedArgs: {'current': '${item.index}', 'total': '${res.totalQuestions}'})} • ${item.errorTitleVi}',
                          style: theme.textTheme.titleSmall?.copyWith(
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    item.prompt,
                    style: theme.textTheme.bodyMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '${'weeklyRecap.yourAnswer'.tr()}: ${item.userAnswer.isEmpty ? 'weeklyRecap.blankAnswer'.tr() : item.userAnswer}',
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: item.isCorrect ? greenFg : redFg,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  if (!item.isCorrect) ...[
                    const SizedBox(height: 4),
                    Text(
                      '${'weeklyRecap.correctAnswer'.tr()}: ${item.correctAnswer}',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: greenFg,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                  const SizedBox(height: 8),
                  Text(
                    '${'weeklyRecap.explanationLabel'.tr()}: ${item.explanationVi}',
                    style: theme.textTheme.bodySmall?.copyWith(height: 1.45),
                  ),
                  if (item.quickRuleVi.isNotEmpty) ...[
                    const SizedBox(height: 4),
                    Text(
                      '${'weeklyRecap.ruleLabel'.tr()}: ${item.quickRuleVi}',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: AppColors.primary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          );
        }),
        const SizedBox(height: 10),
        Row(
          children: [
            Expanded(
              child: OutlinedButton(
                onPressed: () {
                  setState(() => _step = _RecapStep.overview);
                  if (widget.initialRecap == null) {
                    _loadRecap();
                  }
                },
                child: Text(
                  'weeklyRecap.backToRecap'.tr(),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: FilledButton(
                onPressed: _isStartingQuiz ? null : _startQuickQuiz,
                child: Text(
                  'weeklyRecap.retakeQuiz'.tr(),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _MiniStatTile extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final String value;

  const _MiniStatTile({
    required this.icon,
    required this.color,
    required this.label,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: isDark
            ? theme.colorScheme.surfaceContainer
            : const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: theme.colorScheme.outlineVariant),
      ),
      child: Row(
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  label,
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ),
                Text(
                  value,
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
