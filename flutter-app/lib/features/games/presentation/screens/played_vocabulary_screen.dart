import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/services/web_tts_helper.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/empty_state_widget.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/games/data/repositories/played_vocabulary_repository.dart';
import 'package:lexilingo_app/features/games/data/services/game_pronunciation_service.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/voice/data/datasources/voice_remote_datasource.dart';
import 'package:lexilingo_app/features/games/presentation/providers/played_vocabulary_provider.dart';
import 'package:lexilingo_app/features/games/presentation/screens/fill_blank_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/grammar_quiz_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/hangman_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/matching_game_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/spelling_bee_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/word_scramble_screen.dart';
import 'package:lexilingo_app/features/games/presentation/widgets/played_vocabulary_detail_sheet.dart';
import 'package:provider/provider.dart';

typedef PlayedVocabularyGameLauncher =
    void Function(
      BuildContext context,
      GameType gameType,
      List<String> wordIds, {
      String mode,
      String? level,
      String? topic,
    });

/// Screen displaying persistent vocabulary encounters from English Games
/// ("Từ vựng đã từng chơi" / "My Played Vocabulary").
class PlayedVocabularyScreen extends StatefulWidget {
  final PlayedVocabularyProvider? provider;
  final PlayedVocabularyRepository? repository;
  final PlayedVocabularyGameLauncher? onLaunchGame;
  final PlayedVocabSpeakCallback? onSpeak;

  const PlayedVocabularyScreen({
    super.key,
    this.provider,
    this.repository,
    this.onLaunchGame,
    this.onSpeak,
  });

  @override
  State<PlayedVocabularyScreen> createState() => _PlayedVocabularyScreenState();
}

class _PlayedVocabularyScreenState extends State<PlayedVocabularyScreen> {
  final TextEditingController _searchController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  Timer? _searchDebounce;

  PlayedVocabularyProvider? _ownedProvider;
  PlayedVocabularyProvider? _activeProvider;
  GamePronunciationService? _pronunciationService;
  bool _initialLoadTriggered = false;

  static const List<String> _fallbackTopics = [
    'daily',
    'travel',
    'business',
    'technology',
    'science',
    'education',
    'health',
  ];

