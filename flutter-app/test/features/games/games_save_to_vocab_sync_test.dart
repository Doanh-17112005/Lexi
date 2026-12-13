import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/core/services/quick_save_vocabulary_service.dart';
import 'package:lexilingo_app/features/games/data/repositories/games_repository.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/games_provider.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/game_answer_explanation.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _RecordingQuickSaveService extends QuickSaveVocabularyService {
  final List<Map<String, String?>> calls = [];
  bool shouldThrow = false;

  _RecordingQuickSaveService() : super(apiClient: ApiClient());

  @override
  Future<QuickSaveVocabularyResult> quickSaveWord({
    required String word,
    required String sourceType,
    String? sourceReference,
    String? contextSentence,
    String? definition,
    String? translation,
    String? partOfSpeech,
    String? difficultyLevel,
  }) async {
    if (shouldThrow) {
      throw Exception('offline error');
    }
    calls.add({
      'word': word,
      'sourceType': sourceType,
      'sourceReference': sourceReference,
      'definition': definition,
      'translation': translation,
      'difficultyLevel': difficultyLevel,
    });
    return QuickSaveVocabularyResult(
      normalizedWord: word.toLowerCase(),
      createdNewItem: true,
      alreadyInCollection: false,
      vocabularyId: 'vocab-1',
    );
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  test(
    'saveToNotebook dual-syncs vocabulary games into personal collection without breaking grammar games',
    () async {
      final notebookRepo = MistakeNotebookRepository(
        prefsFactory: SharedPreferences.getInstance,
        syncEnabled: false,
      );
      final quickSave = _RecordingQuickSaveService();
      final provider = GamesProvider(
        repository: GamesRepository(apiClient: ApiClient()),
        notebookRepository: notebookRepo,
        quickSaveVocabularyService: quickSave,
      );

      final savedScramble = await provider.saveToNotebook(
        itemId: 'w-1',
        gameType: GameType.wordScramble,
        question: 'Unable to be stopped',
        selectedAnswer: 'unstoppble',
        correctAnswer: 'unstoppable',
        explanation: 'Tính từ nghĩa là không thể ngăn cản.',
        vocabularyWord: 'unstoppable',
        vocabularyDefinition: 'Unable to be stopped',
        vocabularyTranslation: 'không thể ngăn cản',
        difficultyLevel: 'b2',
      );
      expect(savedScramble, isTrue);
      expect(provider.isSavedInNotebook('w-1'), isTrue);
      expect(provider.isSyncedToVocabulary('w-1'), isTrue);

      final savedMatching = await provider.saveToNotebook(
        itemId: 'w-2',
        gameType: GameType.matching,
        question: 'resilient',
        selectedAnswer: 'fragile',
        correctAnswer: 'able to recover quickly',
        explanation: 'Nghĩa là kiên cường, hồi phục nhanh.',
        vocabularyWord: 'resilient',
        vocabularyDefinition: 'able to recover quickly',
      );
      expect(savedMatching, isTrue);
      expect(provider.isSyncedToVocabulary('w-2'), isTrue);

      final savedGrammar = await provider.saveToNotebook(
        itemId: 'g-1',
        gameType: GameType.grammarQuiz,
        question: 'She ___ to school every day.',
        selectedAnswer: 'go',
        correctAnswer: 'goes',
        explanation: 'Chủ ngữ ngôi 3 số ít chia động từ thêm -es.',
      );
      expect(savedGrammar, isTrue);
      expect(provider.isSavedInNotebook('g-1'), isTrue);
      expect(provider.isSyncedToVocabulary('g-1'), isFalse);

      expect(quickSave.calls.length, 2);
      expect(quickSave.calls[0]['word'], 'unstoppable');
      expect(quickSave.calls[0]['sourceType'], 'game_word_scramble');
      expect(quickSave.calls[0]['difficultyLevel'], 'B2');
      expect(quickSave.calls[1]['word'], 'resilient');
      expect(quickSave.calls[1]['sourceType'], 'game_matching');

      final List<MistakeNotebookEntry> notebookEntries = await notebookRepo
          .getEntries();
      expect(notebookEntries.length, 3);
    },
  );

  test(
    'saveToNotebook remains successful locally even when quick-save API fails',
    () async {
      final notebookRepo = MistakeNotebookRepository(
        prefsFactory: SharedPreferences.getInstance,
        syncEnabled: false,
      );
      final quickSave = _RecordingQuickSaveService()..shouldThrow = true;
      final provider = GamesProvider(
        repository: GamesRepository(apiClient: ApiClient()),
        notebookRepository: notebookRepo,
        quickSaveVocabularyService: quickSave,
      );

      final saved = await provider.saveToNotebook(
        itemId: 'w-err',
        gameType: GameType.hangman,
        question: 'A brave person',
        selectedAnswer: 'missed',
        correctAnswer: 'courageous',
        explanation: 'dũng cảm',
        vocabularyWord: 'courageous',
      );
      expect(saved, isTrue);
      expect(provider.isSavedInNotebook('w-err'), isTrue);
      expect(provider.isSyncedToVocabulary('w-err'), isFalse);
    },
  );

  testWidgets('GameAnswerExplanationCard shows dual-save SnackBar feedback', (
    tester,
  ) async {
    var tapped = 0;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: GameAnswerExplanationCard(
              isCorrect: false,
              selectedAnswer: 'go',
              correctAnswer: 'courage',
              explanation: const GameExplanation(
                summary: 'dũng cảm',
                rule: 'Noun meaning bravery.',
              ),
              alsoSavesVocabulary: true,
              onSaveToNotebook: () => tapped++,
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.text('Save to notebook'));
    await tester.pump();

    expect(tapped, 1);
    expect(
      find.text('Saved to Mistake Notebook & Saved Vocabulary'),
      findsOneWidget,
    );
  });
}
