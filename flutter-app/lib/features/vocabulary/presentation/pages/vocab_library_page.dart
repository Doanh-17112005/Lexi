import 'dart:async';
import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/core/widgets/app_back_button.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/vocabulary/data/models/vocabulary_tags.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/vocab_provider.dart';
import 'package:lexilingo_app/features/vocabulary/domain/entities/vocab_word.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/widgets/vocab_word_detail_sheet.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/flashcard_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/flashcard_review_screen.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/providers/quiz_provider.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/screens/quiz_review_screen.dart';
import 'package:lexilingo_app/features/games/presentation/screens/played_vocabulary_screen.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:lexilingo_app/features/vocabulary/vocabulary_di.dart'
    as vocab_di;

/// Review modes offered before launching a deck/topic study session.
enum _ReviewMode { quiz, flashcards }

class VocabLibraryPage extends StatefulWidget {
  const VocabLibraryPage({super.key});

  @override
  State<VocabLibraryPage> createState() => _VocabLibraryPageState();
}

class _VocabLibraryPageState extends State<VocabLibraryPage> {
  final TextEditingController _searchController = TextEditingController();
  final ScrollController _wordsScrollController = ScrollController();
  final GlobalKey _wordsFilterAnchorKey = GlobalKey();

  bool _isVi(BuildContext context) =>
      Localizations.maybeLocaleOf(context)?.languageCode == 'vi';

