import 'dart:math' as math;
import 'dart:ui';

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Procedural multi-layer [UniverseTokens] observatory / winter gradient
/// background for authentication screens.
///
/// Adapts automatically between Default Universe Light/Dark and Christmas
/// Winter Light/Dark without relying on external raster assets, and respects
/// `MediaQuery.maybeDisableAnimationsOf(context)` for reduced motion.
class AuthGradientBackground extends StatefulWidget {
  final Widget child;

  const AuthGradientBackground({super.key, required this.child});

  @override
  State<AuthGradientBackground> createState() => _AuthGradientBackgroundState();
}

class _AuthGradientBackgroundState extends State<AuthGradientBackground>
    with TickerProviderStateMixin {
  late final AnimationController _floatCtrl;
  late final AnimationController _particleCtrl;
  late final List<_Particle> _particles;

  @override
  void initState() {
    super.initState();

    _floatCtrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 6),
    );

    _particleCtrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 12),
    );

    final rng = math.Random(42);
    _particles = List.generate(18, (i) => _Particle.random(rng, i));
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _syncAnimations();
  }

  void _syncAnimations() {
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (reducedMotion) {
      _floatCtrl.stop();
      _particleCtrl.stop();
    } else {
      if (!_floatCtrl.isAnimating) {
        _floatCtrl.repeat(reverse: true);
      }
      if (!_particleCtrl.isAnimating) {
        _particleCtrl.repeat();
      }
    }
  }

  @override
  void dispose() {
    _floatCtrl.dispose();
    _particleCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final isWinter = u.isChristmasWinter;
    final size = MediaQuery.sizeOf(context);

    final List<Color> skyColors;
    final Color primaryOrbColor;
    final Color secondaryOrbColor;
    final Color horizonColor;
    final List<Color> particlePalette;

    if (isWinter) {
      // Keep AuthGradientBackground translucent in Christmas Mode so the global
      // 7-layer ChristmasWonderlandShell WebP illustration at MaterialApp.builder
      // shines clearly behind Welcome / Login / Register / Onboarding forms.
      skyColors = isDark
          ? [
              u.canvas.withValues(alpha: 0.40),
              u.midnightBlue.withValues(alpha: 0.22),
              Colors.transparent,
            ]
          : [
              u.snowWhite.withValues(alpha: 0.45),
              Color.lerp(u.snowWhite, u.pineGreenContainer, 0.55)!
                  .withValues(alpha: 0.24),
              Colors.transparent,
            ];
      primaryOrbColor = (isDark ? u.warmGold : u.pineGreen)
          .withValues(alpha: isDark ? 0.14 : 0.11);
      secondaryOrbColor = (isDark ? u.teal : u.christmasRed)
          .withValues(alpha: isDark ? 0.12 : 0.08);
      horizonColor = (isDark ? u.snowWhite : u.frostBorder)
          .withValues(alpha: isDark ? 0.08 : 0.45);
      particlePalette = [
        u.snowWhite,
        u.warmGold,
        u.teal,
        u.christmasRed,
      ];
    } else {
      skyColors = isDark
          ? [
              u.canvas,
              u.heroSurface,
              u.surface,
            ]
          : [
              u.canvas,
              Color.lerp(u.canvas, u.tealContainer, 0.55)!,
              u.surfaceAlt,
            ];
      primaryOrbColor = u.teal.withValues(alpha: isDark ? 0.14 : 0.11);
      secondaryOrbColor = u.violet.withValues(alpha: isDark ? 0.14 : 0.10);
      horizonColor = u.borderSubtle.withValues(alpha: isDark ? 0.28 : 0.45);
      particlePalette = [
        u.amber,
        u.teal,
        u.violet,
        u.coral,
      ];
    }

    final floatOffset = Tween<double>(
      begin: -12.0,
      end: 12.0,
    ).animate(CurvedAnimation(parent: _floatCtrl, curve: Curves.easeInOut));

    return Stack(
      fit: StackFit.expand,
      children: [
        // Layer 1: Universe / Winter sky gradient
        Positioned.fill(
          child: IgnorePointer(
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: skyColors,
                ),
              ),
            ),
          ),
        ),

        // Layer 2: Ambient observatory / winter aura orbs & soft horizon
        Positioned.fill(
          child: IgnorePointer(
            child: RepaintBoundary(
              child: AnimatedBuilder(
                animation: floatOffset,
                builder: (context, _) {
                  return CustomPaint(
                    painter: _ObservatoryBackdropPainter(
                      floatY: floatOffset.value,
                      primaryOrbColor: primaryOrbColor,
                      secondaryOrbColor: secondaryOrbColor,
                      horizonColor: horizonColor,
                      accentRingColor: (isWinter ? u.warmGold : u.teal)
                          .withValues(alpha: isDark ? 0.18 : 0.16),
                    ),
                  );
                },
              ),
            ),
          ),
        ),

        // Layer 3: Gentle rising starlight / snowfall particles
        Positioned.fill(
          child: IgnorePointer(
            child: RepaintBoundary(
              child: AnimatedBuilder(
                animation: _particleCtrl,
                builder: (_, __) {
                  return Stack(
                    children: [
                      for (int i = 0; i < _particles.length; i++)
                        _buildParticle(
                          _particles[i],
                          particlePalette[i % particlePalette.length],
                          size,
                        ),
                    ],
                  );
                },
              ),
            ),
          ),
        ),

        // Layer 4: Interactive auth form content
        widget.child,
      ],
    );
  }

  Widget _buildParticle(_Particle p, Color color, Size size) {
    final t = (_particleCtrl.value + p.phaseOffset) % 1.0;
    final x = p.startX * size.width;
    final y = p.startY * size.height - t * p.travel * size.height;
    final opacity = _particleOpacity(t);

    return Positioned(
      left: x + math.sin(t * 2 * math.pi * p.swayFreq) * p.swayAmp,
      top: y,
      child: Opacity(
        opacity: opacity,
        child: _ParticleWidget(size: p.size, color: color),
      ),
    );
  }

  /// Fade-in at bottom, hold, fade-out near top
  double _particleOpacity(double t) {
    if (t < 0.15) return t / 0.15;
    if (t > 0.85) return (1.0 - t) / 0.15;
    return 1.0;
  }
}

