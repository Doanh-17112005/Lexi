import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/empty_state_widget.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/otter_mascot_widget.dart';
import 'package:lexilingo_app/core/widgets/universe/lexi_companion_preview_card.dart';
import 'package:lexilingo_app/features/auth/presentation/widgets/auth_gradient_background.dart';

/// Valid 1x1 transparent RGBA PNG for in-memory asset bundle testing.
final Uint8List _kValid1x1Png = Uint8List.fromList(<int>[
  0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
  0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
  0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
  0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4,
  0x89, 0x00, 0x00, 0x00, 0x0A, 0x49, 0x44, 0x41,
  0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00,
  0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00,
  0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE,
  0x42, 0x60, 0x82,
]);

class _FakeMascotAssetBundle extends CachingAssetBundle {
  _FakeMascotAssetBundle(
    this.assets, {
    List<String>? manifestKeys,
    this.omitManifest = false,
  }) : _manifestData = const StandardMessageCodec().encodeMessage(<Object?, Object?>{
         for (final key in manifestKeys ?? assets.keys)
           key: <Map<String, Object?>>[
             <String, Object?>{'asset': key},
           ],
       })!;

  final Map<String, Uint8List> assets;
  final ByteData _manifestData;
  final bool omitManifest;
  final List<String> requestedKeys = <String>[];

  @override
  Future<ByteData> load(String key) async {
    requestedKeys.add(key);
    if (key == 'AssetManifest.bin') {
      if (omitManifest) {
        throw FlutterError('Unable to load asset: "$key".');
      }
      return _manifestData;
    }
    final bytes = assets[key];
    if (bytes == null) {
      throw FlutterError('Unable to load asset: "$key".');
    }
    return ByteData.sublistView(bytes);
  }
}

