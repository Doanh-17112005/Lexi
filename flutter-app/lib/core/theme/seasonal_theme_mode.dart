/// Seasonal visual themes available on top of light/dark brightness modes.
///
/// Kept cleanly orthogonal to Flutter's [ThemeMode] (`light` / `dark` / `system`)
/// so Default LexiLingo Universe Light/Dark remains intact and switchable
/// anytime without rewriting feature widgets.
enum SeasonalThemeMode {
  universe,
  christmasWinter;

  bool get isChristmasWinter => this == SeasonalThemeMode.christmasWinter;

  String get storageKey {
    switch (this) {
      case SeasonalThemeMode.universe:
        return 'universe';
      case SeasonalThemeMode.christmasWinter:
        return 'christmas_winter';
    }
  }

  static SeasonalThemeMode fromStorage(String? raw) {
    switch ((raw ?? '').trim().toLowerCase()) {
      case 'christmas_winter':
      case 'christmaswinter':
      case 'christmas':
      case 'winter':
        return SeasonalThemeMode.christmasWinter;
      case 'universe':
      default:
        return SeasonalThemeMode.universe;
    }
  }
}
