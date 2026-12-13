import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_remote_datasource.dart';
import 'package:lexilingo_app/features/mistakes/data/mistake_notebook_repository.dart';
import 'package:lexilingo_app/features/mistakes/domain/mistake_notebook_entry.dart';
import 'package:lexilingo_app/features/practice/data/writing_diff_service.dart';
import 'package:lexilingo_app/features/practice/domain/entities/writing_diff_entities.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _FakeApiClient extends ApiClient {
  int diffSaveCalls = 0;
  bool shouldThrowOnSave = false;

  _FakeApiClient() : super(baseUrl: 'http://127.0.0.1:8000/api/v1');

  @override
  Future<Map<String, dynamic>> post(
    String path, {
    Map<String, String>? headers,
    Object? body,
    Duration? timeout,
  }) async {
    if (path == '/writing/diff-review/save-mistake') {
      diffSaveCalls += 1;
      if (shouldThrowOnSave) {
        throw Exception('network_offline');
      }
      return {
        'success': true,
        'data': {
          'id': 'wdiff_server_123',
          'source_type': 'writing_diff',
          'source_id': 'studio_w1',
          'source_title': 'Writing Studio • Essay',
          'question': 'Nâng cấp câu (Vietlish • B2): "very like"',
          'selected_answer': 'very like',
          'correct_answer': 'really enjoy',
          'explanation': 'Không dùng very trước like.',
          'skill': 'writing',
          'status': 'open',
          'created_at': '2026-12-07T10:00:00Z',
          'review_count': 0,
        },
      };
    }
    throw UnimplementedError('Unexpected path: $path');
  }
}

class _SpyRemoteDataSource implements MistakeNotebookRemoteDataSource {
  int saveCalls = 0;
  final List<MistakeNotebookEntry> remoteEntries = [];

  @override
  Future<void> delete(String id) async {}

  @override
  Future<List<MistakeNotebookEntry>> getEntries({
    String status = 'all',
    int limit = 100,
    int offset = 0,
  }) async => List.unmodifiable(remoteEntries);

  @override
  Future<MistakeNotebookEntry> markReviewed(String id) async {
    throw UnimplementedError();
  }

  @override
  Future<MistakeNotebookEntry> reopen(String id) async {
    throw UnimplementedError();
  }

  @override
  Future<MistakeNotebookEntry> saveMistake(MistakeNotebookEntry entry) async {
    saveCalls += 1;
    remoteEntries.add(entry);
    return entry;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  const sampleDiff = WritingDiffItem(
    originalSegment: 'very like',
    upgradedSegment: 'really enjoy',
    category: 'vietlish',
    explanationVi: 'Không dùng very trước like.',
  );

  test(
    'saveDiffToMistakeNotebook caches locally without duplicate/deferred POST /mistakes when server succeeds',
    () async {
      final api = _FakeApiClient();
      final spyRemote = _SpyRemoteDataSource();
      final repo = MistakeNotebookRepository(remoteDataSource: spyRemote);
      final service = WritingDiffService(
        apiClient: api,
        mistakeRepository: repo,
      );

      final ok = await service.saveDiffToMistakeNotebook(
        sampleDiff,
        sourceTitle: 'Writing Studio • Essay',
        sourceId: 'studio_w1',
        targetLevel: 'B2',
      );

      expect(ok, isTrue);
      expect(api.diffSaveCalls, 1);
      // Critical assertion: must NOT send a duplicate /mistakes remote save
      expect(spyRemote.saveCalls, 0);

      // Must NOT enqueue a deferred pending op that would later fire POST /mistakes
      final prefs = await SharedPreferences.getInstance();
      final pendingRaw = prefs.getString('mistake_notebook_pending_ops_v1');
      expect(pendingRaw == null || pendingRaw == '[]', isTrue);

      // Calling getEntries() later must flush 0 ops and keep cached server entry
      final cached = await repo.getEntries();
      expect(spyRemote.saveCalls, 0);
      expect(cached.length, 1);
      expect(cached.first.id, 'wdiff_server_123');
      expect(cached.first.question, 'Nâng cấp câu (Vietlish • B2): "very like"');
    },
  );

  test(
    'saveDiffToMistakeNotebook queues offline save when diff-review backend fails',
    () async {
      final api = _FakeApiClient()..shouldThrowOnSave = true;
      final spyRemote = _SpyRemoteDataSource();
      final repo = MistakeNotebookRepository(remoteDataSource: spyRemote);
      final service = WritingDiffService(
        apiClient: api,
        mistakeRepository: repo,
      );

      final ok = await service.saveDiffToMistakeNotebook(
        sampleDiff,
        sourceTitle: 'Writing Studio • Essay',
        sourceId: 'studio_w1',
        targetLevel: 'B2',
      );

      expect(ok, isTrue);
      expect(api.diffSaveCalls, 1);
      expect(spyRemote.saveCalls, 1);
      expect(
        spyRemote.remoteEntries.first.question,
        'Nâng cấp câu (Vietlish • B2): "very like"',
      );
    },
  );
}
