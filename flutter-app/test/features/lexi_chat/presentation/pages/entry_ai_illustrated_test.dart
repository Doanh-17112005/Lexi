import 'dart:async';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/di/core_di.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/features/auth/data/services/guest_session_service.dart';
import 'package:lexilingo_app/features/auth/domain/entities/user_entity.dart';
import 'package:lexilingo_app/features/auth/presentation/pages/guest_trial_shell_page.dart';
import 'package:lexilingo_app/features/auth/presentation/pages/login_page.dart';
import 'package:lexilingo_app/features/auth/presentation/pages/register_page.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/chat/domain/entities/story.dart';
import 'package:lexilingo_app/features/chat/domain/repositories/story_repository.dart';
import 'package:lexilingo_app/features/chat/presentation/pages/story_selection_page.dart';
import 'package:lexilingo_app/features/chat/presentation/providers/story_provider.dart';
import 'package:lexilingo_app/features/level/data/datasources/proficiency_data_source.dart';
import 'package:lexilingo_app/features/level/presentation/pages/placement_test_page.dart';
import 'package:lexilingo_app/features/level/presentation/providers/placement_test_provider.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_message.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_messages_page.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_session.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_stream_event.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/repositories/lexi_chat_repository.dart';
import 'package:lexilingo_app/features/lexi_chat/presentation/pages/lexi_chat_page.dart';
import 'package:lexilingo_app/features/lexi_chat/presentation/providers/lexi_chat_provider.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_remote_datasource.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';
import 'package:lexilingo_app/features/mistakes/presentation/pages/mistake_notebook_page.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _EntryAiAssetLoader extends AssetLoader {
  const _EntryAiAssetLoader();

  @override
  Future<Map<String, dynamic>> load(String path, Locale locale) async => {
    'common': {'cancel': 'Cancel', 'refresh': 'Refresh', 'retry': 'Retry', 'done': 'Done'},
    'course': {'durationMin': '{count} min'},
    'lexiChat': {
      'title': 'Lexi AI',
      'statusThinking': 'Thinking...',
      'statusTyping': 'Typing...',
      'statusIdle': 'Ready to help',
      'tooltipSessionHistory': 'History',
      'tooltipToggleVoice': 'Voice',
      'tooltipNewChat': 'New Chat',
      'sessionsDrawerTitle': 'Sessions',
      'tooltipNewSession': 'New Session',
      'noSessions': 'No sessions',
      'startingConversation': 'Starting conversation...',
      'inputHint': 'Message Lexi...',
      'quickReply1': 'Correct my sentence',
      'quickReply2': 'Practice ordering coffee',
      'quickReply3': 'Explain present perfect',
    },
    'storySelection': {
      'pageTitle': 'Topic Stories',
      'topicsAvailableCount': '{total} topics available',
      'searchHint': 'Search topics...',
      'filterAll': 'All',
      'filterBeginner': 'Beginner',
      'filterIntermediate': 'Intermediate',
      'filterAdvanced': 'Advanced',
      'popularScenariosTitle': 'Popular Scenarios',
      'seeAllLink': 'See all',
      'noTopicsFound': 'No topics found',
    },
    'mistakeNotebook': {
      'title': 'Mistake Notebook',
      'heroTitle': 'Turn mistakes into mastery',
      'heroSubtitle': 'Review missed items to strengthen long-term recall.',
      'total': 'Total',
      'toReview': 'To review',
      'reviewed': 'Reviewed',
      'reviewedTimes': 'Reviewed {count}x',
      'filterAll': 'All',
      'filterToReview': 'To review',
      'filterReviewed': 'Reviewed',
      'emptyTitle': 'No mistakes yet',
      'emptySubtitle': 'Keep practicing to log items here.',
      'emptyFilterTitle': 'Nothing in this filter',
      'emptyFilterSubtitle': 'Switch filters to inspect other items.',
      'yourAnswer': 'Your answer',
      'correctAnswer': 'Correct answer',
      'explanation': 'Explanation',
      'markReviewed': 'Mark Reviewed',
      'delete': 'Delete',
      'deleteTitle': 'Delete',
      'deleteMessage': 'Delete entry?',
      'sourceQuiz': 'Quiz',
    },
    'assessment': {
      'placementTest': 'Placement Test',
      'questionCounter': 'Question {current}/{total}',
      'answeredCount': '{answered}/{total} answered',
      'points': '{points} pts',
      'previous': 'Previous',
      'next': 'Next',
      'submitTest': 'Submit Test',
      'loadFailed': 'Load Failed',
      'noQuestions': 'No Questions',
      'noQuestionsSubtitle': 'Try again later',
    },
    'auth': {
      'welcomeBack': 'Welcome back',
      'email': 'Email',
      'emailHint': 'you@example.com',
      'password': 'Password',
      'forgotPassword': 'Forgot password?',
      'enterYourPassword': 'Enter your password',
      'rememberPassword': 'Remember password',
      'signIn': 'Sign In',
      'orLoginWith': 'OR LOGIN WITH',
      'dontHaveAccount': "Don't have an account?",
      'signUpForFree': 'Sign up for free',
      'createAccount': 'Create account',
      'startJourney': 'Start your journey',
      'joinLearners': 'Join learners building daily English habits.',
      'fullName': 'Full Name',
      'enterYourName': 'Enter your name',
      'createPassword': 'Create password',
      'confirmYourPassword': 'Confirm password',
      'termsPrefix': 'I agree to ',
      'termsOfService': 'Terms',
      'termsAnd': ' & ',
      'privacyPolicy': 'Privacy',
      'orContinueWith': 'OR CONTINUE WITH',
      'continueWithGoogle': 'Continue with Google',
      'continueWithFacebook': 'Continue with Facebook',
      'alreadyHaveAccount': 'Already have an account?',
      'login': 'Log in',
    },
  };
}

