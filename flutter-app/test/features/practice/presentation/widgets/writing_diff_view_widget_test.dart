import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/features/practice/domain/entities/writing_diff_entities.dart';
import 'package:lexilingo_app/features/practice/presentation/widgets/writing_diff_view_widget.dart';
import 'package:shared_preferences/shared_preferences.dart';

const _testStrings = <String, dynamic>{
  'writingDiff': {
    'title': 'So sánh & Nâng cấp câu (AI Diff View)',
    'subtitle': 'Đối chiếu câu gốc với phiên bản B2/C1 tự nhiên hơn.',
    'inlineMode': 'So sánh trực tiếp',
    'sideBySideMode': 'Song song (Gốc vs. B2/C1)',
    'originalLabel': 'Câu gốc của bạn',
    'upgradedLabel': 'Bản nâng cấp chuẩn {level}',
    'targetLevelLabel': 'Mục tiêu:',
    'loading': 'Đang phân tích câu văn...',
    'emptyNoIssues': 'Bài viết của bạn đã rất tự nhiên!',
    'retry': 'Phân tích lại',
    'explanationsTitle': 'Giải thích chi tiết từng cụm cần nâng cấp',
    'saveToMistakeNotebook': 'Lưu vào Sổ lỗi sai',
    'savedToMistakeNotebook': 'Đã lưu vào Sổ lỗi sai',
    'saveSuccess': 'Đã lưu cụm lỗi vào Sổ lỗi sai.',
    'saveError': 'Không thể lưu lúc này.',
    'categoryVietlish': 'Vietlish',
    'categoryGrammar': 'Ngữ pháp',
    'categoryWordChoice': 'Từ vựng',
    'categoryCohesion': 'Liên kết câu',
    'tapHint': 'Chạm vào cụm tô màu hoặc xem danh sách bên dưới.',
    'loadError': 'Không thể tạo bảng so sánh AI lúc này.',
  },
};

class _TestAssetLoader extends AssetLoader {
  const _TestAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _testStrings;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  Widget wrap(Widget child) {
    return EasyLocalization(
      supportedLocales: const [Locale('vi')],
      path: 'assets/i18n',
      fallbackLocale: const Locale('vi'),
      startLocale: const Locale('vi'),
      assetLoader: const _TestAssetLoader(),
      child: Builder(
        builder: (context) => MaterialApp(
          locale: context.locale,
          supportedLocales: context.supportedLocales,
          localizationsDelegates: context.localizationDelegates,
          home: Scaffold(body: SingleChildScrollView(child: child)),
        ),
      ),
    );
  }

  testWidgets('renders inline diff, toggles side-by-side, and saves mistake', (
    tester,
  ) async {
    WritingDiffItem? savedItem;
    String? changedLevel;

    const sample = WritingDiffReviewResult(
      originalText: 'I very like learning English because it is very important.',
      upgradedText: 'I really enjoy learning English because it is crucial.',
      targetLevel: 'B2',
      source: 'gemini',
      diffs: [
        WritingDiffItem(
          originalSegment: 'very like',
          upgradedSegment: 'really enjoy',
          category: 'vietlish',
          explanationVi: 'Không dùng very trực tiếp trước like.',
        ),
        WritingDiffItem(
          originalSegment: 'very important',
          upgradedSegment: 'crucial',
          category: 'word_choice',
          explanationVi: 'Dùng crucial tăng điểm từ vựng B2.',
        ),
      ],
    );

    await tester.pumpWidget(
      wrap(
        WritingDiffViewWidget(
          result: sample,
          targetLevel: 'B2',
          onTargetLevelChanged: (lvl) => changedLevel = lvl,
          onSaveMistake: (item) async {
            savedItem = item;
            return true;
          },
        ),
      ),
    );
    await tester.pumpAndSettle();

    // Card #0 is selected initially on first mount
    final card0Deco =
        tester
                .widget<AnimatedContainer>(
                  find.byKey(const Key('writing_diff_card_0')),
                )
                .decoration
            as BoxDecoration;
    expect(card0Deco.border?.top.width, 1.5);

    // Inline spans and explanation cards are visible
    expect(find.byKey(const Key('writing_diff_inline_span_0')), findsOneWidget);
    expect(find.byKey(const Key('writing_diff_card_0')), findsOneWidget);
    expect(find.text('Vietlish'), findsOneWidget);
    expect(find.text('Từ vựng'), findsOneWidget);

    // Switch to Side-by-Side mode
    await tester.tap(find.byKey(const Key('writing_diff_mode_side_by_side')));
    await tester.pumpAndSettle();
    expect(find.text('Câu gốc của bạn'), findsOneWidget);
    expect(find.text('Bản nâng cấp chuẩn B2'), findsOneWidget);

    // Switch level to C1
    await tester.tap(find.byKey(const Key('writing_diff_level_C1')));
    await tester.pumpAndSettle();
    expect(changedLevel, 'C1');

    // Save diff #0 to Mistake Notebook
    await tester.ensureVisible(find.byKey(const Key('writing_diff_save_btn_0')));
    await tester.tap(find.byKey(const Key('writing_diff_save_btn_0')));
    await tester.pumpAndSettle();
    expect(savedItem?.originalSegment, 'very like');
    expect(find.text('Đã lưu vào Sổ lỗi sai'), findsOneWidget);
  });

