import 'dart:typed_data';

import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/learning/domain/entities/lesson_entity.dart';
import 'package:lexilingo_app/features/learning/presentation/widgets/premium_exercise_widgets.dart';
import 'package:lexilingo_app/features/voice/domain/entities/audio_synthesis.dart';
import 'package:lexilingo_app/features/voice/domain/entities/pronunciation_score.dart';
import 'package:lexilingo_app/features/voice/domain/entities/transcription.dart';
import 'package:lexilingo_app/features/voice/domain/repositories/voice_repository.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/assess_pronunciation_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/synthesize_speech_usecase.dart';
import 'package:lexilingo_app/features/voice/domain/usecases/transcribe_audio_usecase.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/voice_provider.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

const _viStrings = <String, dynamic>{
  'lesson': {
    'exercise': {
      'listeningLabel': 'Luyện nghe',
      'tapToListen': 'Nhấn để nghe',
    },
  },
  'voice': {
    'listen': 'Nghe',
    'stop': 'Dừng',
  },
};

class _ViTestAssetLoader extends AssetLoader {
  const _ViTestAssetLoader();

  @override
  Future<Map<String, dynamic>?> load(String path, Locale locale) async =>
      _viStrings;
}

class _RecordingVoiceRepository implements VoiceRepository {
  final List<String> synthesizedTexts = [];

  @override
  Future<Either<Failure, AudioSynthesis>> synthesizeSpeech({
    required String text,
  }) async {
    synthesizedTexts.add(text);
    // Return empty bytes in VM tests so AudioPlayer isn't invoked natively.
    return Right(AudioSynthesis(audioData: Uint8List(0)));
  }

  @override
  Future<Either<Failure, PronunciationScore>> assessPronunciation({
    required Uint8List audioData,
    required String filename,
    required String targetText,
    String? language,
  }) async =>
      throw UnimplementedError();

  @override
  Future<Either<Failure, Transcription>> transcribeAudio({
    required Uint8List audioData,
    required String filename,
    String? language,
  }) async =>
      throw UnimplementedError();
}

Exercise _exercise({
  required String question,
  String correctAnswer = '',
  String uiType = 'listen_and_choose',
  ExerciseType type = ExerciseType.multipleChoice,
  List<String>? options,
  Map<String, dynamic>? metadata,
}) {
  return Exercise(
    id: 'ex-1',
    type: type,
    uiType: uiType,
    question: question,
    options: options,
    correctAnswer: correctAnswer,
    metadata: metadata,
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  group('resolveExerciseAudioText', () {
    test('extracts double-quoted dialogue from sanitized listen_and_choose exercise', () {
      const dialogue =
          'Server: Good morning! Would you like hot tea or black coffee today? Guest: One jasmine tea with warm milk, please.';
      final ex = _exercise(
        question:
            'Listen / Transcript (vowel /iː/ vs /ɪ/): "$dialogue"\n\nWhat does the guest want to drink?',
        correctAnswer: '',
        options: const [
          'Jasmine tea with warm milk',
          'Iced black coffee',
        ],
      );

      expect(resolveExerciseAudioText(ex), dialogue);
    });

    test('extracts practice sentence from speaking_repeat without reading title instructions', () {
      const sentence =
          'Hello! My name is Minh, and I live in Can Tho. On weekends, I enjoy cycling by the river.';
      final ex = _exercise(
        uiType: 'speaking_repeat',
        type: ExerciseType.translate,
        question:
            'Speaking (Self-Intro Greeting, ~30s): Introduce yourself in 20-30 seconds.\n\nPractice saying: "$sentence"',
        correctAnswer: '',
      );

      expect(resolveExerciseAudioText(ex), sentence);
    });

    test('extracts boundary-delimited single-quoted sentence cleanly', () {
      final ex = _exercise(
        uiType: 'speaking_repeat',
        type: ExerciseType.translate,
        question:
            "Repeat the sentence: 'Could you please speak more slowly?'",
        correctAnswer: '',
      );

      expect(
        resolveExerciseAudioText(ex),
        'Could you please speak more slowly?',
      );
    });

    test('prefers explicit metadata audio_text over question and correctAnswer', () {
      final ex = _exercise(
        question: 'Listen / Transcript: "Fallback text"',
        correctAnswer: 'Other text',
        metadata: const {'audio_text': 'Explicit track script'},
      );

      expect(resolveExerciseAudioText(ex), 'Explicit track script');
    });

    test('falls back to correctAnswer then blank-stripped question', () {
      final withAnswer = _exercise(
        uiType: 'dictation',
        type: ExerciseType.fillInBlank,
        question: "Listen and write: '{blank}'",
        correctAnswer: 'Nice to meet you',
      );
      expect(resolveExerciseAudioText(withAnswer), 'Nice to meet you');

      final stripped = _exercise(
        uiType: 'dictation',
        type: ExerciseType.fillInBlank,
        question: 'Listen and write: {blank} carefully.',
        correctAnswer: '',
      );
      expect(resolveExerciseAudioText(stripped), 'Listen and write: carefully.');
    });
  });

  group('ListeningChoiceWidget audio playback trigger', () {
    testWidgets(
      'tapping the listening card or Nhấn để nghe label synthesizes the full dialogue even when correctAnswer is empty',
      (tester) async {
        const dialogue =
            'Server: Good morning! Would you like hot tea or black coffee today? Guest: One jasmine tea with warm milk, please.';
        final ex = _exercise(
          question:
              'Listen / Transcript (vowel /iː/ vs /ɪ/): "$dialogue"\n\nWhat does the guest want to drink?',
          correctAnswer: '',
          options: const [
            'Jasmine tea with warm milk',
            'Iced black coffee',
          ],
        );

        final voiceRepo = _RecordingVoiceRepository();
        final voiceProvider = VoiceProvider(
          transcribeAudioUseCase: TranscribeAudioUseCase(voiceRepo),
          synthesizeSpeechUseCase: SynthesizeSpeechUseCase(voiceRepo),
          assessPronunciationUseCase: AssessPronunciationUseCase(voiceRepo),
        );
        final ttsSettings = TtsSettingsProvider();

        await tester.pumpWidget(
          EasyLocalization(
            supportedLocales: const [Locale('vi'), Locale('en')],
            path: 'assets/i18n',
            fallbackLocale: const Locale('vi'),
            startLocale: const Locale('vi'),
            useOnlyLangCode: true,
            assetLoader: const _ViTestAssetLoader(),
            child: MultiProvider(
              providers: [
                ChangeNotifierProvider<VoiceProvider>.value(value: voiceProvider),
                ChangeNotifierProvider<TtsSettingsProvider>.value(
                  value: ttsSettings,
                ),
              ],
              child: Builder(
                builder: (context) => MaterialApp(
                  locale: context.locale,
                  supportedLocales: context.supportedLocales,
                  localizationsDelegates: context.localizationDelegates,
                  theme: ThemeData.light(useMaterial3: true).copyWith(
                    extensions: [UniverseTokens.light],
                  ),
                  home: Scaffold(
                    body: ListeningChoiceWidget(
                      exercise: ex,
                      onAnswer: (_) {},
                      isAnswered: false,
                    ),
                  ),
                ),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();

        expect(find.byKey(const Key('listening_audio_card')), findsOneWidget);
        expect(find.text('Nhấn để nghe'), findsOneWidget);

        // Tap directly on the "Nhấn để nghe" label inside the card
        await tester.tap(find.text('Nhấn để nghe'));
        await tester.pumpAndSettle();

        expect(voiceRepo.synthesizedTexts, [dialogue]);
      },
    );
  });
}
