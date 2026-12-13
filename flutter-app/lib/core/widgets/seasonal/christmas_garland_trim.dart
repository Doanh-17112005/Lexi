import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Decorative festive pine garland trim featuring evergreen swags, warm
/// twinkling fairy lights, holly leaves with red berries, a crimson ribbon,
/// and subtle snow-dusted edges.
///
/// Strictly non-interactive (`IgnorePointer`) and honors
/// `MediaQuery.maybeDisableAnimationsOf(context)`.
class ChristmasGarlandTrim extends StatefulWidget {
  const ChristmasGarlandTrim({
    super.key,
    this.compact = false,
    this.height = 24,
    this.animationsEnabled = true,
  });

  final bool compact;
  final double height;
  final bool animationsEnabled;

  @override
  State<ChristmasGarlandTrim> createState() => _ChristmasGarlandTrimState();
}

class _ChristmasGarlandTrimState extends State<ChristmasGarlandTrim>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  AnimationController? _controller;
  bool _isResumed = true;
  bool _wasActive = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _sync();
  }

  @override
  void didUpdateWidget(covariant ChristmasGarlandTrim oldWidget) {
    super.didUpdateWidget(oldWidget);
    _sync();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final next = state == AppLifecycleState.resumed;
    if (_isResumed != next) {
      _isResumed = next;
      _sync();
    }
  }

  void _sync() {
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final active =
        widget.animationsEnabled && !reducedMotion && _isResumed;
    if (active) {
      _controller ??= AnimationController(
        vsync: this,
        duration: const Duration(milliseconds: 1400),
      );
      if (!_wasActive) {
        _wasActive = true;
        _controller!.forward(from: 0);
      }
    } else {
      _wasActive = false;
      _controller?.stop();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return IgnorePointer(
      child: RepaintBoundary(
        child: SizedBox(
          height: widget.height,
          width: double.infinity,
          child: _controller != null
              ? AnimatedBuilder(
                  animation: _controller!,
                  builder: (context, _) => CustomPaint(
                    painter: _GarlandPainter(
                      phase: _controller!.value * math.pi * 2,
                      compact: widget.compact,
                      pineGreen: u.pineGreen,
                      christmasRed: u.christmasRed,
                      warmGold: u.warmGold,
                      snowWhite: u.snowWhite,
                    ),
                  ),
                )
              : CustomPaint(
                  painter: _GarlandPainter(
                    phase: 0.0,
                    compact: widget.compact,
                    pineGreen: u.pineGreen,
                    christmasRed: u.christmasRed,
                    warmGold: u.warmGold,
                    snowWhite: u.snowWhite,
                  ),
                ),
        ),
      ),
    );
  }
}

class _GarlandPainter extends CustomPainter {
  const _GarlandPainter({
    required this.phase,
    required this.compact,
    required this.pineGreen,
    required this.christmasRed,
    required this.warmGold,
    required this.snowWhite,
  });

