import 'package:flutter/material.dart';
import 'seasonal_theme_mode.dart';

export 'seasonal_theme_mode.dart';

/// Semantic design tokens for "LexiLingo — Your English Universe" and
/// seasonal variants such as Christmas Winter.
///
/// Built around Deep Navy structure, Cosmos Teal primary actions,
/// Nebula Violet AI/mastery highlights, and Solar Amber/Coral energy cues,
/// with winter palette overrides (Midnight Blue `#112D4E`, Pine Green
/// `#176B5B`, Christmas Red `#C83F47`, Warm Gold `#F2C66D`, Snow White
/// `#F5F9FC`) across Christmas Light and Dark modes.
@immutable
class UniverseTokens extends ThemeExtension<UniverseTokens> {
  const UniverseTokens({
    required this.canvas,
    required this.surface,
    required this.surfaceAlt,
    required this.surfaceElevated,
    required this.heroSurface,
    required this.heroSurfaceBorder,
    required this.heroTextPrimary,
    required this.heroTextSecondary,
    required this.borderSubtle,
    required this.borderStrong,
    required this.textPrimary,
    required this.textSecondary,
    required this.textMuted,
    required this.teal,
    required this.tealText,
    required this.onTeal,
    required this.tealContainer,
    required this.violet,
    required this.violetText,
    required this.violetContainer,
    required this.amber,
    required this.amberText,
    required this.amberContainer,
    required this.coral,
    required this.coralText,
    required this.coralContainer,
    required this.shadowColor,
    this.seasonalMode = SeasonalThemeMode.universe,
    this.midnightBlue = const Color(0xFF112D4E),
    this.pineGreen = const Color(0xFF176B5B),
    this.pineGreenText = const Color(0xFF12584A),
    this.pineGreenContainer = const Color(0xFFE3F3EF),
    this.christmasRed = const Color(0xFFC83F47),
    this.christmasRedText = const Color(0xFFA92D35),
    this.christmasRedContainer = const Color(0xFFFCE8EA),
    this.warmGold = const Color(0xFFF2C66D),
    this.warmGoldText = const Color(0xFF7D5206),
    this.warmGoldContainer = const Color(0xFFFEF5E0),
    this.snowWhite = const Color(0xFFF5F9FC),
    this.frostBorder = const Color(0xFFD4E1EF),
  });

  final Color canvas;
  final Color surface;
  final Color surfaceAlt;
  final Color surfaceElevated;
  final Color heroSurface;
  final Color heroSurfaceBorder;
  final Color heroTextPrimary;
  final Color heroTextSecondary;
  final Color borderSubtle;
  final Color borderStrong;
  final Color textPrimary;
  final Color textSecondary;
  final Color textMuted;
  final Color teal;
  final Color tealText;
  final Color onTeal;
  final Color tealContainer;
  final Color violet;
  final Color violetText;
  final Color violetContainer;
  final Color amber;
  final Color amberText;
  final Color amberContainer;
  final Color coral;
  final Color coralText;
  final Color coralContainer;
  final Color shadowColor;

  /// Active seasonal theme variant.
  final SeasonalThemeMode seasonalMode;

  /// Winter & festive brand palette tokens.
  final Color midnightBlue;
  final Color pineGreen;
  final Color pineGreenText;
  final Color pineGreenContainer;
  final Color christmasRed;
  final Color christmasRedText;
  final Color christmasRedContainer;
  final Color warmGold;
  final Color warmGoldText;
  final Color warmGoldContainer;
  final Color snowWhite;
  final Color frostBorder;

  bool get isChristmasWinter =>
      seasonalMode == SeasonalThemeMode.christmasWinter;

  bool get isDarkSurface => canvas.computeLuminance() < 0.2;

  /// Root scaffold fill: transparent in Christmas Mode so the global 7-layer
  /// Wonderland shell shines behind screens; solid [canvas] in Universe Mode.
  Color get scaffoldBackground =>
      isChristmasWinter ? Colors.transparent : canvas;

  /// Translucent frosted surface for cards/panels in Christmas Mode so text stays
  /// crisp (>= 4.5:1) while the village & lighting shine through clearly.
  Color get frostedSurface => isChristmasWinter
      ? (isDarkSurface
            ? const Color(0xCC0F2644)
            : const Color(0xDBFFFFFF))
      : surface;

