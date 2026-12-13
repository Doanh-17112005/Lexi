import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Custom-painted orbital telemetry progress ring with a glowing node marker.
class CosmicProgressRing extends StatelessWidget {
  const CosmicProgressRing({
    super.key,
    required this.progress,
    this.size = 76,
    this.strokeWidth = 7,
    this.trackColor,
    this.progressColor,
    this.centerChild,
  });

  final double progress;
  final double size;
  final double strokeWidth;
  final Color? trackColor;
  final Color? progressColor;
  final Widget? centerChild;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final clamped = progress.clamp(0.0, 1.0);
    final effectiveTrack = trackColor ?? u.surfaceAlt;
    final effectiveFill = progressColor ?? u.teal;

    return SizedBox(
      width: size,
      height: size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CustomPaint(
            size: Size(size, size),
            painter: _CosmicRingPainter(
              progress: clamped,
              strokeWidth: strokeWidth,
              trackColor: effectiveTrack,
              progressColor: effectiveFill,
            ),
          ),
          if (centerChild != null) centerChild!,
        ],
      ),
    );
  }
}

class _CosmicRingPainter extends CustomPainter {
  const _CosmicRingPainter({
    required this.progress,
    required this.strokeWidth,
    required this.trackColor,
    required this.progressColor,
  });

  final double progress;
  final double strokeWidth;
  final Color trackColor;
  final Color progressColor;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = (math.min(size.width, size.height) - strokeWidth) / 2;
    if (radius <= 0) return;

    final trackPaint = Paint()
      ..color = trackColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth;

    canvas.drawCircle(center, radius, trackPaint);

    // Subtle concentric hairline orbit for original observatory character
    final innerOrbitPaint = Paint()
      ..color = progressColor.withValues(alpha: 0.14)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1;
    if (radius - strokeWidth * 0.9 > 4) {
      canvas.drawCircle(center, radius - strokeWidth * 0.9, innerOrbitPaint);
    }

    if (progress <= 0) return;

    final startAngle = -math.pi / 2;
    final sweepAngle = 2 * math.pi * progress;

    final progressPaint = Paint()
      ..color = progressColor
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = strokeWidth;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      startAngle,
      sweepAngle,
      false,
      progressPaint,
    );

    // Orbital beacon dot at arc head
    final endAngle = startAngle + sweepAngle;
    final dotCenter = Offset(
      center.dx + radius * math.cos(endAngle),
      center.dy + radius * math.sin(endAngle),
    );
    final haloPaint = Paint()..color = progressColor.withValues(alpha: 0.25);
    canvas.drawCircle(dotCenter, strokeWidth * 0.72, haloPaint);
    final corePaint = Paint()..color = Colors.white;
    canvas.drawCircle(dotCenter, strokeWidth * 0.3, corePaint);
  }

  @override
  bool shouldRepaint(covariant _CosmicRingPainter oldDelegate) {
    return oldDelegate.progress != progress ||
        oldDelegate.strokeWidth != strokeWidth ||
        oldDelegate.trackColor != trackColor ||
        oldDelegate.progressColor != progressColor;
  }
}