  final double phase;
  final bool compact;
  final Color pineGreen;
  final Color christmasRed;
  final Color warmGold;
  final Color snowWhite;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.isEmpty) return;

    final swags = compact
        ? 2
        : math.max(3, (size.width / 180).round().clamp(3, 8));
    final step = size.width / swags;
    final sag = size.height * (compact ? 0.42 : 0.46);

    final pineDeep = Color.lerp(pineGreen, Colors.black, 0.25)!;
    final pinePaint = Paint()
      ..color = pineDeep.withValues(alpha: 0.90)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = compact ? 4.2 : 5.4;

    final pineHighlight = Paint()
      ..color = pineGreen.withValues(alpha: 0.85)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = compact ? 2.4 : 3.2;

    final snowTrim = Paint()
      ..color = snowWhite.withValues(alpha: 0.85)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 1.6;

    final wirePaint = Paint()
      ..color = warmGold.withValues(alpha: 0.55)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.1;

    final pinePath = Path();
    final snowPath = Path();
    for (int i = 0; i < swags; i++) {
      final x0 = i * step;
      final x1 = x0 + step;
      final xm = (x0 + x1) * 0.5;
      pinePath
        ..moveTo(x0, 2)
        ..quadraticBezierTo(xm, sag + 4, x1, 2);
      snowPath
        ..moveTo(x0 + 4, 1.5)
        ..quadraticBezierTo(xm, sag * 0.72, x1 - 4, 1.5);
    }

    canvas.drawPath(pinePath, pinePaint);
    canvas.drawPath(pinePath, pineHighlight);
    canvas.drawPath(pinePath, wirePaint);
    canvas.drawPath(snowPath, snowTrim);

    // Fairy lights & ornaments along each swag
    final bulbCount = compact ? 5 : math.min(20, swags * 4);
    for (int i = 0; i <= bulbCount; i++) {
      final t = i / bulbCount;
      final x = 8 + t * (size.width - 16);
      final localT = (t * swags) % 1.0;
      final y = 3 + 4 * localT * (1 - localT) * sag;
      final twinkle = 0.68 + 0.32 * math.sin(phase + i * 1.15);
      final isRedOrnament = !compact && (i % 4 == 2);
      final bulbColor = isRedOrnament
          ? christmasRed
          : (i.isEven ? warmGold : Color.lerp(warmGold, snowWhite, 0.35)!);

      // Soft light halo
      canvas.drawCircle(
        Offset(x, y + 3),
        (compact ? 4.2 : 5.6) * (0.75 + twinkle * 0.35),
        Paint()..color = bulbColor.withValues(alpha: 0.24 * twinkle),
      );
      canvas.drawCircle(
        Offset(x, y + 3),
        isRedOrnament ? 3.2 : (compact ? 2.0 : 2.5),
        Paint()..color = bulbColor.withValues(alpha: 0.85 + twinkle * 0.15),
      );
    }

    // Center crimson ribbon + holly berries cluster
    final cx = size.width * 0.5;
    _drawHollyBow(canvas, Offset(cx, 5));
    if (!compact && size.width > 420) {
      _drawHollyCluster(canvas, const Offset(16, 6));
      _drawHollyCluster(canvas, Offset(size.width - 16, 6));
    }
  }

  void _drawHollyBow(Canvas canvas, Offset c) {
    final ribbon = Paint()..color = christmasRed;
    final pathLeft = Path()
      ..moveTo(c.dx, c.dy)
      ..lineTo(c.dx - 9, c.dy - 4)
      ..lineTo(c.dx - 7, c.dy + 5)
      ..close();
    final pathRight = Path()
      ..moveTo(c.dx, c.dy)
      ..lineTo(c.dx + 9, c.dy - 4)
      ..lineTo(c.dx + 7, c.dy + 5)
      ..close();
    canvas.drawPath(pathLeft, ribbon);
    canvas.drawPath(pathRight, ribbon);
    canvas.drawCircle(c, 2.8, Paint()..color = warmGold);
  }

  void _drawHollyCluster(Canvas canvas, Offset c) {
    final leafPaint = Paint()..color = pineGreen;
    canvas.drawOval(
      Rect.fromCenter(center: c.translate(-4, 1), width: 7, height: 3.5),
      leafPaint,
    );
    canvas.drawOval(
      Rect.fromCenter(center: c.translate(4, 1), width: 7, height: 3.5),
      leafPaint,
    );
    final berry = Paint()..color = christmasRed;
    canvas.drawCircle(c.translate(-1.5, 2), 2.0, berry);
    canvas.drawCircle(c.translate(1.5, 2), 2.0, berry);
  }

  @override
  bool shouldRepaint(covariant _GarlandPainter oldDelegate) =>
      oldDelegate.phase != phase ||
      oldDelegate.compact != compact ||
      oldDelegate.pineGreen != pineGreen;
}
