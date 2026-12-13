import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_learning_illustrations.dart';

/// Reusable illustrated learning module card implementing the LexiLingo
/// Universe design system.
///
/// Combines a responsive top [LexiLearningIllustration] stage (custom vector
/// `CustomPainter` scene + optional floating [LexiIllustrationCue] mini-cards)
/// with an optional eyebrow badge, title, bounded description, optional real
/// metric footer chip, and interactive hover/focus CTA affordance.
///
/// Uses [MainAxisSize.min] and responsive constraints so it works safely inside
/// Desktop 3-col / 2-col grids, Tablet 2-col grids, and Mobile 1-col stacks
/// without `Expanded` unbounded-height crashes or `RenderFlex` overflows.
class LexiIllustratedCard extends StatefulWidget {
  const LexiIllustratedCard({
    super.key,
    required this.scene,
    required this.title,
    required this.description,
    this.badgeLabel,
    this.badgeIcon,
    this.metricLabel,
    this.metricIcon,
    this.ctaLabel = 'Explore',
    this.showCtaArrow = true,
    this.cues,
    this.showDefaultCues = true,
    this.accentColor,
    this.onTap,
    this.illustrationAspectRatio = 16 / 10,
    this.illustrationHeight,
    this.titleMaxLines = 2,
    this.descriptionMaxLines = 3,
    this.borderRadius = 22,
    this.compact = false,
    this.semanticLabel,
  });

  final LexiIllustrationSceneType scene;
  final String title;
  final String description;
  final String? badgeLabel;
  final IconData? badgeIcon;
  final String? metricLabel;
  final IconData? metricIcon;
  final String? ctaLabel;
  final bool showCtaArrow;
  final List<LexiIllustrationCue>? cues;
  final bool showDefaultCues;
  final Color? accentColor;
  final VoidCallback? onTap;
  final double illustrationAspectRatio;
  final double? illustrationHeight;
  final int titleMaxLines;
  final int descriptionMaxLines;
  final double borderRadius;
  final bool compact;
  final String? semanticLabel;

  @override
  State<LexiIllustratedCard> createState() => _LexiIllustratedCardState();
}

class _LexiIllustratedCardState extends State<LexiIllustratedCard> {
  bool _isHovered = false;
  bool _isFocused = false;

  bool get _isInteractive => widget.onTap != null;
  bool get _isHighlighted => _isInteractive && (_isHovered || _isFocused);

