import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/di/core_di.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/auth/domain/entities/user_entity.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_chat_mode.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_message.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_messages_page.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_session.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/entities/lexi_stream_event.dart';
import 'package:lexilingo_app/features/lexi_chat/domain/repositories/lexi_chat_repository.dart';
import 'package:lexilingo_app/features/lexi_chat/presentation/pages/lexi_chat_page.dart';
import 'package:lexilingo_app/features/lexi_chat/presentation/providers/lexi_chat_provider.dart';
import 'package:lexilingo_app/features/user/presentation/providers/settings_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _TestAssetLoader extends AssetLoader {
  const _TestAssetLoader();

  @override
  Future<Map<String, dynamic>> load(String path, Locale locale) async => {
    'lexiChat': {
      'title': 'Lexi',
      'statusThinking': 'Thinking...',
      'statusTyping': 'Typing...',
      'statusIdle': 'Companion',
      'tooltipSessionHistory': 'History',
      'tooltipToggleVoice': 'Voice',
      'tooltipNewChat': 'New chat',
      'sessionsDrawerTitle': 'Sessions',
      'tooltipNewSession': 'New session',
      'noSessions': 'No sessions',
      'startingConversation': 'Starting...',
      'inputHint': 'Message Lexi...',
      'quickReply1': 'Correct my sentence',
      'quickReply2': 'Practice speaking',
      'quickReply3': 'Just chat',
    },
  };
}

class _ModeRecordingRepository
    implements LexiChatRepository, LexiModeAwareRepository {
  String? lastRestMode;
  String? lastStreamMode;
  String nextResolvedMode = 'free_chat';
  String nextDetectedIntent = 'casual_chat';

  @override
  Future<LexiSession> createSession({required String userId}) async =>
      LexiSession(
        sessionId: 's-mode-1',
        userId: userId,
        createdAt: DateTime(2026, 11, 26),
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
  }) => sendMessageInMode(
    userId: userId,
    sessionId: sessionId,
    message: message,
    inputType: inputType,
    audioBase64: audioBase64,
    enableTts: enableTts,
    learnerLevel: learnerLevel,
    nativeLanguage: nativeLanguage,
    storyContext: storyContext,
    idempotencyKey: idempotencyKey,
  );

  @override
  Future<LexiMessage> sendMessageInMode({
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
    String mode = 'smart_auto',
  }) async {
    lastRestMode = mode;
    return LexiMessage(
      id: 'm-rest-1',
      role: 'assistant',
      content: 'Mình nghe bạn đây!',
      timestamp: DateTime(2026, 11, 26),
      mode: mode,
      resolvedMode: nextResolvedMode,
      detectedIntent: nextDetectedIntent,
    );
  }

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
  }) => sendMessageStreamInMode(
    userId: userId,
    sessionId: sessionId,
    message: message,
    inputType: inputType,
    audioBase64: audioBase64,
    enableTts: enableTts,
    learnerLevel: learnerLevel,
    nativeLanguage: nativeLanguage,
    storyContext: storyContext,
  );

  @override
  Stream<LexiStreamEvent> sendMessageStreamInMode({
    required String userId,
    required String sessionId,
    required String message,
    String inputType = 'text',
    String? audioBase64,
    bool enableTts = true,
    String learnerLevel = 'B1',
    String nativeLanguage = 'vi',
    String? storyContext,
    String mode = 'smart_auto',
  }) {
    lastStreamMode = mode;
    return Stream<LexiStreamEvent>.fromIterable([
      const LexiStreamThinking(),
      const LexiStreamChunk('Chào bạn nè!'),
      LexiStreamDone(
        messageId: 'm-stream-1',
        sessionId: sessionId,
        fullText: 'Chào bạn nè!',
        corrections: const [],
        linkedConcepts: const [],
        mode: mode,
        resolvedMode: nextResolvedMode,
        detectedIntent: nextDetectedIntent,
        metadata: {
          'mode': mode,
          'resolved_mode': nextResolvedMode,
          'detected_intent': nextDetectedIntent,
        },
      ),
    ]);
  }
}