  Color get frostedSurfaceAlt => isChristmasWinter
      ? (isDarkSurface
            ? const Color(0xC215345B)
            : const Color(0xCCF0F7FD))
      : surfaceAlt;

  Color get headerGlassSurface => isChristmasWinter
      ? (isDarkSurface
            ? const Color(0xCF0C203B)
            : const Color(0xD4F5FAFE))
      : surface;

  /// Light Mode — "Daylight Observatory"
  static const UniverseTokens light = UniverseTokens(
    canvas: Color(0xFFF4F7FB),
    surface: Color(0xFFFFFFFF),
    surfaceAlt: Color(0xFFEBF1F8),
    surfaceElevated: Color(0xFFFFFFFF),
    heroSurface: Color(0xFF0E1A33),
    heroSurfaceBorder: Color(0xFF233863),
    heroTextPrimary: Color(0xFFF8FAFC),
    heroTextSecondary: Color(0xFFB8C9E8),
    borderSubtle: Color(0xFFD6E1EE),
    borderStrong: Color(0xFFB8CBE0),
    textPrimary: Color(0xFF0B1528),
    textSecondary: Color(0xFF3B4D68),
    textMuted: Color(0xFF5D708C),
    teal: Color(0xFF0D9488),
    tealText: Color(0xFF0F766E),
    onTeal: Color(0xFFFFFFFF),
    tealContainer: Color(0xFFE6F7F5),
    violet: Color(0xFF6D28D9),
    violetText: Color(0xFF5B21B6),
    violetContainer: Color(0xFFF1EBFF),
    amber: Color(0xFFD97706),
    amberText: Color(0xFFB45309),
    amberContainer: Color(0xFFFEF3C7),
    coral: Color(0xFFEA580C),
    coralText: Color(0xFFC2410C),
    coralContainer: Color(0xFFFFEDD5),
    shadowColor: Color(0x120B1528),
    seasonalMode: SeasonalThemeMode.universe,
    frostBorder: Color(0xFFD6E1EE),
  );

  /// Dark Mode — "Deep Space Observatory"
  static const UniverseTokens dark = UniverseTokens(
    canvas: Color(0xFF080F1E),
    surface: Color(0xFF101A2F),
    surfaceAlt: Color(0xFF172540),
    surfaceElevated: Color(0xFF1B2B4B),
    heroSurface: Color(0xFF12203B),
    heroSurfaceBorder: Color(0xFF2B4474),
    heroTextPrimary: Color(0xFFF1F6FF),
    heroTextSecondary: Color(0xFFB8C7E0),
    borderSubtle: Color(0xFF24375C),
    borderStrong: Color(0xFF355182),
    textPrimary: Color(0xFFF1F6FF),
    textSecondary: Color(0xFFB8C7E0),
    textMuted: Color(0xFF8CA2C4),
    teal: Color(0xFF2DD4BF),
    tealText: Color(0xFF5EEAD4),
    onTeal: Color(0xFF052925),
    tealContainer: Color(0xFF10343B),
    violet: Color(0xFFA78BFA),
    violetText: Color(0xFFC4B5FD),
    violetContainer: Color(0xFF251D4B),
    amber: Color(0xFFFBBF24),
    amberText: Color(0xFFFCD34D),
    amberContainer: Color(0xFF35250E),
    coral: Color(0xFFFB923C),
    coralText: Color(0xFFFDBA74),
    coralContainer: Color(0xFF3A1F12),
    shadowColor: Color(0x47000000),
    seasonalMode: SeasonalThemeMode.universe,
    pineGreenText: Color(0xFF7EE8D4),
    pineGreenContainer: Color(0xFF123D3B),
    christmasRedText: Color(0xFFFF9CA1),
    christmasRedContainer: Color(0xFF471C24),
    warmGoldText: Color(0xFFF7D894),
    warmGoldContainer: Color(0xFF3D2E14),
    frostBorder: Color(0xFF2B4474),
  );