  testWidgets(
    'matches tolerant whitespace segments and renders two-layer fallback on non-verbatim diffs in 390x844 dark mode',
    (tester) async {
      tester.view.physicalSize = const Size(390, 844);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      // Case 1: Whitespace-tolerant match inside Inline view
      const wsSample = WritingDiffReviewResult(
        originalText: 'I  very\n  like  English because it helps my career.',
        upgradedText: 'I really enjoy learning English because it advances my career.',
        targetLevel: 'C1',
        source: 'gemini',
        diffs: [
          WritingDiffItem(
            originalSegment: 'very like',
            upgradedSegment: 'really enjoy',
            category: 'vietlish',
            explanationVi: 'Dùng really enjoy thay cho very like.',
          ),
        ],
      );

      await tester.pumpWidget(
        EasyLocalization(
          supportedLocales: const [Locale('vi')],
          path: 'assets/i18n',
          fallbackLocale: const Locale('vi'),
          startLocale: const Locale('vi'),
          assetLoader: const _TestAssetLoader(),
          child: Builder(
            builder: (context) => MaterialApp(
              theme: ThemeData.dark(),
              locale: context.locale,
              supportedLocales: context.supportedLocales,
              localizationsDelegates: context.localizationDelegates,
              home: Scaffold(
                body: SingleChildScrollView(
                  child: WritingDiffViewWidget(
                    result: wsSample,
                    targetLevel: 'C1',
                    onSaveMistake: (_) async => true,
                  ),
                ),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('writing_diff_inline_span_0')), findsOneWidget);
      expect(tester.takeException(), isNull);

      // Toggle Side-by-Side on narrow 390px viewport -> must stack cleanly with zero overflow
      await tester.tap(find.byKey(const Key('writing_diff_mode_side_by_side')));
      await tester.pumpAndSettle();
      expect(find.text('Câu gốc của bạn'), findsOneWidget);
      expect(find.text('Bản nâng cấp chuẩn C1'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'renders two-layer inline fallback on non-verbatim diffs without overflow',
    (tester) async {
      const nonVerbatim = WritingDiffReviewResult(
        originalText: 'I learn English very hard to get good job.',
        upgradedText: 'I study English diligently to secure a rewarding career.',
        targetLevel: 'B2',
        source: 'gemini',
        diffs: [
          WritingDiffItem(
            originalSegment: 'nonexistent phrase from summary',
            upgradedSegment: 'secure a rewarding career',
            category: 'word_choice',
            explanationVi: 'Cụm từ tự nhiên chuẩn B2.',
          ),
        ],
      );

      await tester.pumpWidget(
        wrap(
          const WritingDiffViewWidget(
            result: nonVerbatim,
            targetLevel: 'B2',
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('writing_diff_inline_fallback')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
