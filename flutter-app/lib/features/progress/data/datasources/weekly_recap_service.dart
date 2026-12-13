import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/features/progress/domain/entities/weekly_recap_entities.dart';

class WeeklyRecapService {
  final ApiClient? _apiClient;

  WeeklyRecapService({ApiClient? apiClient}) : _apiClient = apiClient;

  ApiClient? get _client {
    if (_apiClient != null) return _apiClient;
    if (sl.isRegistered<ApiClient>()) return sl<ApiClient>();
    return null;
  }

  Future<WeeklyRecapData> getWeeklyRecap() async {
    final client = _client;
    if (client == null) {
      throw StateError('ApiClient is not registered');
    }
    final response = await client.get('/progress/weekly-recap');
    return WeeklyRecapData.fromJson(response);
  }

  Future<WeeklyQuickQuizSession> startQuickQuiz({
    List<String> errorKeys = const [],
    List<String> mistakeIds = const [],
    String? cefrLevel,
  }) async {
    final client = _client;
    if (client == null) {
      throw StateError('ApiClient is not registered');
    }
    final response = await client.post(
      '/progress/weekly-recap/quick-quiz',
      body: {
        'error_keys': errorKeys,
        'mistake_ids': mistakeIds,
        if (cefrLevel != null && cefrLevel.isNotEmpty) 'cefr_level': cefrLevel,
      },
    );
    return WeeklyQuickQuizSession.fromJson(response);
  }

  Future<WeeklyQuickQuizSubmitResult> submitQuickQuiz({
    required String quizSessionId,
    required List<Map<String, String>> answers,
    int durationSeconds = 60,
  }) async {
    final client = _client;
    if (client == null) {
      throw StateError('ApiClient is not registered');
    }
    final response = await client.post(
      '/progress/weekly-recap/quick-quiz/submit',
      body: {
        'quiz_session_id': quizSessionId,
        'answers': answers,
        'duration_seconds': durationSeconds,
      },
    );
    return WeeklyQuickQuizSubmitResult.fromJson(response);
  }
}