class _ObservatoryBackdropPainter extends CustomPainter {
  const _ObservatoryBackdropPainter({
    required this.floatY,
    required this.primaryOrbColor,
    required this.secondaryOrbColor,
    required this.horizonColor,
    required this.accentRingColor,
  });

  final double floatY;
  final Color primaryOrbColor;
  final Color secondaryOrbColor;
  final Color horizonColor;
  final Color accentRingColor;

  @override
  void paint(Canvas canvas, Size size) {
    if (size.isEmpty) return;

    final w = size.width;
    final h = size.height;

    canvas.drawCircle(
      Offset(w * 0.18, h * 0.20 + floatY),
      math.min(w, h) * 0.28,
      Paint()..color = primaryOrbColor,
    );
    canvas.drawCircle(
      Offset(w * 0.84, h * 0.30 - floatY * 0.8),
      math.min(w, h) * 0.24,
      Paint()..color = secondaryOrbColor,
    );

    canvas.drawCircle(
      Offset(w * 0.50, h * 0.45),
      math.min(w, h) * 0.40,
      Paint()
        ..color = accentRingColor
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2,
    );

    final horizon = Path()
      ..moveTo(0, h * 0.82)
      ..quadraticBezierTo(w * 0.35, h * 0.74, w * 0.70, h * 0.83)
      ..quadraticBezierTo(w * 0.88, h * 0.87, w, h * 0.79)
      ..lineTo(w, h)
      ..lineTo(0, h)
      ..close();
    canvas.drawPath(horizon, Paint()..color = horizonColor);
  }