class _FakeLexiChatRepository implements LexiChatRepository {
  @override
  Future<LexiSession> createSession({required String userId}) async =>
      LexiSession(
        sessionId: 's-1',
        userId: userId,
        createdAt: DateTime(2026, 1, 1),
        title: 'Lexi Chat',
      );

  @override
  Future<void> deleteSession({required String sessionId}) async {}

  @override
  Future<List<LexiMessage>> getMessages({required String sessionId}) async =>
      const [];

  @override
  Future<LexiMessagesPage> getMessagesPaged({
    required String sessionId,
    int limit = 50,
    String? cursor,
  }) async =>
      const LexiMessagesPage(
        messages: [],
        hasMore: false,
        nextCursor: null,
        returned: 0,
      );

  @override
  Future<List<LexiSession>> getSessions({required String userId}) async =>
      const [];

  @override
  Future<void> renameSession({
    required String sessionId,
    required String title,
  }) async {}

  @override
  Future<LexiMessage> sendMessage({
    required String userId,
    required String sessionId,
    required String message,
    String inputType = 'text',
    String? audioBase64,
    bool enableTts = true,
    String learnerLevel = 'B1',
    String nativeLanguage = 'vi',
    String? storyContext,
    String? idempotencyKey,
  }) async =>
      LexiMessage(
        id: 'm-1',
        role: 'assistant',
        content: 'Nice!',
        timestamp: DateTime(2026, 1, 1),
      );

  @override
  Stream<LexiStreamEvent> sendMessageStream({
    required String userId,
    required String sessionId,
    required String message,
    String inputType = 'text',
    String? audioBase64,
    bool enableTts = true,
    String learnerLevel = 'B1',
    String nativeLanguage = 'vi',
    String? storyContext,
  }) =>
      const Stream.empty();
}

class _FakeStoryRepository implements StoryRepository {
  @override
  Future<Either<Failure, List<StoryListItem>>> getStories({
    String? category,
    DifficultyLevel? difficultyLevel,
    int limit = 100,
  }) async =>
      const Right([
        StoryListItem(
          storyId: 'st-1',
          title: LocalizedTitle(en: 'Morning Coffee Order', vi: 'Đặt cà phê sáng'),
          category: 'daily_life',
          difficultyLevel: DifficultyLevel.A2,
          estimatedMinutes: 8,
        ),
        StoryListItem(
          storyId: 'st-2',
          title: LocalizedTitle(en: 'Airport Check-In', vi: 'Làm thủ tục sân bay'),
          category: 'travel',
          difficultyLevel: DifficultyLevel.B1,
          estimatedMinutes: 10,
        ),
      ]);

  @override
  Future<Either<Failure, List<String>>> getCategories() async =>
      const Right(['daily_life', 'travel']);

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _FakeRemoteMistakeDataSource implements MistakeNotebookRemoteDataSource {
  @override
  Future<void> delete(String id) async {}

  @override
  Future<List<MistakeNotebookEntry>> getEntries({String status = 'all'}) async =>
      const [];

  @override
  Future<MistakeNotebookEntry> markReviewed(String id) async =>
      throw UnimplementedError();

  @override
  Future<MistakeNotebookEntry> reopen(String id) async =>
      throw UnimplementedError();

  @override
  Future<MistakeNotebookEntry> saveMistake(MistakeNotebookEntry entry) async =>
      entry;
}

class _FakeProficiencyDataSource extends ProficiencyDataSource {
  _FakeProficiencyDataSource() : super(apiClient: ApiClient());

