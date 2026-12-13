import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Festive milestone and achievement badge with Warm Gold / Pine Green accents.
class FestiveAchievementBadge extends StatelessWidget {
  const FestiveAchievementBadge({
    super.key,
    required this.title,
    this.subtitle,
    this.icon = Icons.workspace_premium_rounded,
    this.isUnlocked = true,
    this.tierLabel,
    this.accentColor,
    this.onTap,
  });

  final String title;
  final String? subtitle;
  final IconData icon;
  final bool isUnlocked;
  final String? tierLabel;
  final Color? accentColor;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final circleAccent = isUnlocked
        ? (accentColor ?? u.warmGold)
        : u.textMuted;
    final cardAccent = isUnlocked
        ? (accentColor ?? u.amber)
        : u.textMuted;
    final pillBg = isUnlocked ? u.warmGoldContainer : u.surfaceAlt;
    final pillFg = isUnlocked ? u.warmGoldText : u.textMuted;
    final radius = BorderRadius.circular(18);

    return DecoratedBox(
      decoration: BoxDecoration(
        color: isUnlocked ? u.surface : u.surfaceAlt,
        borderRadius: radius,
        border: Border.all(
          color: isUnlocked
              ? cardAccent.withValues(alpha: 0.55)
              : u.borderSubtle,
          width: 1.5,
        ),
        boxShadow: isUnlocked
            ? [
                BoxShadow(
                  color: u.shadowColor,
                  blurRadius: 14,
                  offset: const Offset(0, 5),
                ),
              ]
            : const [],
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: radius,
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          borderRadius: radius,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: isUnlocked
                        ? (u.isChristmasWinter ? u.midnightBlue : u.heroSurface)
                        : u.surface,
                    border: Border.all(
                      color: isUnlocked
                          ? circleAccent
                          : u.borderStrong,
                      width: 2,
                    ),
                  ),
                  child: Icon(
                    icon,
                    size: 24,
                    color: isUnlocked ? circleAccent : u.textMuted,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      if (tierLabel != null && tierLabel!.isNotEmpty) ...[
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 2,
                          ),
                          decoration: BoxDecoration(
                            color: pillBg,
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            tierLabel!,
                            style: Theme.of(context).textTheme.labelSmall
                                ?.copyWith(
                                  color: pillFg,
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
                        style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          color: isUnlocked ? u.textPrimary : u.textSecondary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      if (subtitle != null && subtitle!.isNotEmpty) ...[
                        const SizedBox(height: 2),
                        Text(
                          subtitle!,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: isUnlocked ? u.textSecondary : u.textMuted,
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
      ),
    );
  }
}