void main() {
  Widget wrapApp({
    required ThemeData theme,
    required Widget child,
    bool disableAnimations = false,
    Size viewportSize = const Size(420, 844),
  }) {
    return MediaQuery(
      data: MediaQueryData(
        size: viewportSize,
        disableAnimations: disableAnimations,
      ),
      child: MaterialApp(
        theme: theme,
        themeAnimationDuration: Duration.zero,
        home: Scaffold(body: child),
      ),
    );
  }

  group('OtterMascotWidget fallback chain & reduced motion', () {
    testWidgets(
      'uses specific variant when bundled, otherwise falls back to lexi_otter_approved.png',
      (tester) async {
        final variantBundle = _FakeMascotAssetBundle({
          'assets/mascot/lexi_otter_santa_happy.png': _kValid1x1Png,
          OtterMascotWidget.approvedMasterAssetPath: _kValid1x1Png,
        });

        await tester.pumpWidget(
          wrapApp(
            theme: ThemeData(
              brightness: Brightness.light,
              extensions: const [UniverseTokens.christmasLight],
            ),
            child: OtterMascotWidget(
              expression: OtterExpression.happy,
              santaCostume: true,
              bundle: variantBundle,
            ),
          ),
        );
        await tester.pumpAndSettle();
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 50)),
        );
        await tester.pumpAndSettle();

        final variantImage = tester.widget<Image>(find.byType(Image));
        expect(
          (variantImage.image as AssetImage).assetName,
          'assets/mascot/lexi_otter_santa_happy.png',
        );
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsNothing,
        );

        final approvedOnlyBundle = _FakeMascotAssetBundle({
          OtterMascotWidget.approvedMasterAssetPath: _kValid1x1Png,
        });

        await tester.pumpWidget(
          wrapApp(
            theme: ThemeData(
              brightness: Brightness.dark,
              extensions: const [UniverseTokens.christmasDark],
            ),
            child: OtterMascotWidget(
              expression: OtterExpression.celebrating,
              santaCostume: true,
              bundle: approvedOnlyBundle,
            ),
          ),
        );
        await tester.pumpAndSettle();
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 50)),
        );
        await tester.pumpAndSettle();

        final approvedImage = tester.widget<Image>(find.byType(Image));
        expect(
          (approvedImage.image as AssetImage).assetName,
          OtterMascotWidget.approvedMasterAssetPath,
        );
        expect(
          approvedOnlyBundle.requestedKeys,
          isNot(contains('assets/mascot/lexi_otter_santa_celebrating.png')),
        );
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsNothing,
        );
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'falls back to _LexiBookEmblemPlaceholder without loading missing assets when manifest lacks mascot PNGs',
      (tester) async {
        final emptyBundle = _FakeMascotAssetBundle(const {});

        await tester.pumpWidget(
          wrapApp(
            theme: AppTheme.christmasLightTheme,
            disableAnimations: true,
            child: OtterMascotWidget(
              expression: OtterExpression.encouraging,
              santaCostume: true,
              bundle: emptyBundle,
            ),
          ),
        );
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(find.byType(AnimatedSwitcher), findsNothing);
        expect(find.byType(Image), findsNothing);
        expect(
          emptyBundle.requestedKeys.where((k) => k.startsWith('assets/mascot/')),
          isEmpty,
        );
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );

        // Missing manifest must also fall back safely without loading mascot paths.
        final noManifestBundle = _FakeMascotAssetBundle(
          const {},
          omitManifest: true,
        );
        await tester.pumpWidget(
          wrapApp(
            theme: AppTheme.christmasLightTheme,
            disableAnimations: true,
            child: OtterMascotWidget(
              expression: OtterExpression.happy,
              bundle: noManifestBundle,
            ),
          ),
        );
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(
          noManifestBundle.requestedKeys.where(
            (k) => k.startsWith('assets/mascot/'),
          ),
          isEmpty,
        );
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );

        // Corrupt bytes declared in manifest must fall back cleanly via errorBuilder.
        final corruptBundle = _FakeMascotAssetBundle({
          OtterMascotWidget.approvedMasterAssetPath: Uint8List.fromList([
            1,
            2,
            3,
            4,
          ]),
        });

        await tester.pumpWidget(
          wrapApp(
            theme: AppTheme.christmasDarkTheme,
            disableAnimations: true,
            child: OtterMascotWidget(
              expression: OtterExpression.happy,
              bundle: corruptBundle,
            ),
          ),
        );
        await tester.pump();
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );
      },
    );
  });

  group('Winter LexiLearningIllustration', () {
    test('LexiSceneColorSpec.resolve preserves Universe and adapts to Christmas Winter', () {
      final universeLexi = LexiSceneColorSpec.resolve(
        UniverseTokens.light,
        LexiIllustrationSceneType.lexiAi,
      );
      expect(universeLexi.accent, UniverseTokens.light.violet);

      final winterLightLexi = LexiSceneColorSpec.resolve(
        UniverseTokens.christmasLight,
        LexiIllustrationSceneType.lexiAi,
      );
      expect(winterLightLexi.accent, UniverseTokens.christmasLight.pineGreen);
      expect(
        winterLightLexi.secondary,
        UniverseTokens.christmasLight.christmasRed,
      );

      final winterDarkOrbit = LexiSceneColorSpec.resolve(
        UniverseTokens.christmasDark,
        LexiIllustrationSceneType.emptyOrbit,
      );
      expect(winterDarkOrbit.accent, UniverseTokens.christmasDark.teal);
      expect(winterDarkOrbit.secondary, UniverseTokens.christmasDark.warmGold);
    });

    testWidgets(
      'renders all 14 scenes in Christmas Light and Christmas Dark with 0 errors',
      (tester) async {
        for (final theme in [
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          for (final scene in LexiIllustrationSceneType.values) {
            await tester.pumpWidget(
              wrapApp(
                theme: theme,
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: LexiLearningIllustration(
                    scene: scene,
                    height: 150,
                  ),
                ),
              ),
            );

            expect(
              tester.takeException(),
              isNull,
              reason: 'Scene ${scene.name} failed in ${theme.brightness}',
            );
          }
        }
      },
    );
  });

  group('LexiCompanionPreviewCard Universe vs Christmas Winter', () {
    testWidgets(
      'renders starlight companion in Universe and OtterMascotWidget + stats in Christmas Light & Dark',
      (tester) async {
        // Default Universe Light
        await tester.pumpWidget(
          wrapApp(
            theme: AppTheme.lightTheme,
            child: LexiCompanionPreviewCard(
              level: 6,
              cefrLevel: 'B1',
              streakDays: 5,
              totalXP: 420,
              stageTitle: 'Orbit Explorer',
              statusLine: '420 XP earned · 5-day streak',
              ctaLabel: 'Ask Lexi',
              onChatTap: () {},
            ),
          ),
        );
        await tester.pump();
        expect(find.byType(OtterMascotWidget), findsNothing);
        expect(find.text('Ask Lexi'), findsOneWidget);
        expect(tester.takeException(), isNull);

        // Christmas Winter Light & Dark
        for (final theme in [
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          var tapped = false;
          await tester.pumpWidget(
            wrapApp(
              theme: theme,
              viewportSize: const Size(390, 844),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: LexiCompanionPreviewCard(
                  level: 6,
                  cefrLevel: 'B1',
                  streakDays: 5,
                  totalXP: 420,
                  stageTitle: 'Orbit Explorer',
                  statusLine: '420 XP earned · 5-day streak',
                  ctaLabel: 'Chat with Lexi',
                  onChatTap: () => tapped = true,
                ),
              ),
            ),
          );
          await tester.pump();

          expect(tester.takeException(), isNull);
          expect(find.byType(OtterMascotWidget), findsOneWidget);
          expect(
            find.byKey(const Key('lexi-book-emblem-placeholder')),
            findsOneWidget,
          );
          expect(find.text('Lv.6 · B1'), findsOneWidget);
          expect(find.text('5d'), findsOneWidget);
          expect(find.text('420 XP'), findsOneWidget);
          expect(find.text('Chat with Lexi'), findsOneWidget);

          await tester.tap(find.text('Chat with Lexi'));
          await tester.pump();
          expect(tapped, isTrue);
        }
      },
    );
  });

  group('EmptyStateWidget Christmas Winter alignment', () {
    testWidgets(
      'renders winter illustration, OtterMascotWidget badge, and CTA in Christmas Light & Dark',
      (tester) async {
        for (final theme in [
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          var actionCount = 0;
          await tester.pumpWidget(
            wrapApp(
              theme: theme,
              viewportSize: const Size(390, 844),
              child: SingleChildScrollView(
                child: Column(
                  children: [
                    EmptyStateWidget(
                      icon: Icons.auto_awesome_rounded,
                      title: 'No winter lessons yet',
                      description: 'Warm up with a seasonal deck.',
                      actionLabel: 'Browse Courses',
                      onAction: () => actionCount++,
                    ),
                    const SizedBox(height: 12),
                    EmptyStateWidget(
                      icon: Icons.wifi_off_outlined,
                      title: 'Offline mode',
                      description: 'Reconnect to sync progress.',
                      actionLabel: 'Retry',
                      iconColor: Colors.red,
                      onAction: () => actionCount++,
                    ),
                  ],
                ),
              ),
            ),
          );
          await tester.pump();

          expect(tester.takeException(), isNull);
          expect(find.byType(LexiLearningIllustration), findsNWidgets(2));
          expect(find.byType(OtterMascotWidget), findsNWidgets(2));

          await tester.tap(find.text('Browse Courses'));
          await tester.pump();
          expect(actionCount, 1);
        }
      },
    );
  });

  group('AuthGradientBackground procedural Universe & Winter backdrop', () {
    testWidgets(
      'renders without missing asset errors in Universe and Christmas Winter and supports reduced motion',
      (tester) async {
        for (final theme in [
          AppTheme.lightTheme,
          AppTheme.darkTheme,
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          var buttonPressed = false;
          await tester.pumpWidget(
            wrapApp(
              theme: theme,
              disableAnimations: true,
              child: AuthGradientBackground(
                child: Center(
                  child: GlassmorphicAuthCard(
                    child: ElevatedButton(
                      onPressed: () => buttonPressed = true,
                      child: const Text('Sign In'),
                    ),
                  ),
                ),
              ),
            ),
          );
          await tester.pump();

          expect(tester.takeException(), isNull);
          expect(find.byType(Image), findsNothing);
          await tester.tap(find.text('Sign In'));
          await tester.pump();
          expect(buttonPressed, isTrue);
        }
      },
    );
  });
}
