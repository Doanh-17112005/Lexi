/// Vocabulary Item Entity (Domain Layer)
/// Represents a vocabulary word from the master database
/// Clean Architecture: Pure business model without dependencies
class VocabularyItemEntity {
  final String id;
  final String word;
  final String definition;
  final Map<String, dynamic>? translation; // {"vi": "...", "examples": [...]}
  final String? pronunciation; // IPA notation
  final String? audioUrl;
  final String partOfSpeech;
  final String difficultyLevel;
  final String? courseId;
  final String? lessonId;
  final List<String>? tags;
  final int usageFrequency;
  final DateTime createdAt;

  const VocabularyItemEntity({
    required this.id,
    required this.word,
    required this.definition,
    this.translation,
    this.pronunciation,
    this.audioUrl,
    required this.partOfSpeech,
    required this.difficultyLevel,
    this.courseId,
    this.lessonId,
    this.tags,
    this.usageFrequency = 0,
    required this.createdAt,
  });

  /// Get localized translation dynamically.
  /// Never falls back to Vietnamese — showing `vi` to a non-Vietnamese user is
  /// noise, not a translation. Null means "no translation for this locale".
  String? getTranslation(String localeCode) {
    final text =
        translation?[localeCode] as String? ?? translation?['en'] as String?;
    return (text == null || text.isEmpty) ? null : text;
  }

  /// Get Vietnamese translation
  String? get vietnameseTranslation {
    return translation?['vi'] as String?;
  }

  /// Get example sentences
  List<String> get examples {
    final examplesList = translation?['examples'];
    if (examplesList is List) {
      return examplesList
          .map((e) => e is Map ? (e['en']?.toString() ?? '') : e.toString())
          .where((s) => s.isNotEmpty)
          .toList();
    }
    return [];
  }

  List<String> _translationStringList(String key) {
    final raw = translation?[key];
    if (raw is List) {
      return raw.map((e) => e.toString()).where((s) => s.isNotEmpty).toList();
    }
    return const [];
  }

  /// Multiple word senses (`[{pos, en, vi}]`)
  List<Map<String, String>> get senses {
    final raw = translation?['senses'];
    if (raw is! List) return const [];
    return raw
        .whereType<Map>()
        .map((m) => m.map((k, v) => MapEntry(k.toString(), v.toString())))
        .toList();
  }

  List<String> get collocations => _translationStringList('collocations');
  List<String> get synonyms => _translationStringList('synonyms');
  List<String> get antonyms => _translationStringList('antonyms');
  List<String> get commonMistakes => _translationStringList('common_mistakes');
  String? get memoryTip {
    final tip = translation?['memory_tip']?.toString();
    return (tip == null || tip.trim().isEmpty) ? null : tip;
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is VocabularyItemEntity && other.id == id;
  }

  @override
  int get hashCode => id.hashCode;
}
