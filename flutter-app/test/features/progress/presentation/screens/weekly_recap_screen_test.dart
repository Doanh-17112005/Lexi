import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/features/progress/data/datasources/weekly_recap_service.dart';
import 'package:lexilingo_app/features/progress/domain/entities/weekly_recap_entities.dart';
import 'package:lexilingo_app/features/progress/presentation/screens/weekly_recap_screen.dart';
import 'package:shared_preferences/shared_preferences.dart';

const _testStrings = <String, dynamic>{
  'common': {'retry': 'Thử lại'},
  'weeklyRecap': {
    'bannerBadge': 'Tổng kết tuần AI',
    'bannerTitle': 'Báo cáo tuần của bạn',
    'bannerSubtitle': 'Xem kỹ năng bứt phá nhất và Top 3 lỗi.',
    'bannerCta': 'Xem báo cáo tuần',
    'screenTitle': 'Báo cáo tuần của bạn',
    'periodLabel': 'Tuần {week} ({start} – {end})',
    'weeklyXp': 'XP tuần',
    'streakDays': 'Chuỗi học',
    'wordsReviewed': 'Từ đã ôn',
    'activeDays': 'Ngày học',
    'card1Title': 'Kỹ năng bứt phá nhất tuần',
    'mostImprovedBadge': 'Tiến bộ nhất',
    'beforeLabel': 'Tuần trước',
    'afterLabel': 'Hiện tại',
    'deltaLabel': 'Thay đổi',
    'noHistoryYet': 'Đang lập mốc ban đầu',
    'allSkillsComparison': 'So sánh 6 kỹ năng',
    'card2Title': 'Top 3 lỗi cần diệt gọn',
    'mistakeCountBadge': '{count} lần mắc',
    'sampleLabel': 'Ví dụ gần đây',
    'quickTipLabel': 'Mẹo nhớ nhanh',
    'emptyErrorsTitle': 'Tuần này chưa phát sinh lỗi lặp lại!',
    'emptyErrorsSubtitle': 'Bạn vẫn có thể làm nhanh Mini-Quiz 5 câu.',
    'ctaStartQuiz': 'Diệt gọn 3 lỗi này (Mini-Quiz 5 câu)',
    'ctaStartPracticeQuiz': 'Làm nhanh Mini-Quiz 5 câu',
    'quizTitle': 'Mini-Quiz diệt gọn lỗi tuần',
    'questionProgress': 'Câu {current}/{total}',
    'fillBlankHint': 'Nhập đáp án tiếng Anh của bạn...',
    'previous': 'Câu trước',
    'next': 'Câu tiếp theo',
    'submitQuiz': 'Nộp bài & Chấm điểm',
    'submitting': 'Đang chấm điểm...',
    'resultTitle': 'Kết quả diệt lỗi tuần',
    'scoreLabel': 'Đạt {correct}/{total} câu đúng',
    'xpEarned': '+{xp} XP thưởng',
    'mistakesResolved': 'Đã xử lý {count} mục trong Sổ lỗi sai',
    'yourAnswer': 'Câu trả lời của bạn',
    'correctAnswer': 'Đáp án đúng',
    'explanationLabel': 'Giải thích tiếng Việt',
    'ruleLabel': 'Mẹo ghi nhớ',
    'backToRecap': 'Quay lại Báo cáo tuần',
    'retakeQuiz': 'Làm bộ câu hỏi khác',
    'loadError': 'Không tải được báo cáo tuần.',
    'blankAnswer': '(bỏ trống)',
    'answeredCount': 'Đã trả lời {answered}/{total}',
  },
};

class _TestAssetLoader extends AssetLoader {
  const _TestAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _testStrings;
}

class _FakeWeeklyRecapService extends WeeklyRecapService {
  final WeeklyRecapData recap;

  _FakeWeeklyRecapService(this.recap);

  @override
  Future<WeeklyRecapData> getWeeklyRecap() async => recap;

