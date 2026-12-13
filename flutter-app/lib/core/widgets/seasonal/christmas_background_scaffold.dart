import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/christmas_animation_engine.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';

/// Page-level visual variants for the Christmas Winter Wonderland backdrop.
enum ChristmasSceneVariant {
  wonderland,
  roadmap,
  gameArena,
  cozyReading,
  authWelcome,
}

/// Asset catalog & layer mapping for [ChristmasWonderlandShell] and
/// [ChristmasBackgroundScaffold].
class ChristmasWonderlandArtwork {
  const ChristmasWonderlandArtwork._();

  static const String backgroundLightAsset =
      'assets/christmas/background_light.webp';
  static const String backgroundDarkAsset =
      'assets/christmas/background_dark.webp';
  static const String backgroundMobileLightAsset =
      'assets/christmas/background_mobile_light.webp';
  static const String backgroundMobileDarkAsset =
      'assets/christmas/background_mobile_dark.webp';
  static const String headerGarlandAsset =
      'assets/christmas/header_garland.webp';
  static const String christmasTreeAsset =
      'assets/christmas/christmas_tree.webp';
  static const String giftBoxesAsset = 'assets/christmas/gift_boxes.webp';
  static const String snowForegroundAsset =
      'assets/christmas/snow_foreground.webp';
  static const String fairyLightsAsset = 'assets/christmas/fairy_lights.webp';

  static const String lightWonderlandAsset = backgroundLightAsset;
  static const String darkWonderlandAsset = backgroundDarkAsset;
  static const String roadmapWonderlandAsset =
      'assets/christmas/christmas_roadmap_wonderland.webp';
  static const String gameArenaAsset =
      'assets/christmas/christmas_game_arena.webp';
  static const String heroBannerAsset =
      'assets/christmas/christmas_hero_banner.webp';

  static String assetFor({
    required ChristmasSceneVariant variant,
    required bool isDark,
    bool isCompactPortrait = false,
  }) {
    switch (variant) {
      case ChristmasSceneVariant.roadmap:
        return roadmapWonderlandAsset;
      case ChristmasSceneVariant.gameArena:
        return gameArenaAsset;
      case ChristmasSceneVariant.wonderland:
      case ChristmasSceneVariant.cozyReading:
      case ChristmasSceneVariant.authWelcome:
        if (isCompactPortrait) {
          return isDark ? backgroundMobileDarkAsset : backgroundMobileLightAsset;
        }
        return isDark ? backgroundDarkAsset : backgroundLightAsset;
    }
  }
}

/// Global 7-layer Christmas Winter Wonderland background shell applied around
/// the entire learner `MaterialApp` when [SeasonalThemeMode.christmasWinter]
/// is active.
///
/// Layers (bottom -> top):
/// 1. Sky layer (daylight winter gradient or midnight blue starry gradient)
/// 2. Illustrated Mountain + Pine Forest + Christmas Village layer (with mild
///    value-listenable scroll parallax when scrolling)
/// 3. Soft readability veil preserving crisp contrast under cards
/// 4. Ambient starlight / occasional Santa sleigh / drifting snow layers
/// 5. Horizon snow glow foreground layer
/// 6. Interactive application content layer (`child`)
///
/// When [enabled] is `false` (Universe Mode), returns [child] directly with
/// zero Christmas widgets, decorations, or tickers active.
class ChristmasWonderlandShell extends StatefulWidget {
  const ChristmasWonderlandShell({
    super.key,
    required this.child,
    required this.enabled,
    this.variant = ChristmasSceneVariant.wonderland,
    this.snowEnabled = true,
    this.animationsEnabled = true,
    this.enableParallax = true,
  });

  final Widget child;
  final bool enabled;
  final ChristmasSceneVariant variant;
  final bool snowEnabled;
  final bool animationsEnabled;
  final bool enableParallax;

  @override
  State<ChristmasWonderlandShell> createState() =>
      _ChristmasWonderlandShellState();
}

