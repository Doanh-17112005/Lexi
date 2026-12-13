import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/gamification/gamification.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/home/presentation/widgets/home_ui_components.dart';
import 'package:lexilingo_app/features/level/level.dart';
import 'package:lexilingo_app/features/notifications/presentation/pages/notifications_page.dart';
import 'package:lexilingo_app/features/notifications/presentation/providers/notification_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/widgets/points_calendar_dialog.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';

T? _maybeWatch<T>(BuildContext context) {
  try {
    return context.watch<T>();
  } catch (_) {
    return null;
  }
}

/// Top observatory welcome and live telemetry header for Lexi Hub.
class LexiHubHeader extends StatelessWidget {
  const LexiHubHeader({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    final authProvider = _maybeWatch<AuthProvider>(context);
    final homeProvider = _maybeWatch<HomeProvider>(context);
    final levelProvider = _maybeWatch<LevelProvider>(context);
    final streakProvider = _maybeWatch<StreakProvider>(context);
    final gamificationProvider = _maybeWatch<GamificationProvider>(context);
    final notificationProvider = _maybeWatch<NotificationProvider>(context);
    final settingsProvider = _maybeWatch<SettingsProvider>(context);

    final authUser = authProvider?.currentUser;
    final displayName = (authUser?.displayName.isNotEmpty == true)
        ? authUser!.displayName
        : (authUser?.username.isNotEmpty == true)
        ? authUser!.username
        : (homeProvider?.userName.isNotEmpty == true)
        ? homeProvider!.userName
        : 'profile.guestUser'.tr();
    final avatarUrl = authUser?.avatarUrl;

    final levelXP = levelProvider?.levelStatus.totalXP ?? 0;
    final homeXP = homeProvider?.totalXP ?? 0;
    final totalXP = levelXP > 0 ? levelXP : homeXP;

    final streak = streakProvider?.streak;
    final streakDays = streak?.currentStreak ?? homeProvider?.streakDays ?? 0;
    final gems = gamificationProvider?.gems ?? 0;
    final unreadCount = notificationProvider?.unreadCount ?? 0;
    final cefr = levelProvider?.proficiencyLevel ?? 'A1';

    final greeting = getTimeBasedGreeting();
    final timeIcon = u.isChristmasWinter
        ? Icons.ac_unit_rounded
        : getTimeBasedIcon();
    final isWinter = u.isChristmasWinter;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return LayoutBuilder(
      builder: (context, constraints) {
        final isCompact = constraints.maxWidth < 720;

        final seasonalPill = _SeasonalTogglePill(
          isWinter: isWinter,
          compact: isCompact,
          tooltip: isWinter
              ? (isVi
                    ? 'Chuyển sang LexiLingo Universe'
                    : 'Switch to LexiLingo Universe')
              : (isVi
                    ? 'Bật giao diện Christmas Winter'
                    : 'Switch to Christmas Winter'),
          onTap: settingsProvider == null
              ? null
              : () => settingsProvider.toggleSeasonalTheme(),
        );

        final identityBlock = Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            _UniverseAvatar(
              name: displayName,
              avatarUrl: avatarUrl,
              onTap: () => Navigator.of(context).pushNamed('/profile'),
            ),
            const SizedBox(width: 14),
            Flexible(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        timeIcon,
                        size: 15,
                        color: isWinter ? u.warmGoldText : u.amber,
                      ),
                      const SizedBox(width: 6),
                      Flexible(
                        child: Text(
                          greeting,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: u.textMuted,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 2),
                  Text(
                    displayName,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: u.textPrimary,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -0.3,
                    ),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    '${'home.universeSubtitle'.tr()} · $cefr',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      color: isWinter ? u.pineGreenText : u.tealText,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ],
              ),
            ),
          ],
        );

