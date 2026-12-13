class VocabWord {
  final int? id;
  final String? vocabularyId; // Backend master VocabularyItem UUID
  final String? userVocabularyId; // Backend UserVocabulary UUID
  final String word;
  final String definition;
  final bool isLearned;
  final String? pronunciation; // IPA phonetic, e.g. /rɪˈzɪl.jənt/
  final String? audioUrl; // Remote audio URL for TTS playback
  final String? example; // Example sentence
  final String? partOfSpeech; // noun, verb, adjective…
  final String? difficultyLevel; // CEFR A1-C2
  final List<String>? tags; // Topic tags, e.g. ["business", "travel"]
  final String? vietnameseTranslation;
  final List<Map<String, String>>? senses;
  final List<Map<String, String>>? bilingualExamples;
  final List<String>? collocations;
  final List<String>? synonyms;
  final List<String>? antonyms;
  final List<String>? commonMistakes;
  final String? memoryTip;

  VocabWord({
    this.id,
    this.vocabularyId,
    this.userVocabularyId,
    required this.word,
    required this.definition,
    this.isLearned = false,
    this.pronunciation,
    this.audioUrl,
    this.example,
    this.partOfSpeech,
    this.difficultyLevel,
    this.tags,
    this.vietnameseTranslation,
    this.senses,
    this.bilingualExamples,
    this.collocations,
    this.synonyms,
    this.antonyms,
    this.commonMistakes,
    this.memoryTip,
  });
}
