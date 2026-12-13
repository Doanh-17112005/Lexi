import 'dart:convert';
import 'dart:io';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/services/content_bank_service.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/voice/domain/entities/audio_synthesis.dart';
import 'package:lexilingo_app/features/voice/domain/entities/pronunciation_score.dart';
import 'package:lexilingo_app/features/voice/domain/entities/transcription.dart';
import 'package:lexilingo_app/features/voice/domain/repositories/voice_repository.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/assess_pronunciation_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/synthesize_speech_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/transcribe_audio_usecase.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/voice_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/screens/voice_practice_screen.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/pronunciation_score_card.dart';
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

class _FakeVoiceRepository implements VoiceRepository {
  @override
  Future<Either<Failure, PronunciationScore>> assessPronunciation({
    required audioData,
    required String filename,
    required String targetText,
    String? language,
  }) async {
    return Right(
      PronunciationScore(
        overallScore: 70,
        accuracyScore: 70,
        fluencyScore: 75,
        completenessScore: 70,
        userTranscript: targetText,
        targetText: targetText,
        acousticPronunciationAvailable: false,
      ),
    );
  }

  @override
  Future<Either<Failure, AudioSynthesis>> synthesizeSpeech({
    required String text,
  }) async {
    return const Left(ServerFailure('Offline TTS test stub'));
  }

  @override
  Future<Either<Failure, Transcription>> transcribeAudio({
    required audioData,
    required String filename,
    String? language,
  }) async {
    return const Right(Transcription(text: 'hello'));
  }
}

class _FakeContentApiClient extends Fake implements ApiClient {
  final List<String> getPaths = [];
  final List<Map<String, dynamic>> postedBodies = [];
  int adaptiveCallCount = 0;

  @override
  Future<Map<String, dynamic>> get(
    String path, {
    Map<String, String>? headers,
    Duration? timeout,
  }) async {
    getPaths.add(path);
    if (path.startsWith('/content-bank/adaptive-session')) {
      adaptiveCallCount++;
      final uri = Uri.parse('http://test$path');
      final subMode = uri.queryParameters['sub_mode'] ?? 'read_aloud';
      final cefr = uri.queryParameters['cefr'] ?? 'B1';
      final id = 'item-$subMode-$cefr-$adaptiveCallCount';
      return {
        'session_id': 'sess-$adaptiveCallCount',
        'items': [
          {
            'id': id,
            'slug': id,
            'content_type': 'speaking',
            'skill': 'speaking',
            'sub_mode': subMode,
            'cefr_level': cefr,
            'topic': 'daily',
            'difficulty': 2,
            'title': 'Prompt $subMode #$adaptiveCallCount',
            'prompt_en': 'Speaking prompt $adaptiveCallCount for $subMode.',
            'prompt_vi': 'Gợi ý tiếng Việt cho $subMode.',
            'ipa': '/ˈspiːkɪŋ ˈprɑːmpt/',
            'source_tier': 'db_published',
            'payload': {
              'mode': subMode,
              'sample_response': 'Sample response for $subMode.',
              'alternative_expressions': [
                'Natural alternative expression for $subMode.',
              ],
              'focus_criteria': ['clarity'],
            },
          },
        ],
        'mix_breakdown': {'new': 1, 'review': 0, 'mastered': 0},
        'eligible_pool_count': 10,
        'unseen_pool_count': 9,
        'pool_exhausted': false,
        'pool_notice': null,
        'repetition_rate': 0.0,
        'topic_diversity': 1,
        'source_tier': 'db_published',
      };
    }
    return {};
  }

  @override
  Future<Map<String, dynamic>> post(
    String path, {
    Map<String, String>? headers,
    Object? body,
    Duration? timeout,
  }) async {
    final map = body is Map<String, dynamic> ? body : <String, dynamic>{};
    postedBodies.add({'path': path, ...map});
    if (path == '/content-bank/speaking/evaluate') {
      return {
        'sub_mode': map['sub_mode'] ?? 'read_aloud',
        'cefr_level': map['cefr_level'] ?? 'B1',
        'transcript': map['transcript'] ?? '',
        'word_count': 8,
        'assessment_mode': 'transcript_only',
        'acoustic_pronunciation_available': false,
        'pronunciation_score': null,
        'content_score': 82.0,
        'grammar_score': 88.0,
        'vocabulary_score': 84.0,
        'clarity_score': 80.0,
        'fluency_score': 78.0,
        'naturalness_score': 79.0,
        'lexical_coverage': 0.88,
        'passed': true,
        'word_comparison': [
          {'word': 'hello', 'status': 'matched'},
          {'word': 'world', 'status': 'matched'},
        ],
        'grammar_suggestions': const [],
        'alternative_expressions': const ['Hi there, good morning!'],
        'strengths': const ['Bao phủ từ khóa tốt.'],
        'improvements': const [],
        'evaluation_notes': const [
          'Chỉ đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
        ],
        'honesty_disclaimer':
            'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị).',
      };
    }
    if (path == '/content-bank/encounters') {
      return {'recorded': true, 'mastery_state': 'learning'};
    }
    return {};
  }
}

