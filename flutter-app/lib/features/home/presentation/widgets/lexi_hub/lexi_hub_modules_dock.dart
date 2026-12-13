import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';

/// Symmetric 6-tile primary module dock plus compact secondary shortcuts,
/// guaranteeing balanced rows on Desktop (6x1), Tablet (3x2), and Mobile (3x2).
class LexiHubModulesDock extends StatelessWidget {
  const LexiHubModulesDock({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    final primaryModules = [
      (
        icon: Icons.style_rounded,
        label: 'home.vocabulary'.tr(),
        accent: u.violet,
        container: u.violetContainer,
        route: '/vocabulary/review',
      ),
      (
        icon: Icons.podcasts_rounded,
        label: 'home.podcast'.tr(),
        accent: u.teal,
        container: u.tealContainer,
        route: '/podcast',
      ),
      (
        icon: Icons.videocam_rounded,
        label: 'home.youtube'.tr(),
        accent: u.coral,
        container: u.coralContainer,
        route: '/youtube',
      ),
      (
        icon: Icons.article_rounded,
        label: 'home.news'.tr(),
        accent: u.tealText,
        container: u.tealContainer,
        route: '/news',
      ),
      (
        icon: Icons.sports_esports_rounded,
        label: 'home.games'.tr(),
        accent: u.amberText,
        container: u.amberContainer,
        route: '/games',
      ),
      (
        icon: Icons.menu_book_rounded,
        label: 'home.books'.tr(),
        accent: u.violetText,
        container: u.violetContainer,
        route: '/books',
      ),
    ];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        NebulaSectionHeader(
          title: 'home.quickActions'.tr(),
          icon: Icons.grid_view_rounded,
          accentColor: u.teal,
          actionLabel: 'home.universeBrowseCourses'.tr(),
          onActionTap: () => Navigator.of(context).pushNamed('/courses'),
        ),
        const SizedBox(height: 12),
        LayoutBuilder(
          builder: (context, constraints) {
            final cols = constraints.maxWidth >= 720 ? 6 : 3;
            const gap = 10.0;
            final rows = <List<int>>[];
            for (int i = 0; i < primaryModules.length; i += cols) {
              rows.add(
                List.generate(
                  (i + cols <= primaryModules.length)
                      ? cols
                      : primaryModules.length - i,
                  (offset) => i + offset,
                ),
              );
            }

            return Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                for (int r = 0; r < rows.length; r++) ...[
                  if (r > 0) const SizedBox(height: gap),
                  Row(
                    children: [
                      for (int c = 0; c < rows[r].length; c++) ...[
                        if (c > 0) const SizedBox(width: gap),
                        Expanded(
                          child: UniverseActionTile(
                            icon: primaryModules[rows[r][c]].icon,
                            label: primaryModules[rows[r][c]].label,
                            accentColor: primaryModules[rows[r][c]].accent,
                            containerColor:
                                primaryModules[rows[r][c]].container,
                            onTap: () => Navigator.of(context).pushNamed(
                              primaryModules[rows[r][c]].route,
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                ],
              ],
            );
          },
        ),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            _SecondaryToolChip(
              icon: Icons.mic_rounded,
              label: 'home.universeSpeakLab'.tr(),
              onTap: () => Navigator.of(context).pushNamed('/practice-lab'),
            ),
            _SecondaryToolChip(
              icon: Icons.school_rounded,
              label: 'course.title'.tr(),
              onTap: () => Navigator.of(context).pushNamed('/courses'),
            ),
            _SecondaryToolChip(
              icon: Icons.auto_stories_rounded,
              label: 'home.universeMistakes'.tr(),
              onTap: () => Navigator.of(context).pushNamed('/mistake-notebook'),
            ),
          ],
        ),
      ],
    );
  }
}

class _SecondaryToolChip extends StatelessWidget {
  const _SecondaryToolChip({
    required this.icon,
    required this.label,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return ActionChip(
      avatar: Icon(icon, size: 16, color: u.tealText),
      label: Text(
        label,
        style: Theme.of(context).textTheme.labelMedium?.copyWith(
          color: u.textPrimary,
          fontWeight: FontWeight.w600,
        ),
      ),
      backgroundColor: u.surface,
      side: BorderSide(color: u.borderSubtle, width: 1.2),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
      onPressed: onTap,
    );
  }
}
