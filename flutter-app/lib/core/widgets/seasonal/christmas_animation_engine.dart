import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Shared Christmas Wonderland animation layer rendering multi-depth falling
/// snow, twinkling star/fairy lights, subtle dark-mode aurora shimmer, and an
/// occasional distant Santa sleigh silhouette across the upper sky.
///
/// Honors `MediaQuery.maybeDisableAnimationsOf(context)` and automatically pauses
/// when the app or browser tab leaves `AppLifecycleState.resumed`.
class ChristmasAmbientOverlay extends StatefulWidget {
  const ChristmasAmbientOverlay({
    super.key,
    required this.child,
    this.enabled = true,
    this.snowEnabled = true,
    this.animationsEnabled = true,
    this.showSantaSleigh = true,
    this.showAuroraAndStars = true,
    this.snowflakeCount = 34,
  });

  final Widget child;
  final bool enabled;
  final bool snowEnabled;
  final bool animationsEnabled;
  final bool showSantaSleigh;
  final bool showAuroraAndStars;
  final int snowflakeCount;

  @override
  State<ChristmasAmbientOverlay> createState() =>
      ChristmasAmbientOverlayState();
}

class ChristmasAmbientOverlayState extends State<ChristmasAmbientOverlay>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  AnimationController? _controller;
  late List<_WonderlandFlake> _flakes;
  late List<_TwinkleStar> _stars;
  bool _isAppResumed = true;

  bool get isAnimating => _controller?.isAnimating ?? false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _flakes = _buildFlakes(widget.snowflakeCount);
    _stars = _buildStars(20);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _syncTicker();
  }

  @override
  void didUpdateWidget(covariant ChristmasAmbientOverlay oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.snowflakeCount != widget.snowflakeCount) {
      _flakes = _buildFlakes(widget.snowflakeCount);
    }
    _syncTicker();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final nextResumed = state == AppLifecycleState.resumed;
    if (_isAppResumed != nextResumed) {
      _isAppResumed = nextResumed;
      _syncTicker();
    }
  }

  void _syncTicker() {
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final needsTicker =
        widget.enabled &&
        _isAppResumed &&
        !reducedMotion &&
        (widget.snowEnabled || widget.animationsEnabled);

    if (needsTicker) {
      _controller ??= AnimationController(
        vsync: this,
        duration: const Duration(seconds: 18),
      );
      if (!_controller!.isAnimating) {
        _controller!.repeat();
      }
    } else {
      _controller?.stop();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _controller?.dispose();
    super.dispose();
  }

  static List<_WonderlandFlake> _buildFlakes(int count) {
    final rng = math.Random(20261225);
    return List<_WonderlandFlake>.generate(math.max(0, count), (i) {
      final depth = (i % 3); // 0 far, 1 mid, 2 near
      return _WonderlandFlake(
        x: rng.nextDouble(),
        y: rng.nextDouble(),
        radius: 1.2 + depth * 0.9 + rng.nextDouble() * 1.1,
        speed: 0.65 + depth * 0.25 + rng.nextDouble() * 0.35,
        swayPhase: rng.nextDouble() * math.pi * 2,
        swayAmp: 0.006 + depth * 0.004 + rng.nextDouble() * 0.006,
        alpha: 0.34 + depth * 0.16 + rng.nextDouble() * 0.14,
      );
    });
  }

  static List<_TwinkleStar> _buildStars(int count) {
    final rng = math.Random(122502);
    return List<_TwinkleStar>.generate(
      count,
      (_) => _TwinkleStar(
        x: 0.04 + rng.nextDouble() * 0.92,
        y: 0.04 + rng.nextDouble() * 0.38,
        radius: 1.0 + rng.nextDouble() * 1.6,
        phase: rng.nextDouble() * math.pi * 2,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (!widget.enabled) return widget.child;

    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final animateSleighAndStars =
        widget.animationsEnabled && !reducedMotion && _isAppResumed;

    return Stack(
      children: [
        Positioned.fill(
          child: IgnorePointer(
            child: RepaintBoundary(
              child: _controller != null
                  ? AnimatedBuilder(
                      animation: _controller!,
                      builder: (context, _) => CustomPaint(
                        painter: _ChristmasAmbientPainter(
                          progress: _controller!.value,
                          flakes: widget.snowEnabled ? _flakes : const [],
                          stars: widget.showAuroraAndStars
                              ? _stars
                              : const [],
                          snowColor: isDark
                              ? u.snowWhite
                              : Colors.white,
                          snowOutlineColor: isDark
                              ? Colors.transparent
                              : u.midnightBlue.withValues(alpha: 0.16),
                          goldColor: u.warmGold,
                          isDark: isDark,
                          showSleigh:
                              widget.showSantaSleigh && animateSleighAndStars,
                          animateTwinkles: animateSleighAndStars,
                        ),
                      ),
                    )
                  : CustomPaint(
                      painter: _ChristmasAmbientPainter(
                        progress: 0.15,
                        flakes: widget.snowEnabled ? _flakes : const [],
                        stars: widget.showAuroraAndStars
                            ? _stars
                            : const [],
                        snowColor: isDark ? u.snowWhite : Colors.white,
                        snowOutlineColor: isDark
                            ? Colors.transparent
                            : u.midnightBlue.withValues(alpha: 0.16),
                        goldColor: u.warmGold,
                        isDark: isDark,
                        showSleigh: false,
                        animateTwinkles: false,
                      ),
                    ),
            ),
          ),
        ),
        widget.child,
      ],
    );
  }
}

class _WonderlandFlake {
  const _WonderlandFlake({
    required this.x,
    required this.y,
    required this.radius,
    required this.speed,
    required this.swayPhase,
    required this.swayAmp,
    required this.alpha,
  });

  final double x;
  final double y;
  final double radius;
  final double speed;
  final double swayPhase;
  final double swayAmp;
  final double alpha;
}

class _TwinkleStar {
  const _TwinkleStar({
    required this.x,
    required this.y,
    required this.radius,
    required this.phase,
  });

  final double x;
  final double y;
  final double radius;
  final double phase;
}

class _ChristmasAmbientPainter extends CustomPainter {
  const _ChristmasAmbientPainter({
    required this.progress,
    required this.flakes,
    required this.stars,
    required this.snowColor,
    required this.snowOutlineColor,
    required this.goldColor,
    required this.isDark,
    required this.showSleigh,
    required this.animateTwinkles,
  });

  final double progress;
  final List<_WonderlandFlake> flakes;
  final List<_TwinkleStar> stars;
  final Color snowColor;
  final Color snowOutlineColor;
  final Color goldColor;
  final bool isDark;
  final bool showSleigh;
  final bool animateTwinkles;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.isEmpty) return;

    // 1. Subtle starlight / warm gold glints across upper sky
    if (stars.isNotEmpty) {
      final starPaint = Paint()..style = PaintingStyle.fill;
      for (final s in stars) {
        final twinkle = animateTwinkles
            ? 0.45 + 0.55 * math.sin(progress * math.pi * 6 + s.phase)
            : 0.7;
        final baseAlpha = isDark ? 0.52 : 0.28;
        starPaint.color = goldColor.withValues(
          alpha: (baseAlpha * twinkle).clamp(0.08, 0.8),
        );
        final pos = Offset(s.x * size.width, s.y * size.height);
        canvas.drawCircle(pos, s.radius, starPaint);
        if (s.radius > 1.9 && twinkle > 0.72) {
          final rayPaint = Paint()
            ..color = starPaint.color.withValues(alpha: 0.35)
            ..strokeWidth = 1.0;
          canvas.drawLine(
            pos.translate(-s.radius * 2.2, 0),
            pos.translate(s.radius * 2.2, 0),
            rayPaint,
          );
          canvas.drawLine(
            pos.translate(0, -s.radius * 2.2),
            pos.translate(0, s.radius * 2.2),
            rayPaint,
          );
        }
      }
    }

    // 2. Occasional distant Santa sleigh silhouette gliding once across sky
    if (showSleigh && progress >= 0.08 && progress <= 0.48) {
      final t = (progress - 0.08) / 0.40;
      final sx = -80 + t * (size.width + 160);
      final sy =
          size.height * 0.14 - math.sin(t * math.pi) * size.height * 0.045;
      _paintDistantSleigh(canvas, Offset(sx, sy));
    }

    // 3. Multi-depth gentle falling snow
    if (flakes.isNotEmpty) {
      final fillPaint = Paint()..style = PaintingStyle.fill;
      final strokePaint = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 0.65;

      for (final f in flakes) {
        final dy = ((f.y + progress * f.speed) % 1.0) * size.height;
        final sway =
            math.sin(progress * math.pi * 4 + f.swayPhase) *
            f.swayAmp *
            size.width;
        final dx = (f.x * size.width + sway).clamp(0.0, size.width);

        fillPaint.color = snowColor.withValues(alpha: f.alpha);
        canvas.drawCircle(Offset(dx, dy), f.radius, fillPaint);

        if (snowOutlineColor.a > 0) {
          strokePaint.color = snowOutlineColor;
          canvas.drawCircle(Offset(dx, dy), f.radius, strokePaint);
        }
      }
    }
  }

  void _paintDistantSleigh(Canvas canvas, Offset origin) {
    final silhouetteColor = (isDark ? goldColor : const Color(0xFF1D3F68))
        .withValues(alpha: isDark ? 0.32 : 0.22);
    final paint = Paint()
      ..color = silhouetteColor
      ..style = PaintingStyle.fill;
    final linePaint = Paint()
      ..color = silhouetteColor
      ..strokeWidth = 1.4
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    // Tiny sleigh runner & body
    final sleigh = Path()
      ..moveTo(origin.dx, origin.dy + 4)
      ..quadraticBezierTo(origin.dx + 10, origin.dy + 9, origin.dx + 22, origin.dy + 4)
      ..lineTo(origin.dx + 19, origin.dy - 3)
      ..lineTo(origin.dx + 4, origin.dy - 2)
      ..close();
    canvas.drawPath(sleigh, paint);
    canvas.drawLine(
      Offset(origin.dx + 2, origin.dy + 7),
      Offset(origin.dx + 24, origin.dy + 7),
      linePaint,
    );

    // Reindeer silhouettes + faint rein line ahead
    canvas.drawLine(
      Offset(origin.dx + 20, origin.dy),
      Offset(origin.dx + 56, origin.dy - 2),
      linePaint..strokeWidth = 0.8,
    );
    for (final dx in [34.0, 48.0, 62.0]) {
      final ry = origin.dy - 2 - (dx > 50 ? 1.0 : 0.0);
      canvas.drawOval(
        Rect.fromCenter(center: Offset(origin.dx + dx, ry), width: 7, height: 4),
        paint,
      );
      canvas.drawCircle(Offset(origin.dx + dx + 4, ry - 3), 2.0, paint);
    }
  }

  @override
  bool shouldRepaint(covariant _ChristmasAmbientPainter oldDelegate) {
    return oldDelegate.progress != progress ||
        oldDelegate.isDark != isDark ||
        oldDelegate.showSleigh != showSleigh ||
        oldDelegate.animateTwinkles != animateTwinkles ||
        oldDelegate.flakes.length != flakes.length;
  }
}

