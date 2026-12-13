import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/otter_mascot_widget.dart';

/// Seasonal empty state card pairing [OtterMascotWidget] (or its crisp blue
/// Lexi book emblem placeholder until approved otter art is supplied) with an
/// optional action button.
class WinterEmptyState extends StatelessWidget {
  const WinterEmptyState({
    super.key,
    required this.title,
    this.description,
    this.actionLabel,
    this.onAction,
    this.actionIcon = Icons.auto_awesome_rounded,
    this.mascotExpression = OtterExpression.encouraging,
    this.santaCostume = true,
    this.showMascot = true,
    this.mascotSize = 84,
  });

  final String title;
  final String? description;
  final String? actionLabel;
  final VoidCallback? onAction;
  final IconData actionIcon;
  final OtterExpression mascotExpression;
  final bool santaCostume;
  final bool showMascot;
  final double mascotSize;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final theme = Theme.of(context);

    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 440),
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (showMascot) ...[
                OtterMascotWidget(
                  expression: mascotExpression,
                  santaCostume: santaCostume,
                  size: mascotSize,
                ),
                const SizedBox(height: 18),
              ],
              Text(
                title,
                textAlign: TextAlign.center,
                style: theme.textTheme.titleLarge?.copyWith(
                  color: u.textPrimary,
                  fontWeight: FontWeight.w700,
                ),
              ),
              if (description != null && description!.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text(
                  description!,
                  textAlign: TextAlign.center,
                  style: theme.textTheme.bodyMedium?.copyWith(
                    color: u.textSecondary,
                    height: 1.4,
                  ),
                ),
              ],
              if (actionLabel != null && onAction != null) ...[
                const SizedBox(height: 20),
                FilledButton.icon(
                  onPressed: onAction,
                  icon: Icon(actionIcon, size: 18),
                  label: Text(
                    actionLabel!,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                  style: FilledButton.styleFrom(
                    backgroundColor: u.teal,
                    foregroundColor: u.onTeal,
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
}