  String _composeSemanticLabel() {
    if (widget.semanticLabel != null && widget.semanticLabel!.isNotEmpty) {
      return widget.semanticLabel!;
    }
    return _joinSemanticParts([
      widget.badgeLabel,
      widget.title,
      widget.description,
      widget.metricLabel,
      if (_isInteractive) widget.ctaLabel,
    ]);
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final colorSpec = LexiSceneColorSpec.resolve(
      u,
      widget.scene,
      accentOverride: widget.accentColor,
    );

    final innerStageRadius = BorderRadius.circular(
      (widget.borderRadius - 6).clamp(12.0, 20.0),
    );
    final contentPad = widget.compact ? 14.0 : 16.0;

    final hasBadge =
        widget.badgeLabel != null && widget.badgeLabel!.trim().isNotEmpty;
    final hasMetric =
        widget.metricLabel != null && widget.metricLabel!.trim().isNotEmpty;
    final hasCtaLabel =
        widget.ctaLabel != null && widget.ctaLabel!.trim().isNotEmpty;
    final hasCta = _isInteractive && (hasCtaLabel || widget.showCtaArrow);
    final showFooter = hasMetric || hasCta;

    return Semantics(
      container: true,
      excludeSemantics: true,
      button: _isInteractive,
      enabled: _isInteractive,
      onTap: widget.onTap,
      label: _composeSemanticLabel(),
      child: _IllustratedSurfaceShell(
        tokens: u,
        isDark: isDark,
        accentColor: colorSpec.accent,
        borderRadius: widget.borderRadius,
        highlighted: _isHighlighted,
        onTap: widget.onTap,
        onHover: _isInteractive
            ? (v) {
                if (_isHovered != v) setState(() => _isHovered = v);
              }
            : null,
        onFocusChange: _isInteractive
            ? (v) {
                if (_isFocused != v) setState(() => _isFocused = v);
              }
            : null,
        padding: EdgeInsets.all(contentPad),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                LayoutBuilder(
                  builder: (context, constraints) {
                    final double stageHeight;
                    if (widget.illustrationHeight != null) {
                      stageHeight = widget.illustrationHeight!;
                    } else if (constraints.hasBoundedWidth &&
                        constraints.maxWidth.isFinite) {
                      final raw = constraints.maxWidth /
                          widget.illustrationAspectRatio;
                      stageHeight = widget.compact
                          ? raw.clamp(108.0, 156.0)
                          : raw.clamp(128.0, 204.0);
                    } else {
                      stageHeight = widget.compact ? 132.0 : 164.0;
                    }

                    return LexiLearningIllustration(
                      scene: widget.scene,
                      cues: widget.cues,
                      showDefaultCues: widget.showDefaultCues,
                      accentColor: widget.accentColor,
                      borderRadius: innerStageRadius,
                      height: stageHeight,
                    );
                  },
                ),
                SizedBox(height: widget.compact ? 12 : 14),
                if (hasBadge) ...[
                  _EyebrowBadgePill(
                    label: widget.badgeLabel!.trim(),
                    icon: widget.badgeIcon,
                    textColor: colorSpec.accentText,
                    containerColor: colorSpec.container,
                    borderColor: colorSpec.accent.withValues(alpha: 0.24),
                  ),
                  const SizedBox(height: 8),
                ],
                Text(
                  widget.title,
                  maxLines: widget.titleMaxLines,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w700,
                        fontSize: widget.compact ? 15 : 16,
                        height: 1.25,
                      ),
                ),
                const SizedBox(height: 6),
                Text(
                  widget.description,
                  maxLines: widget.descriptionMaxLines,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: u.textSecondary,
                        fontSize: widget.compact ? 12.5 : 13.5,
                        height: 1.4,
                      ),
                ),
              ],
            ),
            if (showFooter) ...[
              SizedBox(height: widget.compact ? 12 : 14),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  if (hasMetric)
                    Flexible(
                      child: _MetricFooterChip(
                        label: widget.metricLabel!.trim(),
                        icon: widget.metricIcon,
                        tokens: u,
                        accentText: colorSpec.accentText,
                      ),
                    )
                  else
                    const SizedBox.shrink(),
                  if (hasMetric && hasCta) const SizedBox(width: 8),
                  if (hasCta)
                    Flexible(
                      child: _CardCtaAffordance(
                        label: hasCtaLabel ? widget.ctaLabel!.trim() : null,
                        showArrow: widget.showCtaArrow,
                        highlighted: _isHighlighted,
                        isDark: isDark,
                        accent: colorSpec.accent,
                        accentText: colorSpec.accentText,
                        container: colorSpec.container,
                      ),
                    ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}

/// Wide horizontal illustrated hero banner for Desktop/Tablet page headers
/// that automatically stacks vertically on narrow mobile viewports (`< 560px`).
class LexiIllustratedBanner extends StatefulWidget {
  const LexiIllustratedBanner({
    super.key,
    required this.scene,
    required this.title,
    required this.description,
    this.badgeLabel,
    this.badgeIcon,
    this.metricLabel,
    this.metricIcon,
    this.metrics = const <Widget>[],
    this.ctaLabel,
    this.showCtaArrow = true,
    this.cues,
    this.showDefaultCues = true,
    this.accentColor,
    this.onTap,
    this.trailing,
    this.illustrationWidth = 228,
    this.illustrationHeight = 148,
    this.illustrationOnLeading = false,
    this.titleMaxLines = 2,
    this.descriptionMaxLines = 3,
    this.borderRadius = 22,
    this.compact = false,
    this.semanticLabel,
  });

  final LexiIllustrationSceneType scene;
  final String title;
  final String description;
  final String? badgeLabel;
  final IconData? badgeIcon;
  final String? metricLabel;
  final IconData? metricIcon;
  final List<Widget> metrics;
  final String? ctaLabel;
  final bool showCtaArrow;
  final List<LexiIllustrationCue>? cues;
  final bool showDefaultCues;
  final Color? accentColor;
  final VoidCallback? onTap;
  final Widget? trailing;
  final double illustrationWidth;
  final double illustrationHeight;
  final bool illustrationOnLeading;
  final int titleMaxLines;
  final int descriptionMaxLines;
  final double borderRadius;
  final bool compact;
  final String? semanticLabel;

  @override
  State<LexiIllustratedBanner> createState() => _LexiIllustratedBannerState();
}

class _LexiIllustratedBannerState extends State<LexiIllustratedBanner> {
  bool _isHovered = false;
  bool _isFocused = false;

  bool get _isInteractive => widget.onTap != null;
  bool get _isHighlighted => _isInteractive && (_isHovered || _isFocused);

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final colorSpec = LexiSceneColorSpec.resolve(
      u,
      widget.scene,
      accentOverride: widget.accentColor,
    );

    final innerStageRadius = BorderRadius.circular(
      (widget.borderRadius - 6).clamp(12.0, 20.0),
    );
    final pad = widget.compact ? 14.0 : 18.0;

    final hasBadge =
        widget.badgeLabel != null && widget.badgeLabel!.trim().isNotEmpty;
    final hasMetric =
        widget.metricLabel != null && widget.metricLabel!.trim().isNotEmpty;
    final hasCtaLabel =
        widget.ctaLabel != null && widget.ctaLabel!.trim().isNotEmpty;
    final hasCta = _isInteractive && (hasCtaLabel || widget.showCtaArrow);
    final hasMetaRow =
        hasMetric || widget.metrics.isNotEmpty || hasCta || widget.trailing != null;

    final semanticText = widget.semanticLabel ??
        _joinSemanticParts([
          widget.badgeLabel,
          widget.title,
          widget.description,
          widget.metricLabel,
          if (_isInteractive) widget.ctaLabel,
        ]);

    return Semantics(
      container: true,
      excludeSemantics: _isInteractive && widget.trailing == null && widget.metrics.isEmpty,
      button: _isInteractive,
      enabled: _isInteractive,
      onTap: widget.onTap,
      label: _isInteractive ? semanticText : null,
      child: _IllustratedSurfaceShell(
        tokens: u,
        isDark: isDark,
        accentColor: colorSpec.accent,
        borderRadius: widget.borderRadius,
        highlighted: _isHighlighted,
        onTap: widget.onTap,
        onHover: _isInteractive
            ? (v) {
                if (_isHovered != v) setState(() => _isHovered = v);
              }
            : null,
        onFocusChange: _isInteractive
            ? (v) {
                if (_isFocused != v) setState(() => _isFocused = v);
              }
            : null,
        padding: EdgeInsets.all(pad),
        child: LayoutBuilder(
          builder: (context, constraints) {
            final isWide =
                constraints.hasBoundedWidth && constraints.maxWidth >= 560;

            final textColumn = Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (hasBadge) ...[
                  _EyebrowBadgePill(
                    label: widget.badgeLabel!.trim(),
                    icon: widget.badgeIcon,
                    textColor: colorSpec.accentText,
                    containerColor: colorSpec.container,
                    borderColor: colorSpec.accent.withValues(alpha: 0.24),
                  ),
                  const SizedBox(height: 10),
                ],
                Text(
                  widget.title,
                  maxLines: widget.titleMaxLines,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                        fontSize: isWide
                            ? (widget.compact ? 17 : 19)
                            : (widget.compact ? 16 : 17.5),
                        height: 1.25,
                      ),
                ),
                const SizedBox(height: 6),
                Text(
                  widget.description,
                  maxLines: widget.descriptionMaxLines,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: u.textSecondary,
                        fontSize: widget.compact ? 13 : 13.5,
                        height: 1.42,
                      ),
                ),
                if (hasMetaRow) ...[
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      if (hasMetric)
                        _MetricFooterChip(
                          label: widget.metricLabel!.trim(),
                          icon: widget.metricIcon,
                          tokens: u,
                          accentText: colorSpec.accentText,
                        ),
                      ...widget.metrics,
                      if (hasCta)
                        _CardCtaAffordance(
                          label: hasCtaLabel ? widget.ctaLabel!.trim() : null,
                          showArrow: widget.showCtaArrow,
                          highlighted: _isHighlighted,
                          isDark: isDark,
                          accent: colorSpec.accent,
                          accentText: colorSpec.accentText,
                          container: colorSpec.container,
                        ),
                      if (widget.trailing != null) widget.trailing!,
                    ],
                  ),
                ],
              ],
            );

            if (!isWide) {
              final narrowHeight = widget.compact ? 116.0 : 138.0;
              return Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  LexiLearningIllustration(
                    scene: widget.scene,
                    cues: widget.cues,
                    showDefaultCues: widget.showDefaultCues,
                    accentColor: widget.accentColor,
                    borderRadius: innerStageRadius,
                    height: narrowHeight,
                  ),
                  SizedBox(height: widget.compact ? 12 : 14),
                  textColumn,
                ],
              );
            }

            final stageWidth = math.min(
              widget.illustrationWidth,
              constraints.maxWidth * 0.42,
            );
            final stageHeight = widget.compact
                ? math.min(widget.illustrationHeight, 128.0)
                : widget.illustrationHeight;

            final illustrationStage = SizedBox(
              width: stageWidth,
              height: stageHeight,
              child: LexiLearningIllustration(
                scene: widget.scene,
                cues: widget.cues,
                showDefaultCues: widget.showDefaultCues,
                accentColor: widget.accentColor,
                borderRadius: innerStageRadius,
              ),
            );

            return Row(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: widget.illustrationOnLeading
                  ? [
                      illustrationStage,
                      const SizedBox(width: 18),
                      Expanded(child: textColumn),
                    ]
                  : [
                      Expanded(child: textColumn),
                      const SizedBox(width: 18),
                      illustrationStage,
                    ],
            );
          },
        ),
      ),
    );
  }
}

