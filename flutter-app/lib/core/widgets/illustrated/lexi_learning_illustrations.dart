import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Original illustrated learning module scenes for LexiLingo.
enum LexiIllustrationSceneType {
  /// Learner studying at a grammar cue board with S / V / O blocks + tense chip.
  grammarCefr,

  /// Learner surrounded by themed floating mini-cards (Health, Tech, Edu, Eco).
  vocabTopic,

  /// Learner holding a flashcard with floating A1–C2 level step chips.
  vocabCefr,

  /// Learner at a microphone with clean soundwave arcs and a speech bubble.
  speaking,

  /// Learner with headphones, flowing audio wave, and mini transcript card.
  listening,

  /// Flipping spaced-repetition deck with memory mastery stars.
  flashcardsReview,

  /// Reader with open illustrated book, bookmark ribbon, and chapter cue.
  booksLibrary,

  /// Playful geometric puzzle blocks, streak trophy, and challenge card.
  gamesPractice,

  /// Friendly geometric Lexi starlight AI mentor with conversation cue chips.
  lexiAi,

  /// Checklist rocket planner with goal ring and daily streak star.
  dailyPlanReview,

  /// Notebook, guided writing prompt cards, pen nib, and structured paragraph lines.
  writingPractice,

  /// Celebratory trophy/starlight streak arc, collectible gem, and milestone ribbon.
  rewardsMomentum,

  /// 6-skill compass dial connecting listening/speaking/reading/writing/grammar/vocab CEFR tiers.
  placementOrbit,

  /// Calm observatory telescope and floating friendly star/book prop for empty/onboarding states.
  emptyOrbit,
}

/// Semantic accent tone for floating [LexiIllustrationCue] mini-cards.
enum LexiCueTone { teal, violet, amber, coral, neutral }

/// Floating subject, level, or status mini-card displayed on an illustration stage.
@immutable
class LexiIllustrationCue {
  const LexiIllustrationCue({
    required this.label,
    this.icon,
    this.tone = LexiCueTone.neutral,
    this.alignment = Alignment.topRight,
  });

  final String label;
  final IconData? icon;
  final LexiCueTone tone;
  final Alignment alignment;
}

/// Resolved theme colors for a specific [LexiIllustrationSceneType].
@immutable
class LexiSceneColorSpec {
  const LexiSceneColorSpec({
    required this.accent,
    required this.accentText,
    required this.container,
    required this.secondary,
  });

  final Color accent;
  final Color accentText;
  final Color container;
  final Color secondary;

  static LexiSceneColorSpec resolve(
    UniverseTokens u,
    LexiIllustrationSceneType scene, {
    Color? accentOverride,
  }) {
    final LexiSceneColorSpec base;
    if (u.isChristmasWinter) {
      base = switch (scene) {
        LexiIllustrationSceneType.grammarCefr ||
        LexiIllustrationSceneType.listening ||
        LexiIllustrationSceneType.writingPractice ||
        LexiIllustrationSceneType.emptyOrbit => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.warmGold,
        ),
        LexiIllustrationSceneType.vocabTopic ||
        LexiIllustrationSceneType.speaking ||
        LexiIllustrationSceneType.gamesPractice ||
        LexiIllustrationSceneType.placementOrbit => LexiSceneColorSpec(
          accent: u.coral,
          accentText: u.coralText,
          container: u.coralContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.vocabCefr ||
        LexiIllustrationSceneType.booksLibrary ||
        LexiIllustrationSceneType.lexiAi => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.coral,
        ),
        LexiIllustrationSceneType.flashcardsReview ||
        LexiIllustrationSceneType.dailyPlanReview ||
        LexiIllustrationSceneType.rewardsMomentum => LexiSceneColorSpec(
          accent: u.amber,
          accentText: u.amberText,
          container: u.amberContainer,
          secondary: u.coral,
        ),
      };
    } else {
      base = switch (scene) {
        LexiIllustrationSceneType.grammarCefr => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.violet,
        ),
        LexiIllustrationSceneType.vocabTopic => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.coral,
        ),
        LexiIllustrationSceneType.vocabCefr => LexiSceneColorSpec(
          accent: u.violet,
          accentText: u.violetText,
          container: u.violetContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.speaking => LexiSceneColorSpec(
          accent: u.coral,
          accentText: u.coralText,
          container: u.coralContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.listening => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.violet,
        ),
        LexiIllustrationSceneType.flashcardsReview => LexiSceneColorSpec(
          accent: u.amber,
          accentText: u.amberText,
          container: u.amberContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.booksLibrary => LexiSceneColorSpec(
          accent: u.violet,
          accentText: u.violetText,
          container: u.violetContainer,
          secondary: u.amber,
        ),
        LexiIllustrationSceneType.gamesPractice => LexiSceneColorSpec(
          accent: u.coral,
          accentText: u.coralText,
          container: u.coralContainer,
          secondary: u.amber,
        ),
        LexiIllustrationSceneType.lexiAi => LexiSceneColorSpec(
          accent: u.violet,
          accentText: u.violetText,
          container: u.violetContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.dailyPlanReview => LexiSceneColorSpec(
          accent: u.amber,
          accentText: u.amberText,
          container: u.amberContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.writingPractice => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.violet,
        ),
        LexiIllustrationSceneType.rewardsMomentum => LexiSceneColorSpec(
          accent: u.amber,
          accentText: u.amberText,
          container: u.amberContainer,
          secondary: u.violet,
        ),
        LexiIllustrationSceneType.placementOrbit => LexiSceneColorSpec(
          accent: u.violet,
          accentText: u.violetText,
          container: u.violetContainer,
          secondary: u.teal,
        ),
        LexiIllustrationSceneType.emptyOrbit => LexiSceneColorSpec(
          accent: u.teal,
          accentText: u.tealText,
          container: u.tealContainer,
          secondary: u.amber,
        ),
      };
    }

    if (accentOverride == null) return base;
    return LexiSceneColorSpec(
      accent: accentOverride,
      accentText: accentOverride,
      container: accentOverride.withValues(alpha: 0.14),
      secondary: base.secondary,
    );
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is LexiSceneColorSpec &&
        other.accent == accent &&
        other.accentText == accentText &&
        other.container == container &&
        other.secondary == secondary;
  }

  @override
  int get hashCode => Object.hash(accent, accentText, container, secondary);
}

/// Expressive, original vector illustration stage combining custom-painted
/// learning scenes with overflow-safe floating [LexiIllustrationCue] mini-cards.
class LexiLearningIllustration extends StatelessWidget {
  const LexiLearningIllustration({
    super.key,
    required this.scene,
    this.cues,
    this.showDefaultCues = true,
    this.accentColor,
    this.backgroundColor,
    this.borderRadius = const BorderRadius.all(Radius.circular(16)),
    this.height,
    this.semanticLabel,
  });

  final LexiIllustrationSceneType scene;
  final List<LexiIllustrationCue>? cues;
  final bool showDefaultCues;
  final Color? accentColor;
  final Color? backgroundColor;
  final BorderRadiusGeometry borderRadius;
  final double? height;
  final String? semanticLabel;

