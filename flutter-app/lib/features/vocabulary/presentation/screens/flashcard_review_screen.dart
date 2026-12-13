import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/features/vocabulary/data/services/flashcard_status_service.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/review_session_entity.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/flashcard_widget.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/review_quality_buttons.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/session_header.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/session_complete_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/vocabulary_speaking_practice_screen.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/tts_speed_selector.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

/// Flashcard Review Screen (Presentation Layer)
/// Interactive flashcard review with animations
/// Clean Code: Single responsibility - handles review UI only
class FlashcardReviewScreen extends StatefulWidget {
  const FlashcardReviewScreen({super.key});

  @override
  State<FlashcardReviewScreen> createState() => _FlashcardReviewScreenState();
}

class _FlashcardReviewScreenState extends State<FlashcardReviewScreen>
    with SingleTickerProviderStateMixin {
  late AnimationController _slideController;
  late Animation<Offset> _slideAnimation;

  @override
  void initState() {
    super.initState();
    _slideController = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    );
    _slideAnimation =
        Tween<Offset>(begin: Offset.zero, end: const Offset(-1.5, 0)).animate(
          CurvedAnimation(parent: _slideController, curve: Curves.easeInOut),
        );

    // Start review session
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final provider = context.read<FlashcardProvider>();
      if (!provider.hasSession) {
        provider.startReviewSession();
      }
    });
  }

  @override
  void dispose() {
    _slideController.dispose();
    super.dispose();
  }

  Future<void> _handleReview(ReviewQuality quality) async {
    final provider = context.read<FlashcardProvider>();

    // Animate card sliding out
    await _slideController.forward();

    // Submit review
    await provider.submitReview(quality);

    // Check if session is complete
    if (provider.currentSession?.isCompleted ?? false) {
      if (mounted) {
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(
            builder: (_) =>
                SessionCompleteScreen(session: provider.currentSession!),
          ),
        );
      }
      return;
    }

    // Reset animation for next card
    _slideController.reset();
  }

  void _openSpeakingPractice() {
    final provider = context.read<FlashcardProvider>();
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ChangeNotifierProvider.value(
          value: provider,
          child: const VocabularySpeakingPracticeScreen(),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : Theme.of(context).scaffoldBackgroundColor,
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () {
            final provider = context.read<FlashcardProvider>();
            if (!provider.hasSession) {
              _exitReviewScreen(context, provider);
              return;
            }
            _showExitDialog(context);
          },
        ),
        title: Text(
          'flashcard.reviewSessionTitle'.tr(),
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
        ),
        centerTitle: true,
        actions: [
          IconButton(
            tooltip: 'flashcard.savedWordsTooltip'.tr(),
            icon: const Icon(Icons.bookmarks_outlined),
            onPressed: () => _showSavedWordsSheet(context),
          ),
          IconButton(
            tooltip: 'flashcard.freshDailyDeckTooltip'.tr(),
            icon: const Icon(Icons.refresh_rounded),
            onPressed: () => context
                .read<FlashcardProvider>()
                .startReviewSession(forceDailyFresh: true),
          ),
          IconButton(
            tooltip: 'lesson.exercise.speakingTitle'.tr(),
            icon: const Icon(Icons.mic_none_rounded),
            onPressed: _openSpeakingPractice,
          ),
          // TTS Speed Control Button
          const TtsSpeedButton(),
          const SizedBox(width: 8),
        ],
      ),
      body: Consumer<FlashcardProvider>(
        builder: (context, provider, child) {
          // Loading state
          if (provider.isLoading && !provider.hasSession) {
            return LoadingScreen(message: 'flashcard.loadingVocabulary'.tr());
          }

          // Error state
          if (provider.errorMessage != null) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(
                      Icons.error_outline,
                      size: 64,
                      color: AppColors.orange,
                    ),
                    const SizedBox(height: 16),
                    Text(
                      provider.errorMessage!,
                      textAlign: TextAlign.center,
                      style: const TextStyle(fontSize: 16),
                    ),
                    const SizedBox(height: 24),
                    ElevatedButton(
                      onPressed: () {
                        provider.clearError();
                        provider.startReviewSession();
                      },
                      child: Text('flashcard.tryAgain'.tr()),
                    ),
                  ],
                ),
              ),
            );
          }

          // No session
          if (!provider.hasSession) {
            return Center(
              child: Text('flashcard.noReviewSessionAvailable'.tr()),
            );
          }

          final session = provider.currentSession!;
          final currentCard = session.currentCard;

          if (currentCard == null) {
            if (!session.isCompleted) {
              // Loaded cards exhausted while background preload is still running
              return const Center(
                child: CircularProgressIndicator(strokeWidth: 3),
              );
            }
            return Center(child: Text('flashcard.sessionComplete'.tr()));
          }

          return SafeArea(
            child: Column(
              children: [
                // Session Header (Progress, Stats)
                if (u.isChristmasWinter)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 4, 16, 0),
                    child: Row(
                      children: [
                        WinterProgressRing(
                          progress: session.progress,
                          size: 46,
                          strokeWidth: 4.5,
                          progressColor: u.pineGreen,
                          centerChild: OtterMascotWidget(
                            expression: provider.isCardFlipped
                                ? OtterExpression.happy
                                : OtterExpression.encouraging,
                            santaCostume: true,
                            size: 28,
                          ),
                        ),
                        const SizedBox(width: 8),
                        Expanded(child: SessionHeader(session: session)),
                      ],
                    ),
                  )
                else
                  SessionHeader(session: session),

                // Mastery Status Quick Toggle ("Đã thuộc" / "Chưa thuộc")
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 6),
                  child: Builder(
                    builder: (context) {
                      final status = provider.getCardStatus(
                        currentCard.vocabularyItem.id,
                      );
                      final isMastered =
                          status == FlashcardMasteryStatus.mastered;
                      final isLearning =
                          status == FlashcardMasteryStatus.learning;
                      return Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          FilterChip(
                            selected: isMastered,
                            label: Text('flashcard.statusMastered'.tr()),
                            avatar: Icon(
                              Icons.check_circle_outline_rounded,
                              size: 16,
                              color: isMastered
                                  ? Colors.white
                                  : AppColors.greenSuccess,
                            ),
                            selectedColor: AppColors.greenSuccess,
                            labelStyle: TextStyle(
                              fontWeight: FontWeight.w600,
                              color: isMastered ? Colors.white : null,
                            ),
                            onSelected: (_) {
                              provider.markCardStatus(
                                currentCard,
                                FlashcardMasteryStatus.mastered,
                              );
                            },
                          ),
                          const SizedBox(width: 10),
                          FilterChip(
                            selected: isLearning,
                            label: Text('flashcard.statusLearning'.tr()),
                            avatar: Icon(
                              Icons.bookmark_border_rounded,
                              size: 16,
                              color: isLearning
                                  ? Colors.white
                                  : AppColors.orange,
                            ),
                            selectedColor: AppColors.orange,
                            labelStyle: TextStyle(
                              fontWeight: FontWeight.w600,
                              color: isLearning ? Colors.white : null,
                            ),
                            onSelected: (_) {
                              provider.markCardStatus(
                                currentCard,
                                FlashcardMasteryStatus.learning,
                              );
                            },
                          ),
                        ],
                      );
                    },
                  ),
                ),

                // Flashcard — fixed position, never shifts when buttons appear
                Expanded(
                  child: Align(
                    alignment: const Alignment(0, -0.15),
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 20),
                      child: SlideTransition(
                        position: _slideAnimation,
                        child: FlashcardWidget(
                          card: currentCard,
                          isFlipped: provider.isCardFlipped,
                          onTap: () {
                            provider.flipCard();
                          },
                        ),
                      ),
                    ),
                  ),
                ),

                // Review Quality Buttons — always occupies space to keep card fixed
                Visibility(
                  visible: provider.isCardFlipped,
                  maintainSize: true,
                  maintainAnimation: true,
                  maintainState: true,
                  child: AnimatedSlide(
                    offset: provider.isCardFlipped
                        ? Offset.zero
                        : const Offset(0, 0.3),
                    duration: const Duration(milliseconds: 300),
                    curve: Curves.easeOutCubic,
                    child: AnimatedOpacity(
                      opacity: provider.isCardFlipped ? 1.0 : 0.0,
                      duration: const Duration(milliseconds: 250),
                      child: ReviewQualityButtons(
                        onQualitySelected: _handleReview,
                        isLoading: provider.isLoading,
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 16),
              ],
            ),
          );
        },
      ),
    );
  }

  void _showSavedWordsSheet(BuildContext context) {
    final provider = context.read<FlashcardProvider>();
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (sheetCtx) {
        var filter = 'all';
        return StatefulBuilder(
          builder: (ctx, setModalState) {
            final all = provider.statusMap.values.toList()
              ..sort((a, b) => b.updatedAt.compareTo(a.updatedAt));
            final filtered = all.where((item) {
              if (filter == 'mastered') {
                return item.status == FlashcardMasteryStatus.mastered;
              }
              if (filter == 'learning') {
                return item.status == FlashcardMasteryStatus.learning;
              }
              return true;
            }).toList();

            return DraggableScrollableSheet(
              expand: false,
              initialChildSize: 0.65,
              maxChildSize: 0.9,
              minChildSize: 0.4,
              builder: (_, scrollController) => Padding(
                padding: const EdgeInsets.fromLTRB(16, 16, 16, 24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            'flashcard.savedWordsTitle'.tr(),
                            style: const TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.close),
                          onPressed: () => Navigator.pop(sheetCtx),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      children: [
                        ChoiceChip(
                          label: Text(
                            '${'vocabulary.filterAll'.tr()} (${all.length})',
                          ),
                          selected: filter == 'all',
                          onSelected: (_) => setModalState(() => filter = 'all'),
                        ),
                        ChoiceChip(
                          label: Text(
                            '${'flashcard.statusMastered'.tr()} (${provider.masteredCards.length})',
                          ),
                          selected: filter == 'mastered',
                          onSelected: (_) =>
                              setModalState(() => filter = 'mastered'),
                        ),
                        ChoiceChip(
                          label: Text(
                            '${'flashcard.statusLearning'.tr()} (${provider.learningCards.length})',
                          ),
                          selected: filter == 'learning',
                          onSelected: (_) =>
                              setModalState(() => filter = 'learning'),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Expanded(
                      child: filtered.isEmpty
                          ? Center(
                              child: Text(
                                'flashcard.savedWordsEmpty'.tr(),
                                style: const TextStyle(color: Colors.grey),
                              ),
                            )
                          : ListView.separated(
                              controller: scrollController,
                              itemCount: filtered.length,
                              separatorBuilder: (_, __) =>
                                  const Divider(height: 1),
                              itemBuilder: (_, index) {
                                final item = filtered[index];
                                final mastered = item.status ==
                                    FlashcardMasteryStatus.mastered;
                                return ListTile(
                                  leading: Icon(
                                    mastered
                                        ? Icons.check_circle_rounded
                                        : Icons.bookmark_rounded,
                                    color: mastered
                                        ? AppColors.greenSuccess
                                        : AppColors.orange,
                                  ),
                                  title: Text(
                                    item.word,
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                    ),
                                  ),
                                  subtitle: item.meaning.isNotEmpty
                                      ? Text(item.meaning)
                                      : null,
                                  trailing: Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      SpeakIconButton(
                                        text: item.word,
                                        size: 18,
                                        color: AppColors.primary,
                                      ),
                                      const SizedBox(width: 8),
                                      Text(
                                        mastered
                                            ? 'flashcard.statusMastered'.tr()
                                            : 'flashcard.statusLearning'.tr(),
                                        style: TextStyle(
                                          fontSize: 12,
                                          fontWeight: FontWeight.w600,
                                          color: mastered
                                              ? AppColors.greenSuccess
                                              : AppColors.orange,
                                        ),
                                      ),
                                    ],
                                  ),
                                );
                              },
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
  }

  void _exitReviewScreen(BuildContext context, FlashcardProvider provider) {
    provider.endSession();
    final navigator = Navigator.of(context);
    if (navigator.canPop()) {
      navigator.pop();
    } else {
      navigator.pushReplacementNamed('/');
    }
  }

  void _showExitDialog(BuildContext context) {
    final provider = context.read<FlashcardProvider>();
    final navigator = Navigator.of(context);
    showDialog(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: Text('flashcard.exitReviewTitle'.tr()),
        content: Text('flashcard.exitReviewMessage'.tr()),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(),
            child: Text('common.cancel'.tr()),
          ),
          TextButton(
            onPressed: () {
              provider.endSession();
              Navigator.of(dialogContext).pop(); // Close dialog
              if (navigator.canPop()) {
                navigator.pop(); // Close screen
              } else {
                navigator.pushReplacementNamed('/');
              }
            },
            child: Text(
              'lesson.exit'.tr(),
              style: TextStyle(color: AppColors.errorBright),
            ),
          ),
        ],
      ),
    );
  }
}
