import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/christmas_background_scaffold.dart';
import 'package:lexilingo_app/core/widgets/seasonal/christmas_garland_trim.dart';

/// Reusable Christmas visual arena wrapper for mini-game screens & hub.
///
/// Wraps content in [ChristmasBackgroundScaffold] (`gameArena` artwork) when
/// Christmas Mode is active, adding subtle frosted panel styling without
/// changing game rules, scoring, or session idempotency.
class ChristmasGameArenaWrapper extends StatelessWidget {
  const ChristmasGameArenaWrapper({
    super.key,
    required this.child,
    this.snowEnabled = true,
    this.animationsEnabled = true,
  });

  final Widget child;
  final bool snowEnabled;
  final bool animationsEnabled;

  @override
  Widget build(BuildContext context) {
    return ChristmasBackgroundScaffold(
      variant: ChristmasSceneVariant.gameArena,
      snowEnabled: snowEnabled,
      animationsEnabled: animationsEnabled,
      child: child,
    );
  }
}

/// Festive winter banner card displayed on top of mini-games or the hub.
class ChristmasGameStageHeader extends StatelessWidget {
  const ChristmasGameStageHeader({
    super.key,
    required this.title,
    required this.subtitle,
    this.badgeLabel = 'Winter Challenge',
    this.trailing,
  });

  final String title;
  final String subtitle;
  final String badgeLabel;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return DecoratedBox(
      decoration: BoxDecoration(
        color: u.midnightBlue,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: u.warmGold.withValues(alpha: 0.45),
          width: 1.5,
        ),
        boxShadow: [
          BoxShadow(
            color: u.shadowColor,
            blurRadius: 18,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(19),
        child: Stack(
          children: [
            Positioned.fill(
              child: IgnorePointer(
                child: Image.asset(
                  ChristmasWonderlandArtwork.heroBannerAsset,
                  fit: BoxFit.cover,
                  alignment: Alignment.centerRight,
                  errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                ),
              ),
            ),
            Positioned.fill(
              child: IgnorePointer(
                child: DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.centerLeft,
                      end: Alignment.centerRight,
                      colors: [
                        u.midnightBlue.withValues(alpha: 0.92),
                        u.pineGreen.withValues(alpha: 0.72),
                        u.midnightBlue.withValues(alpha: 0.35),
                      ],
                    ),
                  ),
                ),
              ),
            ),
            Positioned(
              top: 2,
              left: 12,
              right: 12,
              child: const ChristmasGarlandTrim(compact: true, height: 18),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(18, 22, 18, 16),
              child: Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 9,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: u.warmGold.withValues(alpha: 0.18),
                            borderRadius: BorderRadius.circular(999),
                            border: Border.all(
                              color: u.warmGold.withValues(alpha: 0.50),
                            ),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(Icons.park_rounded, size: 13, color: u.warmGold),
                              const SizedBox(width: 5),
                              Text(
                                badgeLabel,
                                style: TextStyle(
                                  color: u.warmGold,
                                  fontSize: 11,
                                  fontWeight: FontWeight.w800,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          title,
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                            color: u.snowWhite,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          subtitle,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: u.heroTextSecondary,
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (trailing != null) ...[
                    const SizedBox(width: 12),
                    trailing!,
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