  void _scrollToWordsSection() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final anchorContext = _wordsFilterAnchorKey.currentContext;
      if (!mounted || anchorContext == null) return;
      Scrollable.ensureVisible(
        anchorContext,
        duration: const Duration(milliseconds: 280),
        curve: Curves.easeOutCubic,
      );
    });
  }

  @override
  void initState() {
    super.initState();
    _wordsScrollController.addListener(_onWordsScroll);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final provider = context.read<VocabProvider>();
      unawaited(provider.loadWords());
      unawaited(provider.loadDecks());
      unawaited(provider.loadStats());
    });
  }

  @override
  void dispose() {
    _wordsScrollController.removeListener(_onWordsScroll);
    _wordsScrollController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  void _onWordsScroll() {
    if (!_wordsScrollController.hasClients) return;
    final position = _wordsScrollController.position;
    if (position.pixels >= position.maxScrollExtent - 200) {
      unawaited(context.read<VocabProvider>().loadMoreWords());
    }
  }

  static const Map<String, _TagMeta> _tagMeta = {
    'general': _TagMeta(
      labelKey: 'vocabulary.topicGeneral',
      icon: Icons.hearing_rounded,
    ),
    'travel': _TagMeta(labelKey: 'vocabulary.topicTravel', icon: Icons.flight),
    'business': _TagMeta(
      labelKey: 'vocabulary.topicBusiness',
      icon: Icons.work,
    ),
    'daily': _TagMeta(
      labelKey: 'vocabulary.topicDailyLife',
      icon: Icons.coffee,
    ),
    'science': _TagMeta(
      labelKey: 'vocabulary.topicScience',
      icon: Icons.science_rounded,
    ),
    'technology': _TagMeta(
      labelKey: 'vocabulary.topicTechnology',
      icon: Icons.devices_rounded,
    ),
    'ielts': _TagMeta(
      labelKey: 'vocabulary.tagIelts',
      icon: Icons.school_rounded,
    ),
    'academic': _TagMeta(
      labelKey: 'vocabulary.tagAcademic',
      icon: Icons.menu_book_rounded,
    ),
    'health': _TagMeta(
      labelKey: 'vocabulary.tagHealth',
      icon: Icons.health_and_safety_rounded,
    ),
    'food': _TagMeta(
      labelKey: 'vocabulary.tagFood',
      icon: Icons.restaurant_rounded,
    ),
    'sports': _TagMeta(
      labelKey: 'vocabulary.tagSports',
      icon: Icons.sports_rounded,
    ),
    'daily_life': _TagMeta(
      labelKey: 'vocabulary.topicDailyLife',
      icon: Icons.coffee_rounded,
    ),
    'government': _TagMeta(
      labelKey: 'vocabulary.tagGovernment',
      icon: Icons.gavel_rounded,
    ),
    'economics': _TagMeta(
      labelKey: 'vocabulary.tagEconomics',
      icon: Icons.monetization_on_rounded,
    ),
    'education': _TagMeta(
      labelKey: 'vocabulary.tagEducation',
      icon: Icons.school_rounded,
    ),
    'lesson': _TagMeta(
      labelKey: 'vocabulary.tagLesson',
      icon: Icons.import_contacts_rounded,
    ),
    'philosophy': _TagMeta(
      labelKey: 'vocabulary.tagPhilosophy',
      icon: Icons.psychology_rounded,
    ),
    'basic_200': _TagMeta(
      labelKey: 'vocabulary.tagBasic200',
      icon: Icons.star_outline_rounded,
    ),
    'nature': _TagMeta(
      labelKey: 'vocabulary.tagNature',
      icon: Icons.nature_people_rounded,
    ),
    'core-vocab': _TagMeta(
      labelKey: 'vocabulary.tagCore',
      icon: Icons.grade_rounded,
    ),
    'auto': _TagMeta(labelKey: 'vocabulary.tagAuto', icon: Icons.bolt_rounded),
    'crawl': _TagMeta(
      labelKey: 'vocabulary.tagCrawl',
      icon: Icons.download_rounded,
    ),
    'society': _TagMeta(
      labelKey: 'vocabulary.tagSociety',
      icon: Icons.people_rounded,
    ),
    'seed': _TagMeta(labelKey: 'vocabulary.tagSeed', icon: Icons.spa_rounded),
    'history': _TagMeta(
      labelKey: 'vocabulary.tagHistory',
      icon: Icons.history_edu_rounded,
    ),
  };

  @override
  Widget build(BuildContext context) {
    final vocabProvider = Provider.of<VocabProvider>(context);
    final List<VocabWord> words = vocabProvider.filteredWords;
    final u = context.universe;
    final tabAccent = u.isChristmasWinter ? u.teal : AppColors.primary;

    return DefaultTabController(
      length: 2,
      child: Scaffold(
        backgroundColor: u.isChristmasWinter ? Colors.transparent : null,
        appBar: AppBar(
          title: Text('vocabulary.library'.tr()),
          centerTitle: true,
          leading: AppBackButton(
            onPressed: () => Navigator.pop(context),
            icon: Icons.arrow_back_ios,
            color: tabAccent,
          ),
          actions: [
            GestureDetector(
              onTap: () => _showAddWordDialog(context, vocabProvider),
              child: Container(
                margin: const EdgeInsets.only(right: 16),
                child: Icon(
                  Icons.add_circle,
                  color: tabAccent,
                  size: 28,
                ),
              ),
            ),
          ],
          bottom: TabBar(
            indicatorColor: tabAccent,
            labelColor: tabAccent,
            unselectedLabelColor:
                Theme.of(context).colorScheme.onSurfaceVariant,
            labelStyle: const TextStyle(fontWeight: FontWeight.bold),
            tabs: [
              Tab(
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.list_alt_rounded, size: 20),
                    const SizedBox(width: 6),
                    Flexible(
                      child: Text(
                        'vocabulary.tabWords'.tr(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              ),
              Tab(
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.style_outlined, size: 20),
                    const SizedBox(width: 6),
                    Flexible(
                      child: Text(
                        'vocabulary.tabTopics'.tr(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            // Tab 1: Words & Illustrated Discovery
            RefreshIndicator(
              onRefresh: () => vocabProvider.loadWords(force: true),
              child: CustomScrollView(
                controller: _wordsScrollController,
                physics: const AlwaysScrollableScrollPhysics(),
                slivers: [
                  SliverToBoxAdapter(
                    child: _buildSearchBar(context, vocabProvider),
                  ),
                  SliverToBoxAdapter(
                    child: _buildDiscoverySection(context, vocabProvider),
                  ),
                  SliverToBoxAdapter(
                    key: _wordsFilterAnchorKey,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        _buildLevelFilterBar(context, vocabProvider),
                        _buildTopicFilterBar(context, vocabProvider),
                        _buildCollectionFilterBar(context, vocabProvider),
                        _buildWordsHeader(context, vocabProvider, words),
                      ],
                    ),
                  ),
                  if (vocabProvider.isLoading)
                    SliverPadding(
                      padding: const EdgeInsets.all(16),
                      sliver: SliverList.builder(
                        itemCount: 6,
                        itemBuilder: (context, index) =>
                            const SkeletonVocabCard(),
                      ),
                    )
                  else if (vocabProvider.errorMessage != null && words.isEmpty)
                    SliverFillRemaining(
                      hasScrollBody: false,
                      child: _buildLoadError(context, vocabProvider),
                    )
                  else if (words.isEmpty)
                    SliverFillRemaining(
                      hasScrollBody: false,
                      child: EmptyStateWidget.vocabulary(
                        onAdd: () =>
                            _showAddWordDialog(context, vocabProvider),
                      ),
                    )
                  else
                    SliverPadding(
                      padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
                      sliver: SliverList.builder(
                        itemCount:
                            words.length +
                            (_hasPaginationFooter(vocabProvider) ? 1 : 0),
                        itemBuilder: (context, index) {
                          if (index >= words.length) {
                            return _buildPaginationFooter(
                              context,
                              vocabProvider,
                            );
                          }
                          return _buildWordCard(context, words[index]);
                        },
                      ),
                    ),
                ],
              ),
            ),
            // Tab 2: Topics
            _buildTopicFlashcardsTab(context),
          ],
        ),
      ),
    );
  }

  Widget _buildTopicFlashcardsTab(BuildContext context) {
    final vocabProvider = Provider.of<VocabProvider>(context);
    final customDecks = vocabProvider.decks;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Section 1: System Topics Header
          Text(
            'vocabulary.systemTopicsHeader'.tr(),
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 12),

          // Grid for system topics
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            gridDelegate: _topicGridDelegate(context),
            itemCount: _topics.length,
            itemBuilder: (context, index) {
              final topic = _topics[index];
              return _buildTopicCard(context, topic);
            },
          ),

          const SizedBox(height: 24),

          // Section 2: Custom Decks Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'vocabulary.customDecksHeader'.tr(),
                style: Theme.of(
                  context,
                ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold),
              ),
              IconButton(
                icon: const Icon(Icons.add, color: AppColors.primary),
                onPressed: () => _showCreateDeckDialog(context, vocabProvider),
              ),
            ],
          ),
          const SizedBox(height: 12),

          // Grid for custom decks
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            gridDelegate: _topicGridDelegate(context),
            itemCount: customDecks.length + 1, // +1 for the "Create Deck" card
            itemBuilder: (context, index) {
              if (index == customDecks.length) {
                return _buildCreateDeckCard(context, vocabProvider);
              }
              final deck = customDecks[index];
              return _buildCustomDeckCard(context, deck, vocabProvider);
            },
          ),
        ],
      ),
    );
  }

  SliverGridDelegate _topicGridDelegate(BuildContext context) {
    final width = MediaQuery.sizeOf(context).width;
    final columns = width >= 1200
        ? 4
        : width >= 720
        ? 3
        : 2;
    return SliverGridDelegateWithFixedCrossAxisCount(
      crossAxisCount: columns,
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: width >= 720 ? 1.05 : 0.85,
    );
  }

  Widget _buildCustomDeckCard(
    BuildContext context,
    VocabularyDeck deck,
    VocabProvider vocabProvider,
  ) {
    Color deckColor;
    try {
      final hex = deck.color.replaceAll('#', '');
      deckColor = Color(int.parse('FF$hex', radix: 16));
    } catch (_) {
      deckColor = AppColors.primary;
    }

    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        gradient: LinearGradient(
          colors: [deckColor, deckColor.withValues(alpha: 0.7)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        boxShadow: [
          BoxShadow(
            color: deckColor.withValues(alpha: 0.3),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(20),
          onLongPress: () =>
              _showDeleteDeckConfirmation(context, deck, vocabProvider),
          onTap: () => _startDeckStudy(context, deck),
          child: Stack(
            clipBehavior: Clip.antiAlias,
            children: [
              Positioned(
                top: -30,
                right: -30,
                child: Container(
                  width: 90,
                  height: 90,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: Colors.white.withValues(alpha: 0.1),
                  ),
                ),
              ),
              Positioned(
                right: -15,
                bottom: -15,
                child: Transform.rotate(
                  angle: -0.25,
                  child: Icon(
                    Icons.collections_bookmark_rounded,
                    size: 90,
                    color: Colors.white.withValues(alpha: 0.08),
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Container(
                          padding: const EdgeInsets.all(8),
                          decoration: BoxDecoration(
                            color: Colors.white.withValues(alpha: 0.2),
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(
                            Icons.collections_bookmark_rounded,
                            color: Colors.white,
                            size: 24,
                          ),
                        ),
                        IconButton(
                          icon: const Icon(
                            Icons.delete_outline,
                            color: Colors.white70,
                            size: 20,
                          ),
                          onPressed: () => _showDeleteDeckConfirmation(
                            context,
                            deck,
                            vocabProvider,
                          ),
                          constraints: const BoxConstraints(),
                          padding: EdgeInsets.zero,
                        ),
                      ],
                    ),
                    const Spacer(),
                    Text(
                      deck.name,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      '${deck.itemCount} ${'vocabulary.wordsCount'.tr(args: [deck.itemCount.toString()])}',
                      style: TextStyle(
                        color: Colors.white.withValues(alpha: 0.8),
                        fontSize: 12,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    const SizedBox(height: 12),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            'vocabulary.startLearning'.tr(),
                            style: TextStyle(
                              color: deckColor,
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(width: 4),
                          Icon(
                            Icons.play_arrow_rounded,
                            color: deckColor,
                            size: 14,
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildCreateDeckCard(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: isDark ? Colors.white24 : Colors.black12,
          width: 2,
          style: BorderStyle.solid,
        ),
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(20),
          onTap: () => _showCreateDeckDialog(context, vocabProvider),
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  Icons.add_rounded,
                  size: 40,
                  color: isDark ? Colors.white54 : Colors.black54,
                ),
                const SizedBox(height: 8),
                Text(
                  'vocabulary.createCustomDeck'.tr(),
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    color: isDark ? Colors.white70 : Colors.black87,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _showCreateDeckDialog(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    final nameController = TextEditingController();
    final descController = TextEditingController();
    String selectedColor = '#2196F3';

    final List<String> colors = [
      '#2196F3', // Blue
      '#4CAF50', // Green
      '#FF9800', // Orange
      '#E91E63', // Pink
      '#9C27B0', // Purple
      '#9E9E9E', // Grey
    ];

    showDialog(
      context: context,
      builder: (context) {
        return StatefulBuilder(
          builder: (context, setState) {
            return AlertDialog(
              title: Text('vocabulary.createNewDeck'.tr()),
              content: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextField(
                      controller: nameController,
                      decoration: InputDecoration(
                        labelText: 'vocabulary.deckName'.tr(),
                      ),
                    ),
                    const SizedBox(height: 8),
                    TextField(
                      controller: descController,
                      decoration: InputDecoration(
                        labelText: 'vocabulary.deckDescription'.tr(),
                      ),
                    ),
                    const SizedBox(height: 16),
                    Align(
                      alignment: Alignment.centerLeft,
                      child: Text(
                        'vocabulary.selectColor'.tr(),
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                    const SizedBox(height: 8),
                    SizedBox(
                      height: 48,
                      child: ListView.builder(
                        scrollDirection: Axis.horizontal,
                        itemCount: colors.length,
                        itemBuilder: (context, index) {
                          final colorHex = colors[index];
                          final color = Color(
                            int.parse(
                              'FF${colorHex.replaceAll('#', '')}',
                              radix: 16,
                            ),
                          );
                          final isSelected = selectedColor == colorHex;

                          return GestureDetector(
                            onTap: () {
                              setState(() {
                                selectedColor = colorHex;
                              });
                            },
                            child: Container(
                              margin: const EdgeInsets.only(right: 8),
                              width: 36,
                              height: 36,
                              decoration: BoxDecoration(
                                color: color,
                                shape: BoxShape.circle,
                                border: isSelected
                                    ? Border.all(color: Colors.black, width: 3)
                                    : null,
                              ),
                              child: isSelected
                                  ? const Icon(
                                      Icons.check,
                                      color: Colors.white,
                                      size: 18,
                                    )
                                  : null,
                            ),
                          );
                        },
                      ),
                    ),
                  ],
                ),
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: Text('common.cancel'.tr()),
                ),
                ElevatedButton(
                  onPressed: () async {
                    if (nameController.text.trim().isEmpty) return;
                    final success = await vocabProvider.createDeck(
                      nameController.text.trim(),
                      descController.text.trim().isEmpty
                          ? null
                          : descController.text.trim(),
                      selectedColor,
                    );
                    if (context.mounted) {
                      Navigator.pop(context);
                      if (!success) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text(
                              vocabProvider.errorMessage ??
                                  'vocabulary.createDeckFailed'.tr(),
                            ),
                            backgroundColor: AppColors.errorBright,
                          ),
                        );
                      }
                    }
                  },
                  child: Text('common.create'.tr()),
                ),
              ],
            );
          },
        );
      },
    );
  }

  void _showDeleteDeckConfirmation(
    BuildContext context,
    VocabularyDeck deck,
    VocabProvider vocabProvider,
  ) {
    showDialog(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: Text('vocabulary.deleteDeckTitle'.tr()),
          content: Text('vocabulary.deleteDeckPrompt'.tr(args: [deck.name])),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: Text('common.cancel'.tr()),
            ),
            ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.errorBright,
                foregroundColor: Colors.white,
              ),
              onPressed: () async {
                final success = await vocabProvider.deleteDeck(deck.id);
                if (context.mounted) {
                  Navigator.pop(context);
                  if (!success) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        content: Text(
                          vocabProvider.errorMessage ??
                              'vocabulary.deleteDeckFailed'.tr(),
                        ),
                        backgroundColor: AppColors.errorBright,
                      ),
                    );
                  }
                }
              },
              child: Text('common.delete'.tr()),
            ),
          ],
        );
      },
    );
  }

  /// Ask the user whether to study via quiz or flashcards.
  Future<_ReviewMode?> _chooseReviewMode(BuildContext context) {
    return showModalBottomSheet<_ReviewMode>(
      context: context,
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (sheetContext) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const SizedBox(height: 8),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 4),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  'vocabQuiz.chooseMode'.tr(),
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
            ListTile(
              leading: const Icon(Icons.quiz_rounded, color: AppColors.primary),
              title: Text('vocabQuiz.modeQuizTitle'.tr()),
              subtitle: Text('vocabQuiz.modeQuizSubtitle'.tr()),
              onTap: () => Navigator.of(sheetContext).pop(_ReviewMode.quiz),
            ),
            ListTile(
              leading: const Icon(
                Icons.style_rounded,
                color: AppColors.primary,
              ),
              title: Text('vocabQuiz.modeFlashcardTitle'.tr()),
              subtitle: Text('vocabQuiz.modeFlashcardSubtitle'.tr()),
              onTap: () =>
                  Navigator.of(sheetContext).pop(_ReviewMode.flashcards),
            ),
            const SizedBox(height: 12),
          ],
        ),
      ),
    );
  }

  /// Push the quiz screen with a route-owned provider started by [starter].
  void _launchQuiz(
    BuildContext context,
    Future<void> Function(QuizProvider) starter,
  ) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => ChangeNotifierProvider(
          create: (_) => vocab_di.getIt<QuizProvider>(),
          child: QuizReviewScreen(sessionStarter: starter),
        ),
      ),
    );
  }

  /// Launch a flashcard study session with a shared loading indicator and error handling.
  Future<void> _launchFlashcardSession(
    BuildContext context,
    Future<void> Function(FlashcardProvider) starter,
  ) async {
    final flashcardProvider = Provider.of<FlashcardProvider>(
      context,
      listen: false,
    );

    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => const Center(
        child: CircularProgressIndicator(
          valueColor: AlwaysStoppedAnimation<Color>(AppColors.primary),
        ),
      ),
    );

    try {
      await starter(flashcardProvider);
      if (context.mounted) {
        Navigator.pop(context);
        if (flashcardProvider.errorMessage != null) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(flashcardProvider.errorMessage!),
              backgroundColor: AppColors.errorBright,
            ),
          );
        } else {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const FlashcardReviewScreen()),
          );
        }
      }
    } catch (e) {
      if (context.mounted) {
        Navigator.pop(context);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('vocabulary.startStudyFailed'.tr()),
            backgroundColor: AppColors.errorBright,
          ),
        );
      }
    }
  }

  Future<void> _startQuickReview(
    BuildContext context,
    VocabProvider vocabProvider,
  ) async {
    final mode = await _chooseReviewMode(context);
    if (mode == null || !context.mounted) return;
    final activeTag = vocabProvider.selectedTag;
    if (mode == _ReviewMode.quiz) {
      _launchQuiz(
        context,
        activeTag != null
            ? (p) => p.startTopicSession(tag: activeTag)
            : (p) => p.startQuizSession(),
      );
      return;
    }

    await _launchFlashcardSession(
      context,
      activeTag != null
          ? (p) => p.startTopicSession(tag: activeTag)
          : (p) => p.startReviewSession(),
    );
  }

  Future<void> _startDeckStudy(
    BuildContext context,
    VocabularyDeck deck,
  ) async {
    final mode = await _chooseReviewMode(context);
    if (mode == null || !context.mounted) return;
    if (mode == _ReviewMode.quiz) {
      _launchQuiz(context, (p) => p.startDeckSession(deckId: deck.id));
      return;
    }

    await _launchFlashcardSession(
      context,
      (p) => p.startDeckSession(deckId: deck.id),
    );
  }

  Widget _buildTopicCard(BuildContext context, _TopicConfig topic) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        gradient: LinearGradient(
          colors: topic.gradient,
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        boxShadow: [
          BoxShadow(
            color: topic.gradient[0].withValues(alpha: 0.3),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(20),
          onTap: () => _startTopicStudy(context, topic),
          child: Stack(
            clipBehavior: Clip.antiAlias,
            children: [
              Positioned(
                top: -30,
                right: -30,
                child: Container(
                  width: 90,
                  height: 90,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: Colors.white.withValues(alpha: 0.1),
                  ),
                ),
              ),
              Positioned(
                right: -15,
                bottom: -15,
                child: Transform.rotate(
                  angle: -0.25,
                  child: Icon(
                    topic.icon,
                    size: 90,
                    color: Colors.white.withValues(alpha: 0.08),
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      padding: const EdgeInsets.all(8),
                      decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.2),
                        shape: BoxShape.circle,
                      ),
                      child: Icon(topic.icon, color: Colors.white, size: 24),
                    ),
                    const Spacer(),
                    Text(
                      topic.titleKey.tr(),
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      topic.subtitleKey.tr(),
                      style: TextStyle(
                        color: Colors.white.withValues(alpha: 0.8),
                        fontSize: 12,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    const SizedBox(height: 12),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            'vocabulary.startLearning'.tr(),
                            style: TextStyle(
                              color: topic.gradient[0],
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(width: 4),
                          Icon(
                            Icons.play_arrow_rounded,
                            color: topic.gradient[0],
                            size: 14,
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _startTopicStudy(
    BuildContext context,
    _TopicConfig topic,
  ) async {
    final mode = await _chooseReviewMode(context);
    if (mode == null || !context.mounted) return;
    if (mode == _ReviewMode.quiz) {
      _launchQuiz(context, (p) => p.startTopicSession(tag: topic.tag));
      return;
    }

    await _launchFlashcardSession(
      context,
      (p) => p.startTopicSession(tag: topic.tag),
    );
  }

  Widget _buildTopicFilterBar(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    final availableTags = vocabProvider.availableTags;
    final selectedTag = vocabProvider.selectedTag;

    return SizedBox(
      height: 44,
      child: ListView(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 16),
        children: [
          _buildFilterChip(
            'vocabulary.filterAll'.tr(),
            selectedTag == null,
            onTap: () => vocabProvider.setTagFilter(null),
          ),
          ...availableTags.map((tag) {
            final meta = _tagMeta[tag];
            return Padding(
              padding: const EdgeInsets.only(left: 8),
              child: _buildFilterChip(
                _tagLabel(tag),
                selectedTag == tag,
                icon: meta?.icon,
                onTap: () =>
                    vocabProvider.setTagFilter(selectedTag == tag ? null : tag),
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _buildCollectionFilterBar(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    final isVi = _isVi(context);
    final stats = vocabProvider.stats;
    final current = vocabProvider.collectionFilter;
    final filters = <(VocabCollectionFilter, String, IconData)>[
      (VocabCollectionFilter.all, 'vocabulary.filterAll'.tr(), Icons.apps_rounded),
      (VocabCollectionFilter.saved, isVi ? 'Đã lưu' : 'Saved', Icons.bookmark_rounded),
      (VocabCollectionFilter.learning, isVi ? 'Đang học' : 'Learning', Icons.schedule_rounded),
      (VocabCollectionFilter.mastered, isVi ? 'Đã thuộc' : 'Mastered', Icons.check_circle_outline_rounded),
    ];

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
      child: Wrap(
        spacing: 8,
        runSpacing: 8,
        children: [
          ...filters.map(
            (item) => _buildFilterChip(
              item.$2,
              current == item.$1,
              icon: item.$3,
              onTap: () => vocabProvider.setCollectionFilter(item.$1),
            ),
          ),
          if (stats != null && stats.dueForReview > 0)
            _buildFilterChip(
              isVi
                  ? 'Đến hạn (${stats.dueForReview})'
                  : 'Due (${stats.dueForReview})',
              false,
              icon: Icons.bolt_rounded,
              onTap: () => _startQuickReview(context, vocabProvider),
            ),
        ],
      ),
    );
  }

  Widget _buildLevelFilterBar(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    const levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
    return SizedBox(
      height: 44,
      child: ListView(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 16),
        children: [
          _buildFilterChip(
            'vocabulary.filterAll'.tr(),
            vocabProvider.selectedLevel == null,
            onTap: () => vocabProvider.setLevelFilter(null),
          ),
          ...levels.map(
            (level) => Padding(
              padding: const EdgeInsets.only(left: 8),
              child: _buildFilterChip(
                level,
                vocabProvider.selectedLevel == level,
                onTap: () => vocabProvider.setLevelFilter(level),
              ),
            ),
          ),
        ],
      ),
    );
  }

  bool _hasPaginationFooter(VocabProvider provider) =>
      provider.isLoadingMore ||
      provider.loadMoreError != null ||
      provider.hasMoreWords;

  Widget _buildPaginationFooter(
    BuildContext context,
    VocabProvider provider,
  ) {
    final colors = Theme.of(context).colorScheme;
    if (provider.isLoadingMore) {
      return const Padding(
        padding: EdgeInsets.symmetric(vertical: 16),
        child: Center(child: CircularProgressIndicator()),
      );
    }
    if (provider.loadMoreError != null) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 12),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              provider.loadMoreError!,
              textAlign: TextAlign.center,
              style: TextStyle(color: colors.error, fontSize: 13),
            ),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              onPressed: () => unawaited(provider.loadMoreWords()),
              icon: const Icon(Icons.refresh_rounded, size: 18),
              label: Text('common.retry'.tr()),
            ),
          ],
        ),
      );
    }
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12),
      child: Center(
        child: OutlinedButton(
          onPressed: () => unawaited(provider.loadMoreWords()),
          child: Text('common.loadMore'.tr()),
        ),
      ),
    );
  }

  Widget _buildLoadError(BuildContext context, VocabProvider provider) {
    final colors = Theme.of(context).colorScheme;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.cloud_off_rounded, size: 48, color: colors.error),
            const SizedBox(height: 12),
            Text(
              provider.errorMessage!,
              textAlign: TextAlign.center,
              style: TextStyle(color: colors.onSurfaceVariant),
            ),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: provider.loadWords,
              icon: const Icon(Icons.refresh_rounded),
              label: Text('common.retry'.tr()),
            ),
          ],
        ),
      ),
    );
  }

  String _tagLabel(String tag) {
    final meta = _tagMeta[tag];
    return meta == null ? _capitalizeTag(tag) : meta.labelKey.tr();
  }

  String _capitalizeTag(String tag) =>
      tag.isEmpty ? tag : tag[0].toUpperCase() + tag.substring(1);

  Widget _buildFilterChip(
    String label,
    bool isSelected, {
    IconData? icon,
    VoidCallback? onTap,
  }) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 180),
        padding: EdgeInsets.symmetric(
          horizontal: icon != null ? 10 : 14,
          vertical: 8,
        ),
        decoration: BoxDecoration(
          color: isSelected
              ? AppColors.primary
              : (isDark
                    ? Colors.white.withValues(alpha: 0.06)
                    : AppColors.grey100),
          borderRadius: BorderRadius.circular(20),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (icon != null) ...[
              Icon(
                icon,
                size: 14,
                color: isSelected ? Colors.white : AppColors.textGrey,
              ),
              const SizedBox(width: 5),
            ],
            Text(
              label,
              style: TextStyle(
                color: isSelected
                    ? Colors.white
                    : (isDark ? Colors.white70 : AppColors.textDark),
                fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
                fontSize: 12,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildWordCard(BuildContext context, VocabWord vocabWord) {
    final colorScheme = Theme.of(context).colorScheme;
    final word = vocabWord.word;
    final ipa = vocabWord.pronunciation ?? '';
    final def = vocabWord.definition;
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: colorScheme.surface,
        borderRadius: BorderRadius.circular(12),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ],
        border: Border.all(color: Colors.transparent),
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: BorderRadius.circular(12),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: () => showVocabWordDetail(context, vocabWord),
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Row(
                    children: [
                      Container(
                        width: 48,
                        height: 48,
                        decoration: BoxDecoration(
                          color: colorScheme.primaryContainer,
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Icon(
                          Icons.menu_book,
                          color: colorScheme.primary,
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              crossAxisAlignment: CrossAxisAlignment.baseline,
                              textBaseline: TextBaseline.alphabetic,
                              children: [
                                Flexible(
                                  child: Text(
                                    word,
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(
                                      fontWeight: FontWeight.bold,
                                      fontSize: 18,
                                    ),
                                  ),
                                ),
                                if (ipa.isNotEmpty) ...[
                                  const SizedBox(width: 8),
                                  Flexible(
                                    child: Text(
                                      ipa,
                                      overflow: TextOverflow.ellipsis,
                                      style: TextStyle(
                                        color: AppColors.primary.withValues(
                                          alpha: 0.7,
                                        ),
                                        fontSize: 12,
                                      ),
                                    ),
                                  ),
                                ],
                                if ((vocabWord.difficultyLevel ?? '').isNotEmpty) ...[
                                  const SizedBox(width: 6),
                                  Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 6,
                                      vertical: 1,
                                    ),
                                    decoration: BoxDecoration(
                                      color: AppColors.primary.withValues(alpha: 0.1),
                                      borderRadius: BorderRadius.circular(6),
                                    ),
                                    child: Text(
                                      vocabWord.partOfSpeech != null &&
                                              vocabWord.partOfSpeech!.isNotEmpty
                                          ? '${vocabWord.difficultyLevel!.toUpperCase()} · ${vocabWord.partOfSpeech}'
                                          : 'CEFR ${vocabWord.difficultyLevel!.toUpperCase()}',
                                      style: const TextStyle(
                                        fontSize: 10,
                                        fontWeight: FontWeight.w700,
                                        color: AppColors.primary,
                                      ),
                                    ),
                                  ),
                                ],
                              ],
                            ),
                            const SizedBox(height: 4),
                            if ((vocabWord.vietnameseTranslation ?? '').trim().isNotEmpty) ...[
                              Text(
                                vocabWord.vietnameseTranslation!.trim(),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  color: AppColors.primary,
                                  fontWeight: FontWeight.w600,
                                  fontSize: 13,
                                ),
                              ),
                              const SizedBox(height: 2),
                            ],
                            Builder(
                              builder: (context) {
                                final displayDef = def.isEmpty
                                    ? 'vocabulary.noDefinitionYet'.tr()
                                    : def;
                                return Text(
                                  displayDef,
                                  maxLines: 2,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                    color: def.isEmpty
                                        ? Theme.of(context)
                                              .colorScheme
                                              .onSurfaceVariant
                                              .withValues(alpha: 0.45)
                                        : Theme.of(
                                            context,
                                          ).colorScheme.onSurfaceVariant,
                                    fontSize: 14,
                                    fontStyle: def.isEmpty
                                        ? FontStyle.italic
                                        : FontStyle.normal,
                                  ),
                                );
                              },
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    SpeakIconButton(
                      text: word,
                      size: 20,
                      color: AppColors.primary,
                    ),
                    IconButton(
                      tooltip: (vocabWord.userVocabularyId ?? '').isNotEmpty
                          ? (_isVi(context) ? 'Đã lưu' : 'Saved')
                          : 'vocabulary.saveWord'.tr(),
                      icon: Icon(
                        (vocabWord.userVocabularyId ?? '').isNotEmpty
                            ? Icons.bookmark_rounded
                            : Icons.bookmark_border_rounded,
                        size: 20,
                        color: (vocabWord.userVocabularyId ?? '').isNotEmpty
                            ? AppColors.greenSuccessBright
                            : colorScheme.onSurfaceVariant,
                      ),
                      visualDensity: VisualDensity.compact,
                      padding: EdgeInsets.zero,
                      constraints: const BoxConstraints(minWidth: 32, minHeight: 32),
                      onPressed: () async {
                        if ((vocabWord.userVocabularyId ?? '').isNotEmpty) {
                          showVocabWordDetail(context, vocabWord);
                          return;
                        }
                        final ok = await context
                            .read<VocabProvider>()
                            .saveToCollection(vocabWord);
                        if (!context.mounted) return;
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text(
                              ok
                                  ? 'vocabulary.addedToFlashcards'.tr(
                                      namedArgs: {'word': vocabWord.word},
                                    )
                                  : 'vocabulary.saveWordFailed'.tr(),
                            ),
                            duration: const Duration(seconds: 1),
                          ),
                        );
                      },
                    ),
                    Icon(
                      Icons.chevron_right,
                      color: colorScheme.onSurfaceVariant.withValues(alpha: 0.5),
                      size: 20,
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _showAddWordDialog(BuildContext context, VocabProvider provider) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => _AddWordSheet(provider: provider),
    );
  }

  Widget _buildSearchBar(BuildContext context, VocabProvider vocabProvider) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Container(
        height: 48,
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.surfaceContainerHighest,
          borderRadius: BorderRadius.circular(12),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.05),
              blurRadius: 2,
            ),
          ],
        ),
        child: Row(
          children: [
            Padding(
              padding: const EdgeInsets.only(left: 12, right: 8),
              child: Icon(
                Icons.search,
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
            Expanded(
              child: TextField(
                controller: _searchController,
                onChanged: vocabProvider.setSearchQuery,
                decoration: InputDecoration(
                  hintText: 'vocabulary.searchPlaceholder'.tr(),
                  border: InputBorder.none,
                  hintStyle: TextStyle(
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
                ),
              ),
            ),
            ValueListenableBuilder<TextEditingValue>(
              valueListenable: _searchController,
              builder: (context, value, _) {
                if (value.text.isEmpty && vocabProvider.searchQuery.isEmpty) {
                  return const SizedBox(width: 8);
                }
                return IconButton(
                  tooltip: 'common.clear'.tr(),
                  icon: Icon(
                    Icons.clear_rounded,
                    size: 18,
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
                  onPressed: () {
                    _searchController.clear();
                    vocabProvider.setSearchQuery('');
                  },
                );
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildWordsHeader(
    BuildContext context,
    VocabProvider vocabProvider,
    List<VocabWord> words,
  ) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Flexible(
            child: Text(
              vocabProvider.selectedTag == null
                  ? 'vocabulary.recentWordsHeader'.tr()
                  : _tagLabel(vocabProvider.selectedTag!).toUpperCase(),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                fontWeight: FontWeight.bold,
                letterSpacing: 1.2,
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
          ),
          if (!vocabProvider.isLoading) ...[
            const SizedBox(width: 8),
            Text(
              'vocabulary.wordCount'.tr(namedArgs: {'count': '${words.length}'}),
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildDiscoverySection(
    BuildContext context,
    VocabProvider vocabProvider,
  ) {
    final isVi = _isVi(context);
    final u = context.universe;
    final allWords = vocabProvider.words;
    final allWordsCount = allWords.length;
    final filteredCount = vocabProvider.filteredWords.length;
    final availableTags = vocabProvider.availableTags;
    final decksCount = vocabProvider.decks.length;
    final savedCount = allWords
        .where(
          (w) => w.userVocabularyId != null && w.userVocabularyId!.isNotEmpty,
        )
        .length;
    final activeLevels = <String>{
      for (final word in allWords)
        if (word.difficultyLevel != null &&
            word.difficultyLevel!.trim().isNotEmpty)
          word.difficultyLevel!.trim().toUpperCase(),
    };
    final selectedTag = vocabProvider.selectedTag;
    final selectedLevel = vocabProvider.selectedLevel;
    final hasActiveFilter =
        selectedTag != null ||
        selectedLevel != null ||
        vocabProvider.collectionFilter != VocabCollectionFilter.all;

    final topicMetric = selectedTag != null
        ? (isVi
              ? 'Chủ đề: ${_tagLabel(selectedTag)}'
              : 'Topic: ${_tagLabel(selectedTag)}')
        : availableTags.isNotEmpty
        ? (isVi
              ? '${availableTags.length} chủ đề'
              : '${availableTags.length} topics')
        : vocabProvider.isLoading
        ? (isVi ? 'Đang tải...' : 'Loading...')
        : null;

    final cefrMetric = selectedLevel != null
        ? (isVi
              ? 'Cấp $selectedLevel ($filteredCount từ)'
              : 'Level: $selectedLevel ($filteredCount)')
        : activeLevels.isNotEmpty
        ? (isVi
              ? '${activeLevels.length}/6 cấp · $allWordsCount từ'
              : '${activeLevels.length}/6 levels · $allWordsCount words')
        : vocabProvider.isLoading
        ? (isVi ? 'Đang tải...' : 'Loading...')
        : null;

    final reviewMetric = decksCount > 0 && savedCount > 0
        ? (isVi
              ? '$decksCount bộ · $savedCount đã lưu'
              : '$decksCount decks · $savedCount saved')
        : decksCount > 0
        ? (isVi ? '$decksCount bộ thẻ' : '$decksCount decks')
        : savedCount > 0
        ? (isVi ? '$savedCount đã lưu' : '$savedCount saved')
        : allWordsCount > 0
        ? (isVi ? '$allWordsCount từ sẵn sàng' : '$allWordsCount loaded')
        : vocabProvider.isLoading
        ? (isVi ? 'Đang tải...' : 'Loading...')
        : null;

    final topicCues = isVi
        ? const [
            LexiIllustrationCue(
              label: 'Sức khỏe',
              icon: Icons.favorite_outline_rounded,
              tone: LexiCueTone.coral,
              alignment: Alignment.topLeft,
            ),
            LexiIllustrationCue(
              label: 'CNTT',
              icon: Icons.memory_rounded,
              tone: LexiCueTone.violet,
              alignment: Alignment.topRight,
            ),
            LexiIllustrationCue(
              label: 'Giáo dục',
              icon: Icons.school_outlined,
              tone: LexiCueTone.amber,
              alignment: Alignment.bottomLeft,
            ),
            LexiIllustrationCue(
              label: 'Sinh thái',
              icon: Icons.eco_outlined,
              tone: LexiCueTone.teal,
              alignment: Alignment.bottomRight,
            ),
          ]
        : null;

    final reviewCues = isVi
        ? const [
            LexiIllustrationCue(
              label: 'Lật thẻ SRS',
              icon: Icons.style_outlined,
              tone: LexiCueTone.amber,
              alignment: Alignment.topLeft,
            ),
            LexiIllustrationCue(
              label: 'Ghi nhớ',
              icon: Icons.star_outline_rounded,
              tone: LexiCueTone.teal,
              alignment: Alignment.topRight,
            ),
          ]
        : null;

    final topicTitle = isVi ? 'Từ vựng theo Chủ đề' : 'Vocabulary by Topic';
    final topicBadge = isVi ? 'Chủ đề thực tế' : 'Themed Packs';
    final topicDesc = selectedTag != null
        ? (isVi
              ? 'Đang lọc theo ${_tagLabel(selectedTag)}. Chạm để đổi chủ đề hoặc mở thẻ.'
              : 'Filtering by ${_tagLabel(selectedTag)}. Tap to switch topics or browse decks.')
        : (isVi
              ? 'Khám phá từ vựng theo Travel, Business, Daily Life, Science và nhiều chủ đề.'
              : 'Jump directly into curated everyday topics and focus your word list.');
    final topicCta = selectedTag != null
        ? (isVi ? 'Đổi chủ đề' : 'Switch topic')
        : (isVi ? 'Chọn chủ đề' : 'Browse topics');

    final cefrTitle = isVi ? 'Từ vựng theo CEFR' : 'Vocabulary by CEFR';
    final cefrBadge = isVi ? 'Lộ trình A1–C2' : 'A1–C2 Progression';
    final cefrDesc = selectedLevel != null
        ? (isVi
              ? 'Đang tập trung ở trình độ $selectedLevel. Chạm để đổi cấp độ hoặc xem tất cả.'
              : 'Focused on $selectedLevel vocabulary. Tap to change level or view all.')
        : (isVi
              ? 'Luyện từ vựng chuẩn khung A1 đến C2 phù hợp đúng trình độ hiện tại.'
              : 'Track A1–C2 progression and activate a focused CEFR level filter.');
    final cefrCta = selectedLevel != null
        ? (isVi ? 'Đổi cấp độ' : 'Change level')
        : (isVi ? 'Chọn cấp độ' : 'Filter CEFR');

    final reviewTitle = isVi ? 'Thẻ ghi nhớ & Ôn tập' : 'Flashcards & Review';
    final reviewBadge = isVi ? 'Ôn tập thông minh' : 'Spaced Repetition';
    final reviewDesc = selectedTag != null
        ? (isVi
              ? 'Ôn tập chủ đề ${_tagLabel(selectedTag)} với Flashcard hoặc Trắc nghiệm.'
              : 'Review ${_tagLabel(selectedTag)} words with SRS flashcards or quick quiz.')
        : (isVi
              ? 'Ôn tập từ đến hạn bằng Flashcard lật thẻ hoặc Trắc nghiệm phản xạ.'
              : 'Launch spaced-repetition flashcards or a quick multiple-choice quiz.');
    final reviewCta = isVi ? 'Bắt đầu ôn' : 'Start review';

    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
      child: LayoutBuilder(
        builder: (context, constraints) {
          final width = constraints.maxWidth;
          final isDesktop = width >= 1040;
          final isTablet = width >= 640 && width < 1040;
          final stageHeight = isDesktop || isTablet ? 132.0 : 114.0;

          final topicCard = LexiIllustratedCard(
            key: const ValueKey('vocab-discovery-topic-card'),
            scene: LexiIllustrationSceneType.vocabTopic,
            badgeLabel: topicBadge,
            badgeIcon: Icons.category_rounded,
            title: topicTitle,
            description: topicDesc,
            metricLabel: topicMetric,
            metricIcon: Icons.local_offer_outlined,
            ctaLabel: topicCta,
            cues: topicCues,
            compact: true,
            illustrationHeight: stageHeight,
            titleMaxLines: 2,
            descriptionMaxLines: 2,
            onTap: () => _showTopicDiscoverySheet(context, vocabProvider),
          );

          final cefrCard = LexiIllustratedCard(
            key: const ValueKey('vocab-discovery-cefr-card'),
            scene: LexiIllustrationSceneType.vocabCefr,
            badgeLabel: cefrBadge,
            badgeIcon: Icons.stairs_rounded,
            title: cefrTitle,
            description: cefrDesc,
            metricLabel: cefrMetric,
            metricIcon: Icons.bar_chart_rounded,
            ctaLabel: cefrCta,
            compact: true,
            illustrationHeight: stageHeight,
            titleMaxLines: 2,
            descriptionMaxLines: 2,
            onTap: () => _showCefrDiscoverySheet(context, vocabProvider),
          );

          final reviewCard = LexiIllustratedCard(
            key: const ValueKey('vocab-discovery-review-card'),
            scene: LexiIllustrationSceneType.flashcardsReview,
            badgeLabel: reviewBadge,
            badgeIcon: Icons.bolt_rounded,
            title: reviewTitle,
            description: reviewDesc,
            metricLabel: reviewMetric,
            metricIcon: Icons.style_outlined,
            ctaLabel: reviewCta,
            cues: reviewCues,
            compact: true,
            illustrationHeight: stageHeight,
            titleMaxLines: 2,
            descriptionMaxLines: 2,
            onTap: () => _startQuickReview(context, vocabProvider),
          );

          final reviewBanner = LexiIllustratedBanner(
            key: const ValueKey('vocab-discovery-review-banner'),
            scene: LexiIllustrationSceneType.flashcardsReview,
            badgeLabel: reviewBadge,
            badgeIcon: Icons.bolt_rounded,
            title: reviewTitle,
            description: reviewDesc,
            metricLabel: reviewMetric,
            metricIcon: Icons.style_outlined,
            ctaLabel: reviewCta,
            trailing: u.isChristmasWinter
                ? const OtterMascotWidget(
                    expression: OtterExpression.encouraging,
                    santaCostume: true,
                    size: 42,
                  )
                : null,
            cues: reviewCues,
            compact: true,
            illustrationWidth: 210,
            illustrationHeight: 132,
            titleMaxLines: 2,
            descriptionMaxLines: 2,
            onTap: () => _startQuickReview(context, vocabProvider),
          );

          return Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              LayoutBuilder(
                builder: (context, headerConstraints) {
                  final compactHeader = headerConstraints.maxWidth < 520;
                  final ctaButton = _buildPlayedVocabularyButton(context);
                  return SizedBox(
                    width: double.infinity,
                    child: Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      alignment: WrapAlignment.spaceBetween,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                      Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          if (u.isChristmasWinter) ...[
                            const OtterMascotWidget(
                              expression: OtterExpression.happy,
                              santaCostume: true,
                              size: 24,
                            ),
                            const SizedBox(width: 8),
                          ],
                          Flexible(
                            child: Text(
                              isVi ? 'Khám phá từ vựng' : 'Discover Vocabulary',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.titleSmall
                                  ?.copyWith(
                                    color: u.textPrimary,
                                    fontWeight: FontWeight.w700,
                                  ),
                            ),
                          ),
                          if (hasActiveFilter) ...[
                            const SizedBox(width: 8),
                            TextButton.icon(
                              onPressed: () {
                                vocabProvider.setTagFilter(null);
                                vocabProvider.setLevelFilter(null);
                                vocabProvider.setCollectionFilter(
                                  VocabCollectionFilter.all,
                                );
                              },
                              style: TextButton.styleFrom(
                                foregroundColor: u.tealText,
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 10,
                                  vertical: 4,
                                ),
                                minimumSize: Size.zero,
                                tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                              ),
                              icon: const Icon(
                                Icons.filter_alt_off_rounded,
                                size: 16,
                              ),
                              label: Text(
                                isVi ? 'Xóa bộ lọc' : 'Clear filters',
                                style: const TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                          ],
                        ],
                      ),
                      if (compactHeader)
                        SizedBox(width: double.infinity, child: ctaButton)
                      else
                        ctaButton,
                    ],
                    ),
                  );
                },
              ),
              const SizedBox(height: 10),
              if (isDesktop)
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(child: topicCard),
                    const SizedBox(width: 14),
                    Expanded(child: cefrCard),
                    const SizedBox(width: 14),
                    Expanded(child: reviewCard),
                  ],
                )
              else if (isTablet)
                Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(child: topicCard),
                        const SizedBox(width: 14),
                        Expanded(child: cefrCard),
                      ],
                    ),
                    const SizedBox(height: 14),
                    reviewBanner,
                  ],
                )
              else
                Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    topicCard,
                    const SizedBox(height: 12),
                    cefrCard,
                    const SizedBox(height: 12),
                    reviewCard,
                  ],
                ),
            ],
          );
        },
      ),
    );
  }

  Widget _buildPlayedVocabularyButton(BuildContext context) {
    final isVi = _isVi(context);
    final u = context.universe;
    return FilledButton.tonalIcon(
      key: const ValueKey('vocab-discovery-played-history-cta'),
      onPressed: () {
        Navigator.push(
          context,
          MaterialPageRoute(builder: (_) => const PlayedVocabularyScreen()),
        );
      },
      icon: const Icon(Icons.sports_esports_rounded, size: 17),
      label: Text(
        isVi ? 'Từ vựng đã từng chơi' : 'My Played Vocabulary',
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
      ),
      style: FilledButton.styleFrom(
        backgroundColor: u.tealContainer,
        foregroundColor: u.tealText,
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
        minimumSize: Size.zero,
        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
        textStyle: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
      ),
    );
  }

  void _showTopicDiscoverySheet(
    BuildContext pageContext,
    VocabProvider vocabProvider,
  ) {
    final isVi = _isVi(pageContext);
    final u = pageContext.universe;
    final tags = vocabProvider.availableTags.isNotEmpty
        ? vocabProvider.availableTags
        : _topics.map((t) => t.tag).toList();
    final tabController = DefaultTabController.maybeOf(pageContext);

    showModalBottomSheet<void>(
      context: pageContext,
      isScrollControlled: true,
      backgroundColor: Theme.of(pageContext).scaffoldBackgroundColor,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (sheetContext) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                isVi ? 'Khám phá theo Chủ đề' : 'Browse by Topic',
                style: Theme.of(sheetContext).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                  color: u.textPrimary,
                ),
              ),
              const SizedBox(height: 6),
              Text(
                isVi
                    ? 'Chọn chủ đề để lọc danh sách từ vựng ngay bên dưới hoặc chuyển sang thẻ chủ đề.'
                    : 'Pick a topic to filter your word list below or jump into topic flashcards.',
                style: Theme.of(
                  sheetContext,
                ).textTheme.bodySmall?.copyWith(color: u.textSecondary),
              ),
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  ChoiceChip(
                    label: Text('vocabulary.filterAll'.tr()),
                    selected: vocabProvider.selectedTag == null,
                    onSelected: (_) {
                      Navigator.pop(sheetContext);
                      vocabProvider.setTagFilter(null);
                      _scrollToWordsSection();
                    },
                  ),
                  ...tags.map((tag) {
                    final meta = _tagMeta[tag];
                    final count = vocabProvider.words
                        .where(
                          (w) => normalizeVocabularyTags(w.tags).contains(tag),
                        )
                        .length;
                    final label = count > 0
                        ? '${_tagLabel(tag)} ($count)'
                        : _tagLabel(tag);
                    return ChoiceChip(
                      avatar: meta != null
                          ? Icon(meta.icon, size: 16)
                          : null,
                      label: Text(label),
                      selected: vocabProvider.selectedTag == tag,
                      onSelected: (_) {
                        Navigator.pop(sheetContext);
                        vocabProvider.setTagFilter(tag);
                        _scrollToWordsSection();
                      },
                    );
                  }),
                ],
              ),
              if (tabController != null) ...[
                const SizedBox(height: 20),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton.icon(
                    onPressed: () {
                      Navigator.pop(sheetContext);
                      tabController.animateTo(1);
                    },
                    icon: const Icon(Icons.style_outlined, size: 18),
                    label: Text(
                      isVi
                          ? 'Mở tab Thẻ ghi nhớ theo chủ đề'
                          : 'Open Topic Flashcards Tab',
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  static const List<({String code, String enDesc, String viDesc, Color color})>
  _cefrLevelsMeta = [
    (
      code: 'A1',
      enDesc: 'Beginner · Everyday basics',
      viDesc: 'Sơ cấp · Từ vựng cơ bản',
      color: AppColors.cefrA,
    ),
    (
      code: 'A2',
      enDesc: 'Elementary · Routine topics',
      viDesc: 'Cơ bản · Chủ đề quen thuộc',
      color: AppColors.cefrA,
    ),
    (
      code: 'B1',
      enDesc: 'Intermediate · Work & travel',
      viDesc: 'Trung cấp · Công việc & du lịch',
      color: AppColors.cefrB,
    ),
    (
      code: 'B2',
      enDesc: 'Upper-Intermediate · Fluent ideas',
      viDesc: 'Trung cao · Giao tiếp tự tin',
      color: AppColors.cefrB,
    ),
    (
      code: 'C1',
      enDesc: 'Advanced · Academic & nuanced',
      viDesc: 'Cao cấp · Học thuật & tinh tế',
      color: AppColors.cefrC,
    ),
    (
      code: 'C2',
      enDesc: 'Mastery · Near-native precision',
      viDesc: 'Thành thạo · Chính xác tự nhiên',
      color: AppColors.cefrC,
    ),
  ];

  void _showCefrDiscoverySheet(
    BuildContext pageContext,
    VocabProvider vocabProvider,
  ) {
    final isVi = _isVi(pageContext);
    final u = pageContext.universe;

    showModalBottomSheet<void>(
      context: pageContext,
      isScrollControlled: true,
      backgroundColor: Theme.of(pageContext).scaffoldBackgroundColor,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (sheetContext) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Flexible(
                    child: Text(
                      isVi ? 'Chọn cấp độ CEFR' : 'Filter by CEFR Level',
                      style: Theme.of(sheetContext).textTheme.titleMedium
                          ?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: u.textPrimary,
                          ),
                    ),
                  ),
                  TextButton(
                    onPressed: () {
                      Navigator.pop(sheetContext);
                      vocabProvider.setLevelFilter(null);
                      _scrollToWordsSection();
                    },
                    child: Text('vocabulary.filterAll'.tr()),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              ..._cefrLevelsMeta.map((level) {
                final isSelected = vocabProvider.selectedLevel == level.code;
                final count = vocabProvider.words
                    .where(
                      (w) =>
                          w.difficultyLevel?.trim().toUpperCase() == level.code,
                    )
                    .length;
                return Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Material(
                    color: isSelected
                        ? level.color.withValues(alpha: 0.12)
                        : u.surfaceAlt,
                    borderRadius: BorderRadius.circular(14),
                    child: InkWell(
                      borderRadius: BorderRadius.circular(14),
                      onTap: () {
                        Navigator.pop(sheetContext);
                        vocabProvider.setLevelFilter(level.code);
                        _scrollToWordsSection();
                      },
                      child: Padding(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 12,
                        ),
                        child: Row(
                          children: [
                            Container(
                              width: 40,
                              height: 32,
                              alignment: Alignment.center,
                              decoration: BoxDecoration(
                                color: level.color.withValues(alpha: 0.16),
                                borderRadius: BorderRadius.circular(10),
                              ),
                              child: Text(
                                level.code,
                                style: TextStyle(
                                  color: level.color,
                                  fontWeight: FontWeight.w800,
                                  fontSize: 13,
                                ),
                              ),
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Text(
                                isVi ? level.viDesc : level.enDesc,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: Theme.of(sheetContext)
                                    .textTheme
                                    .bodyMedium
                                    ?.copyWith(
                                      color: u.textPrimary,
                                      fontWeight: isSelected
                                          ? FontWeight.w700
                                          : FontWeight.w500,
                                    ),
                              ),
                            ),
                            if (count > 0) ...[
                              const SizedBox(width: 8),
                              Text(
                                isVi ? '$count từ' : '$count',
                                style: Theme.of(sheetContext)
                                    .textTheme
                                    .bodySmall
                                    ?.copyWith(
                                      color: u.textSecondary,
                                      fontWeight: FontWeight.w600,
                                    ),
                              ),
                            ],
                            const SizedBox(width: 6),
                            Icon(
                              isSelected
                                  ? Icons.check_circle_rounded
                                  : Icons.chevron_right_rounded,
                              color: isSelected ? level.color : u.textMuted,
                              size: 20,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                );
              }),
            ],
          ),
        ),
      ),
    );
  }
}

// ─── Add Word Bottom Sheet ────────────────────────────────────────────────────

class _AddWordSheet extends StatefulWidget {
  final VocabProvider provider;
  const _AddWordSheet({required this.provider});

  @override
  State<_AddWordSheet> createState() => _AddWordSheetState();
}

class _AddWordSheetState extends State<_AddWordSheet> {
  final _wordController = TextEditingController();
  final _defController = TextEditingController();
  final _exampleController = TextEditingController();

  Timer? _debounce;
  bool _isLooking = false;
  bool? _wordFound; // null = not checked, true = found, false = not found
  String? _ipa;
  String? _audioUrl;
  String? _partOfSpeech;
  String? _validationError;
  bool _saving = false;

  void _clearValidationError() {
    if (_validationError != null && mounted) {
      setState(() => _validationError = null);
    }
  }

  @override
  void initState() {
    super.initState();
    _wordController.addListener(_onWordChanged);
    _defController.addListener(_clearValidationError);
  }

  @override
  void dispose() {
    _debounce?.cancel();
    _wordController.removeListener(_onWordChanged);
    _defController.removeListener(_clearValidationError);
    _wordController.dispose();
    _defController.dispose();
    _exampleController.dispose();
    super.dispose();
  }

  void _onWordChanged() {
    if (_validationError != null) {
      setState(() => _validationError = null);
    }
    final text = _wordController.text.trim();
    if (text.isEmpty) {
      setState(() {
        _wordFound = null;
        _ipa = null;
        _audioUrl = null;
        _partOfSpeech = null;
        _isLooking = false;
      });
      _debounce?.cancel();
      return;
    }

    _debounce?.cancel();
    _debounce = Timer(const Duration(milliseconds: 700), () async {
      setState(() => _isLooking = true);
      final result = await widget.provider.lookupWord(text);
      if (!mounted) return;
      setState(() {
        _isLooking = false;
        _wordFound = result.found;
        _ipa = result.pronunciation;
        _audioUrl = result.audioUrl;
        _partOfSpeech = result.partOfSpeech;
        // Auto-fill if fields are empty
        if (result.found) {
          if (_defController.text.isEmpty && result.definition != null) {
            _defController.text = result.definition!;
          }
          if (_exampleController.text.isEmpty && result.example != null) {
            _exampleController.text = result.example!;
          }
        }
      });
    });
  }

  Future<void> _save() async {
    final word = _wordController.text.trim();
    final def = _defController.text.trim();
    if (word.isEmpty || def.isEmpty) {
      setState(
        () => _validationError = 'vocabulary.wordAndDefinitionRequired'.tr(),
      );
      return;
    }

    setState(() => _saving = true);
    final ok = await widget.provider.addWord(
      word,
      def,
      pronunciation: _ipa,
      audioUrl: _audioUrl,
      example: _exampleController.text.trim().isEmpty
          ? null
          : _exampleController.text.trim(),
      partOfSpeech: _partOfSpeech,
    );
    if (!mounted) return;
    setState(() => _saving = false);

    if (ok) {
      Navigator.pop(context);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            widget.provider.errorMessage ?? 'vocabulary.failedToSaveWord'.tr(),
          ),
          backgroundColor: AppColors.errorBright,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bottomPadding = MediaQuery.of(context).viewInsets.bottom;

    return Container(
      decoration: BoxDecoration(
        color: cs.surface,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
      ),
      padding: EdgeInsets.fromLTRB(24, 16, 24, 24 + bottomPadding),
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Drag handle
          Center(
            child: Container(
              width: 40,
              height: 4,
              margin: const EdgeInsets.only(bottom: 20),
              decoration: BoxDecoration(
                color: cs.onSurfaceVariant.withValues(alpha: 0.3),
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),

          // Title
          Text(
            'vocabulary.addNewWord'.tr(),
            style: TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.bold,
              color: cs.onSurface,
            ),
          ),
          const SizedBox(height: 20),

          // Word field + spell-check indicator
          TextField(
            controller: _wordController,
            autofocus: true,
            textCapitalization: TextCapitalization.none,
            style: TextStyle(fontSize: 16, color: cs.onSurface),
            decoration: InputDecoration(
              labelText: 'vocabulary.wordLabel'.tr(),
              hintText: 'vocabulary.wordInputHint'.tr(),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              prefixIcon: const Icon(Icons.abc_rounded),
              suffixIcon: _buildWordStatus(),
            ),
          ),

          // IPA + part-of-speech row
          if (_ipa != null || _partOfSpeech != null) ...[
            const SizedBox(height: 10),
            Row(
              children: [
                if (_ipa != null)
                  _InfoChip(
                    icon: Icons.record_voice_over_outlined,
                    label: _ipa!,
                    color: AppColors.primary,
                  ),
                if (_ipa != null && _partOfSpeech != null)
                  const SizedBox(width: 8),
                if (_partOfSpeech != null)
                  _InfoChip(
                    icon: Icons.label_outline,
                    label: _partOfSpeech!,
                    color: isDark ? Colors.teal : Colors.teal.shade700,
                  ),
              ],
            ),
          ],

          const SizedBox(height: 16),

          // Definition field
          TextField(
            controller: _defController,
            maxLines: 3,
            style: TextStyle(fontSize: 15, color: cs.onSurface),
            decoration: InputDecoration(
              labelText: 'vocabulary.definition'.tr(),
              hintText: 'vocabulary.definitionHint'.tr(),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              prefixIcon: const Padding(
                padding: EdgeInsets.only(bottom: 40),
                child: Icon(Icons.menu_book_outlined),
              ),
            ),
          ),

          const SizedBox(height: 16),

          // Example field
          TextField(
            controller: _exampleController,
            maxLines: 2,
            style: TextStyle(fontSize: 15, color: cs.onSurface),
            decoration: InputDecoration(
              labelText: 'vocabulary.exampleSentenceLabel'.tr(),
              hintText: 'vocabulary.exampleSentenceHint'.tr(),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              prefixIcon: const Padding(
                padding: EdgeInsets.only(bottom: 24),
                child: Icon(Icons.format_quote_outlined),
              ),
            ),
          ),

          if (_validationError != null) ...[
            const SizedBox(height: 12),
            Text(
              _validationError!,
              style: TextStyle(
                color: cs.error,
                fontSize: 13,
                fontWeight: FontWeight.w500,
              ),
            ),
          ],

          const SizedBox(height: 24),

          // Action buttons
          Row(
            children: [
              Expanded(
                child: TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: Text('common.cancel'.tr()),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                flex: 2,
                child: ElevatedButton(
                  onPressed: _saving ? null : _save,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.primary,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  child: _saving
                      ? const SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            color: Colors.white,
                          ),
                        )
                      : Text(
                          'vocabulary.saveWord'.tr(),
                          style: const TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 15,
                          ),
                        ),
                ),
              ),
            ],
          ),
        ],
        ),
      ),
    );
  }

  Widget? _buildWordStatus() {
    if (_isLooking) {
      return const Padding(
        padding: EdgeInsets.all(12),
        child: SizedBox(
          width: 20,
          height: 20,
          child: CircularProgressIndicator(strokeWidth: 2),
        ),
      );
    }
    if (_wordFound == true) {
      return const Icon(Icons.check_circle_rounded, color: Colors.green);
    }
    if (_wordFound == false) {
      return Tooltip(
        message: 'vocabulary.wordNotFound'.tr(),
        child: Icon(Icons.warning_amber_rounded, color: Colors.orange.shade700),
      );
    }
    return null;
  }
}

