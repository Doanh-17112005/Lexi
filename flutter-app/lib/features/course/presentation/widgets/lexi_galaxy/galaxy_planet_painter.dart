import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/universe/cosmic_progress_ring.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_models.dart';

/// Original vector planetary artwork + orbital progress ring for Lexi Galaxy.
/// Honors reduced-motion accessibility settings cleanly.
class GalaxyPlanetArtwork extends StatefulWidget {
  const GalaxyPlanetArtwork({
    super.key,
    required this.node,
    this.size = 76,
    this.isSelected = false,
  });

  final GalaxyWorldNode node;
  final double size;
  final bool isSelected;

  @override
  State<GalaxyPlanetArtwork> createState() => _GalaxyPlanetArtworkState();
}

class _GalaxyPlanetArtworkState extends State<GalaxyPlanetArtwork>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 18),
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final disableMotion = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (disableMotion) {
      if (_controller.isAnimating) _controller.stop();
      _controller.value = 0;
    } else if (!_controller.isAnimating) {
      _controller.repeat();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final spec = widget.node.spec;
    final status = widget.node.status;
    final isMuted =
        status == GalaxyWorldStatus.unlinked ||
        status == GalaxyWorldStatus.locked;
    final primary = isMuted ? u.textMuted : spec.primaryAccent(u);
    final secondary = isMuted ? u.borderStrong : spec.secondaryAccent(u);

    final ringProgress = status == GalaxyWorldStatus.completed
        ? 1.0
        : widget.node.progressFraction;

    return SizedBox(
      width: widget.size,
      height: widget.size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CosmicProgressRing(
            progress: ringProgress,
            size: widget.size,
            strokeWidth: widget.isSelected ? 5.5 : 4.2,
            trackColor: u.surfaceAlt,
            progressColor: status == GalaxyWorldStatus.completed
                ? u.teal
                : primary,
            centerChild: Padding(
              padding: EdgeInsets.all(widget.size * 0.14),
              child: AnimatedBuilder(
                animation: _controller,
                builder: (context, _) {
                  return CustomPaint(
                    size: Size.square(widget.size * 0.72),
                    painter: _GalaxyPlanetPainter(
                      planetIndex: spec.planetIndex,
                      primary: primary,
                      secondary: secondary,
                      highlight: u.heroTextPrimary,
                      phase: _controller.value,
                      isMuted: isMuted,
                    ),
                  );
                },
              ),
            ),
          ),
          if (status == GalaxyWorldStatus.completed)
            Positioned(
              right: 2,
              bottom: 2,
              child: _StatusCornerChip(
                icon: Icons.check_rounded,
                background: u.teal,
                foreground: u.onTeal,
              ),
            )
          else if (status == GalaxyWorldStatus.locked)
            Positioned(
              right: 2,
              bottom: 2,
              child: _StatusCornerChip(
                icon: Icons.lock_rounded,
                background: u.surfaceElevated,
                foreground: u.textMuted,
              ),
            )
          else if (status == GalaxyWorldStatus.active)
            Positioned(
              right: 2,
              bottom: 2,
              child: _StatusCornerChip(
                icon: Icons.bolt_rounded,
                background: u.amber,
                foreground: const Color(0xFF0E1A33),
              ),
            ),
        ],
      ),
    );
  }
}

class _StatusCornerChip extends StatelessWidget {
  const _StatusCornerChip({
    required this.icon,
    required this.background,
    required this.foreground,
  });

  final IconData icon;
  final Color background;
  final Color foreground;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 22,
      height: 22,
      decoration: BoxDecoration(
        color: background,
        shape: BoxShape.circle,
        border: Border.all(color: context.universe.surface, width: 2),
      ),
      child: Icon(icon, size: 12, color: foreground),
    );
  }
}

class _GalaxyPlanetPainter extends CustomPainter {
  const _GalaxyPlanetPainter({
    required this.planetIndex,
    required this.primary,
    required this.secondary,
    required this.highlight,
    required this.phase,
    required this.isMuted,
  });

