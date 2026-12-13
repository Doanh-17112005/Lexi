import 'package:lexilingo_app/core/theme/seasonal_theme_mode.dart';
import 'package:lexilingo_app/core/utils/constants.dart';
import 'package:shared_preferences/shared_preferences.dart';

export 'package:lexilingo_app/core/theme/seasonal_theme_mode.dart';

class ThemePreferenceStore {
  final SharedPreferences _preferences;

  ThemePreferenceStore(this._preferences);

  bool get hasPreference => _preferences.containsKey(AppConstants.themeModeKey);

  bool get hasSeasonalPreference =>
      _preferences.containsKey(AppConstants.seasonalThemeModeKey);

  String readTheme() {
    return normalizeTheme(_preferences.getString(AppConstants.themeModeKey));
  }

  Future<void> writeTheme(String theme) async {
    await _preferences.setString(
      AppConstants.themeModeKey,
      normalizeTheme(theme),
    );
  }

  SeasonalThemeMode readSeasonalTheme() {
    return normalizeSeasonalTheme(
      _preferences.getString(AppConstants.seasonalThemeModeKey),
    );
  }

  Future<void> writeSeasonalTheme(SeasonalThemeMode mode) async {
    await _preferences.setString(
      AppConstants.seasonalThemeModeKey,
      mode.storageKey,
    );
  }

  bool readSeasonalSnowEnabled() =>
      _preferences.getBool(AppConstants.seasonalSnowEnabledKey) ?? true;

  Future<void> writeSeasonalSnowEnabled(bool enabled) async {
    await _preferences.setBool(AppConstants.seasonalSnowEnabledKey, enabled);
  }

  bool readSeasonalAnimationsEnabled() =>
      _preferences.getBool(AppConstants.seasonalAnimationsEnabledKey) ?? true;

  Future<void> writeSeasonalAnimationsEnabled(bool enabled) async {
    await _preferences.setBool(
      AppConstants.seasonalAnimationsEnabledKey,
      enabled,
    );
  }

  /// Background holiday music defaults strictly to OFF (`false`).
  bool readSeasonalMusicEnabled() =>
      _preferences.getBool(AppConstants.seasonalMusicEnabledKey) ?? false;

  Future<void> writeSeasonalMusicEnabled(bool enabled) async {
    await _preferences.setBool(AppConstants.seasonalMusicEnabledKey, enabled);
  }

  static String normalizeTheme(String? rawTheme) {
    switch ((rawTheme ?? '').trim().toLowerCase()) {
      case 'light':
        return 'light';
      case 'dark':
        return 'dark';
      case 'system':
        return 'system';
      default:
        return 'system';
    }
  }

  static SeasonalThemeMode normalizeSeasonalTheme(String? rawSeasonalTheme) {
    return SeasonalThemeMode.fromStorage(rawSeasonalTheme);
  }
}