  @override
  Future<WeeklyQuickQuizSession> startQuickQuiz({
    List<String> errorKeys = const [],
    List<String> mistakeIds = const [],
    String? cefrLevel,
  }) async {
    return const WeeklyQuickQuizSession(
      quizSessionId: 'sess_test_1',
      errorKeys: ['verb_tense', 'vietlish_collocation'],
      totalQuestions: 5,
      questions: [
        WeeklyQuickQuizQuestion(
          questionId: 'q1',
          index: 1,
          errorKey: 'verb_tense',
          errorTitleVi: 'Chia thì động từ',
          questionType: 'multiple_choice',
          prompt: 'She ___ yesterday.',
          options: ['go', 'went', 'goes', 'gone'],
        ),
        WeeklyQuickQuizQuestion(
          questionId: 'q2',
          index: 2,
          errorKey: 'verb_tense',
          errorTitleVi: 'Chia thì động từ',
          questionType: 'multiple_choice',
          prompt: 'Did you ___?',
          options: ['finish', 'finished'],
        ),
        WeeklyQuickQuizQuestion(
          questionId: 'q3',
          index: 3,
          errorKey: 'vietlish_collocation',
          errorTitleVi: 'Lỗi Vietlish',
          questionType: 'multiple_choice',
          prompt: 'Choose natural English:',
          options: ['very like', 'really enjoy'],
        ),
        WeeklyQuickQuizQuestion(
          questionId: 'q4',
          index: 4,
          errorKey: 'vietlish_collocation',
          errorTitleVi: 'Lỗi Vietlish',
          questionType: 'fill_blank',
          prompt: 'Could you _____ on the light?',
        ),
        WeeklyQuickQuizQuestion(
          questionId: 'q5',
          index: 5,
          errorKey: 'prepositions',
          errorTitleVi: 'Giới từ',
          questionType: 'multiple_choice',
          prompt: 'Meetup is ___ Monday.',
          options: ['in', 'on'],
        ),
      ],
    );
  }