  /// Default curated floating cues for each [LexiIllustrationSceneType].
  static List<LexiIllustrationCue> defaultCuesFor(
    LexiIllustrationSceneType scene,
  ) {
    return switch (scene) {
      LexiIllustrationSceneType.grammarCefr => const [
          LexiIllustrationCue(
            label: 'S · V · O',
            icon: Icons.account_tree_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Past / Present',
            icon: Icons.schedule_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.vocabTopic => const [
          LexiIllustrationCue(
            label: 'Health',
            icon: Icons.favorite_outline_rounded,
            tone: LexiCueTone.coral,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Tech',
            icon: Icons.memory_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topRight,
          ),
          LexiIllustrationCue(
            label: 'Edu',
            icon: Icons.school_outlined,
            tone: LexiCueTone.amber,
            alignment: Alignment.bottomLeft,
          ),
          LexiIllustrationCue(
            label: 'Eco',
            icon: Icons.eco_outlined,
            tone: LexiCueTone.teal,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.vocabCefr => const [
          LexiIllustrationCue(
            label: 'A1 → C2',
            icon: Icons.stairs_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'CEFR',
            icon: Icons.verified_outlined,
            tone: LexiCueTone.teal,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.speaking => const [
          LexiIllustrationCue(
            label: 'Speak',
            icon: Icons.mic_none_rounded,
            tone: LexiCueTone.coral,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Fluency',
            icon: Icons.graphic_eq_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.listening => const [
          LexiIllustrationCue(
            label: 'Audio',
            icon: Icons.headphones_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Transcript',
            icon: Icons.subtitles_outlined,
            tone: LexiCueTone.violet,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.flashcardsReview => const [
          LexiIllustrationCue(
            label: 'SRS Flip',
            icon: Icons.style_outlined,
            tone: LexiCueTone.amber,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Mastery',
            icon: Icons.star_outline_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.booksLibrary => const [
          LexiIllustrationCue(
            label: 'Story',
            icon: Icons.menu_book_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Chapter',
            icon: Icons.bookmark_border_rounded,
            tone: LexiCueTone.amber,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.gamesPractice => const [
          LexiIllustrationCue(
            label: 'Puzzle',
            icon: Icons.extension_outlined,
            tone: LexiCueTone.coral,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Trophy',
            icon: Icons.emoji_events_outlined,
            tone: LexiCueTone.amber,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.lexiAi => const [
          LexiIllustrationCue(
            label: 'Lexi AI',
            icon: Icons.auto_awesome_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Guided Chat',
            icon: Icons.chat_bubble_outline_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.dailyPlanReview => const [
          LexiIllustrationCue(
            label: 'Daily Goal',
            icon: Icons.track_changes_rounded,
            tone: LexiCueTone.amber,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Checklist',
            icon: Icons.task_alt_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.writingPractice => const [
          LexiIllustrationCue(
            label: 'Prompt',
            icon: Icons.edit_note_rounded,
            tone: LexiCueTone.teal,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Structure',
            icon: Icons.format_align_left_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.rewardsMomentum => const [
          LexiIllustrationCue(
            label: 'Streak',
            icon: Icons.local_fire_department_rounded,
            tone: LexiCueTone.amber,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Milestone',
            icon: Icons.workspace_premium_outlined,
            tone: LexiCueTone.violet,
            alignment: Alignment.topRight,
          ),
        ],
      LexiIllustrationSceneType.placementOrbit => const [
          LexiIllustrationCue(
            label: '6 Skills',
            icon: Icons.radar_rounded,
            tone: LexiCueTone.violet,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'A1–C2',
            icon: Icons.explore_outlined,
            tone: LexiCueTone.teal,
            alignment: Alignment.bottomRight,
          ),
        ],
      LexiIllustrationSceneType.emptyOrbit => const [
          LexiIllustrationCue(
            label: 'Observatory',
            icon: Icons.nights_stay_outlined,
            tone: LexiCueTone.teal,
            alignment: Alignment.topLeft,
          ),
          LexiIllustrationCue(
            label: 'Ready',
            icon: Icons.auto_awesome_outlined,
            tone: LexiCueTone.amber,
            alignment: Alignment.topRight,
          ),
        ],
    };
  }

  /// Default concise accessibility description for a scene.
  static String defaultSemanticLabel(LexiIllustrationSceneType scene) {
    return switch (scene) {
      LexiIllustrationSceneType.grammarCefr =>
        'Illustration of a learner studying sentence structure blocks on a grammar board',
      LexiIllustrationSceneType.vocabTopic =>
        'Illustration of a learner surrounded by topic cards for Health, Tech, Education, and Eco',
      LexiIllustrationSceneType.vocabCefr =>
        'Illustration of a learner holding a vocabulary card beside A1 to C2 level steps',
      LexiIllustrationSceneType.speaking =>
        'Illustration of a learner speaking into a microphone with soundwave arcs',
      LexiIllustrationSceneType.listening =>
        'Illustration of a learner wearing headphones with audio waves and a transcript card',
      LexiIllustrationSceneType.flashcardsReview =>
        'Illustration of flipping spaced-repetition flashcards with mastery stars',
      LexiIllustrationSceneType.booksLibrary =>
        'Illustration of a reader with an open illustrated book and bookmark ribbon',
      LexiIllustrationSceneType.gamesPractice =>
        'Illustration of geometric puzzle blocks, a trophy, and a practice challenge card',
      LexiIllustrationSceneType.lexiAi =>
        'Illustration of Lexi starlight AI mentor with conversation cue chips',
      LexiIllustrationSceneType.dailyPlanReview =>
        'Illustration of a checklist rocket planner with a goal ring and streak star',
      LexiIllustrationSceneType.writingPractice =>
        'Illustration of a notebook with guided writing prompt cards, a pen nib, and structured paragraph lines',
      LexiIllustrationSceneType.rewardsMomentum =>
        'Illustration of a celebratory trophy with starlight streak arc, collectible gem, and milestone ribbon',
      LexiIllustrationSceneType.placementOrbit =>
        'Illustration of a 6-skill compass dial connecting language skills across CEFR tiers',
      LexiIllustrationSceneType.emptyOrbit =>
        'Illustration of a calm observatory telescope with a floating star and book prop',
    };
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final colorSpec = LexiSceneColorSpec.resolve(
      u,
      scene,
      accentOverride: accentColor,
    );
    final stageBg = backgroundColor ??
        (u.isChristmasWinter
            ? Color.lerp(
                isDark ? u.midnightBlue : u.snowWhite,
                colorSpec.container,
                isDark ? 0.34 : 0.56,
              )!
            : Color.lerp(
                u.surfaceAlt,
                colorSpec.container,
                isDark ? 0.42 : 0.62,
              )!);
    final resolvedCues = cues ??
        (showDefaultCues ? defaultCuesFor(scene) : const <LexiIllustrationCue>[]);

    final topCues =
        resolvedCues.where((c) => c.alignment.y <= 0).toList(growable: false);
    final bottomCues =
        resolvedCues.where((c) => c.alignment.y > 0).toList(growable: false);

    Widget content = DecoratedBox(
      decoration: BoxDecoration(
        color: stageBg,
        borderRadius: borderRadius,
        border: Border.all(
          color: u.isChristmasWinter
              ? (isDark ? u.warmGold.withValues(alpha: 0.28) : u.frostBorder)
              : colorSpec.accent.withValues(alpha: isDark ? 0.24 : 0.16),
          width: 1,
        ),
      ),
      child: ClipRRect(
        borderRadius: borderRadius,
        child: LayoutBuilder(
          builder: (context, constraints) {
            final maxCueWidth = constraints.hasBoundedWidth
                ? math.max(64.0, (constraints.maxWidth - 28) * 0.48)
                : 140.0;

            return Stack(
              fit: StackFit.expand,
              children: [
                CustomPaint(
                  painter: _LexiScenePainter(
                    scene: scene,
                    tokens: u,
                    colorSpec: colorSpec,
                    isDark: isDark,
                  ),
                ),
                if (topCues.isNotEmpty || bottomCues.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.all(10),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        if (topCues.isNotEmpty)
                          _CueBand(
                            cues: topCues,
                            maxCueWidth: maxCueWidth,
                            tokens: u,
                            isDark: isDark,
                          )
                        else
                          const SizedBox.shrink(),
                        if (bottomCues.isNotEmpty)
                          _CueBand(
                            cues: bottomCues,
                            maxCueWidth: maxCueWidth,
                            tokens: u,
                            isDark: isDark,
                          )
                        else
                          const SizedBox.shrink(),
                      ],
                    ),
                  ),
              ],
            );
          },
        ),
      ),
    );

    if (height != null) {
      content = SizedBox(height: height, width: double.infinity, child: content);
    }

    return Semantics(
      image: true,
      label: semanticLabel ?? defaultSemanticLabel(scene),
      child: ExcludeSemantics(child: content),
    );
  }
}

class _CueBand extends StatelessWidget {
  const _CueBand({
    required this.cues,
    required this.maxCueWidth,
    required this.tokens,
    required this.isDark,
  });

  final List<LexiIllustrationCue> cues;
  final double maxCueWidth;
  final UniverseTokens tokens;
  final bool isDark;

  @override
  Widget build(BuildContext context) {
    if (cues.length == 1) {
      final cue = cues.first;
      final horizontalAlign = cue.alignment.x > 0.15
          ? Alignment.centerRight
          : cue.alignment.x < -0.15
              ? Alignment.centerLeft
              : Alignment.center;
      return Align(
        alignment: horizontalAlign,
        child: _CueMiniCard(
          cue: cue,
          maxWidth: maxCueWidth * 1.4,
          tokens: tokens,
          isDark: isDark,
        ),
      );
    }

    return SizedBox(
      width: double.infinity,
      child: Wrap(
        alignment: WrapAlignment.spaceBetween,
        runAlignment: WrapAlignment.start,
        spacing: 6,
        runSpacing: 6,
        children: cues
            .map(
              (cue) => _CueMiniCard(
                cue: cue,
                maxWidth: maxCueWidth,
                tokens: tokens,
                isDark: isDark,
              ),
            )
            .toList(growable: false),
      ),
    );
  }
}

class _CueMiniCard extends StatelessWidget {
  const _CueMiniCard({
    required this.cue,
    required this.maxWidth,
    required this.tokens,
    required this.isDark,
  });

  final LexiIllustrationCue cue;
  final double maxWidth;
  final UniverseTokens tokens;
  final bool isDark;

  @override
  Widget build(BuildContext context) {
    final (Color accent, Color textTone, Color tint) = switch (cue.tone) {
      LexiCueTone.teal => (tokens.teal, tokens.tealText, tokens.tealContainer),
      LexiCueTone.violet => tokens.isChristmasWinter
          ? (
              tokens.amber,
              tokens.warmGoldText,
              tokens.warmGoldContainer,
            )
          : (
              tokens.violet,
              tokens.violetText,
              tokens.violetContainer,
            ),
      LexiCueTone.amber => (
          tokens.amber,
          tokens.amberText,
          tokens.amberContainer,
        ),
      LexiCueTone.coral => (
          tokens.coral,
          tokens.coralText,
          tokens.coralContainer,
        ),
      LexiCueTone.neutral => (
          tokens.borderStrong,
          tokens.textSecondary,
          tokens.surfaceAlt,
        ),
    };

    return ConstrainedBox(
      constraints: BoxConstraints(maxWidth: maxWidth),
      child: DecoratedBox(
        decoration: BoxDecoration(
          color: (isDark ? tokens.surfaceElevated : tokens.surface)
              .withValues(alpha: 0.94),
          borderRadius: BorderRadius.circular(11),
          border: Border.all(
            color: accent.withValues(alpha: isDark ? 0.42 : 0.28),
            width: 1,
          ),
          boxShadow: [
            BoxShadow(
              color: tokens.shadowColor,
              blurRadius: 8,
              offset: const Offset(0, 3),
            ),
          ],
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4.5),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (cue.icon != null) ...[
                Container(
                  width: 16,
                  height: 16,
                  decoration: BoxDecoration(
                    color: tint,
                    borderRadius: BorderRadius.circular(5),
                  ),
                  child: Icon(cue.icon, size: 11, color: textTone),
                ),
                const SizedBox(width: 5),
              ],
              Flexible(
                child: Text(
                  cue.label,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.labelSmall?.copyWith(
                        color: tokens.textPrimary,
                        fontWeight: FontWeight.w700,
                        fontSize: 10.5,
                        height: 1.15,
                      ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _LexiScenePainter extends CustomPainter {
  const _LexiScenePainter({
    required this.scene,
    required this.tokens,
    required this.colorSpec,
    required this.isDark,
  });

  final LexiIllustrationSceneType scene;
  final UniverseTokens tokens;
  final LexiSceneColorSpec colorSpec;
  final bool isDark;

  static const double _boardWidth = 240;
  static const double _boardHeight = 150;

  @override
  void paint(Canvas canvas, Size size) {
    _paintStageBackdrop(canvas, size);

    final scale = math.min(
      size.width / _boardWidth,
      size.height / _boardHeight,
    );
    final dx = (size.width - _boardWidth * scale) / 2;
    final dy = (size.height - _boardHeight * scale) / 2;

    canvas.save();
    canvas.translate(dx, dy);
    canvas.scale(scale, scale);

    switch (scene) {
      case LexiIllustrationSceneType.grammarCefr:
        _paintGrammarCefr(canvas);
      case LexiIllustrationSceneType.vocabTopic:
        _paintVocabTopic(canvas);
      case LexiIllustrationSceneType.vocabCefr:
        _paintVocabCefr(canvas);
      case LexiIllustrationSceneType.speaking:
        _paintSpeaking(canvas);
      case LexiIllustrationSceneType.listening:
        _paintListening(canvas);
      case LexiIllustrationSceneType.flashcardsReview:
        _paintFlashcardsReview(canvas);
      case LexiIllustrationSceneType.booksLibrary:
        _paintBooksLibrary(canvas);
      case LexiIllustrationSceneType.gamesPractice:
        _paintGamesPractice(canvas);
      case LexiIllustrationSceneType.lexiAi:
        _paintLexiAi(canvas);
      case LexiIllustrationSceneType.dailyPlanReview:
        _paintDailyPlanReview(canvas);
      case LexiIllustrationSceneType.writingPractice:
        _paintWritingPractice(canvas);
      case LexiIllustrationSceneType.rewardsMomentum:
        _paintRewardsMomentum(canvas);
      case LexiIllustrationSceneType.placementOrbit:
        _paintPlacementOrbit(canvas);
      case LexiIllustrationSceneType.emptyOrbit:
        _paintEmptyOrbit(canvas);
    }

    canvas.restore();
  }

  void _paintStageBackdrop(Canvas canvas, Size size) {
    final w = size.width;
    final h = size.height;

    if (tokens.isChristmasWinter) {
      // Soft starlight gold winter halo in the upper center
      canvas.drawCircle(
        Offset(w * 0.5, h * 0.42),
        math.min(w, h) * 0.45,
        Paint()
          ..color = (isDark ? tokens.warmGold : colorSpec.accent)
              .withValues(alpha: isDark ? 0.11 : 0.08),
      );

      // Secondary Pine Green evergreen glow
      canvas.drawCircle(
        Offset(w * 0.22, h * 0.72),
        math.min(w, h) * 0.23,
        Paint()
          ..color = tokens.pineGreen.withValues(alpha: isDark ? 0.16 : 0.09),
      );

      // Snow-draped winter horizon ground band
      final hillPath = Path()
        ..moveTo(0, h * 0.79)
        ..quadraticBezierTo(w * 0.32, h * 0.68, w * 0.68, h * 0.78)
        ..quadraticBezierTo(w * 0.86, h * 0.83, w, h * 0.75)
        ..lineTo(w, h)
        ..lineTo(0, h)
        ..close();
      canvas.drawPath(
        hillPath,
        Paint()
          ..color = tokens.snowWhite.withValues(alpha: isDark ? 0.13 : 0.86),
      );

      final hillRim = Path()
        ..moveTo(0, h * 0.79)
        ..quadraticBezierTo(w * 0.32, h * 0.68, w * 0.68, h * 0.78)
        ..quadraticBezierTo(w * 0.86, h * 0.83, w, h * 0.75);
      canvas.drawPath(
        hillRim,
        Paint()
          ..color = tokens.frostBorder.withValues(alpha: isDark ? 0.28 : 0.72)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.2,
      );

      // Subtle snowfall & warm gold star accents
      const snowOffsets = [
        Offset(0.14, 0.18),
        Offset(0.28, 0.34),
        Offset(0.42, 0.14),
        Offset(0.64, 0.20),
        Offset(0.84, 0.28),
        Offset(0.90, 0.56),
        Offset(0.10, 0.58),
      ];
      final snowPaint = Paint()
        ..color = isDark
            ? tokens.snowWhite.withValues(alpha: 0.45)
            : tokens.frostBorder.withValues(alpha: 0.90);
      for (int i = 0; i < snowOffsets.length; i++) {
        final pt = Offset(w * snowOffsets[i].dx, h * snowOffsets[i].dy);
        canvas.drawCircle(pt, i.isEven ? 2.1 : 1.5, snowPaint);
      }
      _drawSparkle(
        canvas,
        Offset(w * 0.18, h * 0.24),
        4.2,
        tokens.warmGold.withValues(alpha: isDark ? 0.72 : 0.82),
      );
      _drawSparkle(
        canvas,
        Offset(w * 0.82, h * 0.18),
        3.6,
        tokens.warmGold.withValues(alpha: isDark ? 0.68 : 0.78),
      );
      return;
    }

    // Soft orbital halo in the upper center
    canvas.drawCircle(
      Offset(w * 0.5, h * 0.45),
      math.min(w, h) * 0.46,
      Paint()..color = colorSpec.accent.withValues(alpha: isDark ? 0.10 : 0.08),
    );

    // Secondary soft botanical/orbital blob
    canvas.drawCircle(
      Offset(w * 0.22, h * 0.72),
      math.min(w, h) * 0.22,
      Paint()
        ..color = colorSpec.secondary.withValues(alpha: isDark ? 0.09 : 0.07),
    );

    // Soft curved horizon ground band
    final hillPath = Path()
      ..moveTo(0, h * 0.80)
      ..quadraticBezierTo(w * 0.32, h * 0.68, w * 0.68, h * 0.78)
      ..quadraticBezierTo(w * 0.86, h * 0.83, w, h * 0.75)
      ..lineTo(w, h)
      ..lineTo(0, h)
      ..close();
    canvas.drawPath(
      hillPath,
      Paint()..color = colorSpec.accent.withValues(alpha: isDark ? 0.11 : 0.08),
    );
  }

  // ── Shared Original Vector Art Helpers ───────────────────────────────────

  Color get _skinTone =>
      isDark ? const Color(0xFFE7B694) : const Color(0xFFF3C5A2);

  Color get _hairInk => const Color(0xFF152238);

  Color get _cardFill => isDark ? tokens.surfaceElevated : tokens.surface;

  void _drawGroundShadow(Canvas canvas, Offset center, double width) {
    canvas.drawOval(
      Rect.fromCenter(center: center, width: width, height: 10),
      Paint()..color = tokens.shadowColor.withValues(alpha: isDark ? 0.35 : 0.14),
    );
  }

  void _drawBotanicalLeaf(
    Canvas canvas,
    Offset base,
    double length,
    double angle,
    Color color,
  ) {
    canvas.save();
    canvas.translate(base.dx, base.dy);
    canvas.rotate(angle);

    final leaf = Path()
      ..moveTo(0, 0)
      ..quadraticBezierTo(length * 0.42, -length * 0.34, length, 0)
      ..quadraticBezierTo(length * 0.42, length * 0.34, 0, 0)
      ..close();
    canvas.drawPath(leaf, Paint()..color = color);

    canvas.drawLine(
      Offset(length * 0.12, 0),
      Offset(length * 0.82, 0),
      Paint()
        ..color = _cardFill.withValues(alpha: 0.45)
        ..strokeWidth = 1.1
        ..strokeCap = StrokeCap.round,
    );
    canvas.restore();
  }

  void _drawSparkle(Canvas canvas, Offset center, double radius, Color color) {
    final path = Path();
    for (int i = 0; i < 8; i++) {
      final r = i.isEven ? radius : radius * 0.36;
      final a = (i * math.pi / 4) - math.pi / 2;
      final pt = Offset(center.dx + r * math.cos(a), center.dy + r * math.sin(a));
      if (i == 0) {
        path.moveTo(pt.dx, pt.dy);
      } else {
        path.lineTo(pt.dx, pt.dy);
      }
    }
    path.close();
    canvas.drawPath(path, Paint()..color = color);
  }

  void _drawStar5(Canvas canvas, Offset center, double radius, Color color) {
    final path = Path();
    for (int i = 0; i < 10; i++) {
      final r = i.isEven ? radius : radius * 0.44;
      final a = (i * math.pi / 5) - math.pi / 2;
      final pt = Offset(center.dx + r * math.cos(a), center.dy + r * math.sin(a));
      if (i == 0) {
        path.moveTo(pt.dx, pt.dy);
      } else {
        path.lineTo(pt.dx, pt.dy);
      }
    }
    path.close();
    canvas.drawPath(path, Paint()..color = color);
  }

  void _drawRoundedCard(
    Canvas canvas,
    Rect rect,
    double radius, {
    required Color fill,
    Color? border,
    double strokeWidth = 1.4,
  }) {
    final rrect = RRect.fromRectAndRadius(rect, Radius.circular(radius));
    canvas.drawRRect(
      rrect.shift(const Offset(0, 3)),
      Paint()..color = tokens.shadowColor.withValues(alpha: isDark ? 0.32 : 0.10),
    );
    canvas.drawRRect(rrect, Paint()..color = fill);
    if (border != null) {
      canvas.drawRRect(
        rrect,
        Paint()
          ..color = border
          ..style = PaintingStyle.stroke
          ..strokeWidth = strokeWidth,
      );
    }
  }

  void _drawLabel(
    Canvas canvas,
    String text,
    Offset center, {
    required Color color,
    double fontSize = 11,
    FontWeight fontWeight = FontWeight.w800,
  }) {
    final painter = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color,
          fontSize: fontSize,
          fontWeight: fontWeight,
          fontFamily: 'Lexend',
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(
      canvas,
      Offset(center.dx - painter.width / 2, center.dy - painter.height / 2),
    );
  }

  /// Friendly rounded vector learner figure centered horizontally at [baseCenter.dx].
  void _drawLearner(
    Canvas canvas,
    Offset baseCenter, {
    required Color sweaterColor,
    Color? collarColor,
    double scale = 1.0,
    bool headphones = false,
    bool wavingHand = false,
  }) {
    canvas.save();
    canvas.translate(baseCenter.dx, baseCenter.dy);
    canvas.scale(scale, scale);

    // Rounded torso / sweater
    final torso = Path()
      ..moveTo(-22, 0)
      ..quadraticBezierTo(-22, -26, -8, -30)
      ..lineTo(8, -30)
      ..quadraticBezierTo(22, -26, 22, 0)
      ..close();
    canvas.drawPath(torso, Paint()..color = sweaterColor);

    // Subtle collar band
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-7, -32, 14, 7),
        const Radius.circular(4),
      ),
      Paint()..color = collarColor ?? _cardFill.withValues(alpha: 0.9),
    );

    // Optional raised / waving arm
    if (wavingHand) {
      final armPaint = Paint()
        ..color = sweaterColor
        ..strokeWidth = 7
        ..strokeCap = StrokeCap.round
        ..style = PaintingStyle.stroke;
      final arm = Path()
        ..moveTo(16, -21)
        ..quadraticBezierTo(26, -27, 29, -37);
      canvas.drawPath(arm, armPaint);
      canvas.drawCircle(const Offset(29, -38), 4.2, Paint()..color = _skinTone);
    }

    // Neck + Head
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-4.5, -38, 9, 9),
        const Radius.circular(4),
      ),
      Paint()..color = _skinTone,
    );

    const headCenter = Offset(0, -49);
    canvas.drawCircle(headCenter, 14.5, Paint()..color = _skinTone);

    // Hair crown
    final hair = Path()
      ..moveTo(-14.5, -50)
      ..quadraticBezierTo(-14.5, -66, 1, -65)
      ..quadraticBezierTo(15, -64, 14.5, -49)
      ..quadraticBezierTo(7, -56, -2, -55)
      ..quadraticBezierTo(-9, -54, -14.5, -50)
      ..close();
    canvas.drawPath(hair, Paint()..color = _hairInk);

    // Rosy cheek dots
    canvas.drawCircle(
      const Offset(-6.5, -45.5),
      2.2,
      Paint()..color = tokens.coral.withValues(alpha: 0.28),
    );
    canvas.drawCircle(
      const Offset(6.5, -45.5),
      2.2,
      Paint()..color = tokens.coral.withValues(alpha: 0.28),
    );

    // Expressive eyes + friendly smile
    canvas.drawCircle(const Offset(-4.5, -49), 1.6, Paint()..color = _hairInk);
    canvas.drawCircle(const Offset(4.5, -49), 1.6, Paint()..color = _hairInk);
    canvas.drawArc(
      const Rect.fromLTWH(-4, -47, 8, 5),
      0.15,
      math.pi - 0.3,
      false,
      Paint()
        ..color = _hairInk
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6
        ..strokeCap = StrokeCap.round,
    );

    if (headphones) {
      canvas.drawArc(
        Rect.fromCircle(center: const Offset(0, -50), radius: 17.5),
        math.pi,
        math.pi,
        false,
        Paint()
          ..color = tokens.violet
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3.6
          ..strokeCap = StrokeCap.round,
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(-19.5, -55, 6.5, 13),
          const Radius.circular(3.5),
        ),
        Paint()..color = tokens.teal,
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(13, -55, 6.5, 13),
          const Radius.circular(3.5),
        ),
        Paint()..color = tokens.teal,
      );
    }

    canvas.restore();
  }

  // ── 10 Individual Original Scenes ────────────────────────────────────────

  void _paintGrammarCefr(Canvas canvas) {
    // Botanical accent on left
    _drawBotanicalLeaf(
      canvas,
      const Offset(34, 122),
      24,
      -1.05,
      tokens.teal.withValues(alpha: 0.35),
    );
    _drawBotanicalLeaf(
      canvas,
      const Offset(36, 125),
      18,
      -0.45,
      tokens.teal.withValues(alpha: 0.22),
    );

    // Grammar cue board
    _drawGroundShadow(canvas, const Offset(138, 128), 116);
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(82, 34, 118, 78),
      14,
      fill: _cardFill,
      border: tokens.borderSubtle,
    );

    // S / V / O interlocking sentence blocks
    final blocks = [
      ('S', const Rect.fromLTWH(93, 50, 28, 28), tokens.tealContainer, tokens.tealText),
      ('V', const Rect.fromLTWH(127, 50, 28, 28), tokens.violetContainer, tokens.violetText),
      ('O', const Rect.fromLTWH(161, 50, 28, 28), tokens.amberContainer, tokens.amberText),
    ];
    for (final (letter, rect, fill, textColor) in blocks) {
      _drawRoundedCard(
        canvas,
        rect,
        8,
        fill: fill,
        border: textColor.withValues(alpha: 0.25),
        strokeWidth: 1,
      );
      _drawLabel(canvas, letter, rect.center, color: textColor, fontSize: 13);
    }

    // Grammar flow connector arc & tense rule lines
    canvas.drawArc(
      const Rect.fromLTWH(106, 40, 70, 18),
      math.pi,
      math.pi,
      false,
      Paint()
        ..color = tokens.teal.withValues(alpha: 0.45)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(96, 88, 56, 7),
        const Radius.circular(4),
      ),
      Paint()..color = tokens.surfaceAlt,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(158, 88, 28, 7),
        const Radius.circular(4),
      ),
      Paint()..color = tokens.teal.withValues(alpha: 0.35),
    );

    // Learner studying beside the board
    _drawGroundShadow(canvas, const Offset(62, 127), 44);
    _drawLearner(
      canvas,
      const Offset(62, 124),
      sweaterColor: tokens.teal,
      scale: 0.94,
    );
    _drawSparkle(canvas, const Offset(208, 44), 5, tokens.amber);
  }

  void _paintVocabTopic(Canvas canvas) {
    // Dashed orbital links toward the 4 floating topic cards
    final orbitPaint = Paint()
      ..color = tokens.borderStrong.withValues(alpha: 0.55)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4;
    canvas.drawCircle(const Offset(120, 80), 46, orbitPaint);
    canvas.drawCircle(
      const Offset(120, 80),
      64,
      Paint()
        ..color = tokens.teal.withValues(alpha: 0.14)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2,
    );

    // Botanical leaves framing the center
    _drawBotanicalLeaf(
      canvas,
      const Offset(78, 118),
      20,
      -2.2,
      tokens.teal.withValues(alpha: 0.35),
    );
    _drawBotanicalLeaf(
      canvas,
      const Offset(162, 118),
      20,
      -0.95,
      tokens.coral.withValues(alpha: 0.28),
    );

    // Central learner + notebook
    _drawGroundShadow(canvas, const Offset(120, 126), 54);
    _drawLearner(
      canvas,
      const Offset(120, 122),
      sweaterColor: tokens.teal,
      scale: 0.96,
    );
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(103, 98, 34, 20),
      6,
      fill: _cardFill,
      border: tokens.teal.withValues(alpha: 0.45),
    );
    canvas.drawLine(
      const Offset(110, 106),
      const Offset(130, 106),
      Paint()
        ..color = tokens.teal
        ..strokeWidth = 2
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawLine(
      const Offset(110, 111),
      const Offset(124, 111),
      Paint()
        ..color = tokens.textMuted
        ..strokeWidth = 1.8
        ..strokeCap = StrokeCap.round,
    );

    _drawSparkle(canvas, const Offset(62, 74), 4.5, tokens.amber);
    _drawSparkle(canvas, const Offset(178, 68), 5.0, tokens.violet);
  }

  void _paintVocabCefr(Canvas canvas) {
    // Ascending CEFR staircase blocks A1 -> C2 on right
    const steps = [
      ('A1', 124.0, 98.0, 26.0),
      ('B1', 150.0, 82.0, 42.0),
      ('C1', 176.0, 64.0, 60.0),
    ];
    for (int i = 0; i < steps.length; i++) {
      final (label, x, y, h) = steps[i];
      final color = i == 0
          ? tokens.teal
          : i == 1
              ? tokens.violet
              : tokens.amber;
      _drawRoundedCard(
        canvas,
        Rect.fromLTWH(x, y, 22, h),
        6,
        fill: color.withValues(alpha: isDark ? 0.34 : 0.22),
        border: color.withValues(alpha: 0.6),
      );
      _drawLabel(
        canvas,
        label,
        Offset(x + 11, y + 12),
        color: isDark ? tokens.textPrimary : color,
        fontSize: 9,
      );
    }

    // Learner on left holding a highlighted vocabulary card
    _drawGroundShadow(canvas, const Offset(74, 127), 50);
    _drawLearner(
      canvas,
      const Offset(72, 124),
      sweaterColor: tokens.violet,
      scale: 0.96,
    );
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(88, 78, 32, 24),
      7,
      fill: _cardFill,
      border: tokens.violet,
    );
    _drawSparkle(canvas, const Offset(104, 90), 5, tokens.amber);
    _drawBotanicalLeaf(
      canvas,
      const Offset(36, 122),
      22,
      -1.15,
      tokens.teal.withValues(alpha: 0.32),
    );
  }

  void _paintSpeaking(Canvas canvas) {
    // Soundwave arcs radiating from microphone
    for (int i = 1; i <= 3; i++) {
      canvas.drawArc(
        Rect.fromCircle(center: const Offset(136, 76), radius: 14.0 + i * 10),
        -0.75,
        1.5,
        false,
        Paint()
          ..color = tokens.teal.withValues(alpha: 0.65 - i * 0.14)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2.2
          ..strokeCap = StrokeCap.round,
      );
    }

    // Speech bubble card on upper right
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(146, 44, 54, 30),
      10,
      fill: _cardFill,
      border: tokens.coral.withValues(alpha: 0.5),
    );
    for (int i = 0; i < 4; i++) {
      final barH = (i == 1 || i == 2) ? 14.0 : 8.0;
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(158.0 + i * 8, 59 - barH / 2, 4, barH),
          const Radius.circular(2),
        ),
        Paint()..color = i.isEven ? tokens.coral : tokens.teal,
      );
    }

    // Studio microphone stand
    _drawGroundShadow(canvas, const Offset(132, 126), 34);
    canvas.drawLine(
      const Offset(132, 92),
      const Offset(132, 124),
      Paint()
        ..color = tokens.borderStrong
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawLine(
      const Offset(122, 124),
      const Offset(142, 124),
      Paint()
        ..color = tokens.borderStrong
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round,
    );
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(124, 66, 16, 26),
      8,
      fill: tokens.coral,
      border: _cardFill,
      strokeWidth: 1.5,
    );

    // Learner speaking
    _drawGroundShadow(canvas, const Offset(82, 126), 46);
    _drawLearner(
      canvas,
      const Offset(82, 123),
      sweaterColor: tokens.coral,
      scale: 0.96,
    );
    _drawSparkle(canvas, const Offset(198, 98), 4.5, tokens.amber);
  }

  void _paintListening(Canvas canvas) {
    // Flowing sinusoidal audio wave across center-right
    final wavePath = Path()..moveTo(122, 82);
    for (double x = 122; x <= 204; x += 4) {
      final y = 82 + math.sin((x - 122) * 0.16) * 9;
      wavePath.lineTo(x, y);
    }
    canvas.drawPath(
      wavePath,
      Paint()
        ..color = tokens.teal
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.6
        ..strokeCap = StrokeCap.round,
    );

    // Mini transcript card
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(132, 42, 66, 36),
      10,
      fill: _cardFill,
      border: tokens.violet.withValues(alpha: 0.45),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(142, 52, 46, 5),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.violet.withValues(alpha: 0.65),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(142, 62, 34, 5),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.textMuted.withValues(alpha: 0.45),
    );

    // Learner with headphones
    _drawGroundShadow(canvas, const Offset(82, 126), 50);
    _drawLearner(
      canvas,
      const Offset(82, 123),
      sweaterColor: tokens.teal,
      headphones: true,
      scale: 0.98,
    );
    _drawBotanicalLeaf(
      canvas,
      const Offset(36, 122),
      20,
      -1.1,
      tokens.violet.withValues(alpha: 0.30),
    );
  }

  void _paintFlashcardsReview(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 127), 96);

    // Back tilted deck cards
    canvas.save();
    canvas.translate(120, 84);
    canvas.rotate(-0.14);
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(-46, -34, 86, 58),
      12,
      fill: tokens.tealContainer,
      border: tokens.teal.withValues(alpha: 0.45),
    );
    canvas.restore();

    canvas.save();
    canvas.translate(124, 84);
    canvas.rotate(0.11);
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(-44, -34, 86, 58),
      12,
      fill: tokens.violetContainer,
      border: tokens.violet.withValues(alpha: 0.45),
    );
    canvas.restore();

    // Front active flashcard
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(76, 48, 88, 60),
      14,
      fill: _cardFill,
      border: tokens.amber,
      strokeWidth: 1.8,
    );
    _drawStar5(canvas, const Offset(120, 72), 11, tokens.amber);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(98, 90, 44, 6),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.amber.withValues(alpha: 0.35),
    );

    // Curved flip-arrow motion arc
    canvas.drawArc(
      const Rect.fromLTWH(160, 46, 26, 26),
      -1.8,
      2.4,
      false,
      Paint()
        ..color = tokens.teal
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2
        ..strokeCap = StrokeCap.round,
    );
    _drawStar5(canvas, const Offset(60, 56), 6, tokens.amber);
    _drawSparkle(canvas, const Offset(182, 92), 5, tokens.teal);
  }

  void _paintBooksLibrary(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 126), 112);

    // Open illustrated book pages
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(58, 52, 124, 64),
      12,
      fill: tokens.violet,
      border: tokens.violet,
    );
    // Left page
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(64, 48, 55, 62),
      8,
      fill: _cardFill,
      border: tokens.borderSubtle,
    );
    // Right page
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(121, 48, 55, 62),
      8,
      fill: _cardFill,
      border: tokens.borderSubtle,
    );

    // Illustrated picture block on left page + lines on right page
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(73, 57, 37, 22),
      6,
      fill: tokens.tealContainer,
    );
    _drawBotanicalLeaf(canvas, const Offset(83, 73), 15, -0.45, tokens.teal);

