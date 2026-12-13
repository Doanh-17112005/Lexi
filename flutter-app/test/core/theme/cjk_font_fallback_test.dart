import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('app themes use the bundled CJK and phonetic IPA fallbacks', () {
    for (final theme in [AppTheme.lightTheme, AppTheme.darkTheme]) {
      expect(
        theme.textTheme.bodyMedium?.fontFamilyFallback,
        containsAll(['NotoSansCJK', 'Noto Sans']),
      );
      expect(
        theme.textTheme.titleMedium?.fontFamilyFallback,
        containsAll(['NotoSansCJK', 'Noto Sans']),
      );
    }
  });
}
