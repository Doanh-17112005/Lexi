import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/christmas_background_scaffold.dart';
import 'package:lexilingo_app/core/widgets/seasonal/otter_mascot_widget.dart';

/// Reusable empty state widget with an original Lexi Universe illustration and optional action CTA.
class EmptyStateWidget extends StatelessWidget {
  final IconData icon;
  final String title;
  final String? description;
  final String? actionLabel;
  final VoidCallback? onAction;
  final Color? iconColor;
  final double iconSize;
  final LexiIllustrationSceneType? scene;
  final bool showCues;

  const EmptyStateWidget({
    super.key,
    required this.icon,
    required this.title,
    this.description,
    this.actionLabel,
    this.onAction,
    this.iconColor,
    this.iconSize = 80,
    this.scene,
    this.showCues = false,
  });

  static bool _isLegacyFactoryColor(Color? color) {
    return color == AppColors.primary ||
        color == AppColors.greenSuccessBright ||
        color == AppColors.orange ||
        color == AppColors.purple ||
        color == AppColors.teal ||
        color == AppColors.errorBright;
  }

  Color _resolveAccent(UniverseTokens u) {
    if (!u.isChristmasWinter) {
      return iconColor ?? u.teal;
    }
    if (iconColor == null ||
        iconColor == AppColors.primary ||
        iconColor == AppColors.greenSuccessBright ||
        iconColor == AppColors.teal) {
      return u.teal;
    }
    if (iconColor == AppColors.errorBright) {
      return u.coral;
    }
    if (iconColor == AppColors.orange) {
      return u.amber;
    }
    if (iconColor == AppColors.purple) {
      return u.teal;
    }
    return iconColor!;
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final resolvedAccent = _resolveAccent(u);
    final resolvedScene = scene ?? LexiIllustrationSceneType.emptyOrbit;
    final illustrationAccentOverride =
        isWinter && (iconColor == null || _isLegacyFactoryColor(iconColor))
            ? null
            : iconColor;

    final Widget illustrationStage = LexiLearningIllustration(
      scene: resolvedScene,
      showDefaultCues: showCues,
      accentColor: illustrationAccentOverride,
      borderRadius: BorderRadius.circular(20),
      height: (iconSize * 1.65).clamp(112.0, 168.0),
    );

    final Color buttonForeground = resolvedAccent == u.teal
        ? u.onTeal
        : (ThemeData.estimateBrightnessForColor(resolvedAccent) ==
                  Brightness.dark
              ? Colors.white
              : const Color(0xFF080F1E));

    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 440),
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (isWinter)
                Stack(
                  clipBehavior: Clip.none,
                  alignment: Alignment.bottomCenter,
                  children: [
                    DecoratedBox(
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(22),
                        border: Border.all(
                          color: u.amber.withValues(alpha: 0.42),
                          width: 1.5,
                        ),
                      ),
                      child: illustrationStage,
                    ),
                    Positioned(
                      left: -14,
                      bottom: -8,
                      child: IgnorePointer(
                        child: Image.asset(
                          ChristmasWonderlandArtwork.christmasTreeAsset,
                          height: 62,
                          fit: BoxFit.contain,
                          errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                        ),
                      ),
                    ),
                    Positioned(
                      right: -14,
                      bottom: -8,
                      child: IgnorePointer(
                        child: Image.asset(
                          ChristmasWonderlandArtwork.giftBoxesAsset,
                          width: 58,
                          height: 42,
                          fit: BoxFit.contain,
                          errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                        ),
                      ),
                    ),
                    Positioned(
                      bottom: -16,
                      child: Container(
                        padding: const EdgeInsets.all(3),
                        decoration: BoxDecoration(
                          color: u.surface,
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: u.amber.withValues(alpha: 0.7),
                            width: 1.5,
                          ),
                          boxShadow: [
                            BoxShadow(
                              color: u.shadowColor,
                              blurRadius: 8,
                              offset: const Offset(0, 2),
                            ),
                          ],
                        ),
                        child: const OtterMascotWidget(
                          expression: OtterExpression.encouraging,
                          santaCostume: true,
                          size: 36,
                        ),
                      ),
                    ),
                  ],
                )
              else
                illustrationStage,
              SizedBox(height: isWinter ? 28 : 20),
              Text(
                title,
                style: theme.textTheme.titleLarge?.copyWith(
                  color: u.textPrimary,
                  fontWeight: FontWeight.w700,
                ),
                textAlign: TextAlign.center,
              ),
              if (description != null) ...[
                const SizedBox(height: 8),
                Text(
                  description!,
                  style: theme.textTheme.bodyMedium?.copyWith(
                    color: u.textSecondary,
                    height: 1.4,
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
              if (actionLabel != null && onAction != null) ...[
                const SizedBox(height: 20),
                FilledButton.icon(
                  onPressed: onAction,
                  icon: Icon(icon, size: 18),
                  label: Text(
                    actionLabel!,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                  style: FilledButton.styleFrom(
                    backgroundColor: resolvedAccent,
                    foregroundColor: buttonForeground,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 22,
                      vertical: 12,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  /// Factory for empty course list
  factory EmptyStateWidget.courses() {
    return EmptyStateWidget(
      icon: Icons.school_outlined,
      title: 'emptyState.noCourses'.tr(),
      description: 'emptyState.noCoursesDesc'.tr(),
      iconColor: AppColors.primary,
      scene: LexiIllustrationSceneType.grammarCefr,
    );
  }

  /// Factory for empty vocabulary
  factory EmptyStateWidget.vocabulary({VoidCallback? onAdd}) {
    return EmptyStateWidget(
      icon: Icons.library_books_outlined,
      title: 'emptyState.noVocabulary'.tr(),
      description: 'emptyState.noVocabularyDesc'.tr(),
      actionLabel: onAdd != null ? 'emptyState.addWords'.tr() : null,
      onAction: onAdd,
      iconColor: AppColors.greenSuccessBright,
      scene: LexiIllustrationSceneType.vocabTopic,
    );
  }

  /// Factory for empty notifications
  factory EmptyStateWidget.notifications() {
    return EmptyStateWidget(
      icon: Icons.notifications_none_outlined,
      title: 'notifications.emptyTitle'.tr(),
      description: 'emptyState.allCaughtUp'.tr(),
      iconColor: AppColors.orange,
      scene: LexiIllustrationSceneType.emptyOrbit,
    );
  }

  /// Factory for empty chat history
  factory EmptyStateWidget.chatHistory({VoidCallback? onStartChat}) {
    return EmptyStateWidget(
      icon: Icons.chat_bubble_outline,
      title: 'emptyState.noConversations'.tr(),
      description: 'emptyState.noConversationsDesc'.tr(),
      actionLabel: onStartChat != null ? 'emptyState.startChat'.tr() : null,
      onAction: onStartChat,
      iconColor: AppColors.purple,
      scene: LexiIllustrationSceneType.lexiAi,
    );
  }

  /// Factory for empty search results
  factory EmptyStateWidget.searchResults({String? query}) {
    return EmptyStateWidget(
      icon: Icons.search_off,
      title: 'emptyState.noResults'.tr(),
      description: query != null
          ? 'emptyState.noResultsForQuery'.tr(namedArgs: {'query': query})
          : 'emptyState.noResultsDesc'.tr(),
      scene: LexiIllustrationSceneType.emptyOrbit,
    );
  }

  /// Factory for empty progress
  factory EmptyStateWidget.progress({VoidCallback? onStart}) {
    return EmptyStateWidget(
      icon: Icons.trending_up_outlined,
      title: 'emptyState.noProgress'.tr(),
      description: 'emptyState.noProgressDesc'.tr(),
      actionLabel: onStart != null ? 'course.startLearning'.tr() : null,
      onAction: onStart,
      iconColor: AppColors.teal,
      scene: LexiIllustrationSceneType.dailyPlanReview,
    );
  }

  /// Factory for network error
  factory EmptyStateWidget.networkError({VoidCallback? onRetry}) {
    return EmptyStateWidget(
      icon: Icons.wifi_off_outlined,
      title: 'errors.noInternet'.tr(),
      description: 'emptyState.noInternetDesc'.tr(),
      actionLabel: onRetry != null ? 'common.retry'.tr() : null,
      onAction: onRetry,
      iconColor: AppColors.errorBright,
      scene: LexiIllustrationSceneType.emptyOrbit,
    );
  }

  /// Factory for server error
  factory EmptyStateWidget.serverError({VoidCallback? onRetry}) {
    return EmptyStateWidget(
      icon: Icons.cloud_off_outlined,
      title: 'notifications.somethingWentWrong'.tr(),
      description: 'emptyState.serverErrorDesc'.tr(),
      actionLabel: onRetry != null ? 'common.retry'.tr() : null,
      onAction: onRetry,
      iconColor: AppColors.errorBright,
      scene: LexiIllustrationSceneType.emptyOrbit,
    );
  }
}