    for (int i = 0; i < 4; i++) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(130, 58.0 + i * 10, i == 3 ? 24 : 36, 5),
          const Radius.circular(2.5),
        ),
        Paint()
          ..color = i == 0
              ? tokens.violet.withValues(alpha: 0.65)
              : tokens.textMuted.withValues(alpha: 0.35),
      );
    }

    // Bookmark ribbon hanging from right page
    final ribbon = Path()
      ..moveTo(154, 48)
      ..lineTo(164, 48)
      ..lineTo(164, 82)
      ..lineTo(159, 76)
      ..lineTo(154, 82)
      ..close();
    canvas.drawPath(ribbon, Paint()..color = tokens.amber);

    _drawSparkle(canvas, const Offset(46, 62), 5, tokens.amber);
    _drawSparkle(canvas, const Offset(194, 54), 4.5, tokens.teal);
  }

  void _paintGamesPractice(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 127), 104);

    // Playful geometric puzzle blocks
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(56, 68, 42, 42),
      10,
      fill: tokens.coral,
    );
    canvas.drawCircle(const Offset(98, 89), 8, Paint()..color = tokens.coral);
    _drawSparkle(canvas, const Offset(76, 89), 6, _cardFill);

    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(94, 52, 42, 42),
      10,
      fill: tokens.teal,
    );
    canvas.drawCircle(
      const Offset(115, 94),
      7,
      Paint()..color = tokens.teal,
    );

    // Streak Trophy on right
    final cup = Path()
      ..moveTo(152, 54)
      ..lineTo(182, 54)
      ..quadraticBezierTo(181, 82, 167, 86)
      ..quadraticBezierTo(153, 82, 152, 54)
      ..close();
    canvas.drawPath(cup, Paint()..color = tokens.amber);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(163, 84, 8, 16),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.amber,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(153, 99, 28, 9),
        const Radius.circular(4),
      ),
      Paint()..color = tokens.amberText,
    );
    _drawStar5(canvas, const Offset(167, 68), 6.5, _cardFill);
    _drawSparkle(canvas, const Offset(194, 56), 5, tokens.amber);
  }

  void _paintLexiAi(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 126), 72);
    final isWinter = tokens.isChristmasWinter;
    final orbitRingColor = isWinter
        ? tokens.warmGold.withValues(alpha: 0.75)
        : tokens.borderStrong.withValues(alpha: 0.65);
    final haloColor = isWinter
        ? tokens.pineGreen.withValues(alpha: 0.20)
        : tokens.violet.withValues(alpha: 0.16);
    final visorColor = isWinter ? tokens.midnightBlue : tokens.heroSurface;

    // Tilted orbital ring behind Lexi Starlight mentor
    canvas.save();
    canvas.translate(120, 78);
    canvas.rotate(-0.32);
    canvas.drawOval(
      Rect.fromCenter(center: Offset.zero, width: 92, height: 42),
      Paint()
        ..color = orbitRingColor
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.8,
    );
    canvas.restore();

    // Soft halo
    canvas.drawCircle(
      const Offset(120, 78),
      34,
      Paint()..color = haloColor,
    );

    // Faceted 6-point Lexi Starlight body
    const center = Offset(120, 78);
    final starPath = Path();
    for (int i = 0; i < 12; i++) {
      final r = i.isEven ? 30.0 : 17.0;
      final a = (i * math.pi / 6) - math.pi / 2;
      final pt = Offset(center.dx + r * math.cos(a), center.dy + r * math.sin(a));
      if (i == 0) {
        starPath.moveTo(pt.dx, pt.dy);
      } else {
        starPath.lineTo(pt.dx, pt.dy);
      }
    }
    starPath.close();
    canvas.drawPath(
      starPath,
      Paint()..color = isWinter ? tokens.pineGreen : tokens.teal,
    );

    // Friendly inner visor + eyes
    canvas.drawCircle(center, 12.5, Paint()..color = visorColor);
    canvas.drawCircle(
      const Offset(115.5, 77),
      2.1,
      Paint()..color = tokens.snowWhite,
    );
    canvas.drawCircle(
      const Offset(124.5, 77),
      2.1,
      Paint()..color = tokens.snowWhite,
    );
    canvas.drawArc(
      const Rect.fromLTWH(116, 78.5, 8, 5),
      0.15,
      math.pi - 0.3,
      false,
      Paint()
        ..color = tokens.snowWhite
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6
        ..strokeCap = StrokeCap.round,
    );

    if (isWinter) {
      // Subtle festive Santa-red & Snow-white crest accent above starlight visor
      final crest = Path()
        ..moveTo(111, 56)
        ..quadraticBezierTo(120, 42, 129, 54)
        ..lineTo(126, 58)
        ..lineTo(114, 58)
        ..close();
      canvas.drawPath(crest, Paint()..color = tokens.christmasRed);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(111, 56, 18, 4.5),
          const Radius.circular(2.5),
        ),
        Paint()..color = tokens.snowWhite,
      );
      canvas.drawCircle(
        const Offset(129.5, 51),
        3.2,
        Paint()..color = tokens.snowWhite,
      );
    }

    // Conversation cue bubbles & starlight satellites
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(44, 54, 34, 20),
      8,
      fill: _cardFill,
      border: (isWinter ? tokens.christmasRed : tokens.violet)
          .withValues(alpha: 0.45),
    );
    canvas.drawCircle(
      const Offset(54, 64),
      2,
      Paint()..color = isWinter ? tokens.christmasRed : tokens.violet,
    );
    canvas.drawCircle(
      const Offset(61, 64),
      2,
      Paint()..color = isWinter ? tokens.pineGreen : tokens.teal,
    );
    canvas.drawCircle(
      const Offset(68, 64),
      2,
      Paint()..color = isWinter ? tokens.warmGold : tokens.amber,
    );

    _drawStar5(
      canvas,
      const Offset(174, 54),
      6.5,
      isWinter ? tokens.warmGold : tokens.amber,
    );
    _drawSparkle(
      canvas,
      const Offset(164, 102),
      4.5,
      isWinter ? tokens.christmasRed : tokens.violet,
    );
  }

  void _paintDailyPlanReview(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 127), 100);

    // Checklist board on left-center
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(60, 44, 78, 72),
      12,
      fill: _cardFill,
      border: tokens.borderSubtle,
    );
    for (int i = 0; i < 3; i++) {
      final y = 57.0 + i * 19;
      canvas.drawCircle(
        Offset(74, y),
        5.5,
        Paint()..color = i < 2 ? tokens.teal : tokens.surfaceAlt,
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(85, y - 3, i == 2 ? 32 : 42, 6),
          const Radius.circular(3),
        ),
        Paint()
          ..color = i < 2
              ? tokens.textSecondary.withValues(alpha: 0.45)
              : tokens.textMuted.withValues(alpha: 0.3),
      );
    }

    // Goal ring + Rocket on right
    canvas.drawArc(
      const Rect.fromLTWH(138, 46, 52, 52),
      -math.pi / 2,
      math.pi * 1.45,
      false,
      Paint()
        ..color = tokens.amber
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4.5
        ..strokeCap = StrokeCap.round,
    );

    canvas.save();
    canvas.translate(164, 72);
    canvas.rotate(0.45);
    // Rocket body
    final rocket = Path()
      ..moveTo(0, -16)
      ..quadraticBezierTo(10, -4, 7, 11)
      ..lineTo(-7, 11)
      ..quadraticBezierTo(-10, -4, 0, -16)
      ..close();
    canvas.drawPath(rocket, Paint()..color = tokens.teal);
    canvas.drawCircle(const Offset(0, -2), 3.6, Paint()..color = _cardFill);
    // Rocket flame
    final flame = Path()
      ..moveTo(-4, 12)
      ..lineTo(0, 21)
      ..lineTo(4, 12)
      ..close();
    canvas.drawPath(flame, Paint()..color = tokens.coral);
    canvas.restore();

    _drawStar5(canvas, const Offset(188, 52), 6, tokens.amber);
  }

  void _paintWritingPractice(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 127), 116);

    // Botanical leaves framing left margin
    _drawBotanicalLeaf(
      canvas,
      const Offset(46, 120),
      22,
      -1.15,
      tokens.teal.withValues(alpha: 0.34),
    );

    // Notebook card with spiral rings
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(64, 40, 88, 78),
      12,
      fill: _cardFill,
      border: tokens.borderSubtle,
    );
    for (int i = 0; i < 4; i++) {
      final y = 51.0 + i * 16;
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(58, y, 11, 5.5),
          const Radius.circular(3),
        ),
        Paint()..color = tokens.teal,
      );
    }
    // Structured paragraph lines inside notebook
    for (int i = 0; i < 4; i++) {
      final y = 54.0 + i * 14;
      final width = i == 0 ? 44.0 : (i == 3 ? 36.0 : 58.0);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(78, y, width, 6),
          const Radius.circular(3),
        ),
        Paint()
          ..color = i == 0
              ? tokens.teal.withValues(alpha: 0.68)
              : tokens.textMuted.withValues(alpha: 0.34),
      );
    }

    // Guided writing prompt card overlapping top-right
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(134, 48, 56, 36),
      10,
      fill: tokens.violetContainer,
      border: tokens.violet.withValues(alpha: 0.45),
    );
    canvas.drawCircle(const Offset(146, 61), 4, Paint()..color = tokens.amber);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(154, 58, 26, 5.5),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.violetText.withValues(alpha: 0.65),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(142, 70, 38, 5),
        const Radius.circular(2.5),
      ),
      Paint()..color = tokens.violet.withValues(alpha: 0.30),
    );

    // Angled pen nib sketching near bottom-right
    canvas.save();
    canvas.translate(164, 98);
    canvas.rotate(-0.62);
    final nib = Path()
      ..moveTo(-14, 0)
      ..lineTo(4, -7)
      ..lineTo(18, -5)
      ..lineTo(18, 5)
      ..lineTo(4, 7)
      ..close();
    canvas.drawPath(nib, Paint()..color = tokens.teal);
    canvas.drawCircle(const Offset(1, 0), 2.3, Paint()..color = _cardFill);
    canvas.restore();

    _drawSparkle(canvas, const Offset(194, 44), 4.5, tokens.amber);
  }

  void _paintRewardsMomentum(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(120, 127), 106);

    // Celebratory starlight streak arc behind trophy
    canvas.drawArc(
      const Rect.fromLTWH(64, 34, 112, 86),
      math.pi * 1.08,
      math.pi * 0.84,
      false,
      Paint()
        ..color = tokens.amber.withValues(alpha: 0.48)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round,
    );

    // Collectible faceted violet gem on left
    final gem = Path()
      ..moveTo(64, 68)
      ..lineTo(78, 78)
      ..lineTo(73, 98)
      ..lineTo(55, 98)
      ..lineTo(50, 78)
      ..close();
    canvas.drawPath(gem, Paint()..color = tokens.violet);
    canvas.drawPath(
      Path()
        ..moveTo(64, 68)
        ..lineTo(72, 79)
        ..lineTo(64, 94)
        ..lineTo(56, 79)
        ..close(),
      Paint()..color = tokens.violetText.withValues(alpha: 0.35),
    );

    // Central golden trophy
    canvas.drawArc(
      const Rect.fromLTWH(91, 56, 16, 22),
      math.pi * 0.5,
      math.pi,
      false,
      Paint()
        ..color = tokens.amber
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3,
    );
    canvas.drawArc(
      const Rect.fromLTWH(133, 56, 16, 22),
      -math.pi * 0.5,
      math.pi,
      false,
      Paint()
        ..color = tokens.amber
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3,
    );
    final cup = Path()
      ..moveTo(100, 50)
      ..lineTo(140, 50)
      ..quadraticBezierTo(138, 86, 120, 91)
      ..quadraticBezierTo(102, 86, 100, 50)
      ..close();
    canvas.drawPath(cup, Paint()..color = tokens.amber);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(115, 89, 10, 16),
        const Radius.circular(3),
      ),
      Paint()..color = tokens.amber,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(102, 104, 36, 10),
        const Radius.circular(5),
      ),
      Paint()..color = tokens.amberText,
    );
    _drawStar5(canvas, const Offset(120, 68), 8, _cardFill);

    // Milestone ribbon wave on right
    final ribbon = Path()
      ..moveTo(162, 66)
      ..quadraticBezierTo(176, 56, 188, 66)
      ..lineTo(188, 96)
      ..lineTo(175, 88)
      ..lineTo(162, 96)
      ..close();
    canvas.drawPath(ribbon, Paint()..color = tokens.teal);
    _drawSparkle(canvas, const Offset(175, 76), 5, _cardFill);
    _drawStar5(canvas, const Offset(120, 34), 6, tokens.amber);
  }

  void _paintPlacementOrbit(Canvas canvas) {
    const center = Offset(120, 78);
    _drawGroundShadow(canvas, const Offset(120, 129), 92);

    // Outer and inner compass orbit rings
    canvas.drawCircle(
      center,
      46,
      Paint()
        ..color = tokens.borderStrong.withValues(alpha: 0.65)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6,
    );
    canvas.drawCircle(
      center,
      28,
      Paint()
        ..color = tokens.violet.withValues(alpha: 0.28)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.4,
    );

    // 6-skill spokes and orbital nodes
    final nodeColors = [
      tokens.teal,
      tokens.violet,
      tokens.amber,
      tokens.coral,
      tokens.teal,
      tokens.violet,
    ];
    for (int i = 0; i < 6; i++) {
      final angle = (i * math.pi / 3) - math.pi / 2;
      final pt = Offset(
        center.dx + 46 * math.cos(angle),
        center.dy + 46 * math.sin(angle),
      );
      canvas.drawLine(
        center,
        pt,
        Paint()
          ..color = tokens.borderSubtle
          ..strokeWidth = 1.4,
      );
      canvas.drawCircle(pt, 7, Paint()..color = _cardFill);
      canvas.drawCircle(pt, 4.8, Paint()..color = nodeColors[i]);
    }

    // Central compass needle diamond
    final needleNorth = Path()
      ..moveTo(center.dx, center.dy - 20)
      ..lineTo(center.dx + 7, center.dy)
      ..lineTo(center.dx - 7, center.dy)
      ..close();
    canvas.drawPath(needleNorth, Paint()..color = tokens.teal);

    final needleSouth = Path()
      ..moveTo(center.dx, center.dy + 20)
      ..lineTo(center.dx + 7, center.dy)
      ..lineTo(center.dx - 7, center.dy)
      ..close();
    canvas.drawPath(needleSouth, Paint()..color = tokens.amber);

    canvas.drawCircle(center, 6.5, Paint()..color = tokens.heroSurface);
    canvas.drawCircle(center, 2.5, Paint()..color = const Color(0xFFF8FAFC));

    _drawSparkle(canvas, const Offset(54, 48), 5, tokens.amber);
    _drawSparkle(canvas, const Offset(186, 102), 4.5, tokens.teal);
  }

  void _paintEmptyOrbit(Canvas canvas) {
    _drawGroundShadow(canvas, const Offset(92, 127), 58);
    final isWinter = tokens.isChristmasWinter;

    // Calm observatory tripod legs
    final legPaint = Paint()
      ..color = isWinter ? tokens.midnightBlue : tokens.borderStrong
      ..strokeWidth = 3.2
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(const Offset(92, 88), const Offset(72, 124), legPaint);
    canvas.drawLine(const Offset(92, 88), const Offset(92, 125), legPaint);
    canvas.drawLine(const Offset(92, 88), const Offset(112, 124), legPaint);

    // Telescope barrel angled upward right
    canvas.save();
    canvas.translate(92, 82);
    canvas.rotate(-0.48);
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(-24, -9, 54, 18),
      8,
      fill: isWinter ? tokens.pineGreen : tokens.teal,
      border: _cardFill,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(24, -11, 10, 22),
        const Radius.circular(4),
      ),
      Paint()..color = isWinter ? tokens.midnightBlue : tokens.heroSurface,
    );
    if (isWinter) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(-8, -9, 7, 18),
          const Radius.circular(2),
        ),
        Paint()..color = tokens.warmGold,
      );
    }
    canvas.restore();

    // Dotted observatory gaze dots
    for (int i = 0; i < 3; i++) {
      canvas.drawCircle(
        Offset(132.0 + i * 11, 64.0 - i * 5),
        2.1,
        Paint()
          ..color = (isWinter ? tokens.warmGold : tokens.teal)
              .withValues(alpha: 0.72 - i * 0.14),
      );
    }

    // Floating friendly star & mini open book in sky
    _drawStar5(
      canvas,
      const Offset(174, 48),
      10,
      isWinter ? tokens.warmGold : tokens.amber,
    );
    _drawRoundedCard(
      canvas,
      const Rect.fromLTWH(150, 78, 42, 26),
      7,
      fill: _cardFill,
      border: (isWinter ? tokens.christmasRed : tokens.violet)
          .withValues(alpha: 0.45),
    );
    canvas.drawLine(
      const Offset(171, 82),
      const Offset(171, 100),
      Paint()
        ..color = (isWinter ? tokens.christmasRed : tokens.violet)
            .withValues(alpha: 0.55)
        ..strokeWidth = 1.5,
    );
    _drawBotanicalLeaf(
      canvas,
      const Offset(54, 123),
      18,
      -1.2,
      (isWinter ? tokens.pineGreen : tokens.teal).withValues(alpha: 0.34),
    );
  }

  @override
  bool shouldRepaint(covariant _LexiScenePainter oldDelegate) {
    return oldDelegate.scene != scene ||
        oldDelegate.tokens != tokens ||
        oldDelegate.tokens.seasonalMode != tokens.seasonalMode ||
        oldDelegate.colorSpec != colorSpec ||
        oldDelegate.isDark != isDark;
  }
}
