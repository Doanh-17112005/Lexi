import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Seasonal circular progress ring with frosted track and Warm Gold starlight beacon.
class WinterProgressRing extends StatelessWidget {
  const WinterProgressRing({
    super.key,
    required this.progress,
    this.size = 76,
    this.strokeWidth = 7,
    this.trackColor,
    this.progressColor,
    this.beaconColor,
    this.centerChild,
  });

  final double progress;
  final double size;
  final double strokeWidth;
  final Color? trackColor;
  final Color? progressColor;
  final Color? beaconColor;
  final Widget? centerChild;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final clamped = progress.clamp(0.0, 1.0);
    final effectiveTrack = trackColor ?? u.surfaceAlt;
    final effectiveFill = progressColor ?? u.teal;
    final effectiveBeacon = beaconColor ?? u.warmGold;

    return SizedBox(
      width: size,
      height: size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CustomPaint(
            size: Size(size, size),
            painter: _WinterRingPainter(
              progress: clamped,
              strokeWidth: strokeWidth,
              trackColor: effectiveTrack,
              progressColor: effectiveFill,
              beaconColor: effectiveBeacon,
              frostColor: u.frostBorder,
            ),
          ),
          if (centerChild != null) centerChild!,
        ],
      ),
    );
  }
}

class _WinterRingPainter extends CustomPainter {
  const _WinterRingPainter({
    required this.progress,
    required this.strokeWidth,
    required this.trackColor,
    required this.progressColor,
    required this.beaconColor,
    required this.frostColor,
  });

  final double progress;
  final double strokeWidth;
  final Color trackColor;
  final Color progressColor;
  final Color beaconColor;
  final Color frostColor;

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

    // Subtle frosted inner ring
    if (radius - strokeWidth * 0.9 > 4) {
      final frostPaint = Paint()
        ..color = frostColor.withValues(alpha: 0.45)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1;
      canvas.drawCircle(center, radius - strokeWidth * 0.9, frostPaint);
    }

    if (progress <= 0) return;

    const startAngle = -math.pi / 2;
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

    final endAngle = startAngle + sweepAngle;
    final dotCenter = Offset(
      center.dx + radius * math.cos(endAngle),
      center.dy + radius * math.sin(endAngle),
    );
    final haloPaint = Paint()..color = beaconColor.withValues(alpha: 0.34);
    canvas.drawCircle(dotCenter, strokeWidth * 0.78, haloPaint);
    final corePaint = Paint()..color = beaconColor;
    canvas.drawCircle(dotCenter, strokeWidth * 0.36, corePaint);
  }

  @override
  bool shouldRepaint(covariant _WinterRingPainter oldDelegate) {
    return oldDelegate.progress != progress ||
        oldDelegate.strokeWidth != strokeWidth ||
        oldDelegate.trackColor != trackColor ||
        oldDelegate.progressColor != progressColor ||
        oldDelegate.beaconColor != beaconColor;
  }
}
