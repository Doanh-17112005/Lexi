import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../../../core/network/api_client.dart';
import '../../../../core/network/api_config.dart';
import '../../../../core/services/local_cache_service.dart';
import '../../../../core/services/user_scope_service.dart';
import '../../domain/entities/book_entities.dart';

/// Data access layer for books.
///
/// Combines backend API (Gutendex + Open Library proxy) with
/// local SQLite cache and SharedPreferences for offline access.
///
/// Phase 5: Book Reading.
class BookRepository {
  final http.Client _client;
  final LocalCacheService _cache;
  final ApiClient? _apiClient;

  BookRepository({
    http.Client? client,
    LocalCacheService? cache,
    ApiClient? apiClient,
  }) : _client = client ?? http.Client(),
       _cache = cache ?? LocalCacheService.instance,
       _apiClient = apiClient;

  String get _baseUrl => '${ApiConfig.baseUrl}/books';

  String _stableFingerprint(String value) {
    var hash = 0x811c9dc5;
    for (final codeUnit in value.codeUnits.take(2000)) {
      hash ^= codeUnit;
      hash = (hash * 0x01000193) & 0xffffffff;
    }
    return hash.toRadixString(16).padLeft(8, '0');
  }

  // ── Book Discovery ────────────────────────────────────────────

  /// Fetch curated books, optionally filtered by [cefrLevel].
  Future<List<Book>> getRecommendedBooks({String? cefrLevel}) async {
    final params = <String, String>{if (cefrLevel != null) 'level': cefrLevel};
    final cacheKey = 'books:recommended:${cefrLevel ?? 'all'}';

    final data = await _cache.getOrFetch(
      key: cacheKey,
      type: 'book',
      fetchFn: () async {
        final uri = Uri.parse(
          '$_baseUrl/recommended',
        ).replace(queryParameters: params.isEmpty ? null : params);
        final response = await _client.get(uri);
        if (response.statusCode != 200) {
          throw Exception(
            'Failed to load recommended books: ${response.statusCode}',
          );
        }
        return jsonDecode(response.body) as Map<String, dynamic>;
      },
    );

    final books = (data?['books'] as List<dynamic>? ?? [])
        .map((e) => Book.fromJson(e as Map<String, dynamic>))
        .toList();
    return books;
  }

