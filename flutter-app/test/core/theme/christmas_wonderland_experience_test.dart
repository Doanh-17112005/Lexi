import 'package:dartz/dartz.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/services/notification_service.dart';
import 'package:lexilingo_app/core/services/theme_preference_store.dart';
import 'package:lexilingo_app/core/theme/app_tactile_theme.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/utils/constants.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/user/domain/entities/settings.dart';
import 'package:lexilingo_app/features/user/domain/repositories/settings_repository.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _FakeNotificationService extends NotificationService {
  @override
  Future<void> ensureInitialized() async {}

  @override
  Future<bool> requestPermissions() async => false;

  @override
  Future<void> cancelDailyReminder() async {}
}

class _FakeSettingsRepository implements SettingsRepository {
  @override
  Future<Either<Failure, Settings>> getSettings(String userId) async {
    return Right(Settings(id: 1, userId: userId));
  }

  @override
  Future<Either<Failure, void>> updateSettings(Settings settings) async {
    return const Right(null);
  }

  @override
  Future<Either<Failure, void>> createSettings(Settings settings) async {
    return const Right(null);
  }

  @override
  Future<Either<Failure, void>> updateDailyGoalXP(String userId, int xp) async {
    return const Right(null);
  }

  @override
  Future<Either<Failure, void>> updateNotificationTime(
    String userId,
    String time,
  ) async {
    return const Right(null);
  }
}