/// Festive gift box opening reward reveal for Christmas Victory & Lesson screens.
class ChristmasGiftReveal extends StatefulWidget {
  const ChristmasGiftReveal({
    super.key,
    this.revealed = true,
    this.animationsEnabled = true,
    this.size = 76,
    this.badgeText,
  });

  final bool revealed;
  final bool animationsEnabled;
  final double size;
  final String? badgeText;

  @override
  State<ChristmasGiftReveal> createState() => _ChristmasGiftRevealState();
}

class _ChristmasGiftRevealState extends State<ChristmasGiftReveal>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _lidLift;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 900),
    );
    _lidLift = CurvedAnimation(
      parent: _controller,
      curve: Curves.easeOutBack,
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _syncReveal();
  }

  @override
  void didUpdateWidget(covariant ChristmasGiftReveal oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.revealed != widget.revealed ||
        oldWidget.animationsEnabled != widget.animationsEnabled) {
      _syncReveal();
    }
  }

  void _syncReveal() {
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (!widget.revealed) {
      _controller.value = 0.0;
    } else if (!widget.animationsEnabled || reducedMotion) {
      _controller.value = 1.0;
    } else if (_controller.status != AnimationStatus.completed &&
        !_controller.isAnimating) {
      _controller.forward(from: 0.0);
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
    return AnimatedBuilder(
      animation: _lidLift,
      builder: (context, _) {
        final open = _lidLift.value;
        return SizedBox(
          width: widget.size,
          height: widget.size,
          child: CustomPaint(
            painter: _GiftBoxPainter(
              openProgress: open,
              boxRed: u.christmasRed,
              ribbonGold: u.warmGold,
              pineGreen: u.pineGreen,
            ),
            child: widget.badgeText != null && open > 0.35
                ? Align(
                    alignment: const Alignment(0, -0.75),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 8,
                        vertical: 3,
                      ),
                      decoration: BoxDecoration(
                        color: u.warmGold,
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Text(
                        widget.badgeText!,
                        style: const TextStyle(
                          color: Color(0xFF112D4E),
                          fontSize: 10.5,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ),
                  )
                : null,
          ),
        );
      },
    );
  }
}

class _GiftBoxPainter extends CustomPainter {
  const _GiftBoxPainter({
    required this.openProgress,
    required this.boxRed,
    required this.ribbonGold,
    required this.pineGreen,
  });

  final double openProgress;
  final Color boxRed;
  final Color ribbonGold;
  final Color pineGreen;

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width;
    final h = size.height;

    final glowPaint = Paint()
      ..color = ribbonGold.withValues(alpha: 0.25 * openProgress)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8);
    if (openProgress > 0.1) {
      canvas.drawCircle(Offset(w * 0.5, h * 0.36), w * 0.32, glowPaint);
    }

    // Box base
    final bodyRect = RRect.fromRectAndRadius(
      Rect.fromLTWH(w * 0.18, h * 0.42, w * 0.64, h * 0.48),
      const Radius.circular(8),
    );
    canvas.drawRRect(bodyRect, Paint()..color = boxRed);

    // Gold ribbon stripe
    canvas.drawRect(
      Rect.fromLTWH(w * 0.45, h * 0.42, w * 0.10, h * 0.48),
      Paint()..color = ribbonGold,
    );

    // Lid popping up & tilting slightly when opened
    canvas.save();
    canvas.translate(w * 0.14, h * 0.36 - openProgress * h * 0.14);
    canvas.rotate(-openProgress * 0.22);
    final lidRect = RRect.fromRectAndRadius(
      Rect.fromLTWH(0, 0, w * 0.72, h * 0.14),
      const Radius.circular(5),
    );
    canvas.drawRRect(lidRect, Paint()..color = Color.lerp(boxRed, Colors.black, 0.12)!);
    canvas.drawRect(
      Rect.fromLTWH(w * 0.31, 0, w * 0.10, h * 0.14),
      Paint()..color = ribbonGold,
    );
    // Bow loops
    final bowPaint = Paint()
      ..color = pineGreen
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.6;
    canvas.drawOval(Rect.fromLTWH(w * 0.24, -h * 0.08, w * 0.12, h * 0.09), bowPaint);
    canvas.drawOval(Rect.fromLTWH(w * 0.36, -h * 0.08, w * 0.12, h * 0.09), bowPaint);
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _GiftBoxPainter oldDelegate) =>
      oldDelegate.openProgress != openProgress;
}

