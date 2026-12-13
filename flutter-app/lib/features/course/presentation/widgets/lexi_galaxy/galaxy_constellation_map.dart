import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/galaxy_planet_painter.dart';
import 'package:lexilingo_app/features/course/presentation/widgets/lexi_galaxy/lexi_galaxy_models.dart';

/// Interactive connected constellation map for Desktop & Tablet (`width >= 640px`).
class GalaxyConstellationMap extends StatelessWidget {
  const GalaxyConstellationMap({
    super.key,
    required this.nodes,
    required this.selectedCefr,
    required this.onSelectWorld,
  });

  final List<GalaxyWorldNode> nodes;
  final String selectedCefr;
  final ValueChanged<GalaxyWorldNode> onSelectWorld;

  static const List<Offset> _normalizedPositions = [
    Offset(0.17, 0.27), // A1 Launch Station
    Offset(0.50, 0.21), // A2 Discovery Moon
    Offset(0.83, 0.28), // B1 Orbit City
    Offset(0.83, 0.74), // B2 Nebula Fields
    Offset(0.50, 0.79), // C1 Stellar Academy
    Offset(0.17, 0.72), // C2 Infinity Horizon
  ];

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final activeCount = nodes
        .where((n) => n.isEnrolled || n.status == GalaxyWorldStatus.completed)
        .length;

    return UniverseCard(
      variant: UniverseCardVariant.hero,
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Wrap(
            spacing: 10,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 5,
                ),
                decoration: BoxDecoration(
                  color: Colors.white.withValues(alpha: 0.10),
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(color: u.teal.withValues(alpha: 0.45)),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.auto_awesome_rounded, size: 14, color: u.teal),
                    const SizedBox(width: 6),
                    Flexible(
                      child: Text(
                        'course.galaxySubtitle'.tr(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: Theme.of(context).textTheme.labelSmall?.copyWith(
                          color: u.heroTextPrimary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              Text(
                'course.galaxyWorldsSummary'.tr(
                  namedArgs: {
                    'active': '$activeCount',
                    'total': '${nodes.length}',
                  },
                ),
                style: Theme.of(context).textTheme.labelMedium?.copyWith(
                  color: u.heroTextSecondary,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            'course.galaxyPathHint'.tr(),
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: u.heroTextSecondary,
            ),
          ),
          const SizedBox(height: 18),
          LayoutBuilder(
            builder: (context, constraints) {
              final mapWidth = constraints.maxWidth;
              final mapHeight = mapWidth >= 600 ? 430.0 : 400.0;
              final centers = List<Offset>.generate(nodes.length, (i) {
                final norm = _normalizedPositions[i % _normalizedPositions.length];
                return Offset(norm.dx * mapWidth, norm.dy * mapHeight);
              });
              final completedFlags = List<bool>.generate(
                nodes.length > 1 ? nodes.length - 1 : 0,
                (i) => nodes[i].status == GalaxyWorldStatus.completed,
              );

              return SizedBox(
                width: mapWidth,
                height: mapHeight,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(18),
                  child: Stack(
                    clipBehavior: Clip.none,
                    children: [
                      if (u.isChristmasWinter) ...[
                        Positioned.fill(
                          child: IgnorePointer(
                            child: Image.asset(
                              ChristmasWonderlandArtwork.darkWonderlandAsset,
                              fit: BoxFit.cover,
                              alignment: Alignment.bottomCenter,
                              errorBuilder: (_, __, ___) =>
                                  const SizedBox.shrink(),
                            ),
                          ),
                        ),
                        Positioned.fill(
                          child: IgnorePointer(
                            child: DecoratedBox(
                              decoration: BoxDecoration(
                                gradient: LinearGradient(
                                  begin: Alignment.topCenter,
                                  end: Alignment.bottomCenter,
                                  colors: [
                                    u.midnightBlue.withValues(alpha: 0.62),
                                    u.midnightBlue.withValues(alpha: 0.52),
                                    u.midnightBlue.withValues(alpha: 0.68),
                                  ],
                                ),
                              ),
                            ),
                          ),
                        ),
                      ],
                      Positioned.fill(
                        child: CustomPaint(
                          painter: _GalaxyStarfieldPainter(
                            starColor: u.isChristmasWinter
                                ? u.warmGold
                                : u.heroTextSecondary,
                          ),
                        ),
                      ),
                      Positioned.fill(
                        child: CustomPaint(
                          painter: GalaxyConnectionPainter(
                            points: centers,
                            completedFlags: completedFlags,
                            activeColor:
                                u.isChristmasWinter ? u.warmGold : u.teal,
                            inactiveColor: u.isChristmasWinter
                                ? u.snowWhite.withValues(alpha: 0.55)
                                : u.heroTextSecondary,
                          ),
                        ),
                      ),
                      for (int i = 0; i < nodes.length; i++)
                        Positioned(
                          left: (centers[i].dx - 68).clamp(
                            0.0,
                            mapWidth - 136,
                          ),
                          top: (centers[i].dy - 64).clamp(
                            0.0,
                            mapHeight - 144,
                          ),
                          width: 136,
                          child: _GalaxyPlanetNodeTile(
                            node: nodes[i],
                            isSelected: nodes[i].spec.cefrCode == selectedCefr,
                            onTap: () => onSelectWorld(nodes[i]),
                          ),
                        ),
                    ],
                  ),
                ),
              );
            },
          ),
        ],
      ),
    );
  }
}