  final int planetIndex;
  final Color primary;
  final Color secondary;
  final Color highlight;
  final double phase;
  final bool isMuted;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = math.min(size.width, size.height) * 0.36;
    final angle = phase * math.pi * 2;

    // Subtle planetary atmosphere halo
    final auraPaint = Paint()
      ..color = primary.withValues(alpha: isMuted ? 0.08 : 0.16);
    canvas.drawCircle(center, radius * 1.24, auraPaint);

    // Core sphere base
    final bodyPaint = Paint()
      ..shader = RadialGradient(
        center: const Alignment(-0.35, -0.35),
        radius: 1.0,
        colors: [
          Color.lerp(primary, highlight, 0.28)!,
          primary,
          secondary,
        ],
      ).createShader(Rect.fromCircle(center: center, radius: radius));
    canvas.drawCircle(center, radius, bodyPaint);

    final detailPaint = Paint()
      ..color = highlight.withValues(alpha: isMuted ? 0.25 : 0.65)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4;

    switch (planetIndex) {
      case 0: // A1 Launch Station — gantry orbit & upward beacon
        canvas.save();
        canvas.translate(center.dx, center.dy);
        canvas.rotate(-0.38);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: radius * 2.55,
            height: radius * 0.72,
          ),
          detailPaint,
        );
        canvas.restore();
        final rocketPath = Path()
          ..moveTo(center.dx, center.dy - radius * 0.42)
          ..lineTo(center.dx + radius * 0.25, center.dy + radius * 0.22)
          ..lineTo(center.dx, center.dy + radius * 0.06)
          ..lineTo(center.dx - radius * 0.25, center.dy + radius * 0.22)
          ..close();
        canvas.drawPath(
          rocketPath,
          Paint()..color = highlight.withValues(alpha: 0.9),
        );
        break;

      case 1: // A2 Discovery Moon — faceted craters & crescent arc
        final craterPaint = Paint()
          ..color = secondary.withValues(alpha: 0.45);
        canvas.drawCircle(
          Offset(center.dx - radius * 0.28, center.dy - radius * 0.18),
          radius * 0.2,
          craterPaint,
        );
        canvas.drawCircle(
          Offset(center.dx + radius * 0.26, center.dy + radius * 0.24),
          radius * 0.14,
          craterPaint,
        );
        canvas.drawCircle(
          Offset(center.dx + radius * 0.14, center.dy - radius * 0.34),
          radius * 0.09,
          craterPaint,
        );
        break;

      case 2: // B1 Orbit City — equatorial station ring & geometric spires
        final stripePaint = Paint()
          ..color = highlight.withValues(alpha: 0.32)
          ..strokeWidth = 2.0
          ..style = PaintingStyle.stroke;
        canvas.drawLine(
          Offset(center.dx - radius * 0.72, center.dy + radius * 0.16),
          Offset(center.dx + radius * 0.72, center.dy + radius * 0.16),
          stripePaint,
        );
        final towerPaint = Paint()
          ..color = highlight.withValues(alpha: 0.85);
        canvas.drawRect(
          Rect.fromLTWH(
            center.dx - radius * 0.28,
            center.dy - radius * 0.25,
            radius * 0.16,
            radius * 0.4,
          ),
          towerPaint,
        );
        canvas.drawRect(
          Rect.fromLTWH(
            center.dx - radius * 0.04,
            center.dy - radius * 0.44,
            radius * 0.18,
            radius * 0.59,
          ),
          towerPaint,
        );
        canvas.drawRect(
          Rect.fromLTWH(
            center.dx + radius * 0.22,
            center.dy - radius * 0.16,
            radius * 0.14,
            radius * 0.31,
          ),
          towerPaint,
        );
        break;

      case 3: // B2 Nebula Fields — swirling cosmic ribbons & star specks
        canvas.save();
        canvas.translate(center.dx, center.dy);
        canvas.rotate(0.45);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: radius * 2.65,
            height: radius * 0.82,
          ),
          detailPaint,
        );
        canvas.rotate(-0.9);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: radius * 2.4,
            height: radius * 0.65,
          ),
          detailPaint..color = highlight.withValues(alpha: 0.35),
        );
        canvas.restore();
        break;

      case 4: // C1 Stellar Academy — hexagonal observatory frame & star core
        final hex = Path();
        for (int i = 0; i < 6; i++) {
          final theta = (i * math.pi / 3) - math.pi / 6;
          final pt = Offset(
            center.dx + radius * 0.54 * math.cos(theta),
            center.dy + radius * 0.54 * math.sin(theta),
          );
          if (i == 0) {
            hex.moveTo(pt.dx, pt.dy);
          } else {
            hex.lineTo(pt.dx, pt.dy);
          }
        }
        hex.close();
        canvas.drawPath(hex, detailPaint);
        canvas.drawCircle(
          center,
          radius * 0.16,
          Paint()..color = highlight.withValues(alpha: 0.92),
        );
        break;

      case 5: // C2 Infinity Horizon — dual crossed infinity-tilt rings & zenith star
      default:
        canvas.save();
        canvas.translate(center.dx, center.dy);
        canvas.rotate(0.55);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: radius * 2.65,
            height: radius * 0.72,
          ),
          detailPaint,
        );
        canvas.rotate(-1.1);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: radius * 2.65,
            height: radius * 0.72,
          ),
          detailPaint,
        );
        canvas.restore();
        break;
    }

    // Orbiting satellite moon (respects static phase=0 when reduced motion)
    if (!isMuted) {
      final satX = center.dx + radius * 1.28 * math.cos(angle - 0.5);
      final satY = center.dy + radius * 0.64 * math.sin(angle - 0.5);
      canvas.drawCircle(
        Offset(satX, satY),
        2.6,
        Paint()..color = highlight.withValues(alpha: 0.9),
      );
    }
  }

  @override
  bool shouldRepaint(covariant _GalaxyPlanetPainter oldDelegate) {
    return oldDelegate.planetIndex != planetIndex ||
        oldDelegate.primary != primary ||
        oldDelegate.secondary != secondary ||
        oldDelegate.phase != phase ||
        oldDelegate.isMuted != isMuted;
  }
}

