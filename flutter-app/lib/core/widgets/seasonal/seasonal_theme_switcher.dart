import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';

/// Switcher between Default LexiLingo Universe and Christmas Winter themes,
/// cleanly separated from light/dark [ThemeMode].
///
/// If [selectedMode] and [onChanged] are omitted, reads and updates
/// [SettingsProvider] from the widget tree automatically.
class SeasonalThemeSwitcher extends StatelessWidget {
  const SeasonalThemeSwitcher({
    super.key,
    this.selectedMode,
    this.onChanged,
    this.universeLabel = 'LexiLingo Universe',
    this.christmasLabel = 'Christmas Winter',
  });

  final SeasonalThemeMode? selectedMode;
  final ValueChanged<SeasonalThemeMode>? onChanged;
  final String universeLabel;
  final String christmasLabel;

  SettingsProvider? _maybeWatchSettings(BuildContext context) {
    try {
      return context.watch<SettingsProvider>();
    } on ProviderNotFoundException {
      return null;
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final settings = selectedMode == null ? _maybeWatchSettings(context) : null;
    final effectiveMode =
        selectedMode ?? settings?.seasonalThemeMode ?? SeasonalThemeMode.universe;

    void handleSelect(SeasonalThemeMode mode) {
      if (onChanged != null) {
        onChanged!(mode);
      } else {
        settings?.setSeasonalThemeMode(mode);
      }
    }

    return Container(
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: u.borderSubtle, width: 1.5),
      ),
      child: Row(
        children: [
          Expanded(
            child: _SeasonalOptionTile(
              key: const Key('seasonal-option-universe'),
              label: universeLabel,
              icon: Icons.auto_awesome_rounded,
              selected: effectiveMode == SeasonalThemeMode.universe,
              accentColor: u.violet,
              onTap: () => handleSelect(SeasonalThemeMode.universe),
            ),
          ),
          const SizedBox(width: 6),
          Expanded(
            child: _SeasonalOptionTile(
              key: const Key('seasonal-option-christmas-winter'),
              label: christmasLabel,
              icon: Icons.park_rounded,
              secondaryIcon: Icons.auto_awesome_rounded,
              selected: effectiveMode == SeasonalThemeMode.christmasWinter,
              accentColor: u.isChristmasWinter ? u.pineGreen : u.christmasRed,
              onTap: () => handleSelect(SeasonalThemeMode.christmasWinter),
            ),
          ),
        ],
      ),
    );
  }
}

class _SeasonalOptionTile extends StatelessWidget {
  const _SeasonalOptionTile({
    super.key,
    required this.label,
    required this.icon,
    this.secondaryIcon,
    required this.selected,
    required this.accentColor,
    required this.onTap,
  });

  final String label;
  final IconData icon;
  final IconData? secondaryIcon;
  final bool selected;
  final Color accentColor;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final radius = BorderRadius.circular(12);
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;

    return Semantics(
      button: true,
      selected: selected,
      label: label,
      child: Material(
        color: selected ? u.surface : Colors.transparent,
        borderRadius: radius,
        child: InkWell(
          onTap: onTap,
          borderRadius: radius,
          child: AnimatedContainer(
            duration: reducedMotion
                ? Duration.zero
                : const Duration(milliseconds: 220),
            curve: Curves.easeOutCubic,
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 10),
            decoration: BoxDecoration(
              borderRadius: radius,
              border: selected
                  ? Border.all(
                      color: accentColor.withValues(alpha: 0.60),
                      width: 1.5,
                    )
                  : null,
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  icon,
                  size: 16,
                  color: selected ? accentColor : u.textMuted,
                ),
                if (secondaryIcon != null) ...[
                  const SizedBox(width: 2),
                  Icon(
                    secondaryIcon,
                    size: 11,
                    color: selected ? u.warmGoldText : u.textMuted,
                  ),
                ],
                const SizedBox(width: 6),
                Flexible(
                  child: Text(
                    label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.labelMedium?.copyWith(
                      color: selected ? u.textPrimary : u.textSecondary,
                      fontWeight: selected ? FontWeight.w700 : FontWeight.w600,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