  @override
  void initState() {
    super.initState();
    _scrollController.addListener(_onScroll);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final resolved = _resolveProvider();
    if (_activeProvider != resolved) {
      _activeProvider = resolved;
    }
    if (!_initialLoadTriggered && _activeProvider != null) {
      _initialLoadTriggered = true;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted) return;
        unawaited(_activeProvider!.loadHistory(reset: true));
      });
    }
  }

  PlayedVocabularyProvider _resolveProvider() {
    if (widget.provider != null) return widget.provider!;
    try {
      return Provider.of<PlayedVocabularyProvider>(context, listen: false);
    } catch (_) {
      _ownedProvider ??= PlayedVocabularyProvider(
        repository: widget.repository,
      );
      return _ownedProvider!;
    }
  }

  @override
  void dispose() {
    _searchDebounce?.cancel();
    _scrollController.removeListener(_onScroll);
    _scrollController.dispose();
    _searchController.dispose();
    _ownedProvider?.dispose();
    unawaited(_pronunciationService?.dispose());
    super.dispose();
  }

  Future<void> _speakCardWord(PlayedVocabularyEntry entry) async {
    final word = entry.word.trim();
    if (word.isEmpty) return;
    if (widget.onSpeak != null) {
      await widget.onSpeak!(word);
      return;
    }
    try {
      if (sl.isRegistered<VoiceRemoteDataSource>()) {
        _pronunciationService ??= GamePronunciationService(
          voiceDataSource: sl<VoiceRemoteDataSource>(),
        );
        await _pronunciationService!.play(
          text: word,
          playsLeft: 1,
          audioUrl: entry.audioUrl,
          onPlayingChanged: () {},
        );
        if (_pronunciationService!.lastError == null) return;
      }
      if (kIsWeb && WebTtsHelper.isSupported) {
        await WebTtsHelper.speak(word);
      }
    } catch (_) {
      if (kIsWeb && WebTtsHelper.isSupported) {
        await WebTtsHelper.speak(word);
      }
    }
  }

  void _onScroll() {
    if (!_scrollController.hasClients || _activeProvider == null) return;
    final pos = _scrollController.position;
    if (pos.pixels >= pos.maxScrollExtent - 240) {
      if (_activeProvider!.hasMore && !_activeProvider!.isLoadingMore) {
        unawaited(_activeProvider!.loadMore());
      }
    }
  }

  bool _isVi(BuildContext context) =>
      Localizations.maybeLocaleOf(context)?.languageCode == 'vi';

  String _l10n(BuildContext context, {required String en, required String vi}) =>
      _isVi(context) ? vi : en;

  void _onSearchChanged(String value, PlayedVocabularyProvider provider) {
    _searchDebounce?.cancel();
    _searchDebounce = Timer(const Duration(milliseconds: 300), () {
      if (mounted) {
        unawaited(provider.setSearchQuery(value));
      }
    });
  }

  Future<void> _launchReplayWithSelectedWords(
    BuildContext context,
    PlayedVocabularyProvider provider,
  ) async {
    final wordIds = provider.selectedWordIds;
    if (wordIds.isEmpty) return;

    final gameType = await _pickTargetGame(
      context,
      title: _l10n(
        context,
        en: 'Replay ${wordIds.length} Selected Words In',
        vi: 'Chọn trò chơi để chơi lại ${wordIds.length} từ đã chọn',
      ),
    );
    if (gameType == null || !context.mounted) return;

    _openGame(
      context,
      gameType,
      wordIds,
      mode: 'replay',
      level: provider.selectedCefrLevel,
      topic: provider.selectedTopic,
    );
  }

  void _launchSingleWordPractice(
    BuildContext context,
    GameType gameType,
    PlayedVocabularyEntry entry,
  ) {
    _openGame(
      context,
      gameType,
      [entry.stableWordId],
      mode: 'review',
      level: entry.cefrLevel,
      topic: entry.topics.isNotEmpty ? entry.topics.first : null,
    );
  }

  void _openGame(
    BuildContext context,
    GameType gameType,
    List<String> wordIds, {
    String mode = 'replay',
    String? level,
    String? topic,
  }) {
    if (widget.onLaunchGame != null) {
      widget.onLaunchGame!(
        context,
        gameType,
        wordIds,
        mode: mode,
        level: level,
        topic: topic,
      );
      return;
    }

    final screen = switch (gameType) {
      GameType.wordScramble => WordScrambleScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
      GameType.matching => MatchingGameScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
      GameType.spellingBee => SpellingBeeScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
      GameType.hangman => HangmanScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
      GameType.fillBlank => FillBlankScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
      GameType.grammarQuiz => GrammarQuizScreen(
        mode: mode,
        wordIds: wordIds,
        level: level,
        topic: topic,
      ),
    };
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => screen));
  }

  Future<GameType?> _pickTargetGame(
    BuildContext context, {
    required String title,
  }) {
    const vocabGames = [
      GameType.wordScramble,
      GameType.matching,
      GameType.spellingBee,
      GameType.hangman,
      GameType.fillBlank,
    ];
    return showModalBottomSheet<GameType>(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (sheetContext) {
        final u = sheetContext.universe;
        return Material(
          color: u.surface,
          shape: RoundedRectangleBorder(
            borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
            side: BorderSide(color: u.borderSubtle),
          ),
          clipBehavior: Clip.antiAlias,
          child: SafeArea(
            top: false,
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: Theme.of(sheetContext).textTheme.titleMedium
                        ?.copyWith(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w800,
                        ),
                  ),
                  const SizedBox(height: 10),
                  ...vocabGames.map(
                    (game) => ListTile(
                      key: ValueKey('played-vocab-pick-game-${game.apiKey}'),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 6),
                      leading: CircleAvatar(
                        backgroundColor: u.tealContainer,
                        foregroundColor: u.tealText,
                        child: Icon(game.icon, size: 20),
                      ),
                      title: Text(
                        game.displayName,
                        style: TextStyle(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      subtitle: Text(
                        game.description,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(color: u.textSecondary, fontSize: 12),
                      ),
                      trailing: Icon(
                        Icons.play_arrow_rounded,
                        color: u.tealText,
                      ),
                      onTap: () => Navigator.of(sheetContext).pop(game),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  String _categoryLabel(
    BuildContext context,
    PlayedVocabularyCategory category,
  ) {
    return switch (category) {
      PlayedVocabularyCategory.all => _l10n(
        context,
        en: 'All Played Words',
        vi: 'Tất cả từ đã chơi',
      ),
      PlayedVocabularyCategory.wrong => _l10n(
        context,
        en: 'Answered Wrong',
        vi: 'Từ trả lời sai',
      ),
      PlayedVocabularyCategory.unknown => _l10n(
        context,
        en: 'Not Yet Known',
        vi: 'Từ chưa thuộc',
      ),
      PlayedVocabularyCategory.known => _l10n(
        context,
        en: 'Known',
        vi: 'Từ đã thuộc',
      ),
      PlayedVocabularyCategory.needsReview => _l10n(
        context,
        en: 'Needs Review',
        vi: 'Từ cần ôn lại',
      ),
      PlayedVocabularyCategory.recent => _l10n(
        context,
        en: 'Recently Encountered',
        vi: 'Từ mới gặp gần đây',
      ),
      PlayedVocabularyCategory.byGame => _l10n(
        context,
        en: 'By Game',
        vi: 'Theo trò chơi',
      ),
      PlayedVocabularyCategory.byCefr => _l10n(
        context,
        en: 'By CEFR Level',
        vi: 'Theo cấp độ CEFR',
      ),
      PlayedVocabularyCategory.byTopic => _l10n(
        context,
        en: 'By Topic',
        vi: 'Theo chủ đề',
      ),
    };
  }

  String _sortLabel(BuildContext context, PlayedVocabularySort sort) {
    return switch (sort) {
      PlayedVocabularySort.recent => _l10n(
        context,
        en: 'Recent',
        vi: 'Gần đây',
      ),
      PlayedVocabularySort.mostMissed => _l10n(
        context,
        en: 'Most Missed',
        vi: 'Hay sai nhất',
      ),
      PlayedVocabularySort.alpha => 'A-Z',
    };
  }

  String _gameLabel(String apiKey) {
    for (final g in GameType.values) {
      if (g.apiKey == apiKey) return g.displayName;
    }
    return apiKey;
  }

  @override
  Widget build(BuildContext context) {
    final provider = _activeProvider ?? _resolveProvider();
    return ChangeNotifierProvider<PlayedVocabularyProvider>.value(
      value: provider,
      child: Consumer<PlayedVocabularyProvider>(
        builder: (context, p, _) {
          final u = context.universe;
          return Scaffold(
            backgroundColor: u.scaffoldBackground,
            appBar: AppBar(
              backgroundColor: u.surface,
              foregroundColor: u.textPrimary,
              elevation: 0,
              scrolledUnderElevation: 1,
              title: Text(
                _l10n(
                  context,
                  en: 'My Played Vocabulary',
                  vi: 'Từ vựng đã từng chơi',
                ),
                style: TextStyle(
                  color: u.textPrimary,
                  fontWeight: FontWeight.w800,
                ),
              ),
              actions: [
                TextButton.icon(
                  key: const ValueKey('played-vocab-selection-toggle'),
                  onPressed: p.items.isEmpty
                      ? null
                      : () => p.toggleSelectionMode(),
                  icon: Icon(
                    p.isSelectionMode
                        ? Icons.close_rounded
                        : Icons.checklist_rounded,
                    size: 18,
                  ),
                  label: Text(
                    p.isSelectionMode
                        ? _l10n(context, en: 'Cancel', vi: 'Hủy chọn')
                        : _l10n(context, en: 'Select', vi: 'Chọn từ'),
                  ),
                  style: TextButton.styleFrom(
                    foregroundColor: p.isSelectionMode ? u.coralText : u.tealText,
                  ),
                ),
                const SizedBox(width: 8),
              ],
            ),
            body: Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 1180),
                child: RefreshIndicator(
                  onRefresh: () => p.loadHistory(reset: true),
                  child: CustomScrollView(
                    controller: _scrollController,
                    physics: const AlwaysScrollableScrollPhysics(),
                    slivers: [
                      SliverToBoxAdapter(
                        child: Padding(
                          padding: const EdgeInsets.fromLTRB(16, 10, 16, 6),
                          child: _buildHeaderBanner(context, p),
                        ),
                      ),
                      SliverToBoxAdapter(
                        child: Padding(
                          padding: const EdgeInsets.fromLTRB(16, 2, 16, 6),
                          child: _buildSearchAndSortBar(context, p),
                        ),
                      ),
                      SliverToBoxAdapter(
                        child: Padding(
                          padding: const EdgeInsets.fromLTRB(16, 2, 16, 6),
                          child: _buildCategoryChips(context, p),
                        ),
                      ),
                      if (_shouldShowSubFacetBar(p))
                        SliverToBoxAdapter(
                          child: Padding(
                            padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
                            child: _buildSubFacetBar(context, p),
                          ),
                        ),
                      if (p.isSelectionMode)
                        SliverToBoxAdapter(
                          child: Padding(
                            padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
                            child: _buildSelectionBar(context, p),
                          ),
                        ),
                      if (p.errorMessage != null && p.items.isNotEmpty)
                        SliverToBoxAdapter(
                          child: Padding(
                            padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
                            child: _buildErrorNotice(context, p),
                          ),
                        ),
                      if (p.isLoading && p.items.isEmpty)
                        const SliverToBoxAdapter(
                          child: Padding(
                            padding: EdgeInsets.symmetric(vertical: 64),
                            child: Center(child: CircularProgressIndicator()),
                          ),
                        )
                      else if (p.errorMessage != null && p.items.isEmpty)
                        SliverToBoxAdapter(
                          child: EmptyStateWidget(
                            icon: Icons.refresh_rounded,
                            iconSize: 64,
                            title: _l10n(
                              context,
                              en: 'Unable to load played vocabulary',
                              vi: 'Không thể tải lịch sử từ vựng',
                            ),
                            description: p.errorMessage,
                            actionLabel: _l10n(
                              context,
                              en: 'Retry',
                              vi: 'Thử lại',
                            ),
                            onAction: () => p.loadHistory(reset: true),
                            scene: LexiIllustrationSceneType.emptyOrbit,
                          ),
                        )
                      else if (p.items.isEmpty)
                        SliverToBoxAdapter(
                          child: _buildEmptyState(context, p),
                        )
                      else
                        _buildResponsiveCardSliver(context, p),
                      if (p.hasMore && p.items.isNotEmpty)
                        SliverToBoxAdapter(
                          child: Padding(
                            padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
                            child: Center(
                              child: p.isLoadingMore
                                  ? const CircularProgressIndicator()
                                  : OutlinedButton.icon(
                                      onPressed: () => p.loadMore(),
                                      icon: const Icon(
                                        Icons.expand_more_rounded,
                                      ),
                                      label: Text(
                                        _l10n(
                                          context,
                                          en: 'Load more words',
                                          vi: 'Tải thêm từ vựng',
                                        ),
                                      ),
                                    ),
                            ),
                          ),
                        )
                      else
                        const SliverToBoxAdapter(child: SizedBox(height: 24)),
                    ],
                  ),
                ),
              ),
            ),
            bottomNavigationBar: p.selectedCount > 0
                ? _buildReplayBottomBar(context, p)
                : null,
          );
        },
      ),
    );
  }

  Widget _buildHeaderBanner(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    final totalAll = p.countForCategory(PlayedVocabularyCategory.all);
    final wrongCount = p.countForCategory(PlayedVocabularyCategory.wrong);
    final knownCount = p.countForCategory(PlayedVocabularyCategory.known);

    final banner = LexiIllustratedBanner(
      key: const ValueKey('played-vocab-hero-banner'),
      scene: LexiIllustrationSceneType.gamesPractice,
      badgeLabel: _l10n(
        context,
        en: 'Persistent Word Bank',
        vi: 'Kho từ vựng qua Game',
      ),
      badgeIcon: Icons.auto_awesome_rounded,
      title: _l10n(
        context,
        en: 'Review & Replay Words You Encountered',
        vi: 'Từ vựng đã từng chơi & Ôn tập thông minh',
      ),
      description: _l10n(
        context,
        en: 'Every word from mini-games is tracked separately from your SM-2 schedule. Filter weak words and replay them anytime.',
        vi: 'Mỗi từ bạn gặp trong các trò chơi đều được lưu riêng theo tài khoản. Lọc từ hay sai, đánh dấu đã thuộc hoặc chọn bộ từ để chơi lại.',
      ),
      compact: true,
      illustrationWidth: 200,
      illustrationHeight: 112,
      descriptionMaxLines: 2,
      metrics: [
        _BannerMetricPill(
          label: _l10n(
            context,
            en: '$totalAll words played',
            vi: '$totalAll từ đã chơi',
          ),
          icon: Icons.library_books_rounded,
          color: u.tealText,
          bg: u.tealContainer,
        ),
        _BannerMetricPill(
          label: _l10n(
            context,
            en: '$wrongCount missed',
            vi: '$wrongCount hay sai',
          ),
          icon: Icons.error_outline_rounded,
          color: u.coralText,
          bg: u.coralContainer,
        ),
        _BannerMetricPill(
          label: _l10n(
            context,
            en: '$knownCount known',
            vi: '$knownCount đã thuộc',
          ),
          icon: Icons.verified_rounded,
          color: u.violetText,
          bg: u.violetContainer,
        ),
      ],
    );

    if (!u.isChristmasWinter) return banner;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        ChristmasFeatureCard(
          icon: Icons.ac_unit_rounded,
          badgeLabel: _l10n(
            context,
            en: 'Winter Word Review',
            vi: 'Ôn tập mùa đông',
          ),
          title: _l10n(
            context,
            en: 'Lexi Seasonal Word Bank',
            vi: 'Kho từ vựng mùa đông cùng Lexi',
          ),
          subtitle: _l10n(
            context,
            en: 'Pick weak words and replay a festive mini-game round.',
            vi: 'Chọn từ hay sai hoặc chưa thuộc để luyện lại cùng Lexi.',
          ),
          accentColor: u.isChristmasWinter ? u.teal : u.pineGreen,
          containerColor: u.isChristmasWinter
              ? u.tealContainer
              : u.pineGreenContainer,
          trailing: const OtterMascotWidget(
            expression: OtterExpression.encouraging,
            santaCostume: true,
            size: 46,
          ),
        ),
        const SizedBox(height: 10),
        banner,
      ],
    );
  }

  Widget _buildSearchAndSortBar(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;

    final searchField = TextField(
      key: const ValueKey('played-vocab-search-field'),
      controller: _searchController,
      onChanged: (v) => _onSearchChanged(v, p),
      onSubmitted: (v) {
        _searchDebounce?.cancel();
        unawaited(p.setSearchQuery(v));
      },
      decoration: InputDecoration(
        hintText: _l10n(
          context,
          en: 'Search word, meaning, or topic...',
          vi: 'Tìm theo từ, nghĩa tiếng Việt, chủ đề...',
        ),
        prefixIcon: Icon(Icons.search_rounded, color: u.textMuted),
        suffixIcon: _searchController.text.isNotEmpty || p.searchQuery.isNotEmpty
            ? IconButton(
                tooltip: _l10n(context, en: 'Clear', vi: 'Xóa'),
                onPressed: () {
                  _searchDebounce?.cancel();
                  _searchController.clear();
                  unawaited(p.setSearchQuery(''));
                },
                icon: Icon(Icons.clear_rounded, color: u.textMuted),
              )
            : null,
        filled: true,
        fillColor: u.surface,
        contentPadding: const EdgeInsets.symmetric(
          horizontal: 14,
          vertical: 12,
        ),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: u.borderSubtle),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: u.borderSubtle),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: u.teal, width: 1.5),
        ),
      ),
    );

    final sortDropdown = Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: u.borderSubtle),
      ),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<PlayedVocabularySort>(
          key: const ValueKey('played-vocab-sort-dropdown'),
          value: p.sort,
          icon: Icon(Icons.sort_rounded, color: u.tealText, size: 20),
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
            color: u.textPrimary,
            fontWeight: FontWeight.w600,
          ),
          dropdownColor: u.surfaceElevated,
          onChanged: (nextSort) {
            if (nextSort != null) {
              unawaited(p.setSort(nextSort));
            }
          },
          items: PlayedVocabularySort.values
              .map(
                (sort) => DropdownMenuItem<PlayedVocabularySort>(
                  value: sort,
                  child: Text(_sortLabel(context, sort)),
                ),
              )
              .toList(),
        ),
      ),
    );

    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth < 560) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              searchField,
              const SizedBox(height: 10),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Flexible(
                    child: Text(
                      _l10n(
                        context,
                        en: '${p.total} matching words',
                        vi: '${p.total} từ phù hợp',
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: u.textSecondary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  sortDropdown,
                ],
              ),
            ],
          );
        }
        return Row(
          children: [
            Expanded(child: searchField),
            const SizedBox(width: 12),
            sortDropdown,
          ],
        );
      },
    );
  }

  Widget _buildCategoryChips(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: PlayedVocabularyCategory.values.map((category) {
        final selected = p.activeCategory == category;
        final label = _categoryLabel(context, category);
        final hasNumericCount =
            category != PlayedVocabularyCategory.byGame &&
            category != PlayedVocabularyCategory.byCefr &&
            category != PlayedVocabularyCategory.byTopic &&
            p.countsByCategory.isNotEmpty;
        final count = hasNumericCount ? p.countForCategory(category) : null;

        return ChoiceChip(
          key: ValueKey('played-vocab-cat-${category.name}'),
          selected: selected,
          showCheckmark: false,
          label: Text(count != null ? '$label ($count)' : label),
          selectedColor: u.tealContainer,
          backgroundColor: u.surface,
          side: BorderSide(
            color: selected ? u.teal : u.borderSubtle,
            width: selected ? 1.5 : 1,
          ),
          labelStyle: TextStyle(
            color: selected ? u.tealText : u.textSecondary,
            fontWeight: selected ? FontWeight.w700 : FontWeight.w600,
            fontSize: 13,
          ),
          onSelected: (_) => unawaited(p.selectCategory(category)),
        );
      }).toList(),
    );
  }

  bool _shouldShowSubFacetBar(PlayedVocabularyProvider p) {
    return p.activeCategory == PlayedVocabularyCategory.byGame ||
        p.activeCategory == PlayedVocabularyCategory.byCefr ||
        p.activeCategory == PlayedVocabularyCategory.byTopic ||
        p.selectedGameType != null ||
        p.selectedCefrLevel != null ||
        p.selectedTopic != null;
  }

  Widget _buildSubFacetBar(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    final showGame =
        p.activeCategory == PlayedVocabularyCategory.byGame ||
        p.selectedGameType != null;
    final showCefr =
        p.activeCategory == PlayedVocabularyCategory.byCefr ||
        p.selectedCefrLevel != null;
    final showTopic =
        p.activeCategory == PlayedVocabularyCategory.byTopic ||
        p.selectedTopic != null;

    final topics = p.availableTopics.isNotEmpty
        ? p.availableTopics
        : _fallbackTopics;

    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: u.surfaceAlt,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: u.borderSubtle),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (showGame) ...[
            Text(
              _l10n(context, en: 'Filter by Game', vi: 'Chọn trò chơi'),
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: u.textSecondary,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Wrap(
              spacing: 8,
              runSpacing: 6,
              children: [
                FilterChip(
                  label: Text(_l10n(context, en: 'All Games', vi: 'Tất cả')),
                  selected: p.selectedGameType == null,
                  onSelected: (_) => unawaited(p.setGameTypeFilter(null)),
                ),
                ...p.availableGameTypes.map(
                  (gameKey) => FilterChip(
                    key: ValueKey('played-vocab-game-$gameKey'),
                    label: Text(_gameLabel(gameKey)),
                    selected: p.selectedGameType == gameKey,
                    onSelected: (selected) => unawaited(
                      p.setGameTypeFilter(selected ? gameKey : null),
                    ),
                  ),
                ),
              ],
            ),
          ],
          if (showCefr) ...[
            if (showGame) const SizedBox(height: 10),
            Text(
              _l10n(
                context,
                en: 'Filter by CEFR Level',
                vi: 'Chọn cấp độ CEFR',
              ),
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: u.textSecondary,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Wrap(
              spacing: 8,
              runSpacing: 6,
              children: [
                FilterChip(
                  label: Text(_l10n(context, en: 'All Levels', vi: 'Tất cả')),
                  selected: p.selectedCefrLevel == null,
                  onSelected: (_) => unawaited(p.setCefrLevelFilter(null)),
                ),
                ...p.availableCefrLevels.map(
                  (level) => FilterChip(
                    key: ValueKey('played-vocab-cefr-$level'),
                    label: Text(level),
                    selected: p.selectedCefrLevel == level,
                    onSelected: (selected) => unawaited(
                      p.setCefrLevelFilter(selected ? level : null),
                    ),
                  ),
                ),
              ],
            ),
          ],
          if (showTopic) ...[
            if (showGame || showCefr) const SizedBox(height: 10),
            Text(
              _l10n(context, en: 'Filter by Topic', vi: 'Chọn chủ đề'),
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: u.textSecondary,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Wrap(
              spacing: 8,
              runSpacing: 6,
              children: [
                FilterChip(
                  label: Text(_l10n(context, en: 'All Topics', vi: 'Tất cả')),
                  selected: p.selectedTopic == null,
                  onSelected: (_) => unawaited(p.setTopicFilter(null)),
                ),
                ...topics.map(
                  (topic) => FilterChip(
                    key: ValueKey('played-vocab-topic-$topic'),
                    label: Text(topic),
                    selected: p.selectedTopic == topic,
                    onSelected: (selected) =>
                        unawaited(p.setTopicFilter(selected ? topic : null)),
                  ),
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildSelectionBar(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: u.tealContainer,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: u.teal.withValues(alpha: 0.35)),
      ),
      child: Wrap(
        spacing: 10,
        runSpacing: 8,
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          Text(
            _l10n(
              context,
              en: '${p.selectedCount} word(s) selected for replay',
              vi: 'Đã chọn ${p.selectedCount} từ để chơi lại',
            ),
            style: TextStyle(
              color: u.tealText,
              fontWeight: FontWeight.w700,
            ),
          ),
          Wrap(
            spacing: 8,
            children: [
              TextButton(
                onPressed: p.items.isEmpty ? null : p.selectAllLoaded,
                child: Text(
                  _l10n(context, en: 'Select All', vi: 'Chọn tất cả'),
                ),
              ),
              TextButton(
                onPressed: p.selectedCount == 0 ? null : p.clearSelection,
                child: Text(
                  _l10n(context, en: 'Clear', vi: 'Bỏ chọn'),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildErrorNotice(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: u.coralContainer,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Icon(Icons.warning_amber_rounded, color: u.coralText, size: 18),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              p.errorMessage ?? '',
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: TextStyle(color: u.coralText, fontSize: 12),
            ),
          ),
          TextButton(
            onPressed: () => p.loadHistory(reset: true),
            child: Text(_l10n(context, en: 'Retry', vi: 'Thử lại')),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyState(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    final hasFilter =
        p.activeCategory != PlayedVocabularyCategory.all ||
        p.hasActiveSecondaryFilters;
    final title = hasFilter
        ? _l10n(
            context,
            en: 'No matching words found',
            vi: 'Không tìm thấy từ phù hợp',
          )
        : _l10n(
            context,
            en: 'No played vocabulary yet',
            vi: 'Chưa có từ vựng đã từng chơi',
          );
    final description = hasFilter
        ? _l10n(
            context,
            en: 'Try clearing some filters or searching with a different keyword.',
            vi: 'Thử xóa bớt bộ lọc hoặc nhập từ khóa khác để tìm lại.',
          )
        : _l10n(
            context,
            en: 'Play Word Scramble, Matching, Spelling Bee, Hangman, or Fill in the Blank to build your personal word history.',
            vi: 'Hãy chơi một vòng Word Scramble, Matching, Spelling Bee, Hangman hoặc Fill in the Blank để lưu các từ bạn đã gặp tại đây.',
          );
    final actionLabel = hasFilter
        ? _l10n(context, en: 'Clear Filters', vi: 'Xóa bộ lọc')
        : _l10n(context, en: 'Play a Game', vi: 'Chơi game ngay');
    final actionIcon = hasFilter
        ? Icons.filter_alt_off_rounded
        : Icons.sports_esports_rounded;

    void handleAction() {
      if (hasFilter) {
        _searchController.clear();
        unawaited(p.clearAllFilters());
      } else {
        _openGame(context, GameType.wordScramble, const [], mode: 'new');
      }
    }

    if (u.isChristmasWinter) {
      return WinterEmptyState(
        title: title,
        description: description,
        actionLabel: actionLabel,
        actionIcon: actionIcon,
        onAction: handleAction,
        mascotExpression: OtterExpression.encouraging,
        santaCostume: true,
      );
    }

    return EmptyStateWidget(
      icon: actionIcon,
      iconSize: 64,
      title: title,
      description: description,
      actionLabel: actionLabel,
      onAction: handleAction,
      scene: LexiIllustrationSceneType.emptyOrbit,
    );
  }

  Widget _buildResponsiveCardSliver(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    return SliverLayoutBuilder(
      builder: (context, constraints) {
        final width = constraints.crossAxisExtent;
        final columns = width >= 1060
            ? 3
            : width >= 660
            ? 2
            : 1;
        final rowCount = (p.items.length / columns).ceil();

        return SliverPadding(
          padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
          sliver: SliverList.builder(
            itemCount: rowCount,
            itemBuilder: (context, rowIndex) {
              final start = rowIndex * columns;
              return Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: List.generate(columns, (colIndex) {
                    final itemIndex = start + colIndex;
                    if (itemIndex >= p.items.length) {
                      return const Expanded(child: SizedBox.shrink());
                    }
                    final entry = p.items[itemIndex];
                    return Expanded(
                      child: Padding(
                        padding: EdgeInsets.only(
                          right: colIndex < columns - 1 ? 12 : 0,
                        ),
                        child: _PlayedVocabularyCard(
                          key: ValueKey('played-vocab-card-${entry.stableWordId}'),
                          entry: entry,
                          isSelectionMode: p.isSelectionMode,
                          isSelected: p.selectedEntryIds.contains(entry.entryId),
                          isMutating: p.isMutating(entry.entryId),
                          isVi: _isVi(context),
                          onTap: () {
                            if (p.isSelectionMode) {
                              p.toggleSelected(entry.entryId);
                            } else {
                              unawaited(
                                showPlayedVocabularyDetailSheet(
                                  context,
                                  entry: entry,
                                  provider: p,
                                  onSpeak: widget.onSpeak,
                                  onPracticeInGame: (gameType, targetEntry) =>
                                      _launchSingleWordPractice(
                                        context,
                                        gameType,
                                        targetEntry,
                                      ),
                                ),
                              );
                            }
                          },
                          onLongPress: () => p.toggleSelected(entry.entryId),
                          onToggleSelected: () => p.toggleSelected(entry.entryId),
                          onToggleKnown: () => unawaited(p.toggleKnownState(entry)),
                          onSpeakWord: () => unawaited(_speakCardWord(entry)),
                        ),
                      ),
                    );
                  }),
                ),
              );
            },
          ),
        );
      },
    );
  }

  Widget _buildReplayBottomBar(
    BuildContext context,
    PlayedVocabularyProvider p,
  ) {
    final u = context.universe;
    return SafeArea(
      top: false,
      child: Container(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
        decoration: BoxDecoration(
          color: u.surface,
          border: Border(top: BorderSide(color: u.borderSubtle)),
          boxShadow: [
            BoxShadow(
              color: u.shadowColor,
              blurRadius: 12,
              offset: const Offset(0, -4),
            ),
          ],
        ),
        child: Center(
          heightFactor: 1,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 1180),
            child: LayoutBuilder(
              builder: (context, constraints) {
                final narrow = constraints.maxWidth < 460;
                final button = FilledButton.icon(
                  key: const ValueKey('played-vocab-replay-selected-btn'),
                  onPressed: () => _launchReplayWithSelectedWords(context, p),
                  icon: const Icon(Icons.replay_rounded),
                  label: Text(
                    _l10n(
                      context,
                      en: 'Replay Selected Words (${p.selectedCount})',
                      vi: 'Chơi lại với bộ từ đã chọn (${p.selectedCount})',
                    ),
                  ),
                  style: FilledButton.styleFrom(
                    backgroundColor: u.teal,
                    foregroundColor: u.onTeal,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 18,
                      vertical: 13,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                );
                if (narrow) {
                  return SizedBox(width: double.infinity, child: button);
                }
                return Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: Text(
                        _l10n(
                          context,
                          en: '${p.selectedCount} word(s) ready to replay',
                          vi: 'Đã chọn ${p.selectedCount} từ sẵn sàng luyện lại',
                        ),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                    const SizedBox(width: 12),
                    button,
                  ],
                );
              },
            ),
          ),
        ),
      ),
    );
  }
}

class _PlayedVocabularyCard extends StatelessWidget {
  final PlayedVocabularyEntry entry;
  final bool isSelectionMode;
  final bool isSelected;
  final bool isMutating;
  final bool isVi;
  final VoidCallback onTap;
  final VoidCallback onLongPress;
  final VoidCallback onToggleSelected;
  final VoidCallback onToggleKnown;
  final VoidCallback onSpeakWord;

  const _PlayedVocabularyCard({
    super.key,
    required this.entry,
    required this.isSelectionMode,
    required this.isSelected,
    required this.isMutating,
    required this.isVi,
    required this.onTap,
    required this.onLongPress,
    required this.onToggleSelected,
    required this.onToggleKnown,
    required this.onSpeakWord,
  });

  String _l10n(String en, String vi) => isVi ? vi : en;

  String _gameShortLabel(String? apiKey) {
    if (apiKey == null || apiKey.isEmpty) return '';
    for (final g in GameType.values) {
      if (g.apiKey == apiKey) return g.displayName;
    }
    return apiKey;
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final theme = Theme.of(context);
    final isKnown = entry.isKnown;

    return Material(
      color: isSelected ? u.tealContainer.withValues(alpha: 0.45) : u.surface,
      borderRadius: BorderRadius.circular(18),
      child: InkWell(
        onTap: onTap,
        onLongPress: onLongPress,
        borderRadius: BorderRadius.circular(18),
        child: Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(18),
            border: Border.all(
              color: isSelected ? u.teal : u.borderSubtle,
              width: isSelected ? 1.8 : 1,
            ),
            boxShadow: [
              BoxShadow(
                color: u.shadowColor,
                blurRadius: 10,
                offset: const Offset(0, 3),
              ),
            ],
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (isSelectionMode)
                    Padding(
                      padding: const EdgeInsets.only(right: 6),
                      child: Checkbox(
                        value: isSelected,
                        onChanged: (_) => onToggleSelected(),
                        activeColor: u.teal,
                        visualDensity: VisualDensity.compact,
                      ),
                    ),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Flexible(
                              child: Text(
                                entry.word,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: theme.textTheme.titleMedium?.copyWith(
                                  color: u.textPrimary,
                                  fontWeight: FontWeight.w800,
                                ),
                              ),
                            ),
                            const SizedBox(width: 6),
                            _MiniBadge(
                              label: entry.cefrLevel,
                              bg: u.tealContainer,
                              fg: u.tealText,
                            ),
                          ],
                        ),
                        if (entry.ipa.isNotEmpty ||
                            entry.partOfSpeech.isNotEmpty) ...[
                          const SizedBox(height: 3),
                          Text(
                            [
                              if (entry.ipa.isNotEmpty) entry.ipa,
                              if (entry.partOfSpeech.isNotEmpty)
                                entry.partOfSpeech,
                            ].join(' · '),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: u.violetText,
                              fontWeight: FontWeight.w600,
                              fontFamilyFallback: const [
                                'Noto Sans',
                                'Segoe UI',
                                'Roboto',
                                'Arial',
                                'sans-serif',
                              ],
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                  const SizedBox(width: 4),
                  IconButton(
                    key: ValueKey('played-vocab-speak-btn-${entry.stableWordId}'),
                    tooltip: _l10n('Pronounce', 'Phát âm'),
                    onPressed: onSpeakWord,
                    icon: Icon(
                      Icons.volume_up_rounded,
                      color: u.tealText,
                      size: 20,
                    ),
                    visualDensity: VisualDensity.compact,
                    padding: EdgeInsets.zero,
                    constraints: const BoxConstraints(
                      minWidth: 30,
                      minHeight: 30,
                    ),
                  ),
                  const SizedBox(width: 2),
                  IconButton(
                    key: ValueKey('played-vocab-known-btn-${entry.stableWordId}'),
                    tooltip: isKnown
                        ? _l10n('Known', 'Đã thuộc')
                        : _l10n('Mark as Known', 'Đánh dấu Đã thuộc'),
                    onPressed: isMutating ? null : onToggleKnown,
                    icon: Icon(
                      isKnown
                          ? Icons.check_circle_rounded
                          : Icons.radio_button_unchecked_rounded,
                      color: isKnown ? u.tealText : u.textMuted,
                      size: 22,
                    ),
                    visualDensity: VisualDensity.compact,
                    padding: EdgeInsets.zero,
                    constraints: const BoxConstraints(
                      minWidth: 32,
                      minHeight: 32,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                entry.vietnameseTranslation.isNotEmpty
                    ? entry.vietnameseTranslation
                    : entry.definition,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: u.textSecondary,
                  height: 1.35,
                ),
              ),
              const SizedBox(height: 10),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  _MiniBadge(
                    label:
                        '${entry.correctAttempts}/${entry.totalEncounters} ${_l10n('correct', 'đúng')}',
                    bg: u.surfaceAlt,
                    fg: u.textSecondary,
                  ),
                  if (entry.incorrectAttempts > 0)
                    _MiniBadge(
                      label:
                          '${entry.incorrectAttempts} ${_l10n('wrong', 'sai')}',
                      bg: u.coralContainer,
                      fg: u.coralText,
                    ),
                  if (entry.lastGameType != null)
                    _MiniBadge(
                      label: _gameShortLabel(entry.lastGameType),
                      bg: u.surfaceAlt,
                      fg: u.textMuted,
                    ),
                  if (entry.inReviewQueue)
                    _MiniBadge(
                      label: 'SM-2',
                      bg: u.violetContainer,
                      fg: u.violetText,
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _MiniBadge extends StatelessWidget {
  final String label;
  final Color bg;
  final Color fg;

  const _MiniBadge({
    required this.label,
    required this.bg,
    required this.fg,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: TextStyle(
          color: fg,
          fontSize: 11,
          fontWeight: FontWeight.w700,
        ),
      ),
    );
  }
}

class _BannerMetricPill extends StatelessWidget {
  final String label;
  final IconData icon;
  final Color color;
  final Color bg;

  const _BannerMetricPill({
    required this.label,
    required this.icon,
    required this.color,
    required this.bg,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: color),
          const SizedBox(width: 5),
          Text(
            label,
            style: TextStyle(
              color: color,
              fontSize: 12,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}
