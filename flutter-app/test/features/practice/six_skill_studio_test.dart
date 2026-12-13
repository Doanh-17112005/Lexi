import 'dart:convert';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/services/content_bank_service.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/practice/presentation/pages/practice_lab_page.dart';
import 'package:lexilingo_app/features/practice/presentation/pages/six_skill_studio_screen.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocab_word.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/vocab_word_detail_sheet.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LocalJsonAssetLoader extends AssetLoader {
  const _LocalJsonAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async {
    final file = File('$path/${locale.languageCode}.json');
    if (!file.existsSync()) return {};
    return jsonDecode(file.readAsStringSync()) as Map<String, dynamic>;
  }
}

class _StubProficiencyProvider extends ChangeNotifier
    implements ProficiencyProvider {
  @override
  String get levelCode => 'B1';

  @override
  List<SkillScore> get weakestSkills => const [];

  @override
  bool get isLoading => false;

  @override
  Future<void> loadProfile() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

class _StudioFakeApiClient extends Fake implements ApiClient {
  final List<Map<String, dynamic>> posted = [];

  @override
  Future<Map<String, dynamic>> get(
    String path, {
    Map<String, String>? headers,
    Duration? timeout,
  }) async {
    throw Exception('Trigger curated starter bank in widget tests');
  }

  @override
  Future<Map<String, dynamic>> post(
    String path, {
    Map<String, String>? headers,
    Object? body,
    Duration? timeout,
  }) async {
    final map = body is Map<String, dynamic> ? body : <String, dynamic>{};
    posted.add({'path': path, ...map});
    if (path == '/content-bank/encounters') {
      return {'recorded': true, 'mastery_state': 'learning'};
    }
    if (path == '/content-bank/writing/evaluate') {
      return {
        'writing_type': map['writing_type'] ?? 'paragraph',
        'cefr_level': map['cefr_level'] ?? 'B1',
        'word_count': 42,
        'sentence_count': 3,
        'min_words': 25,
        'max_words': 120,
        'word_count_status': 'within_range',
        'word_count_feedback_vi': 'Độ dài đạt chuẩn (42 từ).',
        'overall_score': 87.5,
        'grammar_score': 90.0,
        'vocabulary_score': 85.0,
        'coherence_score': 86.0,
        'task_achievement_score': 89.0,
        'lexical_diversity': 0.82,
        'checklist_coverage': 1.0,
        'checklist_results': const [
          {'item': 'Polite greeting', 'covered': true, 'evidence': 'Hello'},
        ],
        'corrections': const [
          {
            'category': 'spelling',
            'original': 'recieve',
            'suggestion': 'receive',
            'explanation_vi': 'Lỗi chính tả thường gặp.',
            'explanation_en': 'Spelling fix.',
          },
        ],
        'strengths': const ['Mạch lạc tốt'],
        'next_steps_vi': const [],
        'upgraded_sample': 'Hello Reception, thank you for holding my room.',
        'summary_vi': 'Điểm tổng 87.5/100 (message, B1).',
      };
    }
    return {};
  }
}

Widget _wrapApp(Widget home, {AssetLoader? loader}) {
  return EasyLocalization(
    supportedLocales: const [Locale('en'), Locale('vi')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('en'),
    startLocale: const Locale('en'),
    assetLoader: loader ?? const _LocalJsonAssetLoader(),
    child: Builder(
      builder: (context) => MaterialApp(
        localizationsDelegates: context.localizationDelegates,
        supportedLocales: context.supportedLocales,
        locale: context.locale,
        theme: AppTheme.lightTheme,
        home: home,
      ),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  testWidgets(
    'PracticeLabPage surfaces CEFR Six-Skill Studio card cleanly with 0 overflows',
    (tester) async {
      tester.view.physicalSize = const Size(1280, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(() {
        tester.view.resetPhysicalSize();
        tester.view.resetDevicePixelRatio();
      });

      await tester.pumpWidget(
        ChangeNotifierProvider<ProficiencyProvider>.value(
          value: _StubProficiencyProvider(),
          child: _wrapApp(const PracticeLabPage()),
        ),
      );
      await tester.pumpAndSettle();

      expect(tester.takeException(), isNull);
      expect(
        find.byKey(const Key('practice-six-skill-studio-card')),
        findsOneWidget,
      );
      expect(find.text('CEFR Six-Skill Studio (A1–C2)'), findsOneWidget);
    },
  );

  testWidgets(
    'SixSkillStudioScreen supports CEFR A1-C2 and all 6 interactive skill tabs',
    (tester) async {
      tester.view.physicalSize = const Size(1280, 960);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(() {
        tester.view.resetPhysicalSize();
        tester.view.resetDevicePixelRatio();
      });

      final fakeApi = _StudioFakeApiClient();
      final contentService = ContentBankService(apiClient: fakeApi);

      await tester.pumpWidget(
        _wrapApp(
          SixSkillStudioScreen(
            initialCefr: 'B1',
            contentBankService: contentService,
          ),
        ),
      );
      await tester.pumpAndSettle();

      // 1. Vocabulary tab (B1 -> resilient)
      expect(find.text('resilient'), findsOneWidget);
      await tester.tap(find.text('resilient'));
      await tester.pumpAndSettle();
      expect(find.text('Collocations'), findsOneWidget);
      expect(find.textContaining('adaptable'), findsOneWidget);

      await tester.dragUntilVisible(
        find.text('Nhớ tốt'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.text('Nhớ tốt'));
      await tester.pumpAndSettle();
      expect(
        fakeApi.posted.any((p) => p['path'] == '/content-bank/encounters'),
        isTrue,
      );

      // 2. Grammar tab
      await tester.tap(find.text('Grammar'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Second Conditional'), findsOneWidget);
      await tester.dragUntilVisible(
        find.text('were'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.tap(find.text('were'));
      await tester.pumpAndSettle();
      await tester.dragUntilVisible(
        find.text('Kiểm tra đáp án'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.tap(find.text('Kiểm tra đáp án'));
      await tester.pumpAndSettle();
      await tester.dragUntilVisible(
        find.text('Giải thích chi tiết sau khi trả lời'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      expect(find.text('Giải thích chi tiết sau khi trả lời'), findsOneWidget);

      // 3. Listening tab
      await tester.tap(find.text('Listening'));
      await tester.pumpAndSettle();
      expect(find.text('Sprint Standup Check-In'), findsOneWidget);
      await tester.dragUntilVisible(
        find.text('Hiện Transcript'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.tap(find.text('Hiện Transcript'));
      await tester.pumpAndSettle();
      expect(find.textContaining('all twelve modes'), findsWidgets);

      // 4. Reading tab
      await tester.tap(find.text('Reading'));
      await tester.pumpAndSettle();
      expect(find.text('Project Milestone Update Email'), findsOneWidget);
      await tester.dragUntilVisible(
        find.text('ahead of schedule'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.tap(find.text('ahead of schedule'));
      await tester.pumpAndSettle();
      expect(find.textContaining('sớm hơn kế hoạch'), findsWidgets);

      // 5. Writing tab
      await tester.tap(find.text('Writing'));
      await tester.pumpAndSettle();
      expect(find.text('Hotel Late Check-In Message'), findsOneWidget);
      await tester.dragUntilVisible(
        find.byType(TextField),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.enterText(
        find.byType(TextField),
        'Hello Reception, my flight is delayed so I will arrive around 11:30 PM. Thank you!',
      );
      await tester.dragUntilVisible(
        find.text('Chấm bài viết'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      await tester.tap(find.text('Chấm bài viết'));
      await tester.pumpAndSettle();
      await tester.dragUntilVisible(
        find.textContaining('Điểm tổng 87.5/100'),
        find.byType(ListView).first,
        const Offset(0, -200),
      );
      expect(find.textContaining('Điểm tổng 87.5/100'), findsOneWidget);
      expect(
        fakeApi.posted.any(
          (p) => p['path'] == '/content-bank/writing/evaluate',
        ),
        isTrue,
      );

      // 6. Speaking tab
      await tester.tap(find.text('Speaking'));
      await tester.pumpAndSettle();
      expect(
        find.text('Mở 12-Mode Speaking Studio (B1)'),
        findsOneWidget,
      );
    },
  );

  testWidgets(
    'VocabWord detail sheet back face surfaces senses, collocations, synonyms, antonyms, and memory tip',
    (tester) async {
      final word = VocabWord(
        word: 'commute',
        definition: 'to travel regularly between home and work',
        vietnameseTranslation: 'đi làm hằng ngày',
        partOfSpeech: 'verb',
        pronunciation: '/kəˈmjuːt/',
        example: 'She commutes by bus every day.',
        senses: const [
          {'pos': 'verb', 'en': 'travel daily to work', 'vi': 'đi làm hằng ngày'},
        ],
        collocations: const ['daily commute', 'morning commute'],
        synonyms: const ['travel daily'],
        antonyms: const ['stay home'],
        commonMistakes: const ['Do not use for one-off vacations.'],
        memoryTip: 'Com- + mute -> regular route.',
      );

      await tester.pumpWidget(
        _wrapApp(
          Builder(
            builder: (context) => Scaffold(
              body: Center(
                child: ElevatedButton(
                  onPressed: () => showVocabWordDetail(context, word),
                  child: const Text('Open Word'),
                ),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();

      await tester.tap(find.text('Open Word'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('commute'));
      await tester.pumpAndSettle();

      expect(find.text('daily commute'), findsOneWidget);
      expect(find.textContaining('travel daily to work'), findsOneWidget);
      expect(find.text('Synonyms: travel daily'), findsOneWidget);
      expect(find.textContaining('stay home'), findsOneWidget);
      expect(find.textContaining('Com- + mute'), findsOneWidget);
    },
  );
}
