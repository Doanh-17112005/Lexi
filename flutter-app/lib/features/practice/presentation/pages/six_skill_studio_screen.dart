import 'dart:async';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/services/content_bank_service.dart';
import 'package:lexilingo_app/core/services/skill_event_recorder.dart';
import 'package:lexilingo_app/core/services/web_tts_helper.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/practice/data/writing_diff_service.dart';
import 'package:lexilingo_app/features/practice/domain/entities/writing_diff_entities.dart';
import 'package:lexilingo_app/features/practice/presentation/widgets/writing_diff_view_widget.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/voice_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/screens/voice_practice_screen.dart';

/// Unified CEFR Six-Skill Studio (A1-C2):
/// Vocabulary, Grammar, Listening, Reading, Writing, and Speaking.
class SixSkillStudioScreen extends StatefulWidget {
  final String? initialCefr;
  final int initialSkillIndex;
  final ContentBankService? contentBankService;

  const SixSkillStudioScreen({
    super.key,
    this.initialCefr,
    this.initialSkillIndex = 0,
    this.contentBankService,
  });

  @override
  State<SixSkillStudioScreen> createState() => _SixSkillStudioScreenState();
}

class _SixSkillStudioScreenState extends State<SixSkillStudioScreen>
    with SingleTickerProviderStateMixin {
  late final TabController _tabController;
  late final ContentBankService _contentBank;
  final SkillEventRecorder _skillRecorder = const SkillEventRecorder();

  late String _selectedCefr;
  String _selectedTopic = 'All';

  // Per-skill items & tracking
  bool _isLoading = false;
  String? _poolNotice;
  final Set<String> _seenIds = {};

  // Vocabulary state
  List<ContentBankItem> _vocabItems = [];
  int _vocabIndex = 0;
  bool _vocabFlipped = false;
  bool _vocabMistakeReview = false;
  final List<ContentBankItem> _vocabMistakes = [];

  // Grammar state
  List<ContentBankItem> _grammarItems = [];
  int _grammarIndex = 0;
  String? _grammarSelectedOption;
  final TextEditingController _grammarTextController = TextEditingController();
  bool _grammarSubmitted = false;
  int _grammarCorrect = 0;
  int _grammarTotal = 0;

  // Listening state
  String _listeningTypeFilter = 'All';
  double _listeningSpeed = 1.0;
  bool _showListeningTranscript = false;
  bool _showListeningVi = false;
  bool _isListeningSpeaking = false;
  List<ContentBankItem> _listeningItems = [];
  int _listeningIndex = 0;
  final Map<int, String> _listeningAnswers = {};
  bool _listeningQuizSubmitted = false;
  final TextEditingController _dictationController = TextEditingController();
  String? _dictationFeedback;

  // Reading state
  String _readingTypeFilter = 'All';
  bool _showReadingVi = false;
  List<ContentBankItem> _readingItems = [];
  int _readingIndex = 0;
  ContextualVocabItem? _selectedGlossaryWord;
  final Map<int, String> _readingAnswers = {};
  bool _readingQuizSubmitted = false;

  // Writing state
  String _writingTypeFilter = 'All';
  List<ContentBankItem> _writingItems = [];
  int _writingIndex = 0;
  bool _showWritingVi = true;
  final TextEditingController _writingController = TextEditingController();
  bool _isEvaluatingWriting = false;
  WritingEvaluationResult? _writingResult;
  final WritingDiffService _writingDiffService = WritingDiffService();
  WritingDiffReviewResult? _writingDiffResult;
  bool _isLoadingWritingDiff = false;
  String? _writingDiffError;
  String _writingDiffTargetLevel = 'B2';
  int _writingDiffRequestSeq = 0;
  String _lastSubmittedWritingText = '';

  static const _listeningTypes = [
    'All',
    'sentence',
    'dialogue',
    'story',
    'announcement',
    'interview',
    'dictation',
  ];

  static const _readingTypes = [
    'All',
    'message',
    'email',
    'story',
    'article',
    'news',
    'academic',
  ];

  static const _writingTypes = [
    'All',
    'sentence_construction',
    'message',
    'email',
    'paragraph',
    'essay',
    'report',
  ];

  static const Map<String, Map<String, String>> _studioTypeLabels = {
    'All': {'vi': 'Tất cả', 'en': 'All'},
    'sentence': {'vi': 'Câu đơn', 'en': 'Sentence'},
    'sentence_construction': {'vi': 'Đặt câu', 'en': 'Sentence Construction'},
    'dialogue': {'vi': 'Hội thoại', 'en': 'Dialogue'},
    'story': {'vi': 'Câu chuyện', 'en': 'Story'},
    'announcement': {'vi': 'Thông báo', 'en': 'Announcement'},
    'interview': {'vi': 'Phỏng vấn', 'en': 'Interview'},
    'dictation': {'vi': 'Chính tả', 'en': 'Dictation'},
    'message': {'vi': 'Tin nhắn', 'en': 'Message'},
    'email': {'vi': 'Email', 'en': 'Email'},
    'article': {'vi': 'Bài báo', 'en': 'Article'},
    'news': {'vi': 'Tin tức', 'en': 'News'},
    'academic': {'vi': 'Học thuật', 'en': 'Academic'},
    'paragraph': {'vi': 'Đoạn văn', 'en': 'Paragraph'},
    'essay': {'vi': 'Bài luận', 'en': 'Essay'},
    'report': {'vi': 'Báo cáo', 'en': 'Report'},
  };

  String _formatStudioTypeLabel(BuildContext context, String raw) {
    final isVi = Localizations.maybeLocaleOf(context)?.languageCode == 'vi';
    final entry = _studioTypeLabels[raw];
    if (entry != null) {
      return isVi ? entry['vi']! : entry['en']!;
    }
    final cleaned = raw.replaceAll('_', ' ').trim();
    if (cleaned.isEmpty) return raw;
    return cleaned[0].toUpperCase() + cleaned.substring(1);
  }

  @override
  void initState() {
    super.initState();
    _contentBank = widget.contentBankService ?? ContentBankService();
    _tabController = TabController(
      length: 6,
      vsync: this,
      initialIndex: widget.initialSkillIndex.clamp(0, 5),
    );
    _tabController.addListener(_onTabChanged);

    String defaultCefr = 'B1';
    if (widget.initialCefr != null &&
        kCefrLevels.contains(widget.initialCefr!.toUpperCase())) {
      defaultCefr = widget.initialCefr!.toUpperCase();
    } else {
      try {
        final profLevel = context
            .read<ProficiencyProvider>()
            .levelCode
            .toUpperCase();
        if (kCefrLevels.contains(profLevel)) {
          defaultCefr = profLevel;
        }
      } catch (_) {}
    }
    _selectedCefr = defaultCefr;
    _writingController.addListener(() {
      if (mounted) setState(() {});
    });

    unawaited(_loadActiveTab());
  }

  void _onTabChanged() {
    if (_tabController.indexIsChanging) return;
    unawaited(_loadActiveTab());
  }

  @override
  void dispose() {
    _tabController.removeListener(_onTabChanged);
    _tabController.dispose();
    _grammarTextController.dispose();
    _dictationController.dispose();
    _writingController.dispose();
    WebTtsHelper.stop();
    super.dispose();
  }

  Future<void> _loadActiveTab({bool excludeCurrent = false}) async {
    final tab = _tabController.index;
    if (tab == 5) return; // Speaking launches VoicePracticeScreen

    final skill = switch (tab) {
      0 => 'vocabulary',
      1 => 'grammar',
      2 => 'listening',
      3 => 'reading',
      4 => 'writing',
      _ => 'vocabulary',
    };

    String? subMode;
    if (tab == 2 && _listeningTypeFilter != 'All') {
      subMode = _listeningTypeFilter;
    } else if (tab == 3 && _readingTypeFilter != 'All') {
      subMode = _readingTypeFilter;
    } else if (tab == 4 && _writingTypeFilter != 'All') {
      subMode = _writingTypeFilter;
    }

    if (excludeCurrent) {
      final currentList = switch (tab) {
        0 => _vocabItems,
        1 => _grammarItems,
        2 => _listeningItems,
        3 => _readingItems,
        4 => _writingItems,
        _ => const <ContentBankItem>[],
      };
      for (final item in currentList) {
        _seenIds.add(item.id);
      }
    }

    setState(() => _isLoading = true);
    final resp = await _contentBank.fetchAdaptiveSession(
      count: 8,
      skill: skill,
      contentType: skill,
      subMode: subMode,
      cefr: _selectedCefr,
      topic: _selectedTopic == 'All' ? null : _selectedTopic,
      excludeIds: _seenIds.toList(),
    );

    if (!mounted) return;
    setState(() {
      _isLoading = false;
      _poolNotice = resp.poolNotice;
      switch (tab) {
        case 0:
          _vocabItems = resp.items;
          _vocabIndex = 0;
          _vocabFlipped = false;
          _vocabMistakeReview = false;
          break;
        case 1:
          _grammarItems = resp.items;
          _grammarIndex = 0;
          _grammarSelectedOption = null;
          _grammarTextController.clear();
          _grammarSubmitted = false;
          break;
        case 2:
          _listeningItems = resp.items;
          _listeningIndex = 0;
          _listeningAnswers.clear();
          _listeningQuizSubmitted = false;
          _dictationController.clear();
          _dictationFeedback = null;
          break;
        case 3:
          _readingItems = resp.items;
          _readingIndex = 0;
          _selectedGlossaryWord = null;
          _readingAnswers.clear();
          _readingQuizSubmitted = false;
          break;
        case 4:
          _writingItems = resp.items;
          _writingIndex = 0;
          _writingResult = null;
          _writingDiffResult = null;
          _writingDiffError = null;
          _isLoadingWritingDiff = false;
          break;
      }
    });
  }

  Future<void> _speakText(String text, {double rate = 1.0}) async {
    if (text.trim().isEmpty) return;
    if (kIsWeb && WebTtsHelper.isSupported) {
      setState(() => _isListeningSpeaking = true);
      await WebTtsHelper.speak(text.trim(), lang: 'en-US', rate: rate);
      if (mounted) setState(() => _isListeningSpeaking = false);
      return;
    }
    try {
      await context.read<VoiceProvider>().synthesizeAndPlay(text: text.trim());
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;

    return Scaffold(
      backgroundColor: u.scaffoldBackground,
      appBar: AppBar(
        title: const Text('Six-Skill Studio (CEFR A1–C2)'),
        actions: [
          IconButton(
            tooltip: 'Tải bộ bài mới',
            icon: const Icon(Icons.refresh_rounded),
            onPressed: _isLoading
                ? null
                : () => _loadActiveTab(excludeCurrent: true),
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          isScrollable: true,
          tabs: const [
            Tab(icon: Icon(Icons.style_rounded), text: 'Vocabulary'),
            Tab(icon: Icon(Icons.rule_rounded), text: 'Grammar'),
            Tab(icon: Icon(Icons.headphones_rounded), text: 'Listening'),
            Tab(icon: Icon(Icons.menu_book_rounded), text: 'Reading'),
            Tab(icon: Icon(Icons.edit_note_rounded), text: 'Writing'),
            Tab(icon: Icon(Icons.mic_rounded), text: 'Speaking'),
          ],
        ),
      ),
      body: Column(
        children: [
          _buildTopCefrAndTopicBar(context),
          if (_poolNotice != null && _poolNotice!.isNotEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 4),
              child: Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: AppColors.primary.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  _poolNotice!,
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ),
            ),
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                _buildVocabularyTab(context),
                _buildGrammarTab(context),
                _buildListeningTab(context),
                _buildReadingTab(context),
                _buildWritingTab(context),
                _buildSpeakingTab(context),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTopCefrAndTopicBar(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        border: Border(
          bottom: BorderSide(color: AppColors.grey300.withValues(alpha: 0.5)),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                const Text(
                  'CEFR: ',
                  style: TextStyle(fontWeight: FontWeight.w800, fontSize: 12),
                ),
                ...kCefrLevels.map((lvl) {
                  final selected = _selectedCefr == lvl;
                  return Padding(
                    padding: const EdgeInsets.only(right: 6),
                    child: ChoiceChip(
                      label: Text(lvl),
                      selected: selected,
                      visualDensity: VisualDensity.compact,
                      onSelected: (_) {
                        setState(() => _selectedCefr = lvl);
                        unawaited(_loadActiveTab());
                      },
                    ),
                  );
                }),
                const SizedBox(width: 8),
                DropdownButton<String>(
                  value: _selectedTopic,
                  isDense: true,
                  underline: const SizedBox.shrink(),
                  items: kContentTopics
                      .map(
                        (t) => DropdownMenuItem(
                          value: t,
                          child: Text('Topic: $t'),
                        ),
                      )
                      .toList(),
                  onChanged: (val) {
                    if (val == null) return;
                    setState(() => _selectedTopic = val);
                    unawaited(_loadActiveTab());
                  },
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyPoolState(BuildContext context, String skillLabel) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            OtterMascotWidget(
              expression: OtterExpression.thinking,
              santaCostume: context.universe.isChristmasWinter,
              size: 64,
            ),
            const SizedBox(height: 12),
            Text(
              'Chưa có bài $skillLabel ở cấp độ $_selectedCefr cho bộ lọc hiện tại.',
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: () {
                setState(() {
                  _selectedTopic = 'All';
                  _listeningTypeFilter = 'All';
                  _readingTypeFilter = 'All';
                  _writingTypeFilter = 'All';
                });
                unawaited(_loadActiveTab());
              },
              icon: const Icon(Icons.filter_alt_off_rounded),
              label: const Text('Đặt lại bộ lọc chủ đề'),
            ),
          ],
        ),
      ),
    );
  }

  // ── 1. VOCABULARY TAB ──────────────────────────────────────────────────────
  Widget _buildVocabularyTab(BuildContext context) {
    if (_isLoading && _vocabItems.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }
    final list = _vocabMistakeReview ? _vocabMistakes : _vocabItems;
    if (list.isEmpty) {
      return _buildEmptyPoolState(context, 'Từ vựng');
    }
    final idx = _vocabIndex.clamp(0, list.length - 1);
    final item = list[idx];

    Future<void> handleSrs(bool known) async {
      if (!known && !_vocabMistakes.any((m) => m.id == item.id)) {
        _vocabMistakes.add(item);
      }
      unawaited(
        _contentBank.recordEncounter(
          contentItemId: item.id,
          isCorrect: known,
          score: known ? 100.0 : 40.0,
          userAnswer: known ? 'known' : 'review_again',
          correctAnswer: item.word,
          explanation: item.vietnameseMeaning,
        ),
      );
      unawaited(
        _skillRecorder.record([
          ExerciseResultData(
            exerciseType: 'vocabulary_flashcard',
            skill: SkillType.vocabulary,
            difficultyLevel: _selectedCefr,
            isCorrect: known,
            score: known ? 100.0 : 30.0,
            conceptId: vocabConceptId(item.word),
          ),
        ]),
      );
      if (!mounted) return;
      if (idx + 1 < list.length) {
        setState(() {
          _vocabIndex = idx + 1;
          _vocabFlipped = false;
        });
      } else {
        await _loadActiveTab(excludeCurrent: true);
      }
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Wrap(
          spacing: 8,
          runSpacing: 8,
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            Text(
              'Thẻ ${idx + 1} / ${list.length}',
              style: Theme.of(context).textTheme.labelLarge,
            ),
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (_vocabMistakes.isNotEmpty)
                  FilterChip(
                    selected: _vocabMistakeReview,
                    label: Text('Ôn từ chưa nhớ (${_vocabMistakes.length})'),
                    onSelected: (v) => setState(() {
                      _vocabMistakeReview = v;
                      _vocabIndex = 0;
                      _vocabFlipped = false;
                    }),
                  ),
                const SizedBox(width: 8),
                OutlinedButton(
                  onPressed: () => _loadActiveTab(excludeCurrent: true),
                  child: const Text('Bộ từ mới'),
                ),
              ],
            ),
          ],
        ),
        const SizedBox(height: 12),
        Material(
          color: Theme.of(context).cardColor,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
            side: BorderSide(color: AppColors.primary.withValues(alpha: 0.25)),
          ),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: () => setState(() => _vocabFlipped = !_vocabFlipped),
            borderRadius: BorderRadius.circular(20),
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                Row(
                  children: [
                    CefrBadge(level: item.cefrLevel, size: CefrBadgeSize.small),
                    const SizedBox(width: 8),
                    Chip(
                      label: Text(item.partOfSpeech),
                      visualDensity: VisualDensity.compact,
                    ),
                    const Spacer(),
                    IconButton(
                      tooltip: 'Phát âm từ',
                      icon: const Icon(Icons.volume_up_rounded),
                      onPressed: () => _speakText(item.word),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  item.word,
                  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
                if (item.ipa != null && item.ipa!.isNotEmpty)
                  Text(
                    item.ipa!,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      color: AppColors.primary,
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                const SizedBox(height: 10),
                Text(
                  _vocabFlipped
                      ? 'Chạm thẻ để thu gọn'
                      : 'Chạm thẻ để xem đầy đủ nghĩa, ví dụ, collocations & mẹo nhớ',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: AppColors.textGrey,
                  ),
                ),
                const Divider(height: 22),
                Text(
                  'Định nghĩa (EN): ${item.definition}',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                if (item.vietnameseMeaning.isNotEmpty) ...[
                  const SizedBox(height: 6),
                  Text(
                    'Nghĩa tiếng Việt: ${item.vietnameseMeaning}',
                    style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                      color: AppColors.primary,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ],
                if (_vocabFlipped) ...[
                  if (item.senses.isNotEmpty) ...[
                    const SizedBox(height: 14),
                    const Text(
                      'Các sắc thái nghĩa (Multiple Senses)',
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 4),
                    ...item.senses.map(
                      (s) => Padding(
                        padding: const EdgeInsets.only(bottom: 4),
                        child: Text(
                          '• [${s['pos'] ?? ''}] ${s['en'] ?? ''} — ${s['vi'] ?? ''}',
                        ),
                      ),
                    ),
                  ],
                  if (item.bilingualExamples.isNotEmpty) ...[
                    const SizedBox(height: 12),
                    const Text(
                      'Ví dụ song ngữ',
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 4),
                    ...item.bilingualExamples.map(
                      (ex) => ListTile(
                        dense: true,
                        contentPadding: EdgeInsets.zero,
                        title: Text(ex['en'] ?? ''),
                        subtitle: Text(ex['vi'] ?? ''),
                        trailing: IconButton(
                          icon: const Icon(Icons.volume_up_outlined, size: 18),
                          onPressed: () => _speakText(ex['en'] ?? ''),
                        ),
                      ),
                    ),
                  ],
                  if (item.collocations.isNotEmpty) ...[
                    const SizedBox(height: 10),
                    const Text(
                      'Collocations',
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 6),
                    Wrap(
                      spacing: 6,
                      runSpacing: 6,
                      children: item.collocations
                          .map((c) => Chip(label: Text(c), visualDensity: VisualDensity.compact))
                          .toList(),
                    ),
                  ],
                  if (item.synonyms.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text('Đồng nghĩa (Synonyms): ${item.synonyms.join(', ')}'),
                  ],
                  if (item.antonyms.isNotEmpty) ...[
                    const SizedBox(height: 4),
                    Text('Trái nghĩa (Antonyms): ${item.antonyms.join(', ')}'),
                  ],
                  if (item.commonMistakes.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text(
                      'Lỗi hay gặp: ${item.commonMistakes.join(' ')}',
                      style: const TextStyle(color: AppColors.deepOrange),
                    ),
                  ],
                  if (item.memoryTip.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text(
                      'Mẹo nhớ: ${item.memoryTip}',
                      style: const TextStyle(fontStyle: FontStyle.italic),
                    ),
                  ],
                  ],
                ],
              ),
            ),
          ),
        ),
        const SizedBox(height: 16),
        Wrap(
          spacing: 10,
          runSpacing: 10,
          alignment: WrapAlignment.center,
          children: [
            OutlinedButton.icon(
              onPressed: () => handleSrs(false),
              icon: const Icon(Icons.replay_rounded, color: AppColors.errorBright),
              label: const Text('Ôn lại (Chưa nhớ)'),
            ),
            OutlinedButton.icon(
              onPressed: () => handleSrs(false),
              icon: const Icon(Icons.help_outline_rounded, color: AppColors.orange),
              label: const Text('Khó'),
            ),
            FilledButton.icon(
              onPressed: () => handleSrs(true),
              icon: const Icon(Icons.check_rounded),
              label: const Text('Nhớ tốt'),
            ),
            ElevatedButton.icon(
              onPressed: () => handleSrs(true),
              icon: const Icon(Icons.star_rounded),
              label: const Text('Rất thuộc'),
            ),
          ],
        ),
      ],
    );
  }

  // ── 2. GRAMMAR TAB ─────────────────────────────────────────────────────────
  Widget _buildGrammarTab(BuildContext context) {
    if (_isLoading && _grammarItems.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_grammarItems.isEmpty) {
      return _buildEmptyPoolState(context, 'Ngữ pháp');
    }
    final idx = _grammarIndex.clamp(0, _grammarItems.length - 1);
    final item = _grammarItems[idx];
    final options = item.options;
    final exp = item.explanationMap;

    void submitGrammar() {
      final userAnswer = options.isNotEmpty
          ? (_grammarSelectedOption ?? '')
          : _grammarTextController.text.trim();
      if (userAnswer.isEmpty) return;
      final isCorrect =
          userAnswer.trim().toLowerCase() ==
          item.correctAnswer.trim().toLowerCase();

      setState(() {
        _grammarSubmitted = true;
        _grammarTotal++;
        if (isCorrect) _grammarCorrect++;
      });

      unawaited(
        _contentBank.recordEncounter(
          contentItemId: item.id,
          isCorrect: isCorrect,
          score: isCorrect ? 100.0 : 0.0,
          userAnswer: userAnswer,
          correctAnswer: item.correctAnswer,
          explanation: exp['why_correct']?.toString() ?? item.theory,
        ),
      );
      unawaited(
        _skillRecorder.record([
          ExerciseResultData(
            exerciseType: item.exerciseType,
            skill: SkillType.grammar,
            difficultyLevel: item.cefrLevel,
            isCorrect: isCorrect,
            score: isCorrect ? 100.0 : 0.0,
          ),
        ]),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Câu ${idx + 1} / ${_grammarItems.length} · Đúng: $_grammarCorrect/$_grammarTotal',
              style: Theme.of(context).textTheme.labelLarge,
            ),
            CefrBadge(level: item.cefrLevel, size: CefrBadgeSize.small),
          ],
        ),
        const SizedBox(height: 10),
        ExpansionTile(
          initiallyExpanded: true,
          title: Text(
            item.title.isNotEmpty ? item.title : 'Lý thuyết & Cấu trúc',
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          childrenPadding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
          children: [
            if (item.theory.isNotEmpty)
              Align(
                alignment: Alignment.centerLeft,
                child: Text('Lý thuyết: ${item.theory}'),
              ),
            if (item.grammarForm.isNotEmpty) ...[
              const SizedBox(height: 6),
              Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  'Công thức: ${item.grammarForm}',
                  style: const TextStyle(
                    fontWeight: FontWeight.w700,
                    color: AppColors.primary,
                  ),
                ),
              ),
            ],
            if (item.grammarUsage.isNotEmpty) ...[
              const SizedBox(height: 4),
              Align(
                alignment: Alignment.centerLeft,
                child: Text('Cách dùng: ${item.grammarUsage}'),
              ),
            ],
            if (item.commonMistakes.isNotEmpty) ...[
              const SizedBox(height: 4),
              Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  'Lỗi thường gặp: ${item.commonMistakes.join('; ')}',
                  style: const TextStyle(color: AppColors.deepOrange),
                ),
              ),
            ],
          ],
        ),
        const SizedBox(height: 10),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Theme.of(context).cardColor,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.grey300.withValues(alpha: 0.7)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                item.promptEn,
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w700,
                ),
              ),
              if (item.promptVi != null && item.promptVi!.isNotEmpty) ...[
                const SizedBox(height: 6),
                Text(
                  item.promptVi!,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    fontStyle: FontStyle.italic,
                  ),
                ),
              ],
              const SizedBox(height: 14),
              if (options.isNotEmpty)
                ...options.map((opt) {
                  final selected = _grammarSelectedOption == opt;
                  final isRightOpt =
                      opt.trim().toLowerCase() ==
                      item.correctAnswer.trim().toLowerCase();
                  Color? tileColor;
                  if (_grammarSubmitted) {
                    if (isRightOpt) {
                      tileColor = AppColors.greenSuccessBright.withValues(alpha: 0.14);
                    } else if (selected) {
                      tileColor = AppColors.errorBright.withValues(alpha: 0.14);
                    }
                  }
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: InkWell(
                      onTap: _grammarSubmitted
                          ? null
                          : () => setState(() => _grammarSelectedOption = opt),
                      borderRadius: BorderRadius.circular(12),
                      child: Container(
                        width: double.infinity,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 12,
                        ),
                        decoration: BoxDecoration(
                          color: tileColor ??
                              (selected
                                  ? AppColors.primary.withValues(alpha: 0.12)
                                  : null),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(
                            color: selected
                                ? AppColors.primary
                                : AppColors.grey300,
                          ),
                        ),
                        child: Text(
                          opt,
                          style: TextStyle(
                            fontWeight: selected ? FontWeight.w700 : null,
                          ),
                        ),
                      ),
                    ),
                  );
                })
              else
                TextField(
                  controller: _grammarTextController,
                  enabled: !_grammarSubmitted,
                  decoration: InputDecoration(
                    labelText: 'Điền hoặc sửa câu đúng',
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
              const SizedBox(height: 10),
              Row(
                children: [
                  if (!_grammarSubmitted)
                    FilledButton(
                      onPressed:
                          (options.isNotEmpty &&
                                      _grammarSelectedOption == null) ||
                                  (options.isEmpty &&
                                      _grammarTextController.text
                                          .trim()
                                          .isEmpty)
                              ? null
                              : submitGrammar,
                      child: const Text('Kiểm tra đáp án'),
                    )
                  else
                    FilledButton.icon(
                      onPressed: () {
                        if (idx + 1 < _grammarItems.length) {
                          setState(() {
                            _grammarIndex = idx + 1;
                            _grammarSelectedOption = null;
                            _grammarTextController.clear();
                            _grammarSubmitted = false;
                          });
                        } else {
                          unawaited(_loadActiveTab(excludeCurrent: true));
                        }
                      },
                      icon: const Icon(Icons.arrow_forward_rounded),
                      label: const Text('Câu tiếp theo'),
                    ),
                ],
              ),
            ],
          ),
        ),
        if (_grammarSubmitted && exp.isNotEmpty) ...[
          const SizedBox(height: 14),
          _buildTwelveSectionExplanation(context, exp),
        ],
      ],
    );
  }

  Widget _buildTwelveSectionExplanation(
    BuildContext context,
    Map<String, dynamic> exp,
  ) {
    final rows = <(String, String)>[
      if ((exp['correct_answer'] ?? '').toString().isNotEmpty)
        ('Đáp án đúng', exp['correct_answer'].toString()),
      if ((exp['vietnamese_meaning'] ?? '').toString().isNotEmpty)
        ('Nghĩa tiếng Việt', exp['vietnamese_meaning'].toString()),
      if ((exp['why_correct'] ?? '').toString().isNotEmpty)
        ('Vì sao đúng', exp['why_correct'].toString()),
      if ((exp['grammar_rule'] ?? '').toString().isNotEmpty)
        ('Quy tắc ngữ pháp', exp['grammar_rule'].toString()),
      if ((exp['ipa'] ?? '').toString().isNotEmpty)
        ('Phát âm IPA', exp['ipa'].toString()),
      if ((exp['part_of_speech'] ?? '').toString().isNotEmpty)
        ('Từ loại', exp['part_of_speech'].toString()),
      if ((exp['usage_context'] ?? '').toString().isNotEmpty)
        ('Ngữ cảnh sử dụng', exp['usage_context'].toString()),
      if ((exp['memory_tip'] ?? '').toString().isNotEmpty)
        ('Mẹo ghi nhớ', exp['memory_tip'].toString()),
    ];

    final whyOthers = exp['why_others_wrong'];
    final alternatives = exp['alternatives'];
    final mistakes = exp['common_mistakes'];
    final examples = exp['bilingual_examples'];

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.06),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.primary.withValues(alpha: 0.2)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Giải thích chi tiết sau khi trả lời',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w800,
              color: AppColors.primary,
            ),
          ),
          const SizedBox(height: 10),
          ...rows.map(
            (r) => Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Text('${r.$1}: ${r.$2}'),
            ),
          ),
          if (whyOthers is Map && whyOthers.isNotEmpty) ...[
            const SizedBox(height: 6),
            const Text(
              'Vì sao các phương án khác sai:',
              style: TextStyle(fontWeight: FontWeight.w700),
            ),
            ...whyOthers.entries.map(
              (e) => Text('• ${e.key}: ${e.value}'),
            ),
          ],
          if (examples is List && examples.isNotEmpty) ...[
            const SizedBox(height: 6),
            const Text(
              'Ví dụ song ngữ:',
              style: TextStyle(fontWeight: FontWeight.w700),
            ),
            ...examples.whereType<Map>().map(
              (ex) => Text('• ${ex['en']} — ${ex['vi']}'),
            ),
          ],
          if (alternatives is List && alternatives.isNotEmpty) ...[
            const SizedBox(height: 6),
            Text('Cách diễn đạt tương đương: ${alternatives.join(', ')}'),
          ],
          if (mistakes is List && mistakes.isNotEmpty) ...[
            const SizedBox(height: 6),
            Text(
              'Lỗi dễ mắc: ${mistakes.join('; ')}',
              style: const TextStyle(color: AppColors.deepOrange),
            ),
          ],
        ],
      ),
    );
  }

  // ── 3. LISTENING TAB ───────────────────────────────────────────────────────
  Widget _buildListeningTab(BuildContext context) {
    final typeChips = SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
      child: Row(
        children: _listeningTypes.map((t) {
          return Padding(
            padding: const EdgeInsets.only(right: 6),
            child: FilterChip(
              label: Text(_formatStudioTypeLabel(context, t)),
              selected: _listeningTypeFilter == t,
              visualDensity: VisualDensity.compact,
              onSelected: (_) {
                setState(() => _listeningTypeFilter = t);
                unawaited(_loadActiveTab());
              },
            ),
          );
        }).toList(),
      ),
    );

    if (_isLoading && _listeningItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          const Expanded(child: Center(child: CircularProgressIndicator())),
        ],
      );
    }

    if (_listeningItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          Expanded(child: _buildEmptyPoolState(context, 'Nghe hiểu')),
        ],
      );
    }

    final idx = _listeningIndex.clamp(0, _listeningItems.length - 1);
    final item = _listeningItems[idx];
    final questions = item.questions;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        typeChips,
        const SizedBox(height: 8),
        Row(
          children: [
            CefrBadge(level: item.cefrLevel, size: CefrBadgeSize.small),
            const SizedBox(width: 8),
            Chip(
              label: Text(item.subMode ?? 'listening'),
              visualDensity: VisualDensity.compact,
            ),
            const Spacer(),
            Text('${idx + 1} / ${_listeningItems.length}'),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          item.title,
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w800,
          ),
        ),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            ElevatedButton.icon(
              onPressed: _isListeningSpeaking
                  ? () {
                      WebTtsHelper.stop();
                      setState(() => _isListeningSpeaking = false);
                    }
                  : () => _speakText(item.transcript, rate: _listeningSpeed),
              icon: Icon(
                _isListeningSpeaking ? Icons.stop : Icons.play_arrow_rounded,
              ),
              label: Text(
                _isListeningSpeaking ? 'Dừng phát' : 'Phát audio luyện nghe',
              ),
            ),
            for (final spd in const [0.75, 1.0, 1.25])
              ChoiceChip(
                label: Text('${spd}x'),
                selected: _listeningSpeed == spd,
                visualDensity: VisualDensity.compact,
                onSelected: (_) => setState(() => _listeningSpeed = spd),
              ),
          ],
        ),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          children: [
            TextButton.icon(
              onPressed: () => setState(
                () => _showListeningTranscript = !_showListeningTranscript,
              ),
              icon: const Icon(Icons.subtitles_outlined, size: 16),
              label: Text(
                _showListeningTranscript ? 'Ẩn Transcript' : 'Hiện Transcript',
              ),
            ),
            TextButton.icon(
              onPressed: () =>
                  setState(() => _showListeningVi = !_showListeningVi),
              icon: const Icon(Icons.translate_rounded, size: 16),
              label: Text(_showListeningVi ? 'Ẩn bản dịch VI' : 'Hiện bản dịch VI'),
            ),
          ],
        ),
        if (_showListeningTranscript)
          Container(
            padding: const EdgeInsets.all(12),
            margin: const EdgeInsets.only(bottom: 8),
            decoration: BoxDecoration(
              color: Theme.of(context).cardColor,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.grey300),
            ),
            child: Text(item.transcript),
          ),
        if (_showListeningVi && item.transcriptVi.isNotEmpty)
          Container(
            padding: const EdgeInsets.all(12),
            margin: const EdgeInsets.only(bottom: 12),
            decoration: BoxDecoration(
              color: AppColors.primary.withValues(alpha: 0.06),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Text(item.transcriptVi),
          ),
        // Dictation check
        if (item.dictationTarget.isNotEmpty) ...[
          const SizedBox(height: 8),
          const Text(
            'Nghe chép chính tả (Dictation Check)',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 6),
          TextField(
            controller: _dictationController,
            maxLines: 2,
            decoration: InputDecoration(
              hintText: 'Gõ lại câu bạn nghe được...',
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),
          const SizedBox(height: 6),
          Align(
            alignment: Alignment.centerRight,
            child: OutlinedButton(
              onPressed: () {
                final targetWords = item.dictationTarget
                    .toLowerCase()
                    .replaceAll(RegExp(r'[^\w\s]'), '')
                    .split(RegExp(r'\s+'))
                    .where((w) => w.isNotEmpty)
                    .toList();
                final typedWords = _dictationController.text
                    .toLowerCase()
                    .replaceAll(RegExp(r'[^\w\s]'), '')
                    .split(RegExp(r'\s+'))
                    .where((w) => w.isNotEmpty)
                    .toSet();
                final matched = targetWords.where(typedWords.contains).length;
                final pct = targetWords.isEmpty
                    ? 0
                    : ((matched / targetWords.length) * 100).round();
                setState(() {
                  _dictationFeedback =
                      'Khớp $matched/${targetWords.length} từ ($pct%). Câu chuẩn: "${item.dictationTarget}"';
                });
              },
              child: const Text('Kiểm tra chính tả'),
            ),
          ),
          if (_dictationFeedback != null)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: Text(
                _dictationFeedback!,
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
            ),
        ],
        // Comprehension questions
        ...List.generate(questions.length, (qIdx) {
          final q = questions[qIdx];
          return _ComprehensionQuestionCard(
            index: qIdx,
            question: q,
            selected: _listeningAnswers[qIdx],
            submitted: _listeningQuizSubmitted,
            onSelect: (opt) => setState(() => _listeningAnswers[qIdx] = opt),
          );
        }),
        const SizedBox(height: 10),
        Row(
          children: [
            if (questions.isNotEmpty && !_listeningQuizSubmitted)
              FilledButton(
                onPressed: () {
                  final correctCount = [
                    for (var i = 0; i < questions.length; i++)
                      if (_listeningAnswers[i] == questions[i].correctAnswer) 1,
                  ].length;
                  final pct = (correctCount / questions.length) * 100.0;
                  setState(() => _listeningQuizSubmitted = true);
                  unawaited(
                    _contentBank.recordEncounter(
                      contentItemId: item.id,
                      isCorrect: pct >= 60,
                      score: pct,
                    ),
                  );
                },
                child: const Text('Nộp bài nghe'),
              )
            else
              FilledButton.icon(
                onPressed: () {
                  if (idx + 1 < _listeningItems.length) {
                    setState(() {
                      _listeningIndex = idx + 1;
                      _listeningAnswers.clear();
                      _listeningQuizSubmitted = false;
                      _dictationController.clear();
                      _dictationFeedback = null;
                    });
                  } else {
                    unawaited(_loadActiveTab(excludeCurrent: true));
                  }
                },
                icon: const Icon(Icons.arrow_forward_rounded),
                label: const Text('Bài nghe tiếp theo'),
              ),
          ],
        ),
      ],
    );
  }

  // ── 4. READING TAB ─────────────────────────────────────────────────────────
  Widget _buildReadingTab(BuildContext context) {
    final typeChips = SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
      child: Row(
        children: _readingTypes.map((t) {
          return Padding(
            padding: const EdgeInsets.only(right: 6),
            child: FilterChip(
              label: Text(_formatStudioTypeLabel(context, t)),
              selected: _readingTypeFilter == t,
              visualDensity: VisualDensity.compact,
              onSelected: (_) {
                setState(() => _readingTypeFilter = t);
                unawaited(_loadActiveTab());
              },
            ),
          );
        }).toList(),
      ),
    );

    if (_isLoading && _readingItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          const Expanded(child: Center(child: CircularProgressIndicator())),
        ],
      );
    }

    if (_readingItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          Expanded(child: _buildEmptyPoolState(context, 'Đọc hiểu')),
        ],
      );
    }

    final idx = _readingIndex.clamp(0, _readingItems.length - 1);
    final item = _readingItems[idx];
    final glossary = item.contextualVocabulary;
    final questions = item.questions;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        typeChips,
        const SizedBox(height: 8),
        Row(
          children: [
            CefrBadge(level: item.cefrLevel, size: CefrBadgeSize.small),
            const SizedBox(width: 8),
            Chip(
              label: Text(item.subMode ?? 'reading'),
              visualDensity: VisualDensity.compact,
            ),
            const Spacer(),
            Text('${idx + 1} / ${_readingItems.length}'),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          item.title,
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w800,
          ),
        ),
        const SizedBox(height: 10),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Theme.of(context).cardColor,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.grey300.withValues(alpha: 0.7)),
          ),
          child: SelectableText(
            item.passage,
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(height: 1.55),
          ),
        ),
        if (item.passageVi.isNotEmpty) ...[
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              onPressed: () => setState(() => _showReadingVi = !_showReadingVi),
              icon: const Icon(Icons.translate_rounded, size: 16),
              label: Text(
                _showReadingVi ? 'Ẩn bản dịch tiếng Việt' : 'Hiện bản dịch tiếng Việt',
              ),
            ),
          ),
          if (_showReadingVi)
            Container(
              padding: const EdgeInsets.all(12),
              margin: const EdgeInsets.only(bottom: 12),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.06),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(item.passageVi),
            ),
        ],
        if (glossary.isNotEmpty) ...[
          const SizedBox(height: 8),
          const Text(
            'Từ vựng trong ngữ cảnh (chạm từ để xem IPA & nghĩa)',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: glossary.map((g) {
              final selected = _selectedGlossaryWord?.word == g.word;
              return ActionChip(
                label: Text(g.word),
                backgroundColor: selected
                    ? AppColors.primary.withValues(alpha: 0.14)
                    : null,
                onPressed: () => setState(() => _selectedGlossaryWord = g),
              );
            }).toList(),
          ),
          if (_selectedGlossaryWord != null) ...[
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.accentMint.withValues(alpha: 0.14),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '${_selectedGlossaryWord!.word} ${_selectedGlossaryWord!.ipa}',
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                  Text('Nghĩa: ${_selectedGlossaryWord!.meaningVi}'),
                  if (_selectedGlossaryWord!.example.isNotEmpty)
                    Text('Ví dụ: "${_selectedGlossaryWord!.example}"'),
                ],
              ),
            ),
          ],
        ],
        const SizedBox(height: 14),
        ...List.generate(questions.length, (qIdx) {
          return _ComprehensionQuestionCard(
            index: qIdx,
            question: questions[qIdx],
            selected: _readingAnswers[qIdx],
            submitted: _readingQuizSubmitted,
            onSelect: (opt) => setState(() => _readingAnswers[qIdx] = opt),
          );
        }),
        const SizedBox(height: 10),
        Row(
          children: [
            if (questions.isNotEmpty && !_readingQuizSubmitted)
              FilledButton(
                onPressed: () {
                  final correctCount = [
                    for (var i = 0; i < questions.length; i++)
                      if (_readingAnswers[i] == questions[i].correctAnswer) 1,
                  ].length;
                  final pct = (correctCount / questions.length) * 100.0;
                  setState(() => _readingQuizSubmitted = true);
                  unawaited(
                    _contentBank.recordEncounter(
                      contentItemId: item.id,
                      isCorrect: pct >= 60,
                      score: pct,
                    ),
                  );
                },
                child: const Text('Nộp bài đọc'),
              )
            else
              FilledButton.icon(
                onPressed: () {
                  if (idx + 1 < _readingItems.length) {
                    setState(() {
                      _readingIndex = idx + 1;
                      _selectedGlossaryWord = null;
                      _readingAnswers.clear();
                      _readingQuizSubmitted = false;
                    });
                  } else {
                    unawaited(_loadActiveTab(excludeCurrent: true));
                  }
                },
                icon: const Icon(Icons.arrow_forward_rounded),
                label: const Text('Bài đọc tiếp theo'),
              ),
          ],
        ),
      ],
    );
  }

  // ── 5. WRITING TAB ─────────────────────────────────────────────────────────
  Widget _buildWritingTab(BuildContext context) {
    final typeChips = SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
      child: Row(
        children: _writingTypes.map((t) {
          return Padding(
            padding: const EdgeInsets.only(right: 6),
            child: FilterChip(
              label: Text(_formatStudioTypeLabel(context, t)),
              selected: _writingTypeFilter == t,
              visualDensity: VisualDensity.compact,
              onSelected: (_) {
                setState(() => _writingTypeFilter = t);
                unawaited(_loadActiveTab());
              },
            ),
          );
        }).toList(),
      ),
    );

    if (_isLoading && _writingItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          const Expanded(child: Center(child: CircularProgressIndicator())),
        ],
      );
    }

    if (_writingItems.isEmpty) {
      return Column(
        children: [
          typeChips,
          Expanded(child: _buildEmptyPoolState(context, 'Viết')),
        ],
      );
    }

    final idx = _writingIndex.clamp(0, _writingItems.length - 1);
    final item = _writingItems[idx];
    final currentWords = _writingController.text
        .trim()
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty)
        .length;

    Future<void> loadWritingDiff(String text, {String? level}) async {
      final targetLvl = level ?? _writingDiffTargetLevel;
      if (text.trim().isEmpty) return;
      final reqSeq = ++_writingDiffRequestSeq;
      setState(() {
        _isLoadingWritingDiff = true;
        _writingDiffError = null;
      });
      try {
        final diff = await _writingDiffService.reviewWriting(
          text: text,
          promptEn: item.promptEn,
          targetLevel: targetLvl,
          writingType: item.writingType,
        );
        if (!mounted || reqSeq != _writingDiffRequestSeq) return;
        setState(() {
          _writingDiffResult = diff;
          _isLoadingWritingDiff = false;
        });
      } catch (_) {
        if (!mounted || reqSeq != _writingDiffRequestSeq) return;
        setState(() {
          _isLoadingWritingDiff = false;
          _writingDiffError = 'writingDiff.loadError'.tr();
        });
      }
    }

    Future<void> submitWriting() async {
      setState(() => _isEvaluatingWriting = true);
      final submittedText = _writingController.text;
      _lastSubmittedWritingText = submittedText;
      unawaited(loadWritingDiff(submittedText));
      final eval = await _contentBank.evaluateWriting(
        promptEn: item.promptEn,
        responseText: submittedText,
        writingType: item.writingType,
        cefrLevel: item.cefrLevel,
        minWords: item.minWords,
        maxWords: item.maxWords,
        checklist: item.checklist,
      );
      if (!mounted) return;
      setState(() {
        _isEvaluatingWriting = false;
        _writingResult = eval;
      });
      unawaited(
        _contentBank.recordEncounter(
          contentItemId: item.id,
          isCorrect: eval.overallScore >= 65,
          score: eval.overallScore,
          userAnswer: submittedText,
        ),
      );
      unawaited(
        _skillRecorder.record([
          ExerciseResultData(
            exerciseType: 'writing_${item.writingType}',
            skill: SkillType.writing,
            difficultyLevel: item.cefrLevel,
            isCorrect: eval.overallScore >= 65,
            score: eval.overallScore,
          ),
        ]),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        typeChips,
        const SizedBox(height: 8),
        Row(
          children: [
            CefrBadge(level: item.cefrLevel, size: CefrBadgeSize.small),
            const SizedBox(width: 8),
            Chip(
              label: Text(item.writingType),
              visualDensity: VisualDensity.compact,
            ),
            const Spacer(),
            Text('Số từ: $currentWords / ${item.minWords}–${item.maxWords}'),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          item.title,
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w800,
          ),
        ),
        const SizedBox(height: 6),
        Text(item.promptEn),
        if (item.promptVi != null && item.promptVi!.isNotEmpty) ...[
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton(
              onPressed: () => setState(() => _showWritingVi = !_showWritingVi),
              child: Text(_showWritingVi ? 'Ẩn gợi ý VI' : 'Hiện gợi ý VI'),
            ),
          ),
          if (_showWritingVi)
            Text(
              item.promptVi!,
              style: const TextStyle(fontStyle: FontStyle.italic),
            ),
        ],
        if (item.checklist.isNotEmpty) ...[
          const SizedBox(height: 10),
          const Text(
            'Checklist tiêu chí:',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          ...item.checklist.map(
            (c) => Padding(
              padding: const EdgeInsets.only(top: 3),
              child: Text('• $c'),
            ),
          ),
        ],
        if (item.usefulPhrases.isNotEmpty) ...[
          const SizedBox(height: 8),
          ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: const Text(
              'Cụm từ gợi ý (Useful Phrases)',
              style: TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
            ),
            children: item.usefulPhrases
                .map(
                  (p) => ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    title: Text(p),
                  ),
                )
                .toList(),
          ),
        ],
        const SizedBox(height: 8),
        TextField(
          controller: _writingController,
          maxLines: 6,
          decoration: InputDecoration(
            labelText: 'Bài viết tiếng Anh của bạn',
            hintText: 'Viết bài tại đây...',
            border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
          ),
        ),
        const SizedBox(height: 10),
        Row(
          children: [
            FilledButton.icon(
              onPressed: _isEvaluatingWriting ? null : submitWriting,
              icon: _isEvaluatingWriting
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.fact_check_rounded),
              label: const Text('Chấm bài viết'),
            ),
            const SizedBox(width: 10),
            OutlinedButton(
              onPressed: () {
                if (idx + 1 < _writingItems.length) {
                  setState(() {
                    _writingIndex = idx + 1;
                    _writingController.clear();
                    _writingResult = null;
                    _writingDiffRequestSeq++;
                    _isLoadingWritingDiff = false;
                    _lastSubmittedWritingText = '';
                    _writingDiffResult = null;
                    _writingDiffError = null;
                  });
                } else {
                  setState(() {
                    _writingResult = null;
                    _writingDiffRequestSeq++;
                    _isLoadingWritingDiff = false;
                    _lastSubmittedWritingText = '';
                    _writingDiffResult = null;
                    _writingDiffError = null;
                  });
                  unawaited(_loadActiveTab(excludeCurrent: true));
                }
              },
              child: const Text('Đề tiếp theo'),
            ),
          ],
        ),
        if (_writingResult != null) ...[
          const SizedBox(height: 16),
          _buildWritingFeedbackCard(context, _writingResult!),
        ],
        if (_writingResult != null ||
            _isLoadingWritingDiff ||
            _writingDiffResult != null) ...[
          const SizedBox(height: 14),
          WritingDiffViewWidget(
            result: _writingDiffResult,
            isLoading: _isLoadingWritingDiff,
            errorMessage: _writingDiffError,
            targetLevel: _writingDiffTargetLevel,
            onTargetLevelChanged: (lvl) {
              setState(() => _writingDiffTargetLevel = lvl);
              final sourceText = _lastSubmittedWritingText.isNotEmpty
                  ? _lastSubmittedWritingText
                  : _writingController.text;
              unawaited(loadWritingDiff(sourceText, level: lvl));
            },
            onRetry: () {
              final sourceText = _lastSubmittedWritingText.isNotEmpty
                  ? _lastSubmittedWritingText
                  : _writingController.text;
              unawaited(
                loadWritingDiff(sourceText, level: _writingDiffTargetLevel),
              );
            },
            onSaveMistake: (diff) => _writingDiffService.saveDiffToMistakeNotebook(
              diff,
              sourceTitle: 'Writing Studio • ${item.title}',
              sourceId: item.id,
              promptEn: item.promptEn,
              targetLevel: _writingDiffTargetLevel,
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildWritingFeedbackCard(
    BuildContext context,
    WritingEvaluationResult res,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.06),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.primary.withValues(alpha: 0.2)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            res.summaryVi,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w800,
              color: AppColors.primary,
            ),
          ),
          const SizedBox(height: 6),
          Text(res.wordCountFeedbackVi),
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              Chip(label: Text('Ngữ pháp: ${res.grammarScore.round()}%')),
              Chip(label: Text('Từ vựng: ${res.vocabularyScore.round()}%')),
              Chip(label: Text('Mạch lạc: ${res.coherenceScore.round()}%')),
              Chip(
                label: Text('Đạt yêu cầu: ${res.taskAchievementScore.round()}%'),
              ),
            ],
          ),
          if (res.checklistResults.isNotEmpty) ...[
            const SizedBox(height: 10),
            const Text(
              'Kiểm tra checklist:',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            ...res.checklistResults.map((c) {
              final ok = c['covered'] == true;
              return Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    ok ? Icons.check_circle : Icons.radio_button_unchecked,
                    size: 16,
                    color: ok ? AppColors.greenSuccessBright : AppColors.orange,
                  ),
                  const SizedBox(width: 6),
                  Expanded(
                    child: Text('${c['item']}: ${c['evidence']}'),
                  ),
                ],
              );
            }),
          ],
          if (res.corrections.isNotEmpty) ...[
            const SizedBox(height: 10),
            const Text(
              'Gợi ý chỉnh sửa chi tiết:',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            ...res.corrections.map(
              (c) => Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  '• "${c['original']}" → "${c['suggestion']}" (${c['explanation_vi']})',
                ),
              ),
            ),
          ],
          if (res.upgradedSample.isNotEmpty) ...[
            const SizedBox(height: 12),
            const Text(
              'Bản tham khảo nâng cấp:',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 4),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Theme.of(context).cardColor,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Text(res.upgradedSample),
            ),
          ],
        ],
      ),
    );
  }

  // ── 6. SPEAKING TAB ────────────────────────────────────────────────────────
  Widget _buildSpeakingTab(BuildContext context) {
    void openSpeaking({String? mode}) {
      Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => VoicePracticeScreen(
            initialCefr: _selectedCefr,
            initialMode: mode,
            contentBankService: _contentBank,
          ),
        ),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: [
                AppColors.primary.withValues(alpha: 0.14),
                AppColors.accentMint.withValues(alpha: 0.10),
              ],
            ),
            borderRadius: BorderRadius.circular(20),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  OtterMascotWidget(
                    expression: OtterExpression.listening,
                    santaCostume: context.universe.isChristmasWinter,
                    size: 48,
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'Speaking Studio · CEFR $_selectedCefr',
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              const Text(
                'Mở phòng luyện nói 12 chế độ (Read Aloud, Shadowing, Roleplay, Interview, Debate...) đã lọc sẵn đúng cấp độ CEFR đang chọn.',
              ),
              const SizedBox(height: 14),
              FilledButton.icon(
                onPressed: () => openSpeaking(),
                icon: const Icon(Icons.mic_rounded),
                label: Text('Mở 12-Mode Speaking Studio ($_selectedCefr)'),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        const Text(
          'Chọn nhanh chế độ luyện nói:',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: kSpeakingStudioModes.map((mode) {
            return ActionChip(
              avatar: const Icon(Icons.mic_none_rounded, size: 16),
              label: Text('${mode.labelEn} (${mode.labelVi})'),
              onPressed: () => openSpeaking(mode: mode.id),
            );
          }).toList(),
        ),
      ],
    );
  }
}