Future<SettingsProvider> _createSettingsProvider({
  Map<String, Object> initialPreferences = const {},
}) async {
  SharedPreferences.setMockInitialValues(initialPreferences);
  final prefs = await SharedPreferences.getInstance();
  return SettingsProvider(
    repository: _FakeSettingsRepository(),
    notificationService: _FakeNotificationService(),
    themePreferenceStore: ThemePreferenceStore(prefs),
    apiClient: ApiClient(enableLogging: false),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('ChristmasWonderlandShell & transparent theme architecture', () {
    testWidgets(
      'mounts Wonderland stack only when Christmas Winter mode is active',
      (tester) async {
        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.lightTheme,
            home: const ChristmasWonderlandShell(
              enabled: false,
              child: Scaffold(body: Text('Universe Body')),
            ),
          ),
        );

        expect(
          find.byKey(const Key('christmas-wonderland-shell-wonderland')),
          findsNothing,
        );
        expect(find.byType(ChristmasAmbientOverlay), findsNothing);
        expect(find.text('Universe Body'), findsOneWidget);

        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasLightTheme,
            home: const ChristmasWonderlandShell(
              enabled: true,
              child: Scaffold(
                backgroundColor: Colors.transparent,
                body: Text('Wonderland Light Body'),
              ),
            ),
          ),
        );

        expect(
          find.byKey(const Key('christmas-wonderland-shell-wonderland')),
          findsOneWidget,
        );
        expect(find.byType(ChristmasAmbientOverlay), findsOneWidget);
        expect(find.text('Wonderland Light Body'), findsOneWidget);

        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasDarkTheme,
            home: const ChristmasWonderlandShell(
              enabled: true,
              child: Scaffold(
                backgroundColor: Colors.transparent,
                body: Text('Wonderland Dark Body'),
              ),
            ),
          ),
        );

        expect(
          find.byKey(const Key('christmas-wonderland-shell-wonderland')),
          findsOneWidget,
        );
        expect(find.text('Wonderland Dark Body'), findsOneWidget);
      },
    );

    test(
      'AppTactileTheme handles transparent Christmas scaffold backgrounds safely',
      () {
        expect(
          AppTheme.christmasLightTheme.scaffoldBackgroundColor,
          Colors.transparent,
        );
        expect(
          AppTheme.christmasDarkTheme.scaffoldBackgroundColor,
          Colors.transparent,
        );

        for (final theme in [
          AppTheme.lightTheme,
          AppTheme.darkTheme,
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          final tactile = AppTactileTheme.from(theme);
          expect(tactile.pageBackground.a, 1.0);
          final fill = theme.brightness == Brightness.dark
              ? UniverseTokens.christmasDark.surface
              : UniverseTokens.christmasLight.surface;
          final deco = tactile.decoration(
            variant: TactileSurfaceVariant.elevated,
            fill: fill,
            diagnosticId: 'wonderland-card-check',
          );
          final borderColor = (deco.border! as Border).top.color;
          expect(
            AppTactileTheme.contrastRatio(borderColor, fill),
            greaterThanOrEqualTo(3.0),
          );
        }
      },
    );
  });

  group('Seasonal effects preferences & audio guardrails', () {
    test('ThemePreferenceStore & SettingsProvider persist seasonal toggles cleanly', () async {
      final provider = await _createSettingsProvider();
      expect(provider.snowEffectsEnabled, isTrue);
      expect(provider.seasonalAnimationsEnabled, isTrue);
      // Music MUST default to OFF.
      expect(provider.seasonalMusicEnabled, isFalse);

      await provider.setSnowEffectsEnabled(false);
      await provider.setSeasonalAnimationsEnabled(false);
      await provider.setSeasonalMusicEnabled(true);

      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getBool(AppConstants.seasonalSnowEnabledKey), isFalse);
      expect(
        prefs.getBool(AppConstants.seasonalAnimationsEnabledKey),
        isFalse,
      );
      expect(prefs.getBool(AppConstants.seasonalMusicEnabledKey), isTrue);

      final reloaded = await _createSettingsProvider(
        initialPreferences: {
          AppConstants.seasonalSnowEnabledKey: false,
          AppConstants.seasonalAnimationsEnabledKey: false,
          AppConstants.seasonalMusicEnabledKey: true,
        },
      );
      expect(reloaded.snowEffectsEnabled, isFalse);
      expect(reloaded.seasonalAnimationsEnabled, isFalse);
      expect(reloaded.seasonalMusicEnabled, isTrue);
    });
  });

  group('ChristmasAmbientOverlay reduced motion & lifecycle', () {
    testWidgets('stops animation on disableAnimations, toggle OFF, and pause', (
      tester,
    ) async {
      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.christmasLightTheme,
          home: const MediaQuery(
            data: MediaQueryData(disableAnimations: false),
            child: ChristmasAmbientOverlay(
              enabled: true,
              snowEnabled: true,
              animationsEnabled: true,
              child: SizedBox(width: 300, height: 300),
            ),
          ),
        ),
      );

      final activeState = tester.state<ChristmasAmbientOverlayState>(
        find.byType(ChristmasAmbientOverlay),
      );
      expect(activeState.isAnimating, isTrue);

      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.paused);
      await tester.pump();
      expect(activeState.isAnimating, isFalse);

      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
      await tester.pump();
      expect(activeState.isAnimating, isTrue);

      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.christmasDarkTheme,
          home: const MediaQuery(
            data: MediaQueryData(disableAnimations: true),
            child: ChristmasAmbientOverlay(
              enabled: true,
              snowEnabled: true,
              animationsEnabled: true,
              child: SizedBox(width: 300, height: 300),
            ),
          ),
        ),
      );
      expect(activeState.isAnimating, isFalse);
    });
  });

  group('Christmas roadmap regions, garland, gift reveal & zero-substitution mascot', () {
    test('defines all 8 Christmas Winter world regions cleanly', () {
      expect(ChristmasRoadmapCatalog.regions.length, 8);
      final names = ChristmasRoadmapCatalog.regions.map((r) => r.nameEn).toList();
      expect(
        names,
        containsAll([
          'Snowflake Village',
          'Candy Cane Forest',
          'Gingerbread Town',
          'Frozen Lake',
          'Christmas Market',
          'Aurora Mountain',
          "Santa's Workshop",
          'Winter Castle',
        ]),
      );
    });

    testWidgets(
      'ChristmasGarlandTrim, ChristmasGiftReveal, and OtterMascotWidget build cleanly',
      (tester) async {
        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasDarkTheme,
            home: const MediaQuery(
              data: MediaQueryData(disableAnimations: true),
              child: Scaffold(
                backgroundColor: Colors.transparent,
                body: Column(
                  children: [
                    ChristmasGarlandTrim(animationsEnabled: false),
                    ChristmasGiftReveal(
                      revealed: true,
                      animationsEnabled: false,
                      badgeText: '+25 XP',
                    ),
                    OtterMascotWidget(
                      expression: OtterExpression.celebrating,
                      santaCostume: true,
                    ),
                  ],
                ),
              ),
            ),
          ),
        );
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(find.text('+25 XP'), findsOneWidget);
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );
      },
    );

    test('ChristmasWonderlandArtwork resolves desktop and portrait variants', () {
      expect(
        ChristmasWonderlandArtwork.assetFor(
          variant: ChristmasSceneVariant.wonderland,
          isDark: false,
          isCompactPortrait: false,
        ),
        'assets/christmas/background_light.webp',
      );
      expect(
        ChristmasWonderlandArtwork.assetFor(
          variant: ChristmasSceneVariant.wonderland,
          isDark: true,
          isCompactPortrait: false,
        ),
        'assets/christmas/background_dark.webp',
      );
      expect(
        ChristmasWonderlandArtwork.assetFor(
          variant: ChristmasSceneVariant.wonderland,
          isDark: false,
          isCompactPortrait: true,
        ),
        'assets/christmas/background_mobile_light.webp',
      );
      expect(
        ChristmasWonderlandArtwork.assetFor(
          variant: ChristmasSceneVariant.wonderland,
          isDark: true,
          isCompactPortrait: true,
        ),
        'assets/christmas/background_mobile_dark.webp',
      );
      expect(
        ChristmasWonderlandArtwork.headerGarlandAsset,
        'assets/christmas/header_garland.webp',
      );
      expect(
        ChristmasWonderlandArtwork.christmasTreeAsset,
        'assets/christmas/christmas_tree.webp',
      );
      expect(
        ChristmasWonderlandArtwork.giftBoxesAsset,
        'assets/christmas/gift_boxes.webp',
      );
      expect(
        ChristmasWonderlandArtwork.snowForegroundAsset,
        'assets/christmas/snow_foreground.webp',
      );
      expect(
        ChristmasWonderlandArtwork.fairyLightsAsset,
        'assets/christmas/fairy_lights.webp',
      );
    });
  });
}