class _InfoChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  const _InfoChip({
    required this.icon,
    required this.label,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: color.withValues(alpha: 0.25)),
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
              fontSize: 13,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}

class _TagMeta {
  final String labelKey;
  final IconData icon;
  const _TagMeta({required this.labelKey, required this.icon});
}

class _TopicConfig {
  final String titleKey;
  final String tag;
  final String subtitleKey;
  final IconData icon;
  final List<Color> gradient;

  const _TopicConfig({
    required this.titleKey,
    required this.tag,
    required this.subtitleKey,
    required this.icon,
    required this.gradient,
  });
}

const List<_TopicConfig> _topics = [
  _TopicConfig(
    titleKey: 'vocabulary.topicGeneral',
    tag: 'general',
    subtitleKey: 'vocabulary.topicGeneralSubtitle',
    icon: Icons.hearing_rounded,
    gradient: [Color(0xFF4F46E5), Color(0xFF7C3AED)],
  ),
  _TopicConfig(
    titleKey: 'vocabulary.topicTravel',
    tag: 'travel',
    subtitleKey: 'vocabulary.topicTravelSubtitle',
    icon: Icons.flight_takeoff_rounded,
    gradient: [Color(0xFFF97316), Color(0xFFFACC15)],
  ),
  _TopicConfig(
    titleKey: 'vocabulary.topicBusiness',
    tag: 'business',
    subtitleKey: 'vocabulary.topicBusinessSubtitle',
    icon: Icons.business_center_rounded,
    gradient: [Color(0xFF0F766E), Color(0xFF14B8A6)],
  ),
  _TopicConfig(
    titleKey: 'vocabulary.topicDailyLife',
    tag: 'daily',
    subtitleKey: 'vocabulary.topicDailyLifeSubtitle',
    icon: Icons.coffee_rounded,
    gradient: [Color(0xFF9333EA), Color(0xFFEC4899)],
  ),
  _TopicConfig(
    titleKey: 'vocabulary.topicScience',
    tag: 'science',
    subtitleKey: 'vocabulary.topicScienceSubtitle',
    icon: Icons.science_rounded,
    gradient: [Color(0xFF06B6D4), Color(0xFF3B82F6)],
  ),
  _TopicConfig(
    titleKey: 'vocabulary.topicTechnology',
    tag: 'technology',
    subtitleKey: 'vocabulary.topicTechnologySubtitle',
    icon: Icons.devices_rounded,
    gradient: [Color(0xFF475569), Color(0xFF1E293B)],
  ),
];