class _GalaxyPlanetNodeTile extends StatefulWidget {
  const _GalaxyPlanetNodeTile({
    required this.node,
    required this.isSelected,
    required this.onTap,
  });

  final GalaxyWorldNode node;
  final bool isSelected;
  final VoidCallback onTap;

  @override
  State<_GalaxyPlanetNodeTile> createState() => _GalaxyPlanetNodeTileState();
}

class _GalaxyPlanetNodeTileState extends State<_GalaxyPlanetNodeTile> {
  bool _focused = false;
  bool _hovered = false;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final node = widget.node;
    final accent = node.spec.primaryAccent(u);
    final pct = (node.progressFraction * 100).round();
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final winterRegion = u.isChristmasWinter
        ? ChristmasRoadmapCatalog.regionForCefr(node.spec.cefrCode)
        : null;

    return Semantics(
      button: true,
      selected: widget.isSelected,
      label:
          '${node.spec.cefrCode} ${node.spec.worldName}, ${node.totalLessons} lessons, $pct percent',
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: widget.onTap,
          onFocusChange: (val) => setState(() => _focused = val),
          onHover: (val) => setState(() => _hovered = val),
          borderRadius: BorderRadius.circular(18),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 180),
            padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 6),
            decoration: BoxDecoration(
              color: widget.isSelected
                  ? Colors.white.withValues(alpha: 0.13)
                  : _hovered
                  ? (u.isChristmasWinter
                        ? u.midnightBlue.withValues(alpha: 0.72)
                        : Colors.white.withValues(alpha: 0.06))
                  : (u.isChristmasWinter
                        ? u.midnightBlue.withValues(alpha: 0.62)
                        : Colors.transparent),
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: _focused
                    ? u.amber
                    : widget.isSelected
                    ? accent
                    : Colors.transparent,
                width: _focused ? 2 : 1.5,
              ),
            ),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                GalaxyPlanetArtwork(
                  node: node,
                  size: 70,
                  isSelected: widget.isSelected,
                ),
                const SizedBox(height: 6),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 8,
                    vertical: 2,
                  ),
                  decoration: BoxDecoration(
                    color: widget.isSelected
                        ? accent
                        : Colors.white.withValues(alpha: 0.14),
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Text(
                    node.isEnrolled
                        ? '${node.spec.cefrCode} · $pct%'
                        : node.spec.cefrCode,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      color: widget.isSelected && accent == u.teal
                          ? u.onTeal
                          : u.heroTextPrimary,
                      fontWeight: FontWeight.w800,
                      fontSize: 10.5,
                    ),
                  ),
                ),
                const SizedBox(height: 3),
                Text(
                  node.spec.worldName,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: u.heroTextPrimary,
                    fontWeight: FontWeight.w700,
                    fontSize: 12,
                  ),
                ),
                if (winterRegion != null)
                  Text(
                    winterRegion.localizedName(isVi),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      color: u.warmGold,
                      fontWeight: FontWeight.w700,
                      fontSize: 9.5,
                    ),
                  ),
                Text(
                  node.hasCourse
                      ? '${node.totalLessons} ${'course.lessons'.tr()}'
                      : 'course.galaxyStatusEmpty'.tr(),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.labelSmall?.copyWith(
                    color: u.heroTextSecondary,
                    fontSize: 10.5,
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

/// Mobile vertical connected constellation timeline where selecting any world
/// reveals its expandable learning path inline right below that planet.
class GalaxyMobilePathList extends StatelessWidget {
  const GalaxyMobilePathList({
    super.key,
    required this.nodes,
    required this.selectedCefr,
    required this.onSelectWorld,
    required this.inspectorBuilder,
  });

  final List<GalaxyWorldNode> nodes;
  final String selectedCefr;
  final ValueChanged<GalaxyWorldNode> onSelectWorld;
  final Widget Function(GalaxyWorldNode node) inspectorBuilder;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (int i = 0; i < nodes.length; i++) ...[
          _MobileWorldRow(
            node: nodes[i],
            isSelected: nodes[i].spec.cefrCode == selectedCefr,
            showTopConnector: i > 0,
            showBottomConnector: i < nodes.length - 1,
            topConnectorLit: i > 0 && nodes[i - 1].status == GalaxyWorldStatus.completed,
            bottomConnectorLit: nodes[i].status == GalaxyWorldStatus.completed,
            onTap: () => onSelectWorld(nodes[i]),
          ),
          if (nodes[i].spec.cefrCode == selectedCefr) ...[
            const SizedBox(height: 10),
            inspectorBuilder(nodes[i]),
            if (i < nodes.length - 1)
              Padding(
                padding: const EdgeInsets.only(left: 42),
                child: Align(
                  alignment: Alignment.centerLeft,
                  child: Container(
                    width: 2.5,
                    height: 16,
                    color: nodes[i].status == GalaxyWorldStatus.completed
                        ? u.teal
                        : u.borderSubtle,
                  ),
                ),
              ),
          ],
        ],
      ],
    );
  }
}