/// Lightweight seasonal confetti overlay for victory & completed screens.
class ChristmasConfettiBurst extends StatefulWidget {
  const ChristmasConfettiBurst({
    super.key,
    required this.child,
    this.active = true,
    this.animationsEnabled = true,
  });

  final Widget child;
  final bool active;
  final bool animationsEnabled;

  @override
  State<ChristmasConfettiBurst> createState() => _ChristmasConfettiBurstState();
}

class _ChristmasConfettiBurstState extends State<ChristmasConfettiBurst>
    with SingleTickerProviderStateMixin {
  AnimationController? _controller;
  late final List<_ConfettiBit> _bits;

  @override
  void initState() {
    super.initState();
    final rng = math.Random(122526);
    _bits = List.generate(
      26,
      (i) => _ConfettiBit(
        x: 0.08 + rng.nextDouble() * 0.84,
        delay: rng.nextDouble() * 0.35,
        speed: 0.7 + rng.nextDouble() * 0.6,
        colorIndex: i % 4,
      ),
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _sync();
  }

  @override
  void didUpdateWidget(covariant ChristmasConfettiBurst oldWidget) {
    super.didUpdateWidget(oldWidget);
    _sync();
  }

  void _sync() {
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (widget.active && widget.animationsEnabled && !reducedMotion) {
      _controller ??= AnimationController(
        vsync: this,
        duration: const Duration(milliseconds: 2400),
      );
      if (!_controller!.isAnimating && !_controller!.isCompleted) {
        _controller!.forward();
      }
    } else {
      _controller?.stop();
    }
  }

  @override
  void dispose() {
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (!widget.active || _controller == null) return widget.child;
    final u = context.universe;
    final palette = [u.christmasRed, u.pineGreen, u.warmGold, u.snowWhite];
    return Stack(
      children: [
        widget.child,
        Positioned.fill(
          child: IgnorePointer(
            child: RepaintBoundary(
              child: AnimatedBuilder(
                animation: _controller!,
                builder: (context, _) {
                  final v = _controller!.value;
                  if (v >= 0.99) return const SizedBox.shrink();
                  return CustomPaint(
                    painter: _ConfettiBurstPainter(
                      progress: v,
                      bits: _bits,
                      palette: palette,
                    ),
                  );
                },
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _ConfettiBit {
  const _ConfettiBit({
    required this.x,
    required this.delay,
    required this.speed,
    required this.colorIndex,
  });

  final double x;
  final double delay;
  final double speed;
  final int colorIndex;
}

class _ConfettiBurstPainter extends CustomPainter {
  const _ConfettiBurstPainter({
    required this.progress,
    required this.bits,
    required this.palette,
  });

  final double progress;
  final List<_ConfettiBit> bits;
  final List<Color> palette;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.isEmpty) return;
    final paint = Paint()..style = PaintingStyle.fill;
    final fade = (1.0 - progress).clamp(0.0, 1.0);
    for (final b in bits) {
      final t = ((progress - b.delay) * b.speed).clamp(0.0, 1.0);
      if (t <= 0) continue;
      final dx = b.x * size.width + math.sin(t * math.pi * 3) * 14;
      final dy = t * size.height * 0.82;
      paint.color = palette[b.colorIndex].withValues(alpha: fade * 0.85);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromCenter(center: Offset(dx, dy), width: 7, height: 4),
          const Radius.circular(1.5),
        ),
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _ConfettiBurstPainter oldDelegate) =>
      oldDelegate.progress != progress;
}