class _ChristmasWonderlandShellState extends State<ChristmasWonderlandShell> {
  final ValueNotifier<double> _parallaxY = ValueNotifier<double>(0.0);

  @override
  void dispose() {
    _parallaxY.dispose();
    super.dispose();
  }

  bool _onScrollNotification(ScrollNotification notification) {
    if (!widget.enabled || !widget.enableParallax) return false;
    if (notification.metrics.axis != Axis.vertical) return false;
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (reducedMotion || !widget.animationsEnabled) return false;
    final clamped = -(notification.metrics.pixels * 0.04).clamp(-16.0, 16.0);
    if ((_parallaxY.value - clamped).abs() >= 0.5) {
      _parallaxY.value = clamped;
    }
    return false;
  }

  @override
  Widget build(BuildContext context) {
    if (!widget.enabled) {
      return widget.child;
    }

    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final viewportSize = MediaQuery.maybeSizeOf(context);
    final isCompactPortrait =
        viewportSize != null &&
        (viewportSize.width < 650 ||
            viewportSize.height > viewportSize.width * 1.15);
    final artworkAsset = ChristmasWonderlandArtwork.assetFor(
      variant: widget.variant,
      isDark: isDark,
      isCompactPortrait: isCompactPortrait,
    );

    final List<Color> skyColors = isDark
        ? [
            const Color(0xFF06101F),
            u.canvas,
            u.midnightBlue,
          ]
        : [
            const Color(0xFFCDE7FA),
            const Color(0xFFE7F3FC),
            u.snowWhite,
          ];

    final List<Color> scrimColors;
    switch (widget.variant) {
      case ChristmasSceneVariant.gameArena:
        scrimColors = isDark
            ? [
                u.canvas.withValues(alpha: 0.28),
                u.midnightBlue.withValues(alpha: 0.18),
                u.canvas.withValues(alpha: 0.24),
              ]
            : [
                u.snowWhite.withValues(alpha: 0.24),
                u.snowWhite.withValues(alpha: 0.16),
                u.snowWhite.withValues(alpha: 0.20),
              ];
        break;
      case ChristmasSceneVariant.roadmap:
        scrimColors = isDark
            ? [
                u.canvas.withValues(alpha: 0.22),
                u.midnightBlue.withValues(alpha: 0.12),
                u.canvas.withValues(alpha: 0.18),
              ]
            : [
                u.snowWhite.withValues(alpha: 0.20),
                u.snowWhite.withValues(alpha: 0.10),
                u.snowWhite.withValues(alpha: 0.14),
              ];
        break;
      case ChristmasSceneVariant.cozyReading:
        scrimColors = isDark
            ? [
                u.canvas.withValues(alpha: 0.44),
                u.midnightBlue.withValues(alpha: 0.36),
                u.canvas.withValues(alpha: 0.32),
              ]
            : [
                u.snowWhite.withValues(alpha: 0.45),
                u.snowWhite.withValues(alpha: 0.38),
                u.snowWhite.withValues(alpha: 0.32),
              ];
        break;
      case ChristmasSceneVariant.authWelcome:
      case ChristmasSceneVariant.wonderland:
        scrimColors = isDark
            ? [
                u.canvas.withValues(alpha: 0.14),
                u.midnightBlue.withValues(alpha: 0.07),
                u.canvas.withValues(alpha: 0.05),
              ]
            : [
                Colors.white.withValues(alpha: 0.08),
                Colors.white.withValues(alpha: 0.04),
                Colors.white.withValues(alpha: 0.02),
              ];
        break;
    }

    final horizonGlow = isDark
        ? u.warmGold.withValues(alpha: 0.10)
        : Colors.white.withValues(alpha: 0.26);

    return NotificationListener<ScrollNotification>(
      onNotification: _onScrollNotification,
      child: Stack(
        key: Key('christmas-wonderland-shell-${widget.variant.name}'),
        fit: StackFit.expand,
        children: [
          // Layer 1: Sky base gradient
          Positioned.fill(
            child: IgnorePointer(
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: skyColors,
                  ),
                ),
              ),
            ),
          ),

          // Layer 2: Multi-depth mountain / forest / Christmas village artwork
          Positioned.fill(
            child: IgnorePointer(
              child: ValueListenableBuilder<double>(
                valueListenable: _parallaxY,
                builder: (context, offset, child) {
                  return Transform.translate(
                    offset: Offset(0, offset),
                    child: Transform.scale(scale: 1.04, child: child),
                  );
                },
                child: Image.asset(
                  artworkAsset,
                  fit: BoxFit.cover,
                  alignment: Alignment.bottomCenter,
                  filterQuality: FilterQuality.medium,
                  errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                ),
              ),
            ),
          ),

          // Layer 3: Gentle readability veil preserving vibrant village colors
          Positioned.fill(
            child: IgnorePointer(
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: scrimColors,
                  ),
                ),
              ),
            ),
          ),

          // Layer 3b: Warm fairy string lights along top sky arc
          Positioned(
            left: 0,
            right: 0,
            top: 0,
            height: 108,
            child: IgnorePointer(
              child: Opacity(
                opacity: isDark ? 0.90 : 0.72,
                child: Image.asset(
                  ChristmasWonderlandArtwork.fairyLightsAsset,
                  fit: BoxFit.cover,
                  alignment: Alignment.topCenter,
                  errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                ),
              ),
            ),
          ),

          // Layer 4 & 5: Starlight, Santa sleigh & multi-depth falling snow
          ChristmasAmbientOverlay(
            enabled: true,
            snowEnabled: widget.snowEnabled,
            animationsEnabled: widget.animationsEnabled,
            showSantaSleigh:
                widget.variant == ChristmasSceneVariant.wonderland ||
                widget.variant == ChristmasSceneVariant.roadmap,
            child: Stack(
              fit: StackFit.expand,
              children: [
                // Layer 6a: Soft snow foreground drifts along viewport bottom
                Positioned(
                  left: 0,
                  right: 0,
                  bottom: 0,
                  height: 88,
                  child: IgnorePointer(
                    child: Opacity(
                      opacity: isDark ? 0.88 : 0.78,
                      child: Image.asset(
                        ChristmasWonderlandArtwork.snowForegroundAsset,
                        fit: BoxFit.cover,
                        alignment: Alignment.bottomCenter,
                        errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                      ),
                    ),
                  ),
                ),
                // Layer 6b: Subtle warm lantern / snow foreground edge light
                Positioned(
                  left: 0,
                  right: 0,
                  bottom: 0,
                  height: 72,
                  child: IgnorePointer(
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [Colors.transparent, horizonGlow],
                        ),
                      ),
                    ),
                  ),
                ),
                // Layer 7: Foreground interactive application UI
                widget.child,
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Page-level wrapper for screens with specialized Christmas backdrops such as
/// the mini-game arena or learning roadmap.
class ChristmasBackgroundScaffold extends StatelessWidget {
  const ChristmasBackgroundScaffold({
    super.key,
    required this.child,
    this.variant = ChristmasSceneVariant.wonderland,
    this.snowEnabled = true,
    this.animationsEnabled = true,
  });

  final Widget child;
  final ChristmasSceneVariant variant;
  final bool snowEnabled;
  final bool animationsEnabled;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    if (!u.isChristmasWinter) return child;
    SettingsProvider? settings;
    try {
      settings = context.watch<SettingsProvider>();
    } catch (_) {
      settings = null;
    }
    return ChristmasWonderlandShell(
      enabled: true,
      variant: variant,
      snowEnabled: snowEnabled && (settings?.snowEffectsEnabled ?? true),
      animationsEnabled:
          animationsEnabled && (settings?.seasonalAnimationsEnabled ?? true),
      enableParallax: false,
      child: child,
    );
  }
}
