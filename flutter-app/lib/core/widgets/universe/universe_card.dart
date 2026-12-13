import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

enum UniverseCardVariant { standard, recessed, hero, highlighted }

/// Architectural surface card implementing the LexiLingo Universe design system.
class UniverseCard extends StatelessWidget {
  const UniverseCard({
    super.key,
    required this.child,
    this.variant = UniverseCardVariant.standard,
    this.padding = const EdgeInsets.all(20),
    this.borderRadius = 22,
    this.accentColor,
    this.onTap,
    this.showShadow = true,
  });

  final Widget child;
  final UniverseCardVariant variant;
  final EdgeInsetsGeometry padding;
  final double borderRadius;
  final Color? accentColor;
  final VoidCallback? onTap;
  final bool showShadow;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    final Color fillColor;
    final Color borderColor;
    final List<BoxShadow> shadows;

    switch (variant) {
      case UniverseCardVariant.standard:
        fillColor = u.isChristmasWinter ? u.frostedSurface : u.surface;
        borderColor = u.isChristmasWinter ? u.frostBorder : u.borderSubtle;
        shadows = showShadow
            ? [
                BoxShadow(
                  color: u.shadowColor,
                  blurRadius: 16,
                  offset: const Offset(0, 6),
                ),
              ]
            : const [];
      case UniverseCardVariant.recessed:
        fillColor = u.isChristmasWinter ? u.frostedSurfaceAlt : u.surfaceAlt;
        borderColor = u.isChristmasWinter ? u.frostBorder : u.borderSubtle;
        shadows = const [];
      case UniverseCardVariant.hero:
        fillColor = u.heroSurface;
        borderColor = u.isChristmasWinter
            ? u.warmGold.withValues(alpha: 0.38)
            : u.heroSurfaceBorder;
        shadows = showShadow
            ? [
                BoxShadow(
                  color: u.shadowColor,
                  blurRadius: 24,
                  offset: const Offset(0, 10),
                ),
              ]
            : const [];
      case UniverseCardVariant.highlighted:
        fillColor = u.isChristmasWinter ? u.frostedSurface : u.surface;
        borderColor = (accentColor ?? u.teal).withValues(alpha: 0.48);
        shadows = showShadow
            ? [
                BoxShadow(
                  color: (accentColor ?? u.teal).withValues(alpha: 0.08),
                  blurRadius: 18,
                  offset: const Offset(0, 6),
                ),
              ]
            : const [];
    }

    final radius = BorderRadius.circular(borderRadius);

    return DecoratedBox(
      decoration: BoxDecoration(
        color: fillColor,
        borderRadius: radius,
        border: Border.all(color: borderColor, width: 1.5),
        boxShadow: shadows,
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: radius,
        clipBehavior: Clip.antiAlias,
        child: onTap != null
            ? InkWell(
                onTap: onTap,
                borderRadius: radius,
                child: Padding(padding: padding, child: child),
              )
            : Padding(padding: padding, child: child),
      ),
    );
  }
}