String _joinSemanticParts(List<String?> parts) {
  return parts
      .whereType<String>()
      .map((s) => s.trim())
      .where((s) => s.isNotEmpty)
      .join('. ');
}

class _IllustratedSurfaceShell extends StatelessWidget {
  const _IllustratedSurfaceShell({
    required this.tokens,
    required this.isDark,
    required this.accentColor,
    required this.borderRadius,
    required this.highlighted,
    required this.padding,
    required this.child,
    this.onTap,
    this.onHover,
    this.onFocusChange,
  });

  final UniverseTokens tokens;
  final bool isDark;
  final Color accentColor;
  final double borderRadius;
  final bool highlighted;
  final EdgeInsetsGeometry padding;
  final Widget child;
  final VoidCallback? onTap;
  final ValueChanged<bool>? onHover;
  final ValueChanged<bool>? onFocusChange;

  @override
  Widget build(BuildContext context) {
    final radius = BorderRadius.circular(borderRadius);
    final borderColor = highlighted
        ? accentColor.withValues(alpha: isDark ? 0.72 : 0.58)
        : tokens.borderSubtle;

    final boxShadow = highlighted
        ? [
            BoxShadow(
              color: accentColor.withValues(alpha: isDark ? 0.18 : 0.12),
              blurRadius: 22,
              offset: const Offset(0, 8),
            ),
          ]
        : [
            BoxShadow(
              color: tokens.shadowColor,
              blurRadius: 16,
              offset: const Offset(0, 6),
            ),
          ];

    return AnimatedContainer(
      duration: const Duration(milliseconds: 180),
      curve: Curves.easeOutCubic,
      decoration: BoxDecoration(
        color: highlighted && isDark ? tokens.surfaceElevated : tokens.surface,
        borderRadius: radius,
        border: Border.all(
          color: borderColor,
          width: highlighted ? 1.8 : 1.5,
        ),
        boxShadow: boxShadow,
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: radius,
        clipBehavior: Clip.antiAlias,
        child: onTap != null
            ? InkWell(
                onTap: onTap,
                onHover: onHover,
                onFocusChange: onFocusChange,
                borderRadius: radius,
                hoverColor: accentColor.withValues(alpha: 0.04),
                focusColor: accentColor.withValues(alpha: 0.08),
                splashColor: accentColor.withValues(alpha: 0.10),
                child: Padding(padding: padding, child: child),
              )
            : Padding(padding: padding, child: child),
      ),
    );
  }
}

