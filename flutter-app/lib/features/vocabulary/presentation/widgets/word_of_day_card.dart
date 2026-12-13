import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/game_icon.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/skeleton_loading.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocabulary_item_entity.dart';
import 'package:easy_localization/easy_localization.dart';

/// Compact home-screen card for the Word of the Day.
/// Navigates to the full word screen on tap.
class WordOfDayCard extends StatelessWidget {
  const WordOfDayCard({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<HomeProvider>(
      builder: (context, provider, _) {
        if (provider.isLoadingWordOfDay) {
          return const Padding(
            padding: EdgeInsets.symmetric(horizontal: 16),
            child: SkeletonBox(height: 88, borderRadius: 20),
          );
        }
        final word = provider.wordOfDay;
        if (word == null) return const SizedBox.shrink();
        return _WordCard(word: word);
      },
    );
  }
}

class _WordCard extends StatelessWidget {
  final VocabularyItemEntity word;
  const _WordCard({required this.word});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: () => Navigator.of(context).pushNamed(
            '/vocabulary/word-of-day',
            arguments: word,
          ),
          borderRadius: BorderRadius.circular(22),
          child: Ink(
            decoration: BoxDecoration(
              color: u.surface,
              borderRadius: BorderRadius.circular(22),
              border: Border.all(
                color: u.isChristmasWinter
                    ? u.warmGold.withValues(alpha: 0.55)
                    : u.amber.withValues(alpha: 0.42),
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
            padding: const EdgeInsets.all(18),
            child: Row(
              children: [
                // Icon / Winter Mascot
                if (u.isChristmasWinter)
                  const OtterMascotWidget(
                    expression: OtterExpression.happy,
                    santaCostume: true,
                    size: 44,
                  )
                else
                  Container(
                    width: 44,
                    height: 44,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: u.amberContainer,
                    ),
                    child: const AppGameIcon(
                      GameIcon.sparkle,
                      size: 22,
                    ),
                  ),
                const SizedBox(width: 14),

                // Word + definition
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Flexible(
                            child: Text(
                              'vocabulary.wordOfTheDay'.tr(),
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                fontSize: 10.5,
                                fontWeight: FontWeight.w700,
                                color: u.amberText,
                                letterSpacing: 0.6,
                              ),
                            ),
                          ),
                          const SizedBox(width: 8),
                          CefrBadge(
                            level: word.difficultyLevel,
                            size: CefrBadgeSize.small,
                          ),
                        ],
                      ),
                      const SizedBox(height: 3),
                      Text(
                        word.word,
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.w800,
                          color: u.textPrimary,
                        ),
                      ),
                      if (word.pronunciation != null) ...[
                        const SizedBox(height: 1),
                        Text(
                          word.pronunciation!,
                          style: TextStyle(
                            fontSize: 11.5,
                            color: u.textMuted,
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
                      const SizedBox(height: 3),
                      Text(
                        word.definition,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontSize: 12.5,
                          color: u.textSecondary,
                        ),
                      ),
                    ],
                  ),
                ),
                Icon(
                  Icons.arrow_forward_ios_rounded,
                  size: 14,
                  color: u.textMuted,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
