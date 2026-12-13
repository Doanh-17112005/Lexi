import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/christmas_background_scaffold.dart';

/// Seasonal Midnight Blue hero card with frosted border, illustrated hero
/// tree/village artwork on the right flank, and warm gold accents.
class WinterHeroCard extends StatelessWidget {
  const WinterHeroCard({
    super.key,
    required this.title,
    this.subtitle,
    this.badgeLabel,
    this.badgeIcon = Icons.ac_unit_rounded,
    this.leading,
    this.trailing,
    this.actionLabel,
    this.onActionTap,
    this.onTap,
    this.child,
    this.padding = const EdgeInsets.all(20),
    this.borderRadius = 22,
  });

  final String title;
  final String? subtitle;
  final String? badgeLabel;
  final IconData badgeIcon;
  final Widget? leading;
  final Widget? trailing;
  final String? actionLabel;
  final VoidCallback? onActionTap;
  final VoidCallback? onTap;
  final Widget? child;
  final EdgeInsetsGeometry padding;
  final double borderRadius;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final radius = BorderRadius.circular(borderRadius);
    final baseSurface = u.isChristmasWinter ? u.midnightBlue : u.heroSurface;
    final borderColor = u.isChristmasWinter
        ? u.warmGold.withValues(alpha: 0.35)
        : u.heroSurfaceBorder;

    final gradientColors = u.isChristmasWinter
        ? [
            baseSurface,
            Color.lerp(baseSurface, u.pineGreen, 0.24)!,
          ]
        : [
            baseSurface,
            Color.lerp(baseSurface, u.heroSurfaceBorder, 0.25)!,
          ];

    return DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: gradientColors,
        ),
        borderRadius: radius,
        border: Border.all(color: borderColor, width: 1.5),
        boxShadow: [
          BoxShadow(
            color: u.shadowColor,
            blurRadius: 24,
            offset: const Offset(0, 10),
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
          child: Stack(
            children: [
              if (u.isChristmasWinter)
                Positioned.fill(
                  child: IgnorePointer(
                    child: Image.asset(
                      ChristmasWonderlandArtwork.heroBannerAsset,
                      fit: BoxFit.cover,
                      alignment: Alignment.centerRight,
                      errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                    ),
                  ),
                ),
              if (u.isChristmasWinter)
                Positioned.fill(
                  child: IgnorePointer(
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.centerLeft,
                          end: Alignment.centerRight,
                          colors: [
                            baseSurface.withValues(alpha: 0.90),
                            baseSurface.withValues(alpha: 0.72),
                            baseSurface.withValues(alpha: 0.18),
                          ],
                          stops: const [0.0, 0.56, 1.0],
                        ),
                      ),
                    ),
                  ),
                ),
              if (u.isChristmasWinter && MediaQuery.sizeOf(context).width >= 520)
                Positioned(
                  right: 12,
                  bottom: 0,
                  child: IgnorePointer(
                    child: Opacity(
                      opacity: 0.92,
                      child: Image.asset(
                        ChristmasWonderlandArtwork.giftBoxesAsset,
                        width: 84,
                        height: 58,
                        fit: BoxFit.contain,
                        errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                      ),
                    ),
                  ),
                ),
              Padding(
                padding: padding,
                child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                if (badgeLabel != null && badgeLabel!.isNotEmpty) ...[
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 10,
                      vertical: 5,
                    ),
                    decoration: BoxDecoration(
                      color: u.warmGold.withValues(alpha: 0.16),
                      borderRadius: BorderRadius.circular(999),
                      border: Border.all(
                        color: u.warmGold.withValues(alpha: 0.42),
                      ),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(badgeIcon, size: 14, color: u.warmGold),
                        const SizedBox(width: 6),
                        Text(
                          badgeLabel!,
                          style: Theme.of(context).textTheme.labelSmall?.copyWith(
                            color: u.warmGold,
                            fontWeight: FontWeight.w700,
                            letterSpacing: 0.2,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
                Row(
                  crossAxisAlignment: CrossAxisAlignment.center,
                  children: [
                    if (leading != null) ...[
                      leading!,
                      const SizedBox(width: 14),
                    ],
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            title,
                            style: Theme.of(context).textTheme.titleLarge
                                ?.copyWith(
                                  color: u.heroTextPrimary,
                                  fontWeight: FontWeight.w800,
                                  height: 1.2,
                                ),
                          ),
                          if (subtitle != null && subtitle!.isNotEmpty) ...[
                            const SizedBox(height: 6),
                            Text(
                              subtitle!,
                              style: Theme.of(context).textTheme.bodyMedium
                                  ?.copyWith(
                                    color: u.heroTextSecondary,
                                    height: 1.38,
                                  ),
                            ),
                          ],
                        ],
                      ),
                    ),
                    if (trailing != null) ...[
                      const SizedBox(width: 12),
                      trailing!,
                    ],
                  ],
                ),
                if (child != null) ...[
                  const SizedBox(height: 14),
                  child!,
                ],
                if (actionLabel != null && onActionTap != null) ...[
                  const SizedBox(height: 16),
                  FilledButton.icon(
                    onPressed: onActionTap,
                    style: FilledButton.styleFrom(
                      backgroundColor:
                          u.isChristmasWinter ? u.christmasRed : u.teal,
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(
                        horizontal: 18,
                        vertical: 12,
                      ),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(14),
                      ),
                    ),
                    icon: const Icon(Icons.arrow_forward_rounded, size: 18),
                    label: Text(
                      actionLabel!,
                      style: const TextStyle(fontWeight: FontWeight.w700),
                    ),
                  ),
                ],
              ],
            ),
          ),
            ],
          ),
        ),
      ),
    );
  }
}