        final telemetryPills = Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            OrbitStatPill(
              icon: Icons.bolt_rounded,
              value: '$totalXP',
              label: 'XP',
              accentColor: u.amberText,
              containerColor: u.amberContainer,
              compact: isCompact,
            ),
            OrbitStatPill(
              icon: Icons.diamond_rounded,
              value: '$gems',
              accentColor: u.violetText,
              containerColor: u.violetContainer,
              compact: isCompact,
              onTap: () => LearnerRoute.push(
                context,
                (_) => const ShopScreen(),
              ),
            ),
            OrbitStatPill(
              icon: Icons.local_fire_department_rounded,
              value: '$streakDays',
              accentColor: u.coralText,
              containerColor: u.coralContainer,
              compact: isCompact,
              onTap: streak != null
                  ? () => showPointsCalendarDialog(context, streak)
                  : null,
            ),
            if (isCompact) seasonalPill,
          ],
        );

        final utilityButtons = Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (!isCompact) ...[
              seasonalPill,
              const SizedBox(width: 8),
            ],
            _HeaderIconButton(
              icon: isDark
                  ? Icons.light_mode_rounded
                  : Icons.dark_mode_rounded,
              tooltip: 'home.universeSwitchTheme'.tr(),
              onTap: settingsProvider == null
                  ? null
                  : () => settingsProvider.updateTheme(
                      isDark ? 'light' : 'dark',
                    ),
            ),
            const SizedBox(width: 8),
            _NotificationBellButton(
              unreadCount: unreadCount,
              onTap: () => LearnerRoute.push(
                context,
                (_) => const NotificationsPage(),
              ),
            ),
          ],
        );

        final headerCard = UniverseCard(
          padding: EdgeInsets.fromLTRB(
            isCompact ? 16 : 22,
            isWinter ? (isCompact ? 20 : 22) : (isCompact ? 14 : 18),
            isCompact ? 16 : 22,
            isCompact ? 14 : 18,
          ),
          child: isCompact
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.center,
                      children: [
                        Expanded(child: identityBlock),
                        const SizedBox(width: 8),
                        utilityButtons,
                      ],
                    ),
                    const SizedBox(height: 12),
                    telemetryPills,
                  ],
                )
              : Row(
                  crossAxisAlignment: CrossAxisAlignment.center,
                  children: [
                    Expanded(child: identityBlock),
                    const SizedBox(width: 16),
                    telemetryPills,
                    const SizedBox(width: 12),
                    utilityButtons,
                  ],
                ),
        );

        if (!isWinter) return headerCard;
        final fallbackGarland = ChristmasGarlandTrim(
          compact: isCompact,
          height: isCompact ? 18 : 22,
          animationsEnabled:
              settingsProvider?.seasonalAnimationsEnabled ?? true,
        );
        return Stack(
          clipBehavior: Clip.none,
          children: [
            headerCard,
            Positioned(
              left: 16,
              right: 16,
              top: -4,
              child: IgnorePointer(
                child: Image.asset(
                  ChristmasWonderlandArtwork.headerGarlandAsset,
                  height: isCompact ? 22 : 28,
                  width: double.infinity,
                  fit: BoxFit.contain,
                  alignment: Alignment.topCenter,
                  errorBuilder: (_, __, ___) => fallbackGarland,
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}

class _UniverseAvatar extends StatelessWidget {
  const _UniverseAvatar({
    required this.name,
    this.avatarUrl,
    this.onTap,
  });

  final String name;
  final String? avatarUrl;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final trimmed = name.trim();
    final initial = trimmed.isEmpty
        ? 'L'
        : String.fromCharCode(trimmed.runes.first).toUpperCase();

    return Material(
      color: Colors.transparent,
      shape: const CircleBorder(),
      child: InkWell(
        onTap: onTap,
        customBorder: const CircleBorder(),
        child: Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: u.tealContainer,
            border: Border.all(color: u.teal.withValues(alpha: 0.45), width: 2),
          ),
          clipBehavior: Clip.antiAlias,
          child: avatarUrl != null && avatarUrl!.isNotEmpty
              ? Image.network(
                  avatarUrl!,
                  fit: BoxFit.cover,
                  errorBuilder: (_, __, ___) => _InitialAvatar(
                    initial: initial,
                    color: u.tealText,
                  ),
                )
              : _InitialAvatar(initial: initial, color: u.tealText),
        ),
      ),
    );
  }
}

class _InitialAvatar extends StatelessWidget {
  const _InitialAvatar({required this.initial, required this.color});

  final String initial;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Text(
        initial,
        style: TextStyle(
          color: color,
          fontWeight: FontWeight.w800,
          fontSize: 18,
        ),
      ),
    );
  }
}