  @override
  Future<Map<String, dynamic>> startSixSkillPlacementTest() async => {
    'attempt_id': 'att-1',
    'status': 'in_progress',
    'disclaimer': 'Internal LexiLingo placement estimate.',
    'questions': [
      {
        'id': 'q-1',
        'skill': 'listening',
        'task_type': 'listening_mcq',
        'level': 'A2',
        'points': 10,
        'listening_script': 'Go to Gate 4.',
        'question': 'Which gate should passengers use?',
        'options': ['Gate 4', 'Gate 8'],
      },
    ],
  };

  @override
  Future<Map<String, dynamic>> saveSixSkillAnswer({
    required String attemptId,
    required String taskId,
    int? selectedOption,
    String? textResponse,
  }) async => {'saved_task_id': taskId};

  @override
  Future<Map<String, dynamic>> submitSixSkillPlacementTest({
    required String attemptId,
    required List<Map<String, dynamic>> answers,
    required int timeTakenSeconds,
    String? idempotencyKey,
  }) async => {'assessed_level': 'A2'};
}

class _FakeAuthProvider extends ChangeNotifier implements AuthProvider {
  @override
  UserEntity? get user => null;

  @override
  UserEntity? get currentUser => null;

  @override
  bool get isAuthenticated => false;

  @override
  bool get isGuestMode => false;

  @override
  bool get isLoading => false;

  @override
  bool get isCheckingAuth => false;

  @override
  bool get isJustLoggedIn => false;

  @override
  bool get registrationRequiresVerification => true;

  @override
  String? get errorMessage => null;

  @override
  void clearError() {}