  @override
  bool shouldRepaint(covariant _ObservatoryBackdropPainter oldDelegate) {
    return oldDelegate.floatY != floatY ||
        oldDelegate.primaryOrbColor != primaryOrbColor ||
        oldDelegate.secondaryOrbColor != secondaryOrbColor ||
        oldDelegate.horizonColor != horizonColor ||
        oldDelegate.accentRingColor != accentRingColor;
  }
}

class _Particle {
  final double startX;
  final double startY;
  final double travel;
  final double size;
  final double phaseOffset;
  final double swayAmp;
  final double swayFreq;

  const _Particle({
    required this.startX,
    required this.startY,
    required this.travel,
    required this.size,
    required this.phaseOffset,
    required this.swayAmp,
    required this.swayFreq,
  });

  factory _Particle.random(math.Random rng, int index) {
    return _Particle(
      startX: rng.nextDouble(),
      startY: 0.8 + rng.nextDouble() * 0.35,
      travel: 0.45 + rng.nextDouble() * 0.4,
      size: 4.0 + rng.nextDouble() * 6.5,
      phaseOffset: rng.nextDouble(),
      swayAmp: 8.0 + rng.nextDouble() * 18.0,
      swayFreq: 0.5 + rng.nextDouble() * 1.5,
    );
  }
}

class _ParticleWidget extends StatelessWidget {
  final double size;
  final Color color;

  const _ParticleWidget({required this.size, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: color.withValues(alpha: 0.55),
        boxShadow: [
          BoxShadow(
            color: color.withValues(alpha: 0.32),
            blurRadius: size * 1.4,
            spreadRadius: size * 0.25,
          ),
        ],
      ),
    );
  }
}

/// Hero page transition for smooth navigation between auth pages
class AuthPageRoute<T> extends PageRouteBuilder<T> {
  final Widget page;
  final String? heroTag;

  AuthPageRoute({required this.page, this.heroTag})
    : super(
        pageBuilder: (context, animation, secondaryAnimation) => page,
        transitionsBuilder: (context, animation, secondaryAnimation, child) {
          final fadeAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
            CurvedAnimation(parent: animation, curve: Curves.easeOutCubic),
          );

          final scaleAnimation = Tween<double>(begin: 0.9, end: 1.0).animate(
            CurvedAnimation(parent: animation, curve: Curves.easeOutCubic),
          );

          final slideAnimation =
              Tween<Offset>(
                begin: const Offset(0.0, 0.1),
                end: Offset.zero,
              ).animate(
                CurvedAnimation(parent: animation, curve: Curves.easeOutCubic),
              );

          return FadeTransition(
            opacity: fadeAnimation,
            child: ScaleTransition(
              scale: scaleAnimation,
              child: SlideTransition(position: slideAnimation, child: child),
            ),
          );
        },
        transitionDuration: const Duration(milliseconds: 600),
        reverseTransitionDuration: const Duration(milliseconds: 400),
      );
}

/// Glassmorphism card for auth forms
class GlassmorphicAuthCard extends StatelessWidget {
  final Widget child;
  final EdgeInsets? padding;
  final double borderRadius;

  const GlassmorphicAuthCard({
    super.key,
    required this.child,
    this.padding,
    this.borderRadius = 24,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return ClipRRect(
      borderRadius: BorderRadius.circular(borderRadius),
      child: BackdropFilter(
        filter: ImageFilter.blur(sigmaX: 18, sigmaY: 18),
        child: Container(
          padding: padding ?? const EdgeInsets.all(24),
          decoration: BoxDecoration(
            color: u.surface.withValues(alpha: 0.72),
            borderRadius: BorderRadius.circular(borderRadius),
            boxShadow: [
              BoxShadow(
                color: u.shadowColor,
                blurRadius: 24,
                spreadRadius: 2,
                offset: const Offset(0, 8),
              ),
            ],
            border: Border.all(
              color: u.isChristmasWinter
                  ? u.frostBorder.withValues(alpha: 0.85)
                  : u.borderSubtle.withValues(alpha: 0.75),
              width: 1.5,
            ),
          ),
          child: child,
        ),
      ),
    );
  }
}