class _EyebrowBadgePill extends StatelessWidget {
  const _EyebrowBadgePill({
    required this.label,
    required this.icon,
    required this.textColor,
    required this.containerColor,
    required this.borderColor,
  });

  final String label;
  final IconData? icon;
  final Color textColor;
  final Color containerColor;
  final Color borderColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: containerColor,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: borderColor, width: 1),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icon != null) ...[
            Icon(icon, size: 12.5, color: textColor),
            const SizedBox(width: 5),
          ],
          Flexible(
            child: Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                    color: textColor,
                    fontWeight: FontWeight.w700,
                    fontSize: 11,
                    letterSpacing: 0.2,
                  ),
            ),
          ),
        ],
      ),
    );
  }
}

class _MetricFooterChip extends StatelessWidget {
  const _MetricFooterChip({
    required this.label,
    required this.icon,
    required this.tokens,
    required this.accentText,
  });

  final String label;
  final IconData? icon;
  final UniverseTokens tokens;
  final Color accentText;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: tokens.surfaceAlt,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: tokens.borderSubtle, width: 1),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icon != null) ...[
            Icon(icon, size: 13.5, color: accentText),
            const SizedBox(width: 5),
          ],
          Flexible(
            child: Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                    color: tokens.textSecondary,
                    fontWeight: FontWeight.w700,
                    fontSize: 11.5,
                    fontFeatures: const [FontFeature.tabularFigures()],
                  ),
            ),
          ),
        ],
      ),
    );
  }
}