  @override
  Future<void> enterGuestMode() async {}

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _FakeSettingsProvider extends ChangeNotifier implements SettingsProvider {
  @override
  bool get soundEnabled => true;

  @override
  String get language => 'en';

  @override
  String get theme => 'light';

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Widget _wrapApp({
  required Widget home,
  required ThemeMode themeMode,
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('en'), Locale('vi')],
    path: 'assets/translations',
    fallbackLocale: const Locale('en'),
    startLocale: const Locale('en'),
    useOnlyLangCode: true,
    assetLoader: const _EntryAiAssetLoader(),
    child: Builder(
      builder: (context) => MaterialApp(
        locale: context.locale,
        supportedLocales: context.supportedLocales,
        localizationsDelegates: context.localizationDelegates,
        theme: AppTheme.lightTheme,
        darkTheme: AppTheme.darkTheme,
        themeMode: themeMode,
        home: home,
      ),
    ),
  );
}

Future<void> _pumpAtSize(
  WidgetTester tester, {
  required Size size,
  required Widget widget,
  required ThemeMode themeMode,
}) async {
  await tester.binding.setSurfaceSize(size);
  addTearDown(() => tester.binding.setSurfaceSize(null));
  await tester.pumpWidget(_wrapApp(home: widget, themeMode: themeMode));
  await tester.pump();
  await tester.pump(const Duration(milliseconds: 50));
  expect(tester.takeException(), isNull);
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  group('Entry & AI Illustrated Surfaces', () {
    testWidgets('LexiChatPage renders lexiAi landing banner + prompt starters on Desktop Light & Mobile Dark', (tester) async {
      final chatProvider = LexiChatProvider(
        repository: _FakeLexiChatRepository(),
        aiClient: AiApiClient(),
      );
      addTearDown(chatProvider.dispose);

      Widget buildChat() => MultiProvider(
        providers: [
          ChangeNotifierProvider<AuthProvider>.value(value: _FakeAuthProvider()),
          ChangeNotifierProvider<SettingsProvider>.value(value: _FakeSettingsProvider()),
          ChangeNotifierProvider<LexiChatProvider>.value(value: chatProvider),
        ],
        child: const LexiChatPage(),
      );

      await _pumpAtSize(
        tester,
        size: const Size(1440, 900),
        widget: buildChat(),
        themeMode: ThemeMode.light,
      );
      await tester.pump(const Duration(milliseconds: 300));
      await tester.pump();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.text('Practice natural English with Lexi'), findsOneWidget);
      expect(find.text('Correct my sentence'), findsWidgets);

      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildChat(),
        themeMode: ThemeMode.dark,
      );
      await tester.pump(const Duration(milliseconds: 300));
      await tester.pump();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('StorySelectionPage renders speaking/listening discovery banner above topic list on Desktop & Mobile', (tester) async {
      SharedPreferences.setMockInitialValues({});
      Widget buildStories() => ChangeNotifierProvider(
        create: (_) => StoryProvider(repository: _FakeStoryRepository()),
        child: const StorySelectionPage(),
      );

      await _pumpAtSize(
        tester,
        size: const Size(1440, 900),
        widget: buildStories(),
        themeMode: ThemeMode.light,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.text('Morning Coffee Order'), findsOneWidget);

      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildStories(),
        themeMode: ThemeMode.dark,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('MistakeNotebookPage renders recovery banner and emptyOrbit empty state in Light & Dark', (tester) async {
      SharedPreferences.setMockInitialValues({});
      final repo = MistakeNotebookRepository(
        prefsFactory: SharedPreferences.getInstance,
        remoteDataSource: _FakeRemoteMistakeDataSource(),
        syncEnabled: false,
      );

      await _pumpAtSize(
        tester,
        size: const Size(1280, 800),
        widget: MistakeNotebookPage(repository: repo),
        themeMode: ThemeMode.light,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.byType(LexiLearningIllustration), findsNWidgets(2));

      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: MistakeNotebookPage(repository: repo),
        themeMode: ThemeMode.dark,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('PlacementTestPage renders placementOrbit intro banner on Desktop Light & Mobile Dark', (tester) async {
      SharedPreferences.setMockInitialValues({});
      final ds = _FakeProficiencyDataSource();
      final placementProvider = PlacementTestProvider(
        dataSource: ds,
        prefsFactory: SharedPreferences.getInstance,
      );
      final profProvider = ProficiencyProvider(dataSource: ds);

      Widget buildPlacement() => MultiProvider(
        providers: [
          ChangeNotifierProvider<PlacementTestProvider>.value(value: placementProvider),
          ChangeNotifierProvider<ProficiencyProvider>.value(value: profProvider),
        ],
        child: const PlacementTestPage(),
      );

      await _pumpAtSize(
        tester,
        size: const Size(1440, 900),
        widget: buildPlacement(),
        themeMode: ThemeMode.light,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.text('Discover your CEFR level'), findsOneWidget);

      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildPlacement(),
        themeMode: ThemeMode.dark,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('LoginPage & RegisterPage render responsive two-pane Desktop and compact Mobile layouts in Light & Dark', (tester) async {
      SharedPreferences.setMockInitialValues({});
      Widget buildLogin() => ChangeNotifierProvider<AuthProvider>.value(
        value: _FakeAuthProvider(),
        child: const LoginPage(),
      );
      Widget buildRegister() => ChangeNotifierProvider<AuthProvider>.value(
        value: _FakeAuthProvider(),
        child: const RegisterPage(),
      );

      // Login Desktop Light
      await _pumpAtSize(
        tester,
        size: const Size(1440, 900),
        widget: buildLogin(),
        themeMode: ThemeMode.light,
      );
      expect(find.byType(LexiIllustratedCard), findsOneWidget);
      expect(find.text('Sign In'), findsOneWidget);
      expect(find.text('Continue with Google'), findsOneWidget);
      expect(find.byIcon(Icons.facebook), findsNothing);
      expect(find.text('Facebook'), findsNothing);
      expect(find.text('Continue with Facebook'), findsNothing);

      // Login Mobile Dark
      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildLogin(),
        themeMode: ThemeMode.dark,
      );
      expect(find.byType(LexiLearningIllustration), findsOneWidget);
      expect(find.byIcon(Icons.facebook), findsNothing);
      expect(find.text('Facebook'), findsNothing);

      // Register Desktop Dark
      await _pumpAtSize(
        tester,
        size: const Size(1440, 900),
        widget: buildRegister(),
        themeMode: ThemeMode.dark,
      );
      expect(find.byType(LexiIllustratedCard), findsOneWidget);
      expect(find.text('Create account'), findsWidgets);
      expect(find.text('Continue with Google'), findsOneWidget);
      expect(find.byIcon(Icons.facebook), findsNothing);
      expect(find.text('Continue with Facebook'), findsNothing);

      // Register Mobile Light
      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildRegister(),
        themeMode: ThemeMode.light,
      );
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(find.byIcon(Icons.facebook), findsNothing);
      expect(tester.takeException(), isNull);
    });

    testWidgets('GuestTrialShellPage renders illustrated showcase on Desktop Light & Mobile Dark', (tester) async {
      SharedPreferences.setMockInitialValues({});
      final guestService = GuestSessionService(
        prefsFactory: SharedPreferences.getInstance,
      );

      Widget buildGuest() => GuestTrialShellPage(
        guestService: guestService,
        onSignInRequested: () {},
        onRegisterRequested: () {},
      );

      await _pumpAtSize(
        tester,
        size: const Size(1280, 800),
        widget: buildGuest(),
        themeMode: ThemeMode.light,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedCard), findsOneWidget);
      expect(find.text('commute'), findsOneWidget);

      await _pumpAtSize(
        tester,
        size: const Size(390, 844),
        widget: buildGuest(),
        themeMode: ThemeMode.dark,
      );
      await tester.pumpAndSettle();
      expect(find.byType(LexiIllustratedBanner), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  });
}