class _FakeAuthProvider extends ChangeNotifier implements AuthProvider {
  @override
  UserEntity? get user => null;

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _FakeSettingsProvider extends ChangeNotifier implements SettingsProvider {
  @override
  bool get soundEnabled => true;

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  test('LexiChatModes defines all 9 contract modes', () {
    expect(
      LexiChatModes.all.map((m) => m.id).toList(),
      [
        'smart_auto',
        'free_chat',
        'tutor',
        'speaking_partner',
        'grammar_coach',
        'writing_assistant',
        'translator',
        'roleplay',
        'interview',
      ],
    );
  });

  test('LexiChatProvider uses warm non-parrot greeting and forwards mode', () async {
    final repo = _ModeRecordingRepository()
      ..nextResolvedMode = 'translator'
      ..nextDetectedIntent = 'translate';
    final provider = LexiChatProvider(repository: repo, aiClient: AiApiClient());
    addTearDown(provider.dispose);

    expect(provider.selectedMode, 'smart_auto');
    await provider.startSession('u-1');

    final greeting = provider.messages.first.content;
    expect(greeting.toLowerCase(), isNot(contains('squawk')));
    expect(greeting.toLowerCase(), isNot(contains('adventurer')));
    expect(greeting, contains('Chào bạn! Mình là Lexi'));

    provider.setMode('translator');
    expect(provider.selectedMode, 'translator');

    await provider.sendMessage('Dịch câu này giúp mình', userId: 'u-1');
    expect(repo.lastRestMode, 'translator');
    expect(provider.resolvedMode, 'translator');
    expect(provider.detectedIntent, 'translate');

    provider.setMode('smart_auto');
    repo.nextResolvedMode = 'free_chat';
    repo.nextDetectedIntent = 'casual_chat';
    await provider.sendMessageStreaming('Hôm nay tui mệt quá', userId: 'u-1');
    expect(repo.lastStreamMode, 'smart_auto');
    expect(provider.resolvedMode, 'free_chat');
    expect(provider.detectedIntent, 'casual_chat');
  });

  testWidgets(
    'LexiChatPage renders 9-mode selector strip cleanly on mobile and desktop and switches mode on tap',
    (tester) async {
      final repo = _ModeRecordingRepository();
      final provider = LexiChatProvider(
        repository: repo,
        aiClient: AiApiClient(),
      );
      addTearDown(provider.dispose);

      Widget buildApp() => EasyLocalization(
        supportedLocales: const [Locale('en'), Locale('vi')],
        path: 'assets/translations',
        fallbackLocale: const Locale('en'),
        startLocale: const Locale('en'),
        useOnlyLangCode: true,
        assetLoader: const _TestAssetLoader(),
        child: Builder(
          builder: (context) => MultiProvider(
            providers: [
              ChangeNotifierProvider<AuthProvider>.value(
                value: _FakeAuthProvider(),
              ),
              ChangeNotifierProvider<SettingsProvider>.value(
                value: _FakeSettingsProvider(),
              ),
              ChangeNotifierProvider<LexiChatProvider>.value(value: provider),
            ],
            child: MaterialApp(
              locale: context.locale,
              supportedLocales: context.supportedLocales,
              localizationsDelegates: context.localizationDelegates,
              theme: AppTheme.lightTheme,
              home: const LexiChatPage(),
            ),
          ),
        ),
      );

      await tester.binding.setSurfaceSize(const Size(390, 844));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      await tester.pumpWidget(buildApp());
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 200));

      expect(
        find.byKey(const Key('lexi_mode_chip_smart_auto')),
        findsOneWidget,
      );
      expect(find.byKey(const Key('lexi_mode_chip_free_chat')), findsOneWidget);

      await tester.tap(find.byKey(const Key('lexi_mode_chip_free_chat')));
      await tester.pump();

      expect(provider.selectedMode, 'free_chat');
      expect(provider.resolvedMode, 'free_chat');
      expect(find.byKey(const Key('lexi_active_mode_badge')), findsOneWidget);
      expect(tester.takeException(), isNull);

      // Verify desktop layout also renders cleanly without overflow
      await tester.binding.setSurfaceSize(const Size(1440, 900));
      await tester.pump();
      expect(find.byKey(const Key('lexi_mode_chip_tutor')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
