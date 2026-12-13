import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Seasonal feature card for winter quests, holiday modules, and learning CTAs.
class ChristmasFeatureCard extends StatelessWidget {
  const ChristmasFeatureCard({
    super.key,
    required this.icon,
    required this.title,
    this.subtitle,
    this.badgeLabel,
    this.accentColor,
    this.containerColor,
    this.progress,
    this.trailing,
    this.onTap,
    this.borderRadius = 18,
  });

  final IconData icon;
  final String title;
  final String? subtitle;
  final String? badgeLabel;
  final Color? accentColor;
  final Color? containerColor;
  final double? progress;
  final Widget? trailing;
  final VoidCallback? onTap;
  final double borderRadius;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final effectiveAccent = accentColor ?? u.teal;
    final effectiveContainer = containerColor ?? u.tealContainer;
    final radius = BorderRadius.circular(borderRadius);

    return DecoratedBox(
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: radius,
        border: Border.all(
          color: u.isChristmasWinter
              ? effectiveAccent.withValues(alpha: 0.34)
              : u.borderSubtle,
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
      child: Material(
        color: Colors.transparent,
        borderRadius: radius,
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          borderRadius: radius,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      width: 44,
                      height: 44,
                      decoration: BoxDecoration(
                        color: effectiveContainer,
                        borderRadius: BorderRadius.circular(13),
                        border: Border.all(
                          color: effectiveAccent.withValues(alpha: 0.28),
                        ),
                      ),
                      child: Icon(icon, size: 22, color: effectiveAccent),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (badgeLabel != null && badgeLabel!.isNotEmpty) ...[
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 2,
                              ),
                              decoration: BoxDecoration(
                                color: u.christmasRedContainer,
                                borderRadius: BorderRadius.circular(999),
                              ),
                              child: Text(
                                badgeLabel!,
                                style: Theme.of(context).textTheme.labelSmall
                                    ?.copyWith(
                                      color: u.christmasRedText,
                                      fontWeight: FontWeight.w700,
                                      fontSize: 10.5,
                                    ),
                              ),
                            ),
                            const SizedBox(height: 4),
                          ],
                          Text(
                            title,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: Theme.of(context).textTheme.titleMedium
                                ?.copyWith(
                                  color: u.textPrimary,
                                  fontWeight: FontWeight.w700,
                                ),
                          ),
                          if (subtitle != null && subtitle!.isNotEmpty) ...[
                            const SizedBox(height: 2),
                            Text(
                              subtitle!,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.bodySmall
                                  ?.copyWith(
                                    color: u.textSecondary,
                                    height: 1.35,
                                  ),
                            ),
                          ],
                        ],
                      ),
                    ),
                    if (trailing != null) ...[
                      const SizedBox(width: 8),
                      trailing!,
                    ] else if (onTap != null) ...[
                      const SizedBox(width: 8),
                      Icon(
                        Icons.chevron_right_rounded,
                        color: u.textMuted,
                      ),
                    ],
                  ],
                ),
                if (progress != null) ...[
                  const SizedBox(height: 12),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(999),
                    child: LinearProgressIndicator(
                      value: progress!.clamp(0.0, 1.0),
                      minHeight: 6,
                      backgroundColor: u.surfaceAlt,
                      valueColor: AlwaysStoppedAnimation<Color>(
                        effectiveAccent,
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