class _ComprehensionQuestionCard extends StatelessWidget {
  final int index;
  final ContentQuestion question;
  final String? selected;
  final bool submitted;
  final ValueChanged<String> onSelect;

  const _ComprehensionQuestionCard({
    required this.index,
    required this.question,
    required this.selected,
    required this.submitted,
    required this.onSelect,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.grey300.withValues(alpha: 0.7)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Câu ${index + 1}: ${question.question}',
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 8),
          ...question.options.map((opt) {
            final isSel = selected == opt;
            final isRight = opt == question.correctAnswer;
            Color? bg;
            if (submitted) {
              if (isRight) {
                bg = AppColors.greenSuccessBright.withValues(alpha: 0.14);
              } else if (isSel) {
                bg = AppColors.errorBright.withValues(alpha: 0.14);
              }
            }
            return Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: InkWell(
                onTap: submitted ? null : () => onSelect(opt),
                borderRadius: BorderRadius.circular(10),
                child: Container(
                  width: double.infinity,
                  padding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 10,
                  ),
                  decoration: BoxDecoration(
                    color: bg ??
                        (isSel
                            ? AppColors.primary.withValues(alpha: 0.1)
                            : null),
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(
                      color: isSel ? AppColors.primary : AppColors.grey300,
                    ),
                  ),
                  child: Text(opt),
                ),
              ),
            );
          }),
          if (submitted && question.explanationVi.isNotEmpty) ...[
            const SizedBox(height: 4),
            Text(
              'Giải thích: ${question.explanationVi}',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: AppColors.primary,
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