  /// Christmas Winter Light Mode — "Frosted Snowfall & Evergreen"
  static const UniverseTokens christmasLight = UniverseTokens(
    canvas: Color(0xFFF5F9FC), // Snow White
    surface: Color(0xFFFFFFFF),
    surfaceAlt: Color(0xFFEAF1F8),
    surfaceElevated: Color(0xFFFFFFFF),
    heroSurface: Color(0xFF112D4E), // Midnight Blue
    heroSurfaceBorder: Color(0xFF254A75),
    heroTextPrimary: Color(0xFFF5F9FC), // Snow White
    heroTextSecondary: Color(0xFFC9DBEE),
    borderSubtle: Color(0xFFD4E1EF),
    borderStrong: Color(0xFFA9C1DB),
    textPrimary: Color(0xFF112D4E), // Midnight Blue (13.14:1 on Snow White)
    textSecondary: Color(0xFF2B4564), // 9.28:1 on Snow White
    textMuted: Color(0xFF4A6382), // 5.84:1 on Snow White
    teal: Color(0xFF176B5B), // Pine Green (6.38:1 on white, 6.03:1 on snow)
    tealText: Color(0xFF12584A), // 7.27:1 on tealContainer
    onTeal: Color(0xFFFFFFFF), // 6.38:1 on Pine Green
    tealContainer: Color(0xFFE3F3EF),
    violet: Color(0xFF6D28D9),
    violetText: Color(0xFF5B21B6),
    violetContainer: Color(0xFFEFEAFD),
    amber: Color(0xFF946308), // 5.19:1 on white, 4.90:1 on Snow White
    amberText: Color(0xFF7D5206), // 6.28:1 on amberContainer
    amberContainer: Color(0xFFFEF5E0),
    coral: Color(0xFFC83F47), // Christmas Red (4.93:1 on white, 4.66:1 on snow)
    coralText: Color(0xFFA92D35), // 5.74:1 on coralContainer
    coralContainer: Color(0xFFFCE8EA),
    shadowColor: Color(0x14112D4E),
    seasonalMode: SeasonalThemeMode.christmasWinter,
    midnightBlue: Color(0xFF112D4E),
    pineGreen: Color(0xFF176B5B),
    pineGreenText: Color(0xFF12584A),
    pineGreenContainer: Color(0xFFE3F3EF),
    christmasRed: Color(0xFFC83F47),
    christmasRedText: Color(0xFFA92D35),
    christmasRedContainer: Color(0xFFFCE8EA),
    warmGold: Color(0xFFF2C66D),
    warmGoldText: Color(0xFF7D5206),
    warmGoldContainer: Color(0xFFFEF5E0),
    snowWhite: Color(0xFFF5F9FC),
    frostBorder: Color(0xFFD4E1EF),
  );

  /// Christmas Winter Dark Mode — "Midnight Hearth & Starlight Gold"
  static const UniverseTokens christmasDark = UniverseTokens(
    canvas: Color(0xFF091729),
    surface: Color(0xFF112D4E), // Midnight Blue
    surfaceAlt: Color(0xFF16375E),
    surfaceElevated: Color(0xFF1B4270),
    heroSurface: Color(0xFF15355B),
    heroSurfaceBorder: Color(0xFF2D588A),
    heroTextPrimary: Color(0xFFF5F9FC), // Snow White (11.72:1 on heroSurface)
    heroTextSecondary: Color(0xFFC6D8EC), // 8.53:1 on heroSurface
    borderSubtle: Color(0xFF244872),
    borderStrong: Color(0xFF39679B),
    textPrimary: Color(0xFFF5F9FC), // Snow White (13.14:1 on Midnight Blue)
    textSecondary: Color(0xFFC6D8EC), // 9.56:1 on Midnight Blue
    textMuted: Color(0xFF95B0CE), // 6.21:1 on Midnight Blue
    teal: Color(0xFF4FD1B8), // Frosted Pine (7.38:1 on Midnight Blue)
    tealText: Color(0xFF7EE8D4), // 8.19:1 on tealContainer
    onTeal: Color(0xFF072922), // 8.26:1 on teal
    tealContainer: Color(0xFF123D3B),
    violet: Color(0xFFB8A3FF),
    violetText: Color(0xFFD3C5FF),
    violetContainer: Color(0xFF232152),
    amber: Color(0xFFF2C66D), // Warm Gold (8.66:1 on Midnight Blue)
    amberText: Color(0xFFF7D894), // 9.51:1 on amberContainer
    amberContainer: Color(0xFF3D2E14),
    coral: Color(0xFFF2747B), // Illuminated Holiday Red (5.01:1 on Midnight Blue)
    coralText: Color(0xFFFF9CA1), // 7.21:1 on coralContainer
    coralContainer: Color(0xFF471C24),
    shadowColor: Color(0x4D000000),
    seasonalMode: SeasonalThemeMode.christmasWinter,
    midnightBlue: Color(0xFF112D4E),
    pineGreen: Color(0xFF176B5B),
    pineGreenText: Color(0xFF7EE8D4),
    pineGreenContainer: Color(0xFF123D3B),
    christmasRed: Color(0xFFC83F47),
    christmasRedText: Color(0xFFFF9CA1),
    christmasRedContainer: Color(0xFF471C24),
    warmGold: Color(0xFFF2C66D),
    warmGoldText: Color(0xFFF7D894),
    warmGoldContainer: Color(0xFF3D2E14),
    snowWhite: Color(0xFFF5F9FC),
    frostBorder: Color(0xFF2D588A),
  );

