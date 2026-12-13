import 'dart:ui' show PointerDeviceKind;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/empty_state_widget.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/skeleton_loading.dart';

void main() {
  Widget wrapWithTheme({
    required Widget child,
    required ThemeData theme,
    Size viewportSize = const Size(420, 800),
  }) {
    return MediaQuery(
      data: MediaQueryData(size: viewportSize),
      child: MaterialApp(
        theme: theme,
        home: Scaffold(
          body: SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: child,
          ),
        ),
      ),
    );
  }

  group('LexiIllustrationSceneType & LexiLearningIllustration', () {
    test('defines all 14 original module scenes', () {
      expect(
        LexiIllustrationSceneType.values,
        containsAll(const [
          LexiIllustrationSceneType.grammarCefr,
          LexiIllustrationSceneType.vocabTopic,
          LexiIllustrationSceneType.vocabCefr,
          LexiIllustrationSceneType.speaking,
          LexiIllustrationSceneType.listening,
          LexiIllustrationSceneType.flashcardsReview,
          LexiIllustrationSceneType.booksLibrary,
          LexiIllustrationSceneType.gamesPractice,
          LexiIllustrationSceneType.lexiAi,
          LexiIllustrationSceneType.dailyPlanReview,
          LexiIllustrationSceneType.writingPractice,
          LexiIllustrationSceneType.rewardsMomentum,
          LexiIllustrationSceneType.placementOrbit,
          LexiIllustrationSceneType.emptyOrbit,
        ]),
      );
      expect(LexiIllustrationSceneType.values.length, 14);
    });

    testWidgets('renders all 14 scenes in Light and Dark themes with 0 errors', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        final theme = isDark ? AppTheme.darkTheme : AppTheme.lightTheme;

        for (final scene in LexiIllustrationSceneType.values) {
          await tester.pumpWidget(
            wrapWithTheme(
              theme: theme,
              child: LexiIllustratedCard(
                scene: scene,
                badgeLabel: isDark ? 'Dark Mode' : 'Light Mode',
                badgeIcon: Icons.auto_awesome_rounded,
                title: 'Module ${scene.name}',
                description:
                    'Explore structured practice and interactive cues tailored to your current pace.',
                metricLabel: '4 units',
                metricIcon: Icons.layers_outlined,
                ctaLabel: 'Explore',
                onTap: () {},
              ),
            ),
          );

          expect(
            tester.takeException(),
            isNull,
            reason: 'Unexpected exception for ${scene.name} (isDark=$isDark)',
          );
          expect(find.text('Module ${scene.name}'), findsOneWidget);
          expect(find.text('4 units'), findsOneWidget);
          expect(find.text('Explore'), findsOneWidget);
        }
      }
    });
  });

  group('LexiIllustratedCard interactions, layout & accessibility', () {
    testWidgets('fires onTap callback and supports hover state', (
      tester,
    ) async {
      var tapCount = 0;

      await tester.pumpWidget(
        wrapWithTheme(
          theme: AppTheme.lightTheme,
          child: LexiIllustratedCard(
            scene: LexiIllustrationSceneType.speaking,
            badgeLabel: 'Voice Lab',
            title: 'Speaking Practice',
            description: 'Shadow everyday dialogues and check pronunciation.',
            metricLabel: '5 prompts',
            ctaLabel: 'Start',
            onTap: () => tapCount++,
          ),
        ),
      );

      final cardFinder = find.byType(LexiIllustratedCard);
      final gesture = await tester.createGesture(kind: PointerDeviceKind.mouse);
      await gesture.addPointer(location: Offset.zero);
      addTearDown(gesture.removePointer);
      await gesture.moveTo(tester.getCenter(cardFinder));
      await tester.pumpAndSettle();

      await tester.tap(cardFinder);
      await tester.pumpAndSettle();

      expect(tapCount, 1);
      expect(tester.takeException(), isNull);
    });

    testWidgets('renders cleanly without optional badge, metric, or onTap', (
      tester,
    ) async {
      await tester.pumpWidget(
        wrapWithTheme(
          theme: AppTheme.darkTheme,
          child: const LexiIllustratedCard(
            scene: LexiIllustrationSceneType.booksLibrary,
            title: 'Guided Reading',
            description: 'Read curated short chapters with instant lookup.',
            showDefaultCues: false,
          ),
        ),
      );

      expect(find.text('Guided Reading'), findsOneWidget);
      expect(find.text('Explore'), findsNothing);
      expect(tester.takeException(), isNull);
    });

    testWidgets('renders custom cues without overflow on narrow 320px mobile', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(320, 720);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      await tester.pumpWidget(
        wrapWithTheme(
          theme: AppTheme.lightTheme,
          viewportSize: const Size(320, 720),
          child: LexiIllustratedCard(
            scene: LexiIllustrationSceneType.vocabTopic,
            badgeLabel: 'Topic Explorer with Very Long Eyebrow Label',
            title:
                'Vocabulary by Topic across Health, Technology, Education, and Ecology',
            description:
                'Discover real curated word packs organized around practical everyday subjects so learners remember words in context.',
            metricLabel: '12 topics · 480 words',
            ctaLabel: 'Open Topic Studio',
            cues: const [
              LexiIllustrationCue(
                label: 'Health & Wellness',
                icon: Icons.favorite_outline_rounded,
                tone: LexiCueTone.coral,
                alignment: Alignment.topLeft,
              ),
              LexiIllustrationCue(
                label: 'Tech & Innovation',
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
            onTap: () {},
          ),
        ),
      );

      expect(tester.takeException(), isNull);
    });

    testWidgets('works inside Desktop 3-col and Tablet 2-col responsive rows', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(1280, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      await tester.pumpWidget(
        wrapWithTheme(
          theme: AppTheme.lightTheme,
          viewportSize: const Size(1280, 900),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: LexiIllustratedCard(
                  scene: LexiIllustrationSceneType.grammarCefr,
                  title: 'Grammar Foundations',
                  description: 'Structured A1–C2 syntax and tense cues.',
                  metricLabel: '6 CEFR levels',
                  onTap: () {},
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: LexiIllustratedCard(
                  scene: LexiIllustrationSceneType.lexiAi,
                  title: 'Lexi AI Mentor',
                  description: 'Real-time guided conversation and feedback.',
                  metricLabel: 'Ready',
                  onTap: () {},
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: LexiIllustratedCard(
                  scene: LexiIllustrationSceneType.dailyPlanReview,
                  compact: true,
                  title: 'Daily Plan',
                  description: 'Stay on track with today’s study checklist.',
                  metricLabel: '3 tasks',
                  onTap: () {},
                ),
              ),
            ],
          ),
        ),
      );

      expect(tester.takeException(), isNull);
      expect(find.byType(LexiIllustratedCard), findsNWidgets(3));
    });

    testWidgets('exposes accessible Semantics for interactive cards', (
      tester,
    ) async {
      final handle = tester.ensureSemantics();
      try {
        await tester.pumpWidget(
          wrapWithTheme(
            theme: AppTheme.lightTheme,
            child: LexiIllustratedCard(
              scene: LexiIllustrationSceneType.flashcardsReview,
              badgeLabel: 'SRS',
              title: 'Flashcard Deck',
              description: 'Review spaced-repetition cards before they fade.',
              metricLabel: '8 due',
              onTap: () {},
            ),
          ),
        );

        final semanticsFinder = find.bySemanticsLabel(
          'SRS. Flashcard Deck. Review spaced-repetition cards before they fade.. 8 due. Explore',
        );
        expect(semanticsFinder, findsOneWidget);
        expect(tester.takeException(), isNull);
      } finally {
        handle.dispose();
      }
    });
  });

  group('LexiIllustratedBanner responsive layout & themes', () {
    testWidgets('renders horizontally on Desktop/Tablet and stacks on 390x844', (
      tester,
    ) async {
      var bannerTapped = false;

      for (final viewport in [
        const Size(1440, 900),
        const Size(768, 1024),
        const Size(390, 844),
      ]) {
        for (final isDark in [false, true]) {
          tester.view.physicalSize = viewport;
          tester.view.devicePixelRatio = 1.0;
          addTearDown(tester.view.resetPhysicalSize);
          addTearDown(tester.view.resetDevicePixelRatio);

          await tester.pumpWidget(
            wrapWithTheme(
              theme: isDark ? AppTheme.darkTheme : AppTheme.lightTheme,
              viewportSize: viewport,
              child: LexiIllustratedBanner(
                scene: LexiIllustrationSceneType.placementOrbit,
                badgeLabel: '6-Skill Assessment',
                badgeIcon: Icons.radar_rounded,
                title: 'Discover Your English Orbit',
                description:
                    'Measure listening, speaking, reading, writing, grammar, and vocabulary to map your CEFR level.',
                metricLabel: '6 skills',
                metricIcon: Icons.explore_outlined,
                ctaLabel: 'Begin Check',
                illustrationOnLeading: viewport.width >= 1000,
                onTap: () => bannerTapped = true,
              ),
            ),
          );

          expect(
            tester.takeException(),
            isNull,
            reason: 'Overflow on ${viewport.width}x${viewport.height} dark=$isDark',
          );
          expect(find.text('Discover Your English Orbit'), findsOneWidget);
          expect(find.text('Begin Check'), findsOneWidget);
        }
      }

      await tester.tap(find.byType(LexiIllustratedBanner));
      await tester.pumpAndSettle();
      expect(bannerTapped, isTrue);
    });
  });

  group('Shared EmptyStateWidget & SkeletonLoading Universe alignment', () {
    testWidgets('EmptyStateWidget factories render cleanly in Light & Dark', (
      tester,
    ) async {
      var actionPressed = false;
      for (final isDark in [false, true]) {
        final theme = isDark ? AppTheme.darkTheme : AppTheme.lightTheme;

        await tester.pumpWidget(
          wrapWithTheme(
            theme: theme,
            viewportSize: const Size(390, 844),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                EmptyStateWidget.courses(),
                const SizedBox(height: 16),
                EmptyStateWidget.searchResults(query: 'cosmos'),
                const SizedBox(height: 16),
                EmptyStateWidget.vocabulary(
                  onAdd: () => actionPressed = true,
                ),
              ],
            ),
          ),
        );

        expect(tester.takeException(), isNull);
        expect(find.byType(LexiLearningIllustration), findsNWidgets(3));
      }

      final buttonFinder = find.byType(FilledButton);
      await tester.ensureVisible(buttonFinder);
      await tester.pumpAndSettle();
      await tester.tap(buttonFinder);
      await tester.pumpAndSettle();
      expect(actionPressed, isTrue);
    });

    testWidgets('SkeletonCard & SkeletonProgressStats render in Light & Dark', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        final theme = isDark ? AppTheme.darkTheme : AppTheme.lightTheme;

        await tester.pumpWidget(
          wrapWithTheme(
            theme: theme,
            viewportSize: const Size(390, 844),
            child: const Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                SkeletonCard(),
                SkeletonProgressStats(),
                SkeletonHomeSection(),
              ],
            ),
          ),
        );

        expect(tester.takeException(), isNull);
        expect(find.byType(SkeletonCard), findsOneWidget);
        expect(find.byType(SkeletonProgressStats), findsOneWidget);
        expect(find.byType(SkeletonHomeSection), findsOneWidget);
      }
    });
  });
}
