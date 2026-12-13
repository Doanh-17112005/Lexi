import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';

/// Gentle ambient snowflake backdrop for Christmas Winter mode.
///
/// Automatically respects `MediaQuery.maybeDisableAnimationsOf(context)`,
/// app lifecycle state, and [SettingsProvider] snow/animation toggles:
/// when reduced motion is enabled or animations are paused, no
/// [AnimationController] ticker runs and snowflakes render calmly.
class SnowflakeBackground extends StatefulWidget {
  const SnowflakeBackground({
    super.key,
    required this.child,
    this.enabled,
    this.snowflakeCount = 24,
    this.opacity = 0.55,
  });

  final Widget child;

  /// Overrides seasonal activation. When `null`, follows
  /// `context.universe.isChristmasWinter`.
  final bool? enabled;
  final int snowflakeCount;
  final double opacity;

  @override
  State<SnowflakeBackground> createState() => SnowflakeBackgroundState();
}

class SnowflakeBackgroundState extends State<SnowflakeBackground>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  AnimationController? _controller;
  late List<_SnowflakeSpec> _flakes;
  bool _isResumed = true;

  /// Exposed for verification in tests.
  bool get isAnimating => _controller?.isAnimating ?? false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _flakes = _generateFlakes(widget.snowflakeCount);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _syncAnimationState();
  }

  @override
  void didUpdateWidget(covariant SnowflakeBackground oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.snowflakeCount != widget.snowflakeCount) {
      _flakes = _generateFlakes(widget.snowflakeCount);
    }
    _syncAnimationState();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final next = state == AppLifecycleState.resumed;
    if (_isResumed != next) {
      _isResumed = next;
      _syncAnimationState();
    }
  }

  SettingsProvider? _maybeWatchSettings(BuildContext context) {
    try {
      return context.watch<SettingsProvider>();
    } catch (_) {
      return null;
    }
  }

  bool _isActive(BuildContext context, SettingsProvider? settings) {
    final seasonalActive = widget.enabled ?? context.universe.isChristmasWinter;
    if (!seasonalActive) return false;
    return settings?.snowEffectsEnabled ?? true;
  }

  bool _animationsDisabled(BuildContext context, SettingsProvider? settings) {
    final mqDisabled = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final settingOff = !(settings?.seasonalAnimationsEnabled ?? true);
    return mqDisabled || settingOff || !_isResumed;
  }

  void _syncAnimationState() {
    final settings = _maybeWatchSettings(context);
    final active = _isActive(context, settings);
    final reducedMotion = _animationsDisabled(context, settings);

    if (active && !reducedMotion) {
      _controller ??= AnimationController(
        vsync: this,
        duration: const Duration(seconds: 14),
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

  static List<_SnowflakeSpec> _generateFlakes(int count) {
    final rng = math.Random(20251225);
    return List<_SnowflakeSpec>.generate(
      math.max(0, count),
      (_) => _SnowflakeSpec(
        x: rng.nextDouble(),
        y: rng.nextDouble(),
        radius: 1.4 + rng.nextDouble() * 2.4,
        speed: 0.55 + rng.nextDouble() * 0.95,
        swayPhase: rng.nextDouble() * math.pi * 2,
        swayAmplitude: 0.008 + rng.nextDouble() * 0.015,
        alphaFactor: 0.45 + rng.nextDouble() * 0.55,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final settings = _maybeWatchSettings(context);
    final active = _isActive(context, settings);
    if (!active) {
      return widget.child;
    }

    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final flakeColor = isDark
        ? u.snowWhite
        : u.midnightBlue.withValues(alpha: 0.35);

    return Stack(
      children: [
        Positioned.fill(
          child: IgnorePointer(
            child: RepaintBoundary(
              child: _controller != null
                  ? AnimatedBuilder(
                      animation: _controller!,
                      builder: (context, _) {
                        return CustomPaint(
                          painter: _SnowflakePainter(
                            flakes: _flakes,
                            progress: _controller!.value,
                            color: flakeColor,
                            baseOpacity: widget.opacity,
                          ),
                        );
                      },
                    )
                  : CustomPaint(
                      painter: _SnowflakePainter(
                        flakes: _flakes,
                        progress: 0.0,
                        color: flakeColor,
                        baseOpacity: widget.opacity,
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

class _SnowflakeSpec {
  const _SnowflakeSpec({
    required this.x,
    required this.y,
    required this.radius,
    required this.speed,
    required this.swayPhase,
    required this.swayAmplitude,
    required this.alphaFactor,
  });

  final double x;
  final double y;
  final double radius;
  final double speed;
  final double swayPhase;
  final double swayAmplitude;
  final double alphaFactor;
}

class _SnowflakePainter extends CustomPainter {
  const _SnowflakePainter({
    required this.flakes,
    required this.progress,
    required this.color,
    required this.baseOpacity,
  });

  final List<_SnowflakeSpec> flakes;
  final double progress;
  final Color color;
  final double baseOpacity;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.isEmpty || flakes.isEmpty) return;

    final paint = Paint()..style = PaintingStyle.fill;
    for (final flake in flakes) {
      final dy = ((flake.y + progress * flake.speed) % 1.0) * size.height;
      final sway =
          math.sin(progress * math.pi * 2 + flake.swayPhase) *
          flake.swayAmplitude *
          size.width;
      final dx = (flake.x * size.width + sway).clamp(0.0, size.width);

      paint.color = color.withValues(
        alpha: (baseOpacity * flake.alphaFactor).clamp(0.05, 1.0),
      );
      canvas.drawCircle(Offset(dx, dy), flake.radius, paint);
    }
  }

  @override
  bool shouldRepaint(covariant _SnowflakePainter oldDelegate) {
    return oldDelegate.progress != progress ||
        oldDelegate.color != color ||
        oldDelegate.baseOpacity != baseOpacity ||
        oldDelegate.flakes.length != flakes.length;
  }
}
