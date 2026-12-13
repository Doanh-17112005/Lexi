import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/otter_mascot_widget.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_card.dart';

/// Original Lexi Starlight / Winter Otter Companion preview card for Lexi Hub.
///
/// Reflects real learner progression ([level], [cefrLevel], [streakDays],
/// [totalXP]) without inventing separate synthetic currencies or mock stats.
class LexiCompanionPreviewCard extends StatelessWidget {
  const LexiCompanionPreviewCard({
    super.key,
    required this.level,
    required this.cefrLevel,
    required this.streakDays,
    required this.totalXP,
    required this.stageTitle,
    required this.statusLine,
    required this.ctaLabel,
    required this.onChatTap,
  });

  final int level;
  final String cefrLevel;
  final int streakDays;
  final int totalXP;
  final String stageTitle;
  final String statusLine;
  final String ctaLabel;
  final VoidCallback onChatTap;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final evolutionTier = level >= 25
        ? 4
        : level >= 12
        ? 3
        : level >= 5
        ? 2
        : 1;

    return UniverseCard(
      variant: UniverseCardVariant.highlighted,
      accentColor: isWinter ? u.amber : u.violet,
      padding: const EdgeInsets.all(18),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              if (isWinter)
                _WinterMascotBadgeFrame(
                  expression: streakDays >= 7
                      ? OtterExpression.celebrating
                      : OtterExpression.happy,
                )
              else
                SizedBox(
                  width: 64,
                  height: 64,
                  child: CustomPaint(
                    painter: _LexiStarCompanionPainter(
                      tier: evolutionTier,
                      primaryColor: u.teal,
                      secondaryColor: u.violet,
                      accentAmber: u.amber,
                      orbitColor: u.borderStrong,
                    ),
                  ),
                ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Wrap(
                      spacing: 6,
                      runSpacing: 4,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 3,
                          ),
                          decoration: BoxDecoration(
                            color: isWinter
                                ? u.warmGoldContainer
                                : u.violetContainer,
                            borderRadius: BorderRadius.circular(999),
                            border: isWinter
                                ? Border.all(
                                    color: u.amber.withValues(alpha: 0.45),
                                  )
                                : null,
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              if (isWinter) ...[
                                Icon(
                                  Icons.ac_unit_rounded,
                                  size: 11,
                                  color: u.warmGoldText,
                                ),
                                const SizedBox(width: 4),
                              ],
                              Text(
                                stageTitle,
                                style: Theme.of(context).textTheme.labelSmall
                                    ?.copyWith(
                                      color: isWinter
                                          ? u.warmGoldText
                                          : u.violetText,
                                      fontWeight: FontWeight.w700,
                                      fontSize: 11,
                                    ),
                              ),
                            ],
                          ),
                        ),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 3,
                          ),
                          decoration: BoxDecoration(
                            color: isWinter
                                ? u.pineGreenContainer
                                : u.tealContainer,
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            'Lv.$level · $cefrLevel',
                            style: Theme.of(context).textTheme.labelSmall
                                ?.copyWith(
                                  color: isWinter
                                      ? u.pineGreenText
                                      : u.tealText,
                                  fontWeight: FontWeight.w700,
                                  fontSize: 11,
                                ),
                          ),
                        ),
                        if (isWinter) ...[
                          _WinterStatChip(
                            icon: Icons.local_fire_department_rounded,
                            label: '${streakDays}d',
                            backgroundColor: u.christmasRedContainer,
                            foregroundColor: u.christmasRedText,
                            iconColor: u.christmasRed,
                          ),
                          _WinterStatChip(
                            icon: Icons.bolt_rounded,
                            label: '$totalXP XP',
                            backgroundColor: u.surfaceAlt,
                            foregroundColor: u.textPrimary,
                            iconColor: u.warmGoldText,
                          ),
                        ],
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Lexi AI',
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      statusLine,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: u.textSecondary,
                        fontSize: 12.5,
                        height: 1.35,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          SizedBox(
            width: double.infinity,
            child: FilledButton.icon(
              onPressed: onChatTap,
              style: FilledButton.styleFrom(
                backgroundColor: isWinter ? u.christmasRed : u.violet,
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(14),
                ),
              ),
              icon: Icon(
                isWinter
                    ? Icons.chat_bubble_outline_rounded
                    : Icons.auto_awesome_rounded,
                size: 18,
              ),
              label: Text(
                ctaLabel,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _WinterMascotBadgeFrame extends StatelessWidget {
  const _WinterMascotBadgeFrame({required this.expression});

  final OtterExpression expression;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return SizedBox(
      width: 64,
      height: 64,
      child: Stack(
        clipBehavior: Clip.none,
        alignment: Alignment.center,
        children: [
          Container(
            width: 64,
            height: 64,
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  u.midnightBlue,
                  Color.lerp(u.midnightBlue, u.pineGreen, 0.32)!,
                ],
              ),
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: u.warmGold.withValues(alpha: 0.65),
                width: 1.5,
              ),
              boxShadow: [
                BoxShadow(
                  color: u.shadowColor,
                  blurRadius: 10,
                  offset: const Offset(0, 3),
                ),
              ],
            ),
            child: Center(
              child: OtterMascotWidget(
                expression: expression,
                costume: OtterCostume.santa,
                santaCostume: true,
                size: 48,
              ),
            ),
          ),
          Positioned(
            right: -3,
            bottom: -3,
            child: Container(
              width: 20,
              height: 20,
              decoration: BoxDecoration(
                color: u.christmasRed,
                shape: BoxShape.circle,
                border: Border.all(color: u.warmGold, width: 1.5),
              ),
              child: Icon(
                Icons.ac_unit_rounded,
                size: 11,
                color: u.snowWhite,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _WinterStatChip extends StatelessWidget {
  const _WinterStatChip({
    required this.icon,
    required this.label,
    required this.backgroundColor,
    required this.foregroundColor,
    required this.iconColor,
  });

  final IconData icon;
  final String label;
  final Color backgroundColor;
  final Color foregroundColor;
  final Color iconColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 3),
      decoration: BoxDecoration(
        color: backgroundColor,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 11, color: iconColor),
          const SizedBox(width: 3),
          Text(
            label,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
              color: foregroundColor,
              fontWeight: FontWeight.w700,
              fontSize: 10.5,
            ),
          ),
        ],
      ),
    );
  }
}

