import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:lexilingo_app/core/services/user_scope_service.dart';

enum FlashcardMasteryStatus { unknown, learning, mastered }

class SavedFlashcardRecord {
  final String vocabularyId;
  final String word;
  final String meaning;
  final String? pronunciation;
  final FlashcardMasteryStatus status;
  final DateTime updatedAt;

  const SavedFlashcardRecord({
    required this.vocabularyId,
    required this.word,
    required this.meaning,
    this.pronunciation,
    required this.status,
    required this.updatedAt,
  });

  Map<String, dynamic> toJson() => {
    'vocabulary_id': vocabularyId,
    'word': word,
    'meaning': meaning,
    'pronunciation': pronunciation,
    'status': status.name,
    'updated_at': updatedAt.toIso8601String(),
  };

  factory SavedFlashcardRecord.fromJson(Map<String, dynamic> json) {
    final rawStatus = json['status'] as String? ?? 'unknown';
    final status = FlashcardMasteryStatus.values.firstWhere(
      (s) => s.name == rawStatus,
      orElse: () => FlashcardMasteryStatus.unknown,
    );
    return SavedFlashcardRecord(
      vocabularyId: json['vocabulary_id'] as String? ?? '',
      word: json['word'] as String? ?? '',
      meaning: json['meaning'] as String? ?? '',
      pronunciation: json['pronunciation'] as String?,
      status: status,
      updatedAt:
          DateTime.tryParse(json['updated_at'] as String? ?? '') ??
          DateTime.now(),
    );
  }
}

/// Persists user-scoped flashcard mastery ("Đã thuộc" / "Chưa thuộc"),
/// daily card rotation history, and today's learned items.
class FlashcardStatusService {
  static const _statusMapKeyPrefix = 'flashcard_status_map_';
  static const _dailySeenKeyPrefix = 'flashcard_daily_seen_';
  static const _todayHistoryKeyPrefix = 'daily_learned_history_';

  static String _todayDateKey() {
    final now = DateTime.now();
    final m = now.month.toString().padLeft(2, '0');
    final d = now.day.toString().padLeft(2, '0');
    return '${now.year}-$m-$d';
  }

  static Future<String> _scopedKey(String prefix) async {
    final uid = await UserScopeService.getScopeOrDefault();
    return '$prefix$uid';
  }

  static Future<Map<String, SavedFlashcardRecord>> loadAllStatuses() async {
    final prefs = await SharedPreferences.getInstance();
    final key = await _scopedKey(_statusMapKeyPrefix);
    final raw = prefs.getString(key);
    if (raw == null || raw.isEmpty) return {};
    try {
      final decoded = jsonDecode(raw) as Map<String, dynamic>;
      return decoded.map(
        (k, v) => MapEntry(
          k,
          SavedFlashcardRecord.fromJson(v as Map<String, dynamic>),
        ),
      );
    } catch (_) {
      return {};
    }
  }

  static Future<void> setStatus({
    required String vocabularyId,
    required String word,
    required String meaning,
    String? pronunciation,
    required FlashcardMasteryStatus status,
  }) async {
    final prefs = await SharedPreferences.getInstance();
    final key = await _scopedKey(_statusMapKeyPrefix);
    final map = await loadAllStatuses();
    map[vocabularyId] = SavedFlashcardRecord(
      vocabularyId: vocabularyId,
      word: word,
      meaning: meaning,
      pronunciation: pronunciation,
      status: status,
      updatedAt: DateTime.now(),
    );
    await prefs.setString(
      key,
      jsonEncode(map.map((k, v) => MapEntry(k, v.toJson()))),
    );
    await recordTodayLearned(
      id: vocabularyId,
      title: word,
      subtitle: meaning,
      type: 'vocabulary',
    );
  }

  static Future<Set<String>> getTodaySeenIds() async {
    final prefs = await SharedPreferences.getInstance();
    final key = '${await _scopedKey(_dailySeenKeyPrefix)}_${_todayDateKey()}';
    return (prefs.getStringList(key) ?? const <String>[]).toSet();
  }

  static Future<void> markTodaySeen(Iterable<String> ids) async {
    final prefs = await SharedPreferences.getInstance();
    final key = '${await _scopedKey(_dailySeenKeyPrefix)}_${_todayDateKey()}';
    final current = (prefs.getStringList(key) ?? const <String>[]).toSet();
    current.addAll(ids);
    await prefs.setStringList(key, current.toList());
  }

  static Future<void> recordTodayLearned({
    required String id,
    required String title,
    required String subtitle,
    required String type,
  }) async {
    final prefs = await SharedPreferences.getInstance();
    final key =
        '${await _scopedKey(_todayHistoryKeyPrefix)}_${_todayDateKey()}';
    final existing = await getTodayLearnedItems();
    existing.removeWhere((item) => item['id'] == id && item['type'] == type);
    existing.insert(0, {
      'id': id,
      'title': title,
      'subtitle': subtitle,
      'type': type,
      'timestamp': DateTime.now().toIso8601String(),
    });
    await prefs.setString(key, jsonEncode(existing));
  }

  static Future<List<Map<String, dynamic>>> getTodayLearnedItems() async {
    final prefs = await SharedPreferences.getInstance();
    final key =
        '${await _scopedKey(_todayHistoryKeyPrefix)}_${_todayDateKey()}';
    final raw = prefs.getString(key);
    if (raw == null || raw.isEmpty) return [];
    try {
      final list = jsonDecode(raw) as List<dynamic>;
      return list.cast<Map<String, dynamic>>();
    } catch (_) {
      return [];
    }
  }
}