  /// Search for books across Gutendex + Open Library.
  Future<List<Book>> searchBooks({
    required String query,
    String? cefrLevel,
    int page = 1,
  }) async {
    final params = <String, String>{
      'q': query,
      'page': page.toString(),
      if (cefrLevel != null) 'level': cefrLevel,
    };
    final cacheKey =
        'books:search:${query.toLowerCase()}:lvl:${cefrLevel ?? 'all'}:p:$page';

    final data = await _cache.getOrFetch(
      key: cacheKey,
      type: 'book',
      fetchFn: () async {
        final uri = Uri.parse(
          '$_baseUrl/search',
        ).replace(queryParameters: params);
        final response = await _client.get(uri);
        if (response.statusCode != 200) {
          throw Exception('Book search failed: ${response.statusCode}');
        }
        return jsonDecode(response.body) as Map<String, dynamic>;
      },
    );

    return (data?['books'] as List<dynamic>? ?? [])
        .map((e) => Book.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  /// Browse books by CEFR level — triggered by horizontal scroll pagination.
  Future<List<Book>> browseByLevel({
    required String level,
    int page = 1,
    String? topic,
  }) async {
    final params = <String, String>{
      'level': level,
      'page': page.toString(),
      if (topic != null) 'topic': topic,
    };
    final cacheKey =
        'books:browse:${level.toLowerCase()}:t:${topic ?? 'all'}:p:$page';

    final data = await _cache.getOrFetch(
      key: cacheKey,
      type: 'book',
      fetchFn: () async {
        final uri = Uri.parse(
          '$_baseUrl/browse',
        ).replace(queryParameters: params);
        final response = await _client.get(uri);
        if (response.statusCode != 200) {
          throw Exception('Browse failed: ${response.statusCode}');
        }
        return jsonDecode(response.body) as Map<String, dynamic>;
      },
    );

    return (data?['books'] as List<dynamic>? ?? [])
        .map((e) => Book.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  // ── Quiz ─────────────────────────────────────────────────────

  /// Fetch the comprehension quiz for [bookId] chapter [chapter].
  Future<BookQuiz> getChapterQuiz({
    required String bookId,
    required int chapter,
    Book? book,
    String? chapterExcerpt,
  }) async {
    final hasContext = chapterExcerpt?.trim().isNotEmpty == true;
    final cacheKey = hasContext
        ? 'books:quiz:v2:$bookId:ch:$chapter:ctx:${_stableFingerprint(chapterExcerpt!.trim())}'
        : 'books:quiz:v2:$bookId:ch:$chapter';

    final data = await _cache.getOrFetch(
      key: cacheKey,
      type: 'book',
      fetchFn: () async {
        final params = <String, String>{
          'chapter': chapter.toString(),
          if (book?.title.isNotEmpty == true) 'book_title': book!.title,
          if (book?.cefrLevel.isNotEmpty == true) 'cefr_level': book!.cefrLevel,
          if (hasContext) 'chapter_text': chapterExcerpt!.trim(),
        };
        final uri = Uri.parse(
          '$_baseUrl/$bookId/quiz',
        ).replace(queryParameters: params);
        final response = await _client.get(uri);
        if (response.statusCode != 200) {
          throw Exception('Quiz fetch failed: ${response.statusCode}');
        }
        return jsonDecode(response.body) as Map<String, dynamic>;
      },
    );

    return BookQuiz.fromJson(data ?? {});
  }

  // ── Reading Progress ──────────────────────────────────────────

  static const _progressKeyPrefix = 'book_progress_';

  Future<String> _userKey(String prefix, [String? suffix]) async {
    final scope = await UserScopeService.getScopeOrDefault();
    return '$prefix$scope${suffix == null ? '' : '_$suffix'}';
  }

  Future<String?> _readLegacyString(
    SharedPreferences prefs,
    String scopedKey,
    String legacyKey,
  ) async {
    final scoped = prefs.getString(scopedKey);
    if (scoped != null) return scoped;
    final legacy = prefs.getString(legacyKey);
    if (legacy != null) await prefs.setString(scopedKey, legacy);
    return legacy;
  }

  Future<UserBook?> getProgress(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    final key = await _userKey(_progressKeyPrefix, bookId);
    final raw = await _readLegacyString(
      prefs,
      key,
      '$_progressKeyPrefix$bookId',
    );
    if (raw == null) return null;
    return UserBook.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  Future<void> saveProgress(UserBook progress) async {
    final prefs = await SharedPreferences.getInstance();
    final key = await _userKey(_progressKeyPrefix, progress.bookId);
    await prefs.setString(key, jsonEncode(progress.toJson()));
  }

  Future<List<UserBook>> getAllProgress() async {
    final prefs = await SharedPreferences.getInstance();
    final scopedPrefix = '${await _userKey(_progressKeyPrefix)}_';
    final keys = prefs.getKeys().where((k) => k.startsWith(scopedPrefix));
    return keys.map((k) {
      final raw = prefs.getString(k)!;
      return UserBook.fromJson(jsonDecode(raw) as Map<String, dynamic>);
    }).toList();
  }

  // ── Saved Books ───────────────────────────────────────────────

  static const _savedBooksKey = 'book_saved_ids';
  static const _savedBookDataPrefix = 'book_saved_data_';

  Future<List<String>> _savedBookIds(SharedPreferences prefs) async {
    final scopedKey = await _userKey('${_savedBooksKey}_');
    final scoped = prefs.getStringList(scopedKey);
    if (scoped != null) return [...scoped];
    final legacy = prefs.getStringList(_savedBooksKey) ?? <String>[];
    if (legacy.isNotEmpty) await prefs.setStringList(scopedKey, legacy);
    return [...legacy];
  }

  Future<String> _savedBookDataKey(String bookId) =>
      _userKey(_savedBookDataPrefix, bookId);

  Future<bool> isBookSaved(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    final ids = await _savedBookIds(prefs);
    return ids.contains(bookId);
  }

  Future<void> saveBook(Book book) async {
    final prefs = await SharedPreferences.getInstance();
    final ids = await _savedBookIds(prefs);
    final idsKey = await _userKey('${_savedBooksKey}_');
    if (!ids.contains(book.id)) {
      ids.add(book.id);
      await prefs.setStringList(idsKey, ids);
    }
    // Persist enough data to restore book without API call
    final data = jsonEncode({
      'id': book.id,
      'source': book.source,
      'title': book.title,
      'author': book.author,
      'description': book.description,
      'cover_url': book.coverUrl,
      'download_url': book.downloadUrl,
      'language': book.language,
      'cefr_level': book.cefrLevel,
      'subject': book.subject,
      'topic': book.topic,
      'download_count': book.downloadCount,
      'chapter_count': book.chapterCount,
      'word_count': book.wordCount,
    });
    await prefs.setString(await _savedBookDataKey(book.id), data);
  }

  Future<void> unsaveBook(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    final ids = await _savedBookIds(prefs);
    ids.remove(bookId);
    await prefs.setStringList(await _userKey('${_savedBooksKey}_'), ids);
    await prefs.remove(await _savedBookDataKey(bookId));
  }

  Future<List<Book>> getSavedBooks() async {
    final prefs = await SharedPreferences.getInstance();
    final ids = await _savedBookIds(prefs);
    final books = <Book>[];
    for (final id in ids) {
      final scopedKey = await _savedBookDataKey(id);
      final raw = await _readLegacyString(
        prefs,
        scopedKey,
        '$_savedBookDataPrefix$id',
      );
      if (raw != null) {
        try {
          books.add(Book.fromJson(jsonDecode(raw) as Map<String, dynamic>));
        } catch (_) {}
      }
    }
    return books;
  }

  // ── Bookmarks ─────────────────────────────────────────────────

  static const _bookmarksKeyPrefix = 'book_bookmarks_';

  Future<List<Bookmark>> getBookmarks(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    final key = await _userKey(_bookmarksKeyPrefix, bookId);
    final raw = await _readLegacyString(
      prefs,
      key,
      '$_bookmarksKeyPrefix$bookId',
    );
    if (raw == null) return [];
    final list = jsonDecode(raw) as List<dynamic>;
    return list
        .map((e) => Bookmark.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> addBookmark(Bookmark bookmark) async {
    final bookmarks = await getBookmarks(bookmark.bookId);
    // Prevent duplicates at same page
    final updated = [
      ...bookmarks.where((b) => b.page != bookmark.page),
      bookmark,
    ]..sort((a, b) => a.page.compareTo(b.page));

    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(
      await _userKey(_bookmarksKeyPrefix, bookmark.bookId),
      jsonEncode(updated.map((b) => b.toJson()).toList()),
    );
  }

  Future<void> removeBookmark(String bookId, int page) async {
    final bookmarks = await getBookmarks(bookId);
    final updated = bookmarks.where((b) => b.page != page).toList();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(
      await _userKey(_bookmarksKeyPrefix, bookId),
      jsonEncode(updated.map((b) => b.toJson()).toList()),
    );
  }

  Future<bool> isBookmarked(String bookId, int page) async {
    final bookmarks = await getBookmarks(bookId);
    return bookmarks.any((b) => b.page == page);
  }

  // ── Reader Settings ───────────────────────────────────────────

  static const _settingsKey = 'reader_settings';

  Future<ReaderSettings> getReaderSettings() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_settingsKey);
    if (raw == null) return const ReaderSettings();
    return ReaderSettings.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  Future<void> saveReaderSettings(ReaderSettings settings) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_settingsKey, jsonEncode(settings.toJson()));
  }

  // ── Offline Download (plain text) ─────────────────────────────

  static const _downloadedKeyPrefix = 'book_downloaded_';

  /// Download and cache the plain-text content of [book].
  ///
  static const _webOfflineTextPrefix = 'book_web_offline_text_';
  // Keep Web SharedPreferences (window.localStorage ~5 MB origin limit) safe from
  // QuotaExceededError so offline book caching never breaks auth/progress writes.
  static const int _maxWebOfflineBookChars = 1500000;
  static const int _maxWebOfflineTotalChars = 2500000;

  String _resolveTextUrl(String rawUrl) {
    if (rawUrl.isEmpty) return rawUrl;
    if (kIsWeb &&
        rawUrl.contains('gutenberg.org') &&
        !rawUrl.contains('/proxy/text')) {
      return '$_baseUrl/proxy/text?url=${Uri.encodeQueryComponent(rawUrl)}';
    }
    return rawUrl;
  }

  /// Returns the local file path (or web cache marker) on success.
  Future<String> downloadBook(Book book) async {
    if (kIsWeb) {
      final text = await fetchBookText(book);
      if (text.length > _maxWebOfflineBookChars) {
        throw Exception(
          'Sách quá lớn để lưu ngoại tuyến trên trình duyệt '
          '(${(text.length / 1000000).toStringAsFixed(1)} MB > 1.5 MB).',
        );
      }
      final prefs = await SharedPreferences.getInstance();
      final textKey = await _userKey(_webOfflineTextPrefix, book.id);
      var existingChars = 0;
      for (final key in prefs.getKeys()) {
        if (key != textKey && key.startsWith(_webOfflineTextPrefix)) {
          existingChars += prefs.getString(key)?.length ?? 0;
        }
      }
      if (existingChars + text.length > _maxWebOfflineTotalChars) {
        throw Exception(
          'Bộ nhớ ngoại tuyến trình duyệt đã đầy (tối đa 2.5 MB). '
          'Vui lòng xóa bớt sách đã tải trước khi tải thêm.',
        );
      }
      try {
        await prefs.setString(textKey, text);
        final marker = 'web_cached:${book.id}';
        await prefs.setString(
          await _userKey(_downloadedKeyPrefix, book.id),
          marker,
        );
        return marker;
      } catch (_) {
        await prefs.remove(textKey);
        throw Exception(
          'Trình duyệt không đủ dung lượng lưu trữ ngoại tuyến (QuotaExceeded).',
        );
      }
    }
    final appDir = await getApplicationDocumentsDirectory();
    final booksDir = Directory('${appDir.path}/books');
    if (!booksDir.existsSync()) booksDir.createSync(recursive: true);

    final safeId = book.id.replaceAll(RegExp(r'[^\w-]'), '_');
    final filePath = '${booksDir.path}/$safeId.txt';

    if (!File(filePath).existsSync()) {
      final request = http.Request('GET', Uri.parse(book.downloadUrl))
        ..followRedirects = true
        ..maxRedirects = 5
        ..headers['User-Agent'] = 'LexiLingo/1.0 (English learning app)';
      var streamed = await _client.send(request);
      // Handle redirect manually if needed
      if (streamed.statusCode == 301 || streamed.statusCode == 302) {
        final location = streamed.headers['location'];
        if (location != null) {
          final redirectRequest = http.Request('GET', Uri.parse(location))
            ..followRedirects = true
            ..maxRedirects = 5
            ..headers['User-Agent'] = 'LexiLingo/1.0 (English learning app)';
          streamed = await _client.send(redirectRequest);
        }
      }
      if (streamed.statusCode >= 400) {
        throw Exception('Download failed: HTTP ${streamed.statusCode}');
      }
      final bytes = await streamed.stream.toBytes();
      final text = utf8.decode(bytes, allowMalformed: true);
      _assertPlainText(text, book.downloadUrl);
      await File(filePath).writeAsString(text);
    }

    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('$_downloadedKeyPrefix${book.id}', filePath);
    return filePath;
  }

  Future<String?> getDownloadedPath(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    if (kIsWeb) {
      final textKey = await _userKey(_webOfflineTextPrefix, bookId);
      final cachedText = prefs.getString(textKey);
      if (cachedText != null && cachedText.isNotEmpty) {
        return 'web_cached:$bookId';
      }
      return null;
    }
    final path = prefs.getString('$_downloadedKeyPrefix$bookId');
    if (path == null) return null;
    return File(path).existsSync() ? path : null;
  }

  Future<void> deleteDownload(String bookId) async {
    final prefs = await SharedPreferences.getInstance();
    if (kIsWeb) {
      await prefs.remove(await _userKey(_webOfflineTextPrefix, bookId));
      await prefs.remove(await _userKey(_downloadedKeyPrefix, bookId));
      return;
    }
    final path = prefs.getString('$_downloadedKeyPrefix$bookId');
    if (path != null && File(path).existsSync()) {
      await File(path).delete();
    }
    await prefs.remove('$_downloadedKeyPrefix$bookId');
  }

  bool isDownloaded(String bookId, {required String downloadedPath}) =>
      kIsWeb
          ? downloadedPath.startsWith('web_cached:')
          : downloadedPath.isNotEmpty && File(downloadedPath).existsSync();

  // ── XP Award ─────────────────────────────────────────────────

  /// Award XP for book activity (quiz completion, reading milestone).
  ///
  /// Silently returns on failure — XP awards should never block UX.
  Future<void> awardXP({
    required int baseXp,
    required String sourceId,
    String sourceDetail = 'book_reading',
  }) async {
    final client = _apiClient;
    if (client == null) return;

    try {
      await client.post(
        '/xp/award',
        body: {
          'source': 'book',
          'base_xp': baseXp,
          'source_id': sourceId,
          'source_detail': sourceDetail,
        },
      );
    } catch (e) {
      debugPrint('BookRepository.awardXP: $e');
    }
  }

  // ── Text Content ──────────────────────────────────────────────

  /// Fetch plain-text content for [book].
  ///
  /// Resolves: local downloaded file → streaming network fetch.
  Future<String> fetchBookText(Book book) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      final textKey = await _userKey(_webOfflineTextPrefix, book.id);
      final cachedText = prefs.getString(textKey);
      if (cachedText != null && cachedText.isNotEmpty) {
        return cachedText;
      }

      final resolvedUrl = _resolveTextUrl(book.downloadUrl);
      if (resolvedUrl.isEmpty) {
        throw Exception('Sách này chưa có đường dẫn nội dung.');
      }
      final response = await _client
          .get(Uri.parse(resolvedUrl))
          .timeout(const Duration(seconds: 25));
      if (response.statusCode >= 400) {
        throw Exception(
          'Không thể tải nội dung sách: HTTP ${response.statusCode}',
        );
      }
      final text = utf8.decode(response.bodyBytes, allowMalformed: true);
      _assertPlainText(text, resolvedUrl);
      return text;
    }

    final localPath = await getDownloadedPath(book.id);
    if (localPath != null && File(localPath).existsSync()) {
      return File(localPath).readAsString();
    }

    final request = http.Request('GET', Uri.parse(book.downloadUrl))
      ..followRedirects = true
      ..maxRedirects = 5
      ..headers['User-Agent'] = 'LexiLingo/1.0 (English learning app)';
    final streamed = await _client.send(request);
    if (streamed.statusCode == 301 || streamed.statusCode == 302) {
      // Manual redirect follow if auto-redirect didn't work
      final location = streamed.headers['location'];
      if (location != null) {
        final redirectRequest = http.Request('GET', Uri.parse(location))
          ..followRedirects = true
          ..maxRedirects = 5
          ..headers['User-Agent'] = 'LexiLingo/1.0 (English learning app)';
        final redirected = await _client.send(redirectRequest);
        if (redirected.statusCode >= 400) {
          throw Exception(
            'Failed to fetch book text: HTTP ${redirected.statusCode}',
          );
        }
        final bytes = await redirected.stream.toBytes();
        final text = utf8.decode(bytes, allowMalformed: true);
        _assertPlainText(text, location);
        return text;
      }
    }
    if (streamed.statusCode >= 400) {
      throw Exception('Failed to fetch book text: HTTP ${streamed.statusCode}');
    }
    final bytes = await streamed.stream.toBytes();
    // Gutenberg serves UTF-8; decode manually to handle BOMs
    final text = utf8.decode(bytes, allowMalformed: true);
    _assertPlainText(text, book.downloadUrl);
    return text;
  }

  /// Throws if the content appears to be HTML rather than plain text.
  void _assertPlainText(String content, String url) {
    final trimmed = content.trimLeft();
    if (trimmed.startsWith('<!DOCTYPE') ||
        trimmed.startsWith('<html') ||
        trimmed.startsWith('<HTML')) {
      throw Exception(
        'Book source returned HTML instead of plain text. '
        'The server may be rate-limiting requests. Please try again later.',
      );
    }
  }
}