class _LexiStarCompanionPainter extends CustomPainter {
  const _LexiStarCompanionPainter({
    required this.tier,
    required this.primaryColor,
    required this.secondaryColor,
    required this.accentAmber,
    required this.orbitColor,
  });

  final int tier;
  final Color primaryColor;
  final Color secondaryColor;
  final Color accentAmber;
  final Color orbitColor;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = math.min(size.width, size.height) * 0.44;

    // Outer orbital ring
    final orbitPaint = Paint()
      ..color = orbitColor.withValues(alpha: 0.45)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4;
    canvas.save();
    canvas.translate(center.dx, center.dy);
    canvas.rotate(-0.35);
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset.zero,
        width: radius * 2.15,
        height: radius * 1.15,
      ),
      orbitPaint,
    );
    canvas.restore();

    // Soft nebula backdrop
    final auraPaint = Paint()..color = secondaryColor.withValues(alpha: 0.14);
    canvas.drawCircle(center, radius * 0.92, auraPaint);

    // Core faceted starlight companion body
    final corePath = Path();
    final points = 4 + (tier > 2 ? 2 : 0);
    for (int i = 0; i < points * 2; i++) {
      final r = i.isEven ? radius * 0.68 : radius * 0.36;
      final angle = (i * math.pi / points) - math.pi / 2;
      final pt = Offset(
        center.dx + r * math.cos(angle),
        center.dy + r * math.sin(angle),
      );
      if (i == 0) {
        corePath.moveTo(pt.dx, pt.dy);
      } else {
        corePath.lineTo(pt.dx, pt.dy);
      }
    }
    corePath.close();

    final bodyPaint = Paint()..color = primaryColor;
    canvas.drawPath(corePath, bodyPaint);

    // Friendly inner visor core
    final visorPaint = Paint()..color = const Color(0xFF0E1A33);
    canvas.drawCircle(center, radius * 0.27, visorPaint);

    // Expressive eyes
    final eyePaint = Paint()..color = const Color(0xFFF8FAFC);
    canvas.drawCircle(
      Offset(center.dx - radius * 0.09, center.dy - radius * 0.01),
      2.0,
      eyePaint,
    );
    canvas.drawCircle(
      Offset(center.dx + radius * 0.09, center.dy - radius * 0.01),
      2.0,
      eyePaint,
    );

    // Satellite nodes representing progression tier (1..4)
    final satPaint = Paint()..color = accentAmber;
    for (int i = 0; i < tier; i++) {
      final angle = -0.35 + (i * (math.pi * 2 / tier));
      final sx = center.dx + radius * 0.96 * math.cos(angle);
      final sy = center.dy + radius * 0.54 * math.sin(angle);
      canvas.drawCircle(Offset(sx, sy), 3.2, satPaint);
    }
  }

  @override
  bool shouldRepaint(covariant _LexiStarCompanionPainter oldDelegate) {
    return oldDelegate.tier != tier ||
        oldDelegate.primaryColor != primaryColor ||
        oldDelegate.secondaryColor != secondaryColor ||
        oldDelegate.accentAmber != accentAmber;
  }
}