class _SeasonalTogglePill extends StatelessWidget {
  const _SeasonalTogglePill({
    required this.isWinter,
    required this.compact,
    required this.tooltip,
    this.onTap,
  });

  final bool isWinter;
  final bool compact;
  final String tooltip;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final bgColor = isWinter
        ? u.pineGreenContainer
        : u.surfaceAlt;
    final borderColor = isWinter
        ? u.warmGold.withValues(alpha: 0.72)
        : u.borderSubtle;
    final fgColor = isWinter ? u.pineGreenText : u.textSecondary;

    return Tooltip(
      message: tooltip,
      child: Material(
        key: const Key('lexi-hub-seasonal-toggle'),
        color: bgColor,
        borderRadius: BorderRadius.circular(999),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(999),
          child: AnimatedContainer(
            duration: reducedMotion
                ? Duration.zero
                : const Duration(milliseconds: 220),
            curve: Curves.easeOutCubic,
            padding: EdgeInsets.symmetric(
              horizontal: compact ? 10 : 12,
              vertical: compact ? 7 : 9,
            ),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(999),
              border: Border.all(color: borderColor, width: 1.4),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  isWinter ? Icons.park_rounded : Icons.public_rounded,
                  size: compact ? 14 : 16,
                  color: isWinter ? u.christmasRedText : u.violet,
                ),
                const SizedBox(width: 4),
                if (isWinter)
                  Padding(
                    padding: const EdgeInsets.only(right: 3),
                    child: Icon(
                      Icons.auto_awesome_rounded,
                      size: compact ? 11 : 12,
                      color: u.warmGoldText,
                    ),
                  ),
                Text(
                  isWinter ? 'Winter' : 'Universe',
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: fgColor,
                    fontWeight: FontWeight.w700,
                    fontSize: compact ? 11.5 : 12.5,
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

class _HeaderIconButton extends StatelessWidget {
  const _HeaderIconButton({
    required this.icon,
    required this.tooltip,
    this.onTap,
  });

  final IconData icon;
  final String tooltip;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return IconButton(
      onPressed: onTap,
      tooltip: tooltip,
      style: IconButton.styleFrom(
        backgroundColor: u.surfaceAlt,
        foregroundColor: u.textPrimary,
        side: BorderSide(color: u.borderSubtle, width: 1.2),
        minimumSize: const Size(40, 40),
      ),
      icon: Icon(icon, size: 19, color: u.textPrimary),
    );
  }
}

class _NotificationBellButton extends StatelessWidget {
  const _NotificationBellButton({
    required this.unreadCount,
    required this.onTap,
  });

  final int unreadCount;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Stack(
      clipBehavior: Clip.none,
      children: [
        _HeaderIconButton(
          icon: Icons.notifications_none_rounded,
          tooltip: 'Notifications',
          onTap: onTap,
        ),
        if (unreadCount > 0)
          Positioned(
            right: -2,
            top: -2,
            child: IgnorePointer(
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 1),
                constraints: const BoxConstraints(minWidth: 18, minHeight: 18),
                decoration: BoxDecoration(
                  color: u.coral,
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(color: u.surface, width: 1.5),
                ),
                child: Center(
                  child: Text(
                    unreadCount > 99 ? '99+' : '$unreadCount',
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 10,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}
