import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/vocabulary/data/models/vocabulary_tags.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:lexilingo_app/features/vocabulary/domain/repositories/vocabulary_repository.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';

/// Full-screen Word of the Day view.
/// Receives [VocabularyItemEntity] via Navigator arguments.
class WordOfDayScreen extends StatefulWidget {
  const WordOfDayScreen({super.key});

  @override
  State<WordOfDayScreen> createState() => _WordOfDayScreenState();
}

class _WordOfDayScreenState extends State<WordOfDayScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _entrance;
  late final Animation<double> _fade;
  late final Animation<Offset> _slide;
  bool _addedToCollection = false;

  @override
  void initState() {
    super.initState();
    _entrance = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 600),
    );
    _fade = CurvedAnimation(parent: _entrance, curve: Curves.easeOut);
    _slide = Tween<Offset>(
      begin: const Offset(0, 0.08),
      end: Offset.zero,
    ).animate(CurvedAnimation(parent: _entrance, curve: Curves.easeOutCubic));
    _entrance.forward();
  }

  @override
  void dispose() {
    _entrance.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final word = ModalRoute.of(context)?.settings.arguments as VocabularyItemEntity?;
    if (word == null) {
      return Scaffold(
        body: Center(child: Text('vocabulary.noWordAvailable'.tr())),
      );
    }

    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final localizedTranslation = word.getTranslation(
      context.locale.languageCode,
    );

    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
      appBar: AppBar(
        title: Text('vocabulary.wordOfTheDay'.tr()),
        backgroundColor: Colors.transparent,
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.share_rounded),
            onPressed: () => _share(word),
          ),
        ],
      ),
      body: FadeTransition(
        opacity: _fade,
        child: SlideTransition(
          position: _slide,
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 32),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Hero word block
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(24),
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: u.isChristmasWinter
                          ? [
                              u.midnightBlue,
                              Color.lerp(u.midnightBlue, u.pineGreen, 0.35)!,
                            ]
                          : AppColorRoles.primaryGradient(isDark),
                    ),
                    borderRadius: BorderRadius.circular(24),
                    border: u.isChristmasWinter
                        ? Border.all(
                            color: u.warmGold.withValues(alpha: 0.45),
                            width: 1.5,
                          )
                        : null,
                    boxShadow: [
                      BoxShadow(
                        color: (u.isChristmasWinter
                                ? u.midnightBlue
                                : AppColorRoles.primary(isDark))
                            .withValues(alpha: 0.25),
                        blurRadius: 20,
                        offset: const Offset(0, 8),
                      ),
                    ],
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          CefrBadge(
                            level: word.difficultyLevel,
                            onColored: true,
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              word.partOfSpeech,
                              style: TextStyle(
                                fontSize: 12,
                                color: Colors.white.withValues(alpha: 0.8),
                                fontStyle: FontStyle.italic,
                              ),
                            ),
                          ),
                          if (u.isChristmasWinter)
                            const OtterMascotWidget(
                              expression: OtterExpression.happy,
                              santaCostume: true,
                              size: 46,
                            ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.center,
                        children: [
                          Expanded(
                            child: Text(
                              word.word,
                              style: const TextStyle(
                                fontSize: 38,
                                fontWeight: FontWeight.w900,
                                color: Colors.white,
                                letterSpacing: -0.5,
                              ),
                            ),
                          ),
                          SpeakIconButton(
                            text: word.word,
                            color: Colors.white,
                            size: 26,
                          ),
                        ],
                      ),
                      if (word.pronunciation != null &&
                          word.pronunciation!.trim().isNotEmpty) ...[
                        const SizedBox(height: 4),
                        Text(
                          '/${word.pronunciation!.trim().replaceAll(RegExp(r'^/+|/+$'), '')}/',
                          style: TextStyle(
                            fontSize: 16,
                            color: Colors.white.withValues(alpha: 0.8),
                            fontStyle: FontStyle.italic,
                            fontFamilyFallback: const [
                              'Noto Sans',
                              'Segoe UI',
                              'Roboto',
                              'Arial',
                              'sans-serif',
                            ],
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                const SizedBox(height: 24),

                // Definition
                _Section(
                  title: 'vocabulary.definition'.tr(),
                  child: Text(
                    word.definition,
                    style: TextStyle(
                      fontSize: 15,
                      color: AppColorRoles.textPrimary(isDark),
                      height: 1.6,
                    ),
                  ),
                ),

                // Translation in the user's app language (hidden when the word
                // has no entry for that locale).
                if (localizedTranslation != null) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.translationLabel'.tr(),
                    child: Text(
                      localizedTranslation,
                      style: TextStyle(
                        fontSize: 15,
                        color: AppColorRoles.textPrimary(isDark),
                        height: 1.5,
                        fontStyle: FontStyle.italic,
                      ),
                    ),
                  ),
                ],

                // Example sentences
                if (word.examples.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.examples'.tr(),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: word.examples.map((example) {
                        return Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Container(
                                width: 4,
                                height: 4,
                                margin: const EdgeInsets.only(top: 8, right: 10),
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: AppColorRoles.primary(isDark),
                                ),
                              ),
                              Expanded(
                                child: Text(
                                  '"$example"',
                                  style: TextStyle(
                                    fontSize: 14,
                                    color: AppColorRoles.textSecondary(isDark),
                                    height: 1.5,
                                    fontStyle: FontStyle.italic,
                                  ),
                                ),
                              ),
                              SpeakIconButton(
                                text: example,
                                size: 18,
                                color: AppColorRoles.primary(isDark),
                              ),
                            ],
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                ],

                // Tags (filter out internal QA/provenance metadata)
                Builder(
                  builder: (context) {
                    final visibleTags = filterLearnerTopicTags(word.tags);
                    if (visibleTags.isEmpty) return const SizedBox.shrink();
                    return Padding(
                      padding: const EdgeInsets.only(top: 16),
                      child: Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: visibleTags.map((tag) {
                          return Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 10,
                              vertical: 4,
                            ),
                            decoration: BoxDecoration(
                              color: AppColorRoles.primary(
                                isDark,
                              ).withValues(alpha: 0.1),
                              borderRadius: BorderRadius.circular(99),
                            ),
                            child: Text(
                              '#$tag',
                              style: TextStyle(
                                fontSize: 11,
                                color: AppColorRoles.primary(isDark),
                                fontWeight: FontWeight.w500,
                              ),
                            ),
                          );
                        }).toList(),
                      ),
                    );
                  },
                ),

                if (word.senses.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.sensesLabel'.tr(),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: word.senses
                          .map(
                            (s) => Padding(
                              padding: const EdgeInsets.only(bottom: 4),
                              child: Text(
                                '• [${s['pos'] ?? ''}] ${s['en'] ?? ''} — ${s['vi'] ?? ''}',
                                style: TextStyle(
                                  fontSize: 14,
                                  color: AppColorRoles.textPrimary(isDark),
                                ),
                              ),
                            ),
                          )
                          .toList(),
                    ),
                  ),
                ],

                if (word.collocations.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.collocationsLabel'.tr(),
                    child: Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: word.collocations
                          .map((c) => Chip(label: Text(c)))
                          .toList(),
                    ),
                  ),
                ],

                if (word.synonyms.isNotEmpty || word.antonyms.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.synonymsAntonymsLabel'.tr(),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        if (word.synonyms.isNotEmpty)
                          Text(
                            '${'vocabulary.synonymsLabel'.tr()}: ${word.synonyms.join(', ')}',
                          ),
                        if (word.antonyms.isNotEmpty)
                          Padding(
                            padding: const EdgeInsets.only(top: 4),
                            child: Text(
                              '${'vocabulary.antonymsLabel'.tr()}: ${word.antonyms.join(', ')}',
                            ),
                          ),
                      ],
                    ),
                  ),
                ],

                if (word.memoryTip != null) ...[
                  const SizedBox(height: 16),
                  _Section(
                    title: 'vocabulary.memoryTipLabel'.tr(),
                    child: Text(
                      word.memoryTip!,
                      style: const TextStyle(fontStyle: FontStyle.italic),
                    ),
                  ),
                ],

                const SizedBox(height: 32),

                // Add to flashcards button
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    onPressed: _addedToCollection ? null : () => _addToCollection(context, word),
                    style: FilledButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                      ),
                    ),
                    icon: Icon(
                      _addedToCollection
                          ? Icons.check_circle_rounded
                          : Icons.bookmark_add_rounded,
                      size: 20,
                    ),
                    label: Text(
                      _addedToCollection
                          ? 'vocabulary.addedToFlashcardsShort'.tr()
                          : 'vocabulary.addToFlashcardsBtn'.tr(),
                      style: const TextStyle(
                        fontWeight: FontWeight.w700,
                        fontSize: 16,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Future<void> _addToCollection(
    BuildContext context,
    VocabularyItemEntity word,
  ) async {
    HapticFeedback.lightImpact();
    final repo = sl<VocabularyRepository>();
    final result = await repo.addToCollection(word.id);
    if (!context.mounted) return;
    result.fold(
      (failure) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              failure.message.isNotEmpty
                  ? failure.message
                  : 'vocabulary.saveWordFailed'.tr(),
            ),
            backgroundColor: AppColors.errorBright,
            behavior: SnackBarBehavior.floating,
            duration: const Duration(seconds: 2),
          ),
        );
      },
      (_) {
        setState(() => _addedToCollection = true);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('vocabulary.addedToFlashcards'.tr(namedArgs: {'word': word.word})),
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
            ),
            duration: const Duration(seconds: 2),
          ),
        );
      },
    );
  }

  void _share(VocabularyItemEntity word) {
    final text = '📖 Word of the Day: "${word.word}"\n'
        '${word.pronunciation != null ? '${word.pronunciation}\n' : ''}'
        '${word.definition}\n\n'
        'Learn English with LexiLingo!';
    Clipboard.setData(ClipboardData(text: text));
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('common.copiedToClipboard'.tr()),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        duration: const Duration(seconds: 2),
      ),
    );
  }
}

class _Section extends StatelessWidget {
  final String title;
  final Widget child;
  const _Section({required this.title, required this.child});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title.toUpperCase(),
          style: TextStyle(
            fontSize: 11,
            fontWeight: FontWeight.w700,
            color: AppColorRoles.textMuted(isDark),
            letterSpacing: 1.2,
          ),
        ),
        const SizedBox(height: 6),
        child,
      ],
    );
  }
}