VoiceProvider _buildVoiceProvider(ContentBankService service) {
  final repo = _FakeVoiceRepository();
  return VoiceProvider(
    contentBankService: service,
    transcribeAudioUseCase: TranscribeAudioUseCase(repo),
    synthesizeSpeechUseCase: SynthesizeSpeechUseCase(repo),
    assessPronunciationUseCase: AssessPronunciationUseCase(repo),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  group('Honest STT speaking evaluation', () {
    test(
      'VoiceProvider routes transcript evaluation honestly without fake 95/75/35 scores',
      () async {
        final fakeApi = _FakeContentApiClient();
        final contentService = ContentBankService(apiClient: fakeApi);
        final provider = _buildVoiceProvider(contentService);

        final score = await provider.assessPronunciationFromTranscript(
          userTranscript: 'hello world',
          targetText: 'hello world',
          subMode: 'read_aloud',
          cefrLevel: 'A1',
          contentItemId: 'item-1',
        );

        expect(score, isNotNull);
        expect(score!.acousticPronunciationAvailable, isFalse);
        expect(score.pronunciationScore, isNull);
        expect(score.assessmentMode, 'transcript_only');
        expect(score.grammarScore, 88.0);
        expect(score.vocabularyScore, 84.0);
        expect(score.clarityScore, 80.0);
        expect(score.naturalnessScore, 79.0);
        expect(score.wordScores.map((w) => w.score), isNot(contains(95)));
        expect(score.wordScores.map((w) => w.score), isNot(contains(75)));
        expect(score.wordScores.map((w) => w.score), isNot(contains(35)));
        expect(
          fakeApi.postedBodies.any(
            (b) => b['path'] == '/content-bank/speaking/evaluate',
          ),
          isTrue,
        );
        expect(
          fakeApi.postedBodies.any(
            (b) => b['path'] == '/content-bank/encounters',
          ),
          isTrue,
        );
      },
    );

    testWidgets(
      'PronunciationScoreCard shows honest transcript-only badge and metrics',
      (tester) async {
        const honestScore = PronunciationScore(
          overallScore: 82,
          accuracyScore: 85,
          fluencyScore: 78,
          completenessScore: 85,
          userTranscript: 'I wake up early every day',
          targetText: 'I wake up early every day',
          acousticPronunciationAvailable: false,
          assessmentMode: 'transcript_only',
          pronunciationScore: null,
          contentScore: 82,
          grammarScore: 90,
          vocabularyScore: 84,
          clarityScore: 80,
          naturalnessScore: 79,
          evaluationNotes: [
            'Chưa có mô hình căn chỉnh âm vị acoustic.',
          ],
        );

        await tester.pumpWidget(
          EasyLocalization(
            supportedLocales: const [Locale('en'), Locale('vi')],
            path: 'assets/i18n',
            fallbackLocale: const Locale('en'),
            startLocale: const Locale('en'),
            assetLoader: const _LocalJsonAssetLoader(),
            child: Builder(
              builder: (context) => MaterialApp(
                localizationsDelegates: context.localizationDelegates,
                supportedLocales: context.supportedLocales,
                locale: context.locale,
                theme: AppTheme.lightTheme,
                home: const Scaffold(
                  body: SingleChildScrollView(
                    child: PronunciationScoreCard(score: honestScore),
                  ),
                ),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();

        expect(
          find.text(
            'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị)',
          ),
          findsOneWidget,
        );
        expect(find.text('Phát âm âm vị: Chưa đo'), findsOneWidget);
        expect(find.text('Ngữ pháp'), findsOneWidget);
        expect(find.text('Từ vựng'), findsOneWidget);
        expect(find.text('Độ rõ ý'), findsOneWidget);
        expect(find.text('Tự nhiên'), findsOneWidget);
      },
    );
  });

  group('12-Mode Speaking Studio widget flow', () {
    testWidgets(
      'renders all 12 modes, CEFR/topic filters, speed controls, mic denial recovery, and New Topic exclusion',
      (tester) async {
        tester.view.physicalSize = const Size(1280, 900);
        tester.view.devicePixelRatio = 1.0;
        addTearDown(() {
          tester.view.resetPhysicalSize();
          tester.view.resetDevicePixelRatio();
        });

        final fakeApi = _FakeContentApiClient();
        final contentService = ContentBankService(apiClient: fakeApi);
        final provider = _buildVoiceProvider(contentService);

        await tester.pumpWidget(
          EasyLocalization(
            supportedLocales: const [Locale('en'), Locale('vi')],
            path: 'assets/i18n',
            fallbackLocale: const Locale('en'),
            startLocale: const Locale('en'),
            assetLoader: const _LocalJsonAssetLoader(),
            child: Builder(
              builder: (context) => ChangeNotifierProvider<VoiceProvider>.value(
                value: provider,
                child: MaterialApp(
                  localizationsDelegates: context.localizationDelegates,
                  supportedLocales: context.supportedLocales,
                  locale: context.locale,
                  theme: AppTheme.lightTheme,
                  home: VoicePracticeScreen(
                    contentBankService: contentService,
                    initialRecorderPermission: false,
                  ),
                ),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();

        expect(tester.takeException(), isNull);
        for (final mode in kSpeakingStudioModes) {
          expect(find.text(mode.labelEn), findsWidgets);
        }
        expect(find.text('0.75x'), findsOneWidget);
        expect(find.text('1.0x'), findsOneWidget);
        expect(find.text('1.25x'), findsOneWidget);
        expect(
          find.text('Chưa có quyền sử dụng Micro trên Chrome / thiết bị'),
          findsOneWidget,
        );
        expect(find.text('/ˈspiːkɪŋ ˈprɑːmpt/'), findsOneWidget);

        // Tap New Topic -> passes exclude_ids of the previously seen item
        await tester.ensureVisible(find.text('New Topic'));
        await tester.tap(find.text('New Topic'));
        await tester.pumpAndSettle();

        expect(
          fakeApi.getPaths.last,
          contains('exclude_ids=item-read_aloud-B1-1'),
        );

        // Switch mode to Debate -> fetches sub_mode=debate
        await tester.ensureVisible(find.text('Debate'));
        await tester.tap(find.text('Debate'));
        await tester.pumpAndSettle();

        expect(fakeApi.getPaths.last, contains('sub_mode=debate'));
      },
    );
  });
}
