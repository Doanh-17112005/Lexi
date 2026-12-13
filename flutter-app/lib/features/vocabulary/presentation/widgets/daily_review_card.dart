import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/game_icon.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/vocabulary/data/services/flashcard_status_service.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/quiz_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/flashcard_review_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/quiz_review_screen.dart';
import 'package:lexilingo_app/features/vocabulary/vocabulary_di.dart'
    as vocab_di;

/// Daily Review Card Widget
/// Shows due vocabulary count and starts review session
/// Clean Code: Single responsibility - display review status
class DailyReviewCard extends StatefulWidget {
  const DailyReviewCard({super.key});

  @override
  State<DailyReviewCard> createState() => _DailyReviewCardState();
}

class _DailyReviewCardState extends State<DailyReviewCard> {
  int _dueCount = 0;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadDueCount();
  }

  Future<void> _loadDueCount() async {
    var dueCount = 0;
    try {
      final result = await vocab_di
          .getIt<VocabularyRepository>()
          .getVocabularyStats();
      dueCount = result.fold(
        (failure) => 0,
        (stats) => stats['due_for_review'] as int? ?? 0,
      );
    } catch (_) {
      dueCount = 0;
    }
    if (mounted) {
      setState(() {
        _dueCount = dueCount;
        _isLoading = false;
      });
    }
  }

  void _startFlashcards() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ChangeNotifierProvider(
          create: (_) => vocab_di.getIt<FlashcardProvider>(),
          child: const FlashcardReviewScreen(),
        ),
      ),
    );
  }

  void _startQuiz() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ChangeNotifierProvider(
          create: (_) => vocab_di.getIt<QuizProvider>(),
          child: const QuizReviewScreen(),
        ),
      ),
    );
  }

  void _startReview() {
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'vocabQuiz.chooseMode'.tr(),
                style: const TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              _ReviewModeTile(
                icon: Icons.history_edu_rounded,
                title: 'Xem lại nội dung đã học hôm nay',
                subtitle:
                    'Xem toàn bộ từ vựng và bài đã ôn trong ngày hôm nay',
                onTap: () {
                  Navigator.of(sheetContext).pop();
                  _openTodayReviewList();
                },
              ),
              const SizedBox(height: 12),
              _ReviewModeTile(
                icon: Icons.quiz_rounded,
                title: 'vocabQuiz.modeQuizTitle'.tr(),
                subtitle: 'vocabQuiz.modeQuizSubtitle'.tr(),
                onTap: () {
                  Navigator.of(sheetContext).pop();
                  _startQuiz();
                },
              ),
              const SizedBox(height: 12),
              _ReviewModeTile(
                icon: Icons.style_rounded,
                title: 'vocabQuiz.modeFlashcardTitle'.tr(),
                subtitle: 'vocabQuiz.modeFlashcardSubtitle'.tr(),
                onTap: () {
                  Navigator.of(sheetContext).pop();
                  _startFlashcards();
                },
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _openTodayReviewList() async {
    final localItems = await FlashcardStatusService.getTodayLearnedItems();
    final now = DateTime.now();
    final todayItems = <Map<String, dynamic>>[...localItems];

    try {
      final collectionRes = await vocab_di
          .getIt<VocabularyRepository>()
          .getUserCollection(limit: 100);
      collectionRes.fold((_) {}, (list) {
        for (final uv in list) {
          final reviewed = uv.lastReviewedAt;
          if (reviewed != null &&
              reviewed.year == now.year &&
              reviewed.month == now.month &&
              reviewed.day == now.day) {
            final already = todayItems.any((e) => e['id'] == uv.vocabularyId);
            if (!already) {
              todayItems.add({
                'id': uv.vocabularyId,
                'title': uv.word ?? 'Từ vựng #${uv.vocabularyId.substring(0, uv.vocabularyId.length.clamp(0, 6))}',
                'subtitle': 'Lần ôn: ${uv.repetitions ?? 0} • Trạng thái: ${uv.status.name}',
                'type': 'vocabulary',
                'timestamp': reviewed.toIso8601String(),
              });
            }
          }
        }
      });
    } catch (_) {}

    if (!mounted) return;
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (ctx) => DraggableScrollableSheet(
        expand: false,
        initialChildSize: 0.65,
        maxChildSize: 0.9,
        minChildSize: 0.4,
        builder: (_, scrollController) => Padding(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Expanded(
                    child: Text(
                      'Nội dung đã học hôm nay',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  IconButton(
                    icon: const Icon(Icons.close),
                    onPressed: () => Navigator.pop(ctx),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Expanded(
                child: todayItems.isEmpty
                    ? const Center(
                        child: Text(
                          'Bạn chưa ôn từ vựng hoặc bài học nào hôm nay.\nHãy bắt đầu ngay bên dưới nhé!',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: Colors.grey),
                        ),
                      )
                    : ListView.separated(
                        controller: scrollController,
                        itemCount: todayItems.length,
                        separatorBuilder: (_, __) => const Divider(height: 1),
                        itemBuilder: (_, index) {
                          final item = todayItems[index];
                          return ListTile(
                            leading: const CircleAvatar(
                              child: Icon(Icons.check_rounded, size: 18),
                            ),
                            title: Text(
                              item['title']?.toString() ?? '',
                              style: const TextStyle(
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                            subtitle: Text(item['subtitle']?.toString() ?? ''),
                          );
                        },
                      ),
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () {
                        Navigator.pop(ctx);
                        _startFlashcards();
                      },
                      icon: const Icon(Icons.style_rounded, size: 18),
                      label: const Text('Ôn lại Flashcard'),
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: () {
                        Navigator.pop(ctx);
                        _startQuiz();
                      },
                      icon: const Icon(Icons.quiz_rounded, size: 18),
                      label: const Text('Làm Quiz lại'),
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

  void _handleCardTap() {
    if (_isLoading) return;
    _startReview();
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: _handleCardTap,
        borderRadius: BorderRadius.circular(22),
        child: Container(
          padding: const EdgeInsets.all(18),
          decoration: BoxDecoration(
            color: u.surface,
            borderRadius: BorderRadius.circular(22),
            border: Border.all(
              color: u.isChristmasWinter
                  ? u.warmGold.withValues(alpha: 0.42)
                  : u.teal.withValues(alpha: 0.42),
              width: 1.5,
            ),
            boxShadow: [
              BoxShadow(
                color: u.shadowColor,
                blurRadius: 16,
                offset: const Offset(0, 6),
              ),
            ],
          ),
          child: Row(
            children: [
              // Icon / Winter Mascot
              if (u.isChristmasWinter)
                WinterProgressRing(
                  progress: _dueCount == 0 ? 1.0 : 0.45,
                  size: 52,
                  strokeWidth: 4.5,
                  progressColor: u.pineGreen,
                  centerChild: OtterMascotWidget(
                    expression: _dueCount > 0
                        ? OtterExpression.encouraging
                        : OtterExpression.celebrating,
                    santaCostume: true,
                    size: 32,
                  ),
                )
              else
                Container(
                  width: 50,
                  height: 50,
                  decoration: BoxDecoration(
                    color: u.tealContainer,
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: const AppGameIcon(
                    GameIcon.flashcards,
                    size: 26,
                  ),
                ),

              const SizedBox(width: 14),

              // Content
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'home.dailyReview'.tr(),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 4),
                    _isLoading
                        ? SizedBox(
                            width: 100,
                            child: LinearProgressIndicator(
                              backgroundColor: u.surfaceAlt,
                              valueColor: AlwaysStoppedAnimation(u.teal),
                            ),
                          )
                        : Text(
                            _dueCount > 0
                                ? 'home.wordsWaiting'.tr(
                                    namedArgs: {'count': '$_dueCount'},
                                  )
                                : 'home.allCaughtUpTapToCheck'.tr(),
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: Theme.of(context).textTheme.bodySmall
                                ?.copyWith(
                                  color: u.textSecondary,
                                  fontSize: 13,
                                ),
                          ),
                  ],
                ),
              ),

              const SizedBox(width: 12),

              // Button (always accessible, even after completing today's due items)
              if (!_isLoading)
                FilledButton(
                  onPressed: _handleCardTap,
                  style: FilledButton.styleFrom(
                    backgroundColor: u.teal,
                    foregroundColor: u.onTeal,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 11,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  child: Text(
                    _dueCount > 0 ? 'home.startReview'.tr() : 'Xem lại',
                    style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ReviewModeTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _ReviewModeTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final accent = AppColorRoles.primary(isDark);
    return Material(
      color: isDark ? AppColors.surfaceDarkMuted : Colors.white,
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: theme.colorScheme.outlineVariant),
          ),
          child: Row(
            children: [
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: accent.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(icon, color: accent),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: const TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      subtitle,
                      style: TextStyle(
                        fontSize: 13,
                        color: theme.colorScheme.onSurfaceVariant,
                      ),
                    ),
                  ],
                ),
              ),
              Icon(
                Icons.chevron_right_rounded,
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