  static UniverseTokens forBrightness(
    Brightness brightness, {
    SeasonalThemeMode seasonal = SeasonalThemeMode.universe,
  }) {
    final isDark = brightness == Brightness.dark;
    switch (seasonal) {
      case SeasonalThemeMode.universe:
        return isDark ? dark : light;
      case SeasonalThemeMode.christmasWinter:
        return isDark ? christmasDark : christmasLight;
    }
  }

  static UniverseTokens of(BuildContext context) {
    final theme = Theme.of(context);
    return theme.extension<UniverseTokens>() ??
        (theme.brightness == Brightness.dark ? dark : light);
  }

  @override
  UniverseTokens copyWith({
    Color? canvas,
    Color? surface,
    Color? surfaceAlt,
    Color? surfaceElevated,
    Color? heroSurface,
    Color? heroSurfaceBorder,
    Color? heroTextPrimary,
    Color? heroTextSecondary,
    Color? borderSubtle,
    Color? borderStrong,
    Color? textPrimary,
    Color? textSecondary,
    Color? textMuted,
    Color? teal,
    Color? tealText,
    Color? onTeal,
    Color? tealContainer,
    Color? violet,
    Color? violetText,
    Color? violetContainer,
    Color? amber,
    Color? amberText,
    Color? amberContainer,
    Color? coral,
    Color? coralText,
    Color? coralContainer,
    Color? shadowColor,
    SeasonalThemeMode? seasonalMode,
    Color? midnightBlue,
    Color? pineGreen,
    Color? pineGreenText,
    Color? pineGreenContainer,
    Color? christmasRed,
    Color? christmasRedText,
    Color? christmasRedContainer,
    Color? warmGold,
    Color? warmGoldText,
    Color? warmGoldContainer,
    Color? snowWhite,
    Color? frostBorder,
  }) {
    return UniverseTokens(
      canvas: canvas ?? this.canvas,
      surface: surface ?? this.surface,
      surfaceAlt: surfaceAlt ?? this.surfaceAlt,
      surfaceElevated: surfaceElevated ?? this.surfaceElevated,
      heroSurface: heroSurface ?? this.heroSurface,
      heroSurfaceBorder: heroSurfaceBorder ?? this.heroSurfaceBorder,
      heroTextPrimary: heroTextPrimary ?? this.heroTextPrimary,
      heroTextSecondary: heroTextSecondary ?? this.heroTextSecondary,
      borderSubtle: borderSubtle ?? this.borderSubtle,
      borderStrong: borderStrong ?? this.borderStrong,
      textPrimary: textPrimary ?? this.textPrimary,
      textSecondary: textSecondary ?? this.textSecondary,
      textMuted: textMuted ?? this.textMuted,
      teal: teal ?? this.teal,
      tealText: tealText ?? this.tealText,
      onTeal: onTeal ?? this.onTeal,
      tealContainer: tealContainer ?? this.tealContainer,
      violet: violet ?? this.violet,
      violetText: violetText ?? this.violetText,
      violetContainer: violetContainer ?? this.violetContainer,
      amber: amber ?? this.amber,
      amberText: amberText ?? this.amberText,
      amberContainer: amberContainer ?? this.amberContainer,
      coral: coral ?? this.coral,
      coralText: coralText ?? this.coralText,
      coralContainer: coralContainer ?? this.coralContainer,
      shadowColor: shadowColor ?? this.shadowColor,
      seasonalMode: seasonalMode ?? this.seasonalMode,
      midnightBlue: midnightBlue ?? this.midnightBlue,
      pineGreen: pineGreen ?? this.pineGreen,
      pineGreenText: pineGreenText ?? this.pineGreenText,
      pineGreenContainer: pineGreenContainer ?? this.pineGreenContainer,
      christmasRed: christmasRed ?? this.christmasRed,
      christmasRedText: christmasRedText ?? this.christmasRedText,
      christmasRedContainer:
          christmasRedContainer ?? this.christmasRedContainer,
      warmGold: warmGold ?? this.warmGold,
      warmGoldText: warmGoldText ?? this.warmGoldText,
      warmGoldContainer: warmGoldContainer ?? this.warmGoldContainer,
      snowWhite: snowWhite ?? this.snowWhite,
      frostBorder: frostBorder ?? this.frostBorder,
    );
  }

