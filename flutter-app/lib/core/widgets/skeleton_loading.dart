import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:shimmer/shimmer.dart';

/// Base shimmer container aligned with LexiLingo [UniverseTokens].
class ShimmerContainer extends StatelessWidget {
  final Widget child;
  final Color? baseColor;
  final Color? highlightColor;

  const ShimmerContainer({
    super.key,
    required this.child,
    this.baseColor,
    this.highlightColor,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final resolvedBase = baseColor ?? u.surfaceAlt;
    final resolvedHighlight = highlightColor ??
        (isDark
            ? Color.lerp(u.surfaceAlt, u.borderStrong, 0.45)!
            : Color.lerp(u.surfaceAlt, u.surface, 0.72)!);

    return Shimmer.fromColors(
      baseColor: resolvedBase,
      highlightColor: resolvedHighlight,
      child: child,
    );
  }
}

/// Skeleton box with rounded corners.
class SkeletonBox extends StatelessWidget {
  final double? width;
  final double height;
  final double borderRadius;

  const SkeletonBox({
    super.key,
    this.width,
    required this.height,
    this.borderRadius = 8,
  });

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      width: width,
      height: height,
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(borderRadius),
      ),
    );
  }
}

/// Skeleton for text lines.
class SkeletonText extends StatelessWidget {
  final double? width;
  final double height;

  const SkeletonText({super.key, this.width, this.height = 16});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      width: width,
      height: height,
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(6),
      ),
    );
  }
}

/// Skeleton for circular avatars.
class SkeletonCircle extends StatelessWidget {
  final double size;

  const SkeletonCircle({super.key, required this.size});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        shape: BoxShape.circle,
      ),
    );
  }
}

/// Skeleton card loading for course/lesson items.
class SkeletonCard extends StatelessWidget {
  final double? height;
  final EdgeInsets? margin;

  const SkeletonCard({super.key, this.height, this.margin});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      height: height ?? 120,
      margin: margin ?? const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: u.borderSubtle, width: 1.5),
      ),
      child: ShimmerContainer(
        child: Row(
          children: [
            const SkeletonBox(width: 80, height: 80, borderRadius: 14),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const SkeletonText(width: double.infinity, height: 18),
                  const SizedBox(height: 8),
                  const FractionallySizedBox(
                    widthFactor: 0.65,
                    alignment: Alignment.centerLeft,
                    child: SkeletonText(height: 14),
                  ),
                  const SizedBox(height: 12),
                  const SkeletonText(width: 100, height: 12),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Skeleton list for multiple items.
class SkeletonList extends StatelessWidget {
  final int itemCount;
  final Widget Function(BuildContext, int)? itemBuilder;
  final ScrollPhysics? physics;
  final EdgeInsets? padding;

  const SkeletonList({
    super.key,
    this.itemCount = 5,
    this.itemBuilder,
    this.physics,
    this.padding,
  });

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      physics: physics ?? const NeverScrollableScrollPhysics(),
      shrinkWrap: true,
      padding: padding,
      itemCount: itemCount,
      itemBuilder: itemBuilder ?? (_, __) => const SkeletonCard(),
    );
  }
}

/// Skeleton for vocabulary card items.
class SkeletonVocabCard extends StatelessWidget {
  const SkeletonVocabCard({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: u.borderSubtle, width: 1.5),
      ),
      child: ShimmerContainer(
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SkeletonText(width: 150, height: 20),
                  const SizedBox(height: 8),
                  const FractionallySizedBox(
                    widthFactor: 0.72,
                    alignment: Alignment.centerLeft,
                    child: SkeletonText(height: 14),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 12),
            const SkeletonCircle(size: 40),
          ],
        ),
      ),
    );
  }
}

/// Skeleton for home screen sections.
class SkeletonHomeSection extends StatelessWidget {
  const SkeletonHomeSection({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          child: ShimmerContainer(
            child: const SkeletonText(width: 150, height: 22),
          ),
        ),
        SizedBox(
          height: 160,
          child: ListView.builder(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 12),
            itemCount: 3,
            itemBuilder: (_, __) => Container(
              width: 200,
              margin: const EdgeInsets.symmetric(horizontal: 4),
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: u.surface,
                borderRadius: BorderRadius.circular(20),
                border: Border.all(color: u.borderSubtle, width: 1.5),
              ),
              child: const ShimmerContainer(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    SkeletonBox(width: double.infinity, height: 74, borderRadius: 12),
                    SizedBox(height: 12),
                    SkeletonText(width: 130, height: 16),
                    SizedBox(height: 8),
                    SkeletonText(width: 90, height: 12),
                  ],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

/// Skeleton for roadmap/progress items.
class SkeletonRoadmapNode extends StatelessWidget {
  const SkeletonRoadmapNode({super.key});

  @override
  Widget build(BuildContext context) {
    return ShimmerContainer(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 8),
        child: Row(
          children: [
            const SkeletonCircle(size: 60),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SkeletonText(width: 180, height: 18),
                  const SizedBox(height: 8),
                  const FractionallySizedBox(
                    widthFactor: 0.65,
                    alignment: Alignment.centerLeft,
                    child: SkeletonText(height: 14),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Skeleton for progress stats.
class SkeletonProgressStats extends StatelessWidget {
  const SkeletonProgressStats({super.key});

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Container(
      margin: const EdgeInsets.all(16),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: u.borderSubtle, width: 1.5),
      ),
      child: ShimmerContainer(
        child: Column(
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: List.generate(
                3,
                (_) => const Column(
                  children: [
                    SkeletonText(width: 60, height: 28),
                    SizedBox(height: 8),
                    SkeletonText(width: 50, height: 14),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),
            const SkeletonBox(
              width: double.infinity,
              height: 8,
              borderRadius: 4,
            ),
          ],
        ),
      ),
    );
  }
}