  @override
  Future<WeeklyQuickQuizSubmitResult> submitQuickQuiz({
    required String quizSessionId,
    required List<Map<String, String>> answers,
    int durationSeconds = 60,
  }) async {
    return const WeeklyQuickQuizSubmitResult(
      quizSessionId: 'sess_test_1',
      correctCount: 5,
      totalQuestions: 5,
      scorePercent: 100.0,
      xpAwarded: 40,
      alreadyCompleted: false,
      resolvedMistakeCount: 2,
      loweredPriorityCount: 2,
      summaryVi: 'Xuất sắc! Bạn đã hoàn thành 5/5 câu.',
      results: [
        WeeklyQuickQuizResultItem(
          questionId: 'q1',
          index: 1,
          errorKey: 'verb_tense',
          errorTitleVi: 'Chia thì động từ',
          prompt: 'She ___ yesterday.',
          userAnswer: 'went',
          correctAnswer: 'went',
          isCorrect: true,
          explanationVi: 'Quá khứ đơn đi với yesterday.',
          quickRuleVi: 'yesterday -> V2/ed',
        ),
      ],
    );
  }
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
          home: child,
        ),
      ),
    );
  }

  testWidgets('displays skill delta, top 3 errors, runs 5-question quiz & results', (
    tester,
  ) async {
    const recap = WeeklyRecapData(
      isoWeek: '2026-W49',
      periodStart: '2026-12-01',
      periodEnd: '2026-12-07',
      hasEnoughData: true,
      skills: [
        WeeklySkillDelta(
          skill: 'listening',
          labelVi: 'Nghe',
          currentScore: 60,
          previousScore: 58,
          delta: 2,
          comparisonSource: 'snapshot_7d',
        ),
        WeeklySkillDelta(
          skill: 'speaking',
          labelVi: 'Nói',
          currentScore: 55,
          previousScore: 54,
          delta: 1,
          comparisonSource: 'snapshot_7d',
        ),
        WeeklySkillDelta(
          skill: 'reading',
          labelVi: 'Đọc',
          currentScore: 70,
          previousScore: 65,
          delta: 5,
          comparisonSource: 'snapshot_7d',
        ),
        WeeklySkillDelta(
          skill: 'writing',
          labelVi: 'Viết',
          currentScore: 68,
          previousScore: 60,
          delta: 8,
          comparisonSource: 'snapshot_7d',
        ),
        WeeklySkillDelta(
          skill: 'grammar',
          labelVi: 'Ngữ pháp',
          currentScore: 80,
          previousScore: 64,
          delta: 16,
          comparisonSource: 'snapshot_7d',
        ),
        WeeklySkillDelta(
          skill: 'vocabulary',
          labelVi: 'Từ vựng',
          currentScore: 74,
          previousScore: 72,
          delta: 2,
          comparisonSource: 'snapshot_7d',
        ),
      ],
      mostImprovedSkill: WeeklyMostImprovedSkill(
        skill: 'grammar',
        labelVi: 'Ngữ pháp',
        currentScore: 80,
        previousScore: 64,
        delta: 16,
        hasHistory: true,
        comparisonSource: 'snapshot_7d',
        summaryVi: 'Kỹ năng Ngữ pháp tăng +16.0% trong tuần này.',
      ),
      topErrors: [
        WeeklyErrorItem(
          errorKey: 'verb_tense',
          titleVi: 'Chia thì động từ',
          count: 4,
          sampleMistake: "'go' -> 'went'",
          quickTipVi: 'Xem mốc thời gian.',
          mistakeIds: ['m1'],
        ),
        WeeklyErrorItem(
          errorKey: 'vietlish_collocation',
          titleVi: 'Lỗi Vietlish',
          count: 3,
          sampleMistake: "'very like' -> 'really enjoy'",
          quickTipVi: 'Tránh dịch sát từng từ.',
          mistakeIds: ['m2'],
        ),
      ],
      emptyErrorsMessageVi: '',
      weeklyStats: WeeklyCompactStats(
        weeklyXp: 145,
        streakDays: 5,
        wordsReviewed: 18,
        activeDays: 4,
      ),
    );

    await tester.pumpWidget(
      wrap(WeeklyRecapScreen(service: _FakeWeeklyRecapService(recap))),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('weekly_recap_skill_card')), findsOneWidget);
    expect(find.byKey(const Key('weekly_recap_errors_card')), findsOneWidget);
    expect(find.text('145 XP'), findsOneWidget);
    expect(find.text('Chia thì động từ'), findsOneWidget);
    expect(find.text('Lỗi Vietlish'), findsOneWidget);

    // Start 5-question quiz
    final cta = find.byKey(const Key('weekly_recap_start_quiz_cta'));
    await tester.ensureVisible(cta);
    await tester.tap(cta);
    await tester.pumpAndSettle();

    // Q1
    await tester.tap(find.byKey(const Key('weekly_quiz_opt_1_1')));
    await tester.ensureVisible(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.tap(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.pumpAndSettle();
    // Q2
    await tester.tap(find.byKey(const Key('weekly_quiz_opt_2_0')));
    await tester.ensureVisible(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.tap(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.pumpAndSettle();
    // Q3
    await tester.tap(find.byKey(const Key('weekly_quiz_opt_3_1')));
    await tester.ensureVisible(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.tap(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.pumpAndSettle();
    // Q4 (fill blank)
    await tester.enterText(
      find.byKey(const Key('weekly_quiz_fill_blank_4')),
      'turn',
    );
    await tester.ensureVisible(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.tap(find.byKey(const Key('weekly_quiz_next_btn')));
    await tester.pumpAndSettle();
    // Q5 + Submit
    await tester.tap(find.byKey(const Key('weekly_quiz_opt_5_1')));
    await tester.ensureVisible(find.byKey(const Key('weekly_quiz_submit_btn')));
    await tester.tap(find.byKey(const Key('weekly_quiz_submit_btn')));
    await tester.pumpAndSettle();

    expect(
      find.byKey(const Key('weekly_quiz_result_summary_card')),
      findsOneWidget,
    );
    expect(find.text('Đạt 5/5 câu đúng'), findsOneWidget);
    expect(find.text('+40 XP thưởng'), findsOneWidget);
    expect(find.textContaining('Quá khứ đơn đi với yesterday.'), findsOneWidget);
  });

  testWidgets('renders friendly empty state when user has no mistakes yet', (
    tester,
  ) async {
    const emptyRecap = WeeklyRecapData(
      isoWeek: '2026-W49',
      periodStart: '2026-12-01',
      periodEnd: '2026-12-07',
      hasEnoughData: false,
      skills: [],
      mostImprovedSkill: WeeklyMostImprovedSkill(
        skill: 'listening',
        labelVi: 'Nghe',
        currentScore: 0,
        previousScore: 0,
        delta: 0,
        hasHistory: false,
        comparisonSource: 'baseline_same',
        summaryVi: 'Chưa có đủ dữ liệu luyện tập 6 kỹ năng trong tuần này.',
      ),
      topErrors: [],
      emptyErrorsMessageVi:
          'Tuần này bạn chưa ghi nhận lỗi nào trong Sổ lỗi sai!',
      weeklyStats: WeeklyCompactStats(
        weeklyXp: 0,
        streakDays: 0,
        wordsReviewed: 0,
        activeDays: 0,
      ),
    );

    await tester.pumpWidget(
      wrap(WeeklyRecapScreen(service: _FakeWeeklyRecapService(emptyRecap))),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('weekly_recap_errors_card')), findsOneWidget);
    expect(find.text('So sánh 6 kỹ năng'), findsNothing);
    expect(
      find.text('Tuần này chưa phát sinh lỗi lặp lại!'),
      findsOneWidget,
    );
    expect(find.text('Làm nhanh Mini-Quiz 5 câu'), findsOneWidget);
  });

  testWidgets(
    'handles 390x844 mobile dark mode with long error titles and blank answers without overflow',
    (tester) async {
      tester.view.physicalSize = const Size(390, 844);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      const mobileRecap = WeeklyRecapData(
        isoWeek: '2026-W49',
        periodStart: '2026-12-01',
        periodEnd: '2026-12-07',
        hasEnoughData: true,
        skills: [
          WeeklySkillDelta(
            skill: 'grammar',
            labelVi: 'Ngữ pháp nâng cao',
            currentScore: 0.8,
            previousScore: 0.2,
            delta: 0.6,
            comparisonSource: 'snapshot_7d',
          ),
        ],
        mostImprovedSkill: WeeklyMostImprovedSkill(
          skill: 'grammar',
          labelVi: 'Từ loại và cấu trúc động từ',
          currentScore: 0.8,
          previousScore: 0.2,
          delta: 0.6,
          hasHistory: true,
          comparisonSource: 'snapshot_7d',
          summaryVi: 'Kỹ năng Ngữ pháp bắt đầu ghi nhận tiến bộ đầu tiên.',
        ),
        topErrors: [
          WeeklyErrorItem(
            errorKey: 'word_form',
            titleVi: 'Từ loại và cấu trúc động từ (Word Form & V-ing/To-V)',
            count: 3,
            sampleMistake: "'enjoy to learn' -> 'enjoy learning'",
            quickTipVi: 'Sau enjoy/avoid/suggest luôn dùng V-ing.',
            mistakeIds: ['m_mobile_1'],
          ),
        ],
        emptyErrorsMessageVi: '',
        weeklyStats: WeeklyCompactStats(
          weeklyXp: 45,
          streakDays: 2,
          wordsReviewed: 10,
          activeDays: 2,
        ),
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
              home: WeeklyRecapScreen(
                service: _MobileLongTitleFakeService(mobileRecap),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);

      final cta = find.byKey(const Key('weekly_recap_start_quiz_cta'));
      await tester.ensureVisible(cta);
      await tester.tap(cta);
      await tester.pumpAndSettle();

      // Long error title & answered counter must render with zero overflow
      expect(find.text('Đã trả lời 0/2'), findsOneWidget);
      expect(tester.takeException(), isNull);

      await tester.tap(find.byKey(const Key('weekly_quiz_opt_1_0')));
      await tester.pumpAndSettle();
      expect(find.text('Đã trả lời 1/2'), findsOneWidget);

      await tester.ensureVisible(find.byKey(const Key('weekly_quiz_next_btn')));
      await tester.tap(find.byKey(const Key('weekly_quiz_next_btn')));
      await tester.pumpAndSettle();

      // Submit Q2 blank (fill_blank left empty) -> localized "(bỏ trống)" must show
      await tester.ensureVisible(find.byKey(const Key('weekly_quiz_submit_btn')));
      await tester.tap(find.byKey(const Key('weekly_quiz_submit_btn')));
      await tester.pumpAndSettle();

      expect(find.textContaining('(bỏ trống)'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}

class _MobileLongTitleFakeService extends _FakeWeeklyRecapService {
  _MobileLongTitleFakeService(super.recap);

  @override
  Future<WeeklyQuickQuizSession> startQuickQuiz({
    List<String> errorKeys = const [],
    List<String> mistakeIds = const [],
    String? cefrLevel,
  }) async {
    return const WeeklyQuickQuizSession(
      quizSessionId: 'sess_mobile_1',
      errorKeys: ['word_form'],
      totalQuestions: 2,
      questions: [
        WeeklyQuickQuizQuestion(
          questionId: 'mq1',
          index: 1,
          errorKey: 'word_form',
          errorTitleVi: 'Từ loại và cấu trúc động từ (Word Form & V-ing/To-V)',
          questionType: 'multiple_choice',
          prompt: 'I really enjoy ___ English songs.',
          options: ['singing', 'to sing'],
        ),
        WeeklyQuickQuizQuestion(
          questionId: 'mq2',
          index: 2,
          errorKey: 'word_form',
          errorTitleVi: 'Từ loại và cấu trúc động từ (Word Form & V-ing/To-V)',
          questionType: 'fill_blank',
          prompt: 'She suggested ___ earlier.',
        ),
      ],
    );
  }

  @override
  Future<WeeklyQuickQuizSubmitResult> submitQuickQuiz({
    required String quizSessionId,
    required List<Map<String, String>> answers,
    int durationSeconds = 60,
  }) async {
    return const WeeklyQuickQuizSubmitResult(
      quizSessionId: 'sess_mobile_1',
      correctCount: 1,
      totalQuestions: 2,
      scorePercent: 50.0,
      xpAwarded: 20,
      alreadyCompleted: false,
      resolvedMistakeCount: 0,
      loweredPriorityCount: 0,
      summaryVi: 'Tốt lắm! Bạn đạt 1/2 câu.',
      results: [
        WeeklyQuickQuizResultItem(
          questionId: 'mq2',
          index: 2,
          errorKey: 'word_form',
          errorTitleVi: 'Từ loại và cấu trúc động từ (Word Form & V-ing/To-V)',
          prompt: 'She suggested ___ earlier.',
          userAnswer: '',
          correctAnswer: 'going',
          isCorrect: false,
          explanationVi: 'Sau suggest dùng V-ing.',
          quickRuleVi: 'suggest + V-ing',
        ),
      ],
    );
  }
}
