import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Capsule telemetry pill for XP, Gems, Streak, and CEFR Level.
class OrbitStatPill extends StatelessWidget {
  const OrbitStatPill({
    super.key,
    required this.icon,
    required this.value,
    this.label,
    required this.accentColor,
    this.containerColor,
    this.textColor,
    this.onTap,
    this.compact = false,
  });

  final IconData icon;
  final String value;
  final String? label;
  final Color accentColor;
  final Color? containerColor;
  final Color? textColor;
  final VoidCallback? onTap;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final bg = containerColor ?? accentColor.withValues(alpha: 0.12);
    final fg = textColor ?? u.textPrimary;
    final radius = BorderRadius.circular(999);

    final content = Container(
      padding: EdgeInsets.symmetric(
        horizontal: compact ? 10 : 12,
        vertical: compact ? 6 : 8,
      ),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: radius,
        border: Border.all(
          color: accentColor.withValues(alpha: 0.28),
          width: 1.2,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: compact ? 15 : 17, color: accentColor),
          const SizedBox(width: 6),
          Text(
            value,
            style: Theme.of(context).textTheme.labelLarge?.copyWith(
              color: fg,
              fontWeight: FontWeight.w700,
              fontSize: compact ? 12 : 13,
              fontFeatures: const [FontFeature.tabularFigures()],
            ),
          ),
          if (label != null && label!.isNotEmpty) ...[
            const SizedBox(width: 4),
            Text(
              label!,
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: u.textMuted,
                fontWeight: FontWeight.w600,
                fontSize: compact ? 11 : 12,
              ),
            ),
          ],
        ],
      ),
    );

    if (onTap == null) return content;

    return Material(
      color: Colors.transparent,
      borderRadius: radius,
      child: InkWell(
        onTap: onTap,
        borderRadius: radius,
        child: content,
      ),
    );
  }
}