double _contrastRatio(Color a, Color b) {
  final la = a.computeLuminance();
  final lb = b.computeLuminance();
  final lighter = math.max(la, lb);
  final darker = math.min(la, lb);
  return (lighter + 0.05) / (darker + 0.05);
}

class _CardCtaAffordance extends StatelessWidget {
  const _CardCtaAffordance({
    required this.label,
    required this.showArrow,
    required this.highlighted,
    required this.isDark,
    required this.accent,
    required this.accentText,
    required this.container,
  });

  final String? label;
  final bool showArrow;
  final bool highlighted;
  final bool isDark;
  final Color accent;
  final Color accentText;
  final Color container;

  Color _resolveHoverBackground() {
    if (isDark) return accent;
    if (_contrastRatio(Colors.white, accent) >= 4.5) {
      return accent;
    }
    if (_contrastRatio(Colors.white, accentText) >= 4.5) {
      return accentText;
    }
    final hsl = HSLColor.fromColor(accentText);
    return hsl.withLightness((hsl.lightness - 0.14).clamp(0.15, 0.35)).toColor();
  }

  Color _resolveHoverForeground(Color hoverBg) {
    const darkInk = Color(0xFF080F1E);
    return _contrastRatio(darkInk, hoverBg) >= _contrastRatio(Colors.white, hoverBg)
        ? darkInk
        : Colors.white;
  }

  @override
  Widget build(BuildContext context) {
    final hoverBg = _resolveHoverBackground();
    final hoverFg = _resolveHoverForeground(hoverBg);

    return TweenAnimationBuilder<double>(
      tween: Tween<double>(end: highlighted ? 1.0 : 0.0),
      duration: const Duration(milliseconds: 120),
      curve: Curves.easeOutCubic,
      builder: (context, t, _) {
        final bgColor = Color.lerp(container, hoverBg, t) ?? container;
        final fgColor = t >= 0.5 ? hoverFg : accentText;

        return Container(
          padding: EdgeInsets.symmetric(
            horizontal: label != null ? 11 : 8,
            vertical: 6,
          ),
          decoration: BoxDecoration(
            color: bgColor,
            borderRadius: BorderRadius.circular(999),
            border: Border.all(
              color: hoverBg.withValues(alpha: highlighted ? 0.92 : 0.25),
              width: 1,
            ),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (label != null) ...[
                Flexible(
                  child: Text(
                    label!,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.labelMedium?.copyWith(
                          color: fgColor,
                          fontWeight: FontWeight.w700,
                          fontSize: 12,
                        ),
                  ),
                ),
                if (showArrow) const SizedBox(width: 4),
              ],
              if (showArrow)
                Icon(
                  Icons.arrow_forward_rounded,
                  size: 15,
                  color: fgColor,
                ),
            ],
          ),
        );
      },
    );
  }
}
