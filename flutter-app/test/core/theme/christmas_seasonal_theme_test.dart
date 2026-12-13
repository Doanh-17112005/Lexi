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
import 'package:provider/provider.dart';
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
  final preferences = await SharedPreferences.getInstance();
  return SettingsProvider(
    repository: _FakeSettingsRepository(),
    notificationService: _FakeNotificationService(),
    themePreferenceStore: ThemePreferenceStore(preferences),
    apiClient: ApiClient(enableLogging: false),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('UniverseTokens & Christmas Winter contrast', () {
    testWidgets('preserves default Universe Light and Dark themes untouched', (
      tester,
    ) async {
      expect(
        AppTheme.lightTheme.extension<UniverseTokens>(),
        equals(UniverseTokens.light),
      );
      expect(
        AppTheme.darkTheme.extension<UniverseTokens>(),
        equals(UniverseTokens.dark),
      );
      expect(
        AppTheme.lightThemeFor(
          SeasonalThemeMode.universe,
        ).extension<UniverseTokens>(),
        equals(UniverseTokens.light),
      );
      expect(
        AppTheme.darkThemeFor(
          SeasonalThemeMode.universe,
        ).extension<UniverseTokens>(),
        equals(UniverseTokens.dark),
      );
    });

    testWidgets(
      'registers Christmas Light & Dark tokens with winter brand palette',
      (tester) async {
        final lightTokens = AppTheme.christmasLightTheme
            .extension<UniverseTokens>()!;
        final darkTokens = AppTheme.christmasDarkTheme
            .extension<UniverseTokens>()!;

        expect(lightTokens.seasonalMode, SeasonalThemeMode.christmasWinter);
        expect(darkTokens.seasonalMode, SeasonalThemeMode.christmasWinter);

        expect(lightTokens.midnightBlue, const Color(0xFF112D4E));
        expect(lightTokens.pineGreen, const Color(0xFF176B5B));
        expect(lightTokens.christmasRed, const Color(0xFFC83F47));
        expect(lightTokens.warmGold, const Color(0xFFF2C66D));
        expect(lightTokens.snowWhite, const Color(0xFFF5F9FC));

        expect(lightTokens.canvas, const Color(0xFFF5F9FC));
        expect(lightTokens.heroSurface, const Color(0xFF112D4E));
        expect(darkTokens.surface, const Color(0xFF112D4E));
        expect(darkTokens.textPrimary, const Color(0xFFF5F9FC));
      },
    );

    testWidgets(
      'satisfies WCAG AA (>= 4.5:1) contrast in Christmas Light & Dark',
      (tester) async {
      void expectAa(Color fg, Color bg, String label) {
        final ratio = AppTactileTheme.contrastRatio(fg, bg);
        expect(
          ratio,
          greaterThanOrEqualTo(4.5),
          reason: '$label contrast ratio ${ratio.toStringAsFixed(2)}:1 < 4.5:1',
        );
      }

      const l = UniverseTokens.christmasLight;
      expectAa(l.textPrimary, l.canvas, 'Light textPrimary on canvas');
      expectAa(l.textPrimary, l.surface, 'Light textPrimary on surface');
      expectAa(l.textSecondary, l.canvas, 'Light textSecondary on canvas');
      expectAa(l.textSecondary, l.surfaceAlt, 'Light textSecondary on surfaceAlt');
      expectAa(l.textMuted, l.canvas, 'Light textMuted on canvas');
      expectAa(l.heroTextPrimary, l.heroSurface, 'Light heroTextPrimary');
      expectAa(l.heroTextSecondary, l.heroSurface, 'Light heroTextSecondary');
      expectAa(l.warmGold, l.heroSurface, 'Light warmGold on heroSurface');
      expectAa(l.onTeal, l.teal, 'Light onTeal on teal');
      expectAa(l.teal, l.surface, 'Light teal on surface');
      expectAa(l.tealText, l.tealContainer, 'Light tealText on tealContainer');
      expectAa(l.coral, l.surface, 'Light coral on surface');
      expectAa(l.coralText, l.coralContainer, 'Light coralText on container');
      expectAa(l.amberText, l.amberContainer, 'Light amberText on container');
      expectAa(l.violetText, l.violetContainer, 'Light violetText on container');

      const d = UniverseTokens.christmasDark;
      expectAa(d.textPrimary, d.canvas, 'Dark textPrimary on canvas');
      expectAa(d.textPrimary, d.surface, 'Dark textPrimary on surface');
      expectAa(d.textSecondary, d.surface, 'Dark textSecondary on surface');
      expectAa(d.textSecondary, d.surfaceAlt, 'Dark textSecondary on surfaceAlt');
      expectAa(d.textMuted, d.surface, 'Dark textMuted on surface');
      expectAa(d.heroTextPrimary, d.heroSurface, 'Dark heroTextPrimary');
      expectAa(d.heroTextSecondary, d.heroSurface, 'Dark heroTextSecondary');
      expectAa(d.onTeal, d.teal, 'Dark onTeal on teal');
      expectAa(d.teal, d.surface, 'Dark teal on surface');
      expectAa(d.tealText, d.tealContainer, 'Dark tealText on tealContainer');
      expectAa(d.coral, d.surface, 'Dark coral on surface');
      expectAa(d.coralText, d.coralContainer, 'Dark coralText on container');
      expectAa(d.amber, d.surface, 'Dark amber/warmGold on surface');
      expectAa(d.amberText, d.amberContainer, 'Dark amberText on container');
      expectAa(d.violetText, d.violetContainer, 'Dark violetText on container');

      // Tactile surface border and button style generation must pass cleanly
      // across all 4 themes (Universe Light/Dark + Christmas Light/Dark).
      final lightTactile = AppTactileTheme.from(AppTheme.christmasLightTheme);
      final darkTactile = AppTactileTheme.from(AppTheme.christmasDarkTheme);
      expect(
        () => lightTactile.decoration(
          variant: TactileSurfaceVariant.elevated,
          fill: l.surface,
          diagnosticId: 'christmas-light-card',
        ),
        returnsNormally,
      );
      expect(
        () => darkTactile.decoration(
          variant: TactileSurfaceVariant.elevated,
          fill: d.surface,
          diagnosticId: 'christmas-dark-card',
        ),
        returnsNormally,
      );

      for (final appTheme in [
        AppTheme.lightTheme,
        AppTheme.darkTheme,
        AppTheme.christmasLightTheme,
        AppTheme.christmasDarkTheme,
      ]) {
        final tactile = AppTactileTheme.from(appTheme);
        expect(
          () => tactile.filledButtonStyle().side!.resolve(const {}),
          returnsNormally,
        );
        expect(
          () => tactile.outlinedButtonStyle().side!.resolve(const {}),
          returnsNormally,
        );
        expect(
          () => tactile.textButtonStyle().side!.resolve(
            const {WidgetState.focused},
          ),
          returnsNormally,
        );
      }
    });

    testWidgets(
      'LearnerTheme with ElevatedButton, FilledButton, and OutlinedButton builds across all 4 themes',
      (tester) async {
        for (final appTheme in [
          AppTheme.lightTheme,
          AppTheme.darkTheme,
          AppTheme.christmasLightTheme,
          AppTheme.christmasDarkTheme,
        ]) {
          await tester.pumpWidget(
            MaterialApp(
              theme: appTheme,
              home: LearnerTheme(
                child: Scaffold(
                  body: Column(
                    children: [
                      ElevatedButton(
                        onPressed: () {},
                        child: const Text('Start'),
                      ),
                      FilledButton(
                        onPressed: () {},
                        child: const Text('Continue'),
                      ),
                      OutlinedButton(
                        onPressed: () {},
                        child: const Text('Explore'),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          );

          expect(tester.takeException(), isNull);
          expect(find.text('Start'), findsOneWidget);
          expect(find.text('Continue'), findsOneWidget);
          expect(find.text('Explore'), findsOneWidget);
        }
      },
    );
  });

  group('SeasonalThemeMode persistence & SettingsProvider', () {
    test(
      'ThemePreferenceStore defaults to universe and persists seasonal mode separately',
      () async {
        SharedPreferences.setMockInitialValues({
          AppConstants.themeModeKey: 'dark',
        });
        final prefs = await SharedPreferences.getInstance();
        final store = ThemePreferenceStore(prefs);

        expect(store.hasSeasonalPreference, isFalse);
        expect(store.readSeasonalTheme(), SeasonalThemeMode.universe);

        await store.writeSeasonalTheme(SeasonalThemeMode.christmasWinter);

        expect(store.hasSeasonalPreference, isTrue);
        expect(store.readSeasonalTheme(), SeasonalThemeMode.christmasWinter);
        expect(store.readTheme(), 'dark');

        await store.writeSeasonalTheme(SeasonalThemeMode.universe);
        expect(store.readSeasonalTheme(), SeasonalThemeMode.universe);
        expect(store.readTheme(), 'dark');
      },
    );

    test(
      'SettingsProvider separates SeasonalThemeMode from ThemeMode and persists changes',
      () async {
        final provider = await _createSettingsProvider(
          initialPreferences: {
            AppConstants.themeModeKey: 'dark',
            AppConstants.seasonalThemeModeKey: 'christmas_winter',
          },
        );

        expect(provider.themeMode, ThemeMode.dark);
        expect(provider.seasonalThemeMode, SeasonalThemeMode.christmasWinter);
        expect(provider.isChristmasWinter, isTrue);

        var notifications = 0;
        provider.addListener(() => notifications++);

        await provider.toggleSeasonalTheme();
        expect(provider.seasonalThemeMode, SeasonalThemeMode.universe);
        expect(provider.isChristmasWinter, isFalse);
        expect(provider.themeMode, ThemeMode.dark);
        expect(notifications, 1);

        final prefs = await SharedPreferences.getInstance();
        expect(
          prefs.getString(AppConstants.seasonalThemeModeKey),
          'universe',
        );

        await provider.setSeasonalThemeMode(SeasonalThemeMode.christmasWinter);
        expect(provider.seasonalThemeMode, SeasonalThemeMode.christmasWinter);
        expect(
          prefs.getString(AppConstants.seasonalThemeModeKey),
          'christmas_winter',
        );
        expect(provider.themeMode, ThemeMode.dark);
      },
    );
  });

  group('SnowflakeBackground reduced motion', () {
    testWidgets('animates when enabled and animations are allowed', (
      tester,
    ) async {
      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.christmasLightTheme,
          home: const MediaQuery(
            data: MediaQueryData(disableAnimations: false),
            child: SnowflakeBackground(
              enabled: true,
              child: SizedBox(width: 200, height: 200),
            ),
          ),
        ),
      );

      final state = tester.state<SnowflakeBackgroundState>(
        find.byType(SnowflakeBackground),
      );
      expect(state.isAnimating, isTrue);
    });

    testWidgets(
      'stops animation when MediaQuery.disableAnimations is true',
      (tester) async {
        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasDarkTheme,
            home: const MediaQuery(
              data: MediaQueryData(disableAnimations: true),
              child: SnowflakeBackground(
                enabled: true,
                child: Text('Calm Snowfall'),
              ),
            ),
          ),
        );

        final state = tester.state<SnowflakeBackgroundState>(
          find.byType(SnowflakeBackground),
        );
        expect(state.isAnimating, isFalse);
        expect(find.text('Calm Snowfall'), findsOneWidget);
      },
    );
  });

  group('SeasonalThemeSwitcher & seasonal UI primitives', () {
    testWidgets(
      'SeasonalThemeSwitcher updates SettingsProvider and MaterialApp theme',
      (tester) async {
        final provider = await _createSettingsProvider(
          initialPreferences: {AppConstants.themeModeKey: 'light'},
        );

        await tester.pumpWidget(
          ChangeNotifierProvider<SettingsProvider>.value(
            value: provider,
            child: Consumer<SettingsProvider>(
              builder: (context, settings, _) {
                return MaterialApp(
                  theme: AppTheme.lightThemeFor(settings.seasonalThemeMode),
                  darkTheme: AppTheme.darkThemeFor(settings.seasonalThemeMode),
                  themeMode: settings.themeMode,
                  themeAnimationDuration: Duration.zero,
                  home: Scaffold(
                    body: Builder(
                      builder: (context) => Column(
                        children: [
                          Text(
                            context.universe.seasonalMode.name,
                            key: const Key('active-seasonal-mode'),
                          ),
                          const SeasonalThemeSwitcher(),
                        ],
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
        );

        expect(find.text('universe'), findsOneWidget);

        await tester.tap(
          find.byKey(const Key('seasonal-option-christmas-winter')),
        );
        await tester.pump();

        expect(provider.seasonalThemeMode, SeasonalThemeMode.christmasWinter);
        expect(find.text('christmasWinter'), findsOneWidget);

        await tester.tap(find.byKey(const Key('seasonal-option-universe')));
        await tester.pump();

        expect(provider.seasonalThemeMode, SeasonalThemeMode.universe);
        expect(find.text('universe'), findsOneWidget);
      },
    );

    testWidgets(
      'OtterMascotWidget maps variants cleanly and renders Lexi book emblem placeholder when asset is absent',
      (tester) async {
        expect(
          OtterMascotWidget.assetPathFor(expression: OtterExpression.happy),
          'assets/mascot/lexi_otter_happy.png',
        );
        expect(
          OtterMascotWidget.assetPathFor(
            expression: OtterExpression.celebrating,
            santaCostume: true,
          ),
          'assets/mascot/lexi_otter_santa_celebrating.png',
        );

        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasLightTheme,
            home: const Scaffold(
              body: Column(
                children: [
                  OtterMascotWidget(
                    expression: OtterExpression.encouraging,
                    santaCostume: true,
                    size: 72,
                  ),
                ],
              ),
            ),
          ),
        );
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );
      },
    );

    testWidgets(
      'renders all non-otter winter UI primitives without layout errors',
      (tester) async {
        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.christmasDarkTheme,
            home: Scaffold(
              body: SingleChildScrollView(
                child: Column(
                  children: [
                    WinterHeroCard(
                      badgeLabel: 'Winter Challenge',
                      title: 'Master 15 Holiday Idioms',
                      subtitle: 'Warm up with Lexi in Christmas Winter mode.',
                      actionLabel: 'Start Lesson',
                      onActionTap: () {},
                      trailing: const WinterProgressRing(
                        progress: 0.75,
                        centerChild: Text('75%'),
                      ),
                    ),
                    const SizedBox(height: 12),
                    ChristmasFeatureCard(
                      icon: Icons.menu_book_rounded,
                      badgeLabel: 'Festive',
                      title: 'Carol Listening Lab',
                      subtitle: 'Short winter dialogues with native cadence',
                      progress: 0.4,
                      onTap: () {},
                    ),
                    const SizedBox(height: 12),
                    const FestiveAchievementBadge(
                      title: 'Midnight Scholar',
                      subtitle: 'Completed 7 consecutive winter days',
                      tierLabel: 'Gold Tier',
                      isUnlocked: true,
                    ),
                    const SizedBox(height: 12),
                    WinterEmptyState(
                      title: 'No winter quests yet',
                      description: 'Check back soon for new seasonal decks.',
                      actionLabel: 'Explore Library',
                      onAction: () {},
                    ),
                  ],
                ),
              ),
            ),
          ),
        );
        await tester.pump();

        expect(tester.takeException(), isNull);
        expect(find.text('Master 15 Holiday Idioms'), findsOneWidget);
        expect(find.text('Carol Listening Lab'), findsOneWidget);
        expect(find.text('Midnight Scholar'), findsOneWidget);
        expect(find.text('No winter quests yet'), findsOneWidget);
        expect(
          find.byKey(const Key('lexi-book-emblem-placeholder')),
          findsOneWidget,
        );
      },
    );
  });
}