class _MobileWorldRow extends StatelessWidget {
  const _MobileWorldRow({
    required this.node,
    required this.isSelected,
    required this.showTopConnector,
    required this.showBottomConnector,
    required this.topConnectorLit,
    required this.bottomConnectorLit,
    required this.onTap,
  });

  final GalaxyWorldNode node;
  final bool isSelected;
  final bool showTopConnector;
  final bool showBottomConnector;
  final bool topConnectorLit;
  final bool bottomConnectorLit;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final accent = node.spec.primaryAccent(u);
    final pct = (node.progressFraction * 100).round();

    return Semantics(
      button: true,
      selected: isSelected,
      label: '${node.spec.cefrCode} ${node.spec.worldName}, $pct percent',
      child: IntrinsicHeight(
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SizedBox(
              width: 86,
              child: Column(
                children: [
                  SizedBox(
                    height: 10,
                    child: showTopConnector
                        ? Container(
                            width: 2.5,
                            color: topConnectorLit ? u.teal : u.borderSubtle,
                          )
                        : null,
                  ),
                  GalaxyPlanetArtwork(
                    node: node,
                    size: 62,
                    isSelected: isSelected,
                  ),
                  Expanded(
                    child: showBottomConnector
                        ? Container(
                            width: 2.5,
                            color: bottomConnectorLit ? u.teal : u.borderSubtle,
                          )
                        : const SizedBox.shrink(),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: 6),
                child: UniverseCard(
                  variant: isSelected
                      ? UniverseCardVariant.highlighted
                      : UniverseCardVariant.standard,
                  accentColor: accent,
                  padding: const EdgeInsets.all(14),
                  onTap: onTap,
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Wrap(
                              spacing: 6,
                              runSpacing: 4,
                              crossAxisAlignment: WrapCrossAlignment.center,
                              children: [
                                Text(
                                  node.spec.cefrCode,
                                  style: Theme.of(context).textTheme.labelMedium
                                      ?.copyWith(
                                        color: accent,
                                        fontWeight: FontWeight.w800,
                                      ),
                                ),
                                if (node.isEnrolled)
                                  Text(
                                    '· $pct%',
                                    style: Theme.of(context).textTheme.labelSmall
                                        ?.copyWith(
                                          color: u.tealText,
                                          fontWeight: FontWeight.w800,
                                        ),
                                  ),
                              ],
                            ),
                            const SizedBox(height: 2),
                            Text(
                              node.spec.worldName,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.titleMedium
                                  ?.copyWith(
                                    color: u.textPrimary,
                                    fontWeight: FontWeight.w800,
                                  ),
                            ),
                            if (node.course != null) ...[
                              const SizedBox(height: 2),
                              Text(
                                node.course!.title,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: Theme.of(context).textTheme.bodySmall
                                    ?.copyWith(color: u.textSecondary),
                              ),
                            ],
                          ],
                        ),
                      ),
                      const SizedBox(width: 8),
                      Icon(
                        isSelected
                            ? Icons.expand_less_rounded
                            : Icons.expand_more_rounded,
                        color: isSelected ? accent : u.textMuted,
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _GalaxyStarfieldPainter extends CustomPainter {
  const _GalaxyStarfieldPainter({required this.starColor});

  final Color starColor;

  static const List<Offset> _stars = [
    Offset(0.08, 0.14),
    Offset(0.32, 0.10),
    Offset(0.67, 0.12),
    Offset(0.92, 0.18),
    Offset(0.11, 0.48),
    Offset(0.39, 0.45),
    Offset(0.62, 0.51),
    Offset(0.90, 0.52),
    Offset(0.07, 0.88),
    Offset(0.35, 0.90),
    Offset(0.68, 0.91),
    Offset(0.93, 0.87),
  ];

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()..color = starColor.withValues(alpha: 0.25);
    for (int i = 0; i < _stars.length; i++) {
      final pt = Offset(_stars[i].dx * size.width, _stars[i].dy * size.height);
      canvas.drawCircle(pt, i.isEven ? 1.5 : 1.0, paint);
    }
  }

  @override
  bool shouldRepaint(covariant _GalaxyStarfieldPainter oldDelegate) {
    return oldDelegate.starColor != starColor;
  }
}
