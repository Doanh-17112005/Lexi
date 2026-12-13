import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/auth/domain/entities/user_entity.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/user/presentation/pages/settings_page.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _SettingsTestAssetLoader extends AssetLoader {
  const _SettingsTestAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async => {
    'settings': {
      'title': 'Cài đặt',
      'language': 'Ngôn ngữ',
      'language_subtitle': 'Chọn ngôn ngữ hiển thị',
      'notifications': 'Thông báo',
      'notifications_subtitle': 'Lịch nhắc học tập',
      'sound': 'Âm thanh',
      'sound_subtitle': 'Hiệu ứng âm thanh',
      'sound_effects': 'Hiệu ứng âm thanh',
      'theme': 'Giao diện',
      'theme_subtitle': 'Chọn giao diện & mùa',
      'theme_light': 'Sáng',
      'theme_dark': 'Tối',
      'theme_system': 'Hệ thống',
      'account': 'Tài khoản',
      'account_subtitle': 'Quản lý tài khoản',
      'referral': 'Giới thiệu bạn bè',
      'referral_subtitle': 'Chia sẻ mã mời',
      'invite_friends': 'Mời bạn bè',
      'invite_friends_subtitle': 'Nhận thưởng khi mời bạn',
      'about': 'Thông tin',
      'about_subtitle': 'Phiên bản & điều khoản',
      'privacy': 'Chính sách bảo mật',
      'terms': 'Điều khoản dịch vụ',
      'version': 'Phiên bản',
      'dailyReminder': 'Nhắc học mỗi ngày',
      'reminderTime': 'Giờ nhắc',
      'pushReminder': 'Thông báo đẩy',
      'emailReminder': 'Nhắc qua email',
      'emailCadence': 'Tần suất email',
      'emailCadenceWeekly': 'Hàng tuần',
      'minDueCount': 'Từ đến hạn tối thiểu',
      'sign_out': 'Đăng xuất',
      'delete_account': 'Xóa tài khoản',
    },
    'offlineSync': {
      'settingsTitle': 'Đồng bộ ngoại tuyến',
      'settingsSubtitle': 'Quản lý bộ nhớ đệm',
    },
    'common': {'back': 'Quay lại'},
  };
}

class _StubAuthProvider extends ChangeNotifier implements AuthProvider {
  @override
  UserEntity? get currentUser => null;

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StubSettingsProvider extends ChangeNotifier implements SettingsProvider {
  @override
  bool get isLoading => false;

  @override
  String get language => 'vi';

  @override
  String get theme => 'light';

  @override
  SeasonalThemeMode get seasonalThemeMode => SeasonalThemeMode.universe;

  @override
  bool get isChristmasWinter => false;

  @override
  bool get notificationEnabled => true;

  @override
  String get notificationTime => '09:00';

  @override
  bool get soundEnabled => true;

  @override
  bool get pushReminderEnabled => true;

  @override
  bool get emailReminderEnabled => false;

  @override
  int get emailCadenceDays => 7;

  @override
  int get reminderMinDueCount => 1;

  @override
  Future<void> loadSettings(String userId, [BuildContext? context]) async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

Widget _wrapSettingsApp(Size viewport) {
  return EasyLocalization(
    supportedLocales: const [Locale('vi'), Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('vi'),
    startLocale: const Locale('vi'),
    useOnlyLangCode: true,
    assetLoader: const _SettingsTestAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<AuthProvider>(
          create: (_) => _StubAuthProvider(),
        ),
        ChangeNotifierProvider<SettingsProvider>(
          create: (_) => _StubSettingsProvider(),
        ),
      ],
      child: Builder(
        builder: (context) => MediaQuery(
          data: MediaQueryData(size: viewport),
          child: MaterialApp(
            locale: context.locale,
            supportedLocales: context.supportedLocales,
            localizationsDelegates: context.localizationDelegates,
            theme: ThemeData.light(useMaterial3: true).copyWith(
              extensions: const [UniverseTokens.light],
            ),
            home: const SettingsPage(),
          ),
        ),
      ),
    ),
  );
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  testWidgets(
    'SettingsPage constrains desktop width <= 880 and has zero overflow on mobile',
    (tester) async {
      // Desktop 1440x900
      tester.view.physicalSize = const Size(1440, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      await tester.pumpWidget(_wrapSettingsApp(const Size(1440, 900)));
      await tester.pumpAndSettle();

      final containerFinder = find.byKey(
        const Key('settings-content-container'),
      );
      expect(containerFinder, findsOneWidget);
      final size = tester.getSize(containerFinder);
      expect(size.width, lessThanOrEqualTo(880));

      // Mobile 390x844
      tester.view.physicalSize = const Size(390, 844);
      final errors = <FlutterErrorDetails>[];
      final prevOnError = FlutterError.onError;
      FlutterError.onError = (d) => errors.add(d);
      addTearDown(() => FlutterError.onError = prevOnError);

      await tester.pumpWidget(_wrapSettingsApp(const Size(390, 844)));
      await tester.pumpAndSettle();

      expect(
        errors.where((e) => e.toString().contains('RenderFlex overflowed')),
        isEmpty,
      );
    },
  );
}