/// Draws connected constellation segments between planetary centers.
class GalaxyConnectionPainter extends CustomPainter {
  const GalaxyConnectionPainter({
    required this.points,
    required this.completedFlags,
    required this.activeColor,
    required this.inactiveColor,
  });

  final List<Offset> points;
  final List<bool> completedFlags;
  final Color activeColor;
  final Color inactiveColor;

  @override
  void paint(Canvas canvas, Size size) {
    if (points.length < 2) return;

    for (int i = 0; i < points.length - 1; i++) {
      final start = points[i];
      final end = points[i + 1];
      final isLit = i < completedFlags.length && completedFlags[i];

      final mid = Offset(
        (start.dx + end.dx) / 2,
        (start.dy + end.dy) / 2 - (i.isEven ? 24 : -24),
      );
      final path = Path()
        ..moveTo(start.dx, start.dy)
        ..quadraticBezierTo(mid.dx, mid.dy, end.dx, end.dy);

      final paint = Paint()
        ..color = (isLit ? activeColor : inactiveColor).withValues(
          alpha: isLit ? 0.72 : 0.45,
        )
        ..style = PaintingStyle.stroke
        ..strokeCap = StrokeCap.round
        ..strokeWidth = isLit ? 2.6 : 1.8;

      if (isLit) {
        canvas.drawPath(path, paint);
      } else {
        for (final metric in path.computeMetrics()) {
          double distance = 0;
          const dash = 7.0;
          const gap = 6.0;
          while (distance < metric.length) {
            final next = math.min(distance + dash, metric.length);
            canvas.drawPath(metric.extractPath(distance, next), paint);
            distance += dash + gap;
          }
        }
      }
    }
  }

  @override
  bool shouldRepaint(covariant GalaxyConnectionPainter oldDelegate) {
    return oldDelegate.points != points ||
        oldDelegate.completedFlags != completedFlags ||
        oldDelegate.activeColor != activeColor ||
        oldDelegate.inactiveColor != inactiveColor;
  }
}