  @override
  UniverseTokens lerp(ThemeExtension<UniverseTokens>? other, double t) {
    if (other is! UniverseTokens) return this;
    return UniverseTokens(
      canvas: Color.lerp(canvas, other.canvas, t)!,
      surface: Color.lerp(surface, other.surface, t)!,
      surfaceAlt: Color.lerp(surfaceAlt, other.surfaceAlt, t)!,
      surfaceElevated: Color.lerp(surfaceElevated, other.surfaceElevated, t)!,
      heroSurface: Color.lerp(heroSurface, other.heroSurface, t)!,
      heroSurfaceBorder:
          Color.lerp(heroSurfaceBorder, other.heroSurfaceBorder, t)!,
      heroTextPrimary: Color.lerp(heroTextPrimary, other.heroTextPrimary, t)!,
      heroTextSecondary:
          Color.lerp(heroTextSecondary, other.heroTextSecondary, t)!,
      borderSubtle: Color.lerp(borderSubtle, other.borderSubtle, t)!,
      borderStrong: Color.lerp(borderStrong, other.borderStrong, t)!,
      textPrimary: Color.lerp(textPrimary, other.textPrimary, t)!,
      textSecondary: Color.lerp(textSecondary, other.textSecondary, t)!,
      textMuted: Color.lerp(textMuted, other.textMuted, t)!,
      teal: Color.lerp(teal, other.teal, t)!,
      tealText: Color.lerp(tealText, other.tealText, t)!,
      onTeal: Color.lerp(onTeal, other.onTeal, t)!,
      tealContainer: Color.lerp(tealContainer, other.tealContainer, t)!,
      violet: Color.lerp(violet, other.violet, t)!,
      violetText: Color.lerp(violetText, other.violetText, t)!,
      violetContainer: Color.lerp(violetContainer, other.violetContainer, t)!,
      amber: Color.lerp(amber, other.amber, t)!,
      amberText: Color.lerp(amberText, other.amberText, t)!,
      amberContainer: Color.lerp(amberContainer, other.amberContainer, t)!,
      coral: Color.lerp(coral, other.coral, t)!,
      coralText: Color.lerp(coralText, other.coralText, t)!,
      coralContainer: Color.lerp(coralContainer, other.coralContainer, t)!,
      shadowColor: Color.lerp(shadowColor, other.shadowColor, t)!,
      seasonalMode: t < 0.5 ? seasonalMode : other.seasonalMode,
      midnightBlue: Color.lerp(midnightBlue, other.midnightBlue, t)!,
      pineGreen: Color.lerp(pineGreen, other.pineGreen, t)!,
      pineGreenText: Color.lerp(pineGreenText, other.pineGreenText, t)!,
      pineGreenContainer:
          Color.lerp(pineGreenContainer, other.pineGreenContainer, t)!,
      christmasRed: Color.lerp(christmasRed, other.christmasRed, t)!,
      christmasRedText:
          Color.lerp(christmasRedText, other.christmasRedText, t)!,
      christmasRedContainer:
          Color.lerp(christmasRedContainer, other.christmasRedContainer, t)!,
      warmGold: Color.lerp(warmGold, other.warmGold, t)!,
      warmGoldText: Color.lerp(warmGoldText, other.warmGoldText, t)!,
      warmGoldContainer:
          Color.lerp(warmGoldContainer, other.warmGoldContainer, t)!,
      snowWhite: Color.lerp(snowWhite, other.snowWhite, t)!,
      frostBorder: Color.lerp(frostBorder, other.frostBorder, t)!,
    );
  }
}

extension UniverseThemeContext on BuildContext {
  UniverseTokens get universe => UniverseTokens.of(this);
}
