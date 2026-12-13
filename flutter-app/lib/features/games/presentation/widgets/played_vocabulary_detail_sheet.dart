import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/services/web_tts_helper.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/games/data/repositories/played_vocabulary_repository.dart';
import 'package:lexilingo_app/features/games/data/services/game_pronunciation_service.dart';
import 'package:lexilingo_app/features/games/domain/entities/game_entities.dart';
import 'package:lexilingo_app/features/games/presentation/providers/played_vocabulary_provider.dart';
import 'package:lexilingo_app/features/voice/data/datasources/voice_remote_datasource.dart';

typedef PlayedVocabSpeakCallback = Future<void> Function(String text);
typedef PlayedVocabLaunchGameCallback =
    void Function(GameType gameType, PlayedVocabularyEntry entry);

/// Opens [PlayedVocabularyDetailSheet] responsively as a centered dialog on
/// Tablet/Desktop (`>= 720px`) or a draggable bottom sheet on Mobile.
Future<void> showPlayedVocabularyDetailSheet(
  BuildContext context, {
  required PlayedVocabularyEntry entry,
  PlayedVocabularyProvider? provider,
  PlayedVocabSpeakCallback? onSpeak,
  PlayedVocabLaunchGameCallback? onPracticeInGame,
}) {
  final width = MediaQuery.sizeOf(context).width;
  if (width >= 720) {
    return showDialog<void>(
      context: context,
      builder: (dialogContext) {
        final maxHeight = MediaQuery.sizeOf(dialogContext).height * 0.86;
        return Dialog(
          backgroundColor: Colors.transparent,
          insetPadding: const EdgeInsets.symmetric(
            horizontal: 24,
            vertical: 24,
          ),
          child: ConstrainedBox(
            constraints: BoxConstraints(maxWidth: 580, maxHeight: maxHeight),
            child: PlayedVocabularyDetailSheet(
              entry: entry,
              provider: provider,
              isDialog: true,
              onSpeak: onSpeak,
              onPracticeInGame: onPracticeInGame,
            ),
          ),
        );
      },
    );
  }

  return showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.transparent,
    builder: (sheetContext) {
      final maxHeight = MediaQuery.sizeOf(sheetContext).height * 0.9;
      return ConstrainedBox(
        constraints: BoxConstraints(maxHeight: maxHeight),
        child: PlayedVocabularyDetailSheet(
          entry: entry,
          provider: provider,
          isDialog: false,
          onSpeak: onSpeak,
          onPracticeInGame: onPracticeInGame,
        ),
      );
    },
  );
}

/// Responsive detail view for a single played vocabulary entry.
class PlayedVocabularyDetailSheet extends StatefulWidget {
  final PlayedVocabularyEntry entry;
  final PlayedVocabularyProvider? provider;
  final bool isDialog;
  final PlayedVocabSpeakCallback? onSpeak;
  final PlayedVocabLaunchGameCallback? onPracticeInGame;

  const PlayedVocabularyDetailSheet({
    super.key,
    required this.entry,
    this.provider,
    this.isDialog = false,
    this.onSpeak,
    this.onPracticeInGame,
  });

  @override
  State<PlayedVocabularyDetailSheet> createState() =>
      _PlayedVocabularyDetailSheetState();
}

class _PlayedVocabularyDetailSheetState
    extends State<PlayedVocabularyDetailSheet> {
  late PlayedVocabularyEntry _entry;
  bool _isSpeaking = false;
  bool _isTogglingKnown = false;
  bool _isAddingToReview = false;
  AudioPlayer? _audioPlayer;
  GamePronunciationService? _pronunciationService;

  @override
  void initState() {
    super.initState();
    _entry = widget.entry;
    widget.provider?.addListener(_syncFromProvider);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _refreshDetailIfAvailable();
    });
  }

  @override
  void dispose() {
    widget.provider?.removeListener(_syncFromProvider);
    unawaited(_audioPlayer?.dispose());
    unawaited(_pronunciationService?.dispose());
    super.dispose();
  }

  void _syncFromProvider() {
    final provider = widget.provider;
    if (!mounted || provider == null) return;
    for (final item in provider.items) {
      if (item.entryId == _entry.entryId) {
        setState(() => _entry = item);
        return;
      }
    }
  }

  Future<void> _refreshDetailIfAvailable() async {
    final provider = widget.provider;
    if (provider == null || _entry.entryId.isEmpty) return;
    final detail = await provider.fetchEntryDetail(_entry.entryId);
    if (mounted && detail != null) {
      setState(() => _entry = detail);
    }
  }

  bool _isVi(BuildContext context) =>
      Localizations.maybeLocaleOf(context)?.languageCode == 'vi';

  String _l10n(BuildContext context, {required String en, required String vi}) =>
      _isVi(context) ? vi : en;

  Future<void> _playPronunciation() async {
    if (_isSpeaking || _entry.word.trim().isEmpty) return;
    setState(() => _isSpeaking = true);
    try {
      if (widget.onSpeak != null) {
        await widget.onSpeak!(_entry.word);
        return;
      }

      if (_entry.audioUrl != null && _entry.audioUrl!.trim().isNotEmpty) {
        _audioPlayer ??= AudioPlayer();
        await _audioPlayer!.setUrl(_entry.audioUrl!.trim());
        await _audioPlayer!.play();
        return;
      }

      if (sl.isRegistered<VoiceRemoteDataSource>()) {
        _pronunciationService ??= GamePronunciationService(
          voiceDataSource: sl<VoiceRemoteDataSource>(),
        );
        await _pronunciationService!.play(
          text: _entry.word,
          playsLeft: 1,
          audioUrl: _entry.audioUrl,
          onPlayingChanged: () {},
        );
        if (_pronunciationService!.lastError == null) return;
      }

      if (kIsWeb && WebTtsHelper.isSupported) {
        final spoken = await WebTtsHelper.speak(_entry.word);
        if (spoken) return;
      }

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              _l10n(
                context,
                en: 'Pronunciation audio is unavailable offline.',
                vi: 'Phát âm chưa khả dụng khi ngoại tuyến.',
              ),
            ),
          ),
        );
      }
    } catch (_) {
      if (kIsWeb && WebTtsHelper.isSupported) {
        await WebTtsHelper.speak(_entry.word);
      } else if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              _l10n(
                context,
                en: 'Could not play pronunciation audio.',
                vi: 'Không thể phát âm từ này lúc này.',
              ),
            ),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isSpeaking = false);
    }
  }

  Future<void> _handleToggleKnown() async {
    if (_isTogglingKnown) return;
    setState(() => _isTogglingKnown = true);
    try {
      final provider = widget.provider;
      PlayedVocabularyEntry? updated;
      if (provider != null) {
        updated = await provider.toggleKnownState(_entry);
      } else {
        final nextState = _entry.isKnown ? 'unknown' : 'known';
        updated = _entry.copyWith(knowledgeState: nextState);
      }
      if (!mounted) return;
      if (updated != null) {
        setState(() => _entry = updated!);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              updated.isKnown
                  ? _l10n(
                      context,
                      en: 'Marked "${updated.word}" as Known.',
                      vi: 'Đã đánh dấu "${updated.word}" là Đã thuộc.',
                    )
                  : _l10n(
                      context,
                      en: 'Marked "${updated.word}" as Not Yet Known.',
                      vi: 'Đã chuyển "${updated.word}" về Chưa thuộc.',
                    ),
            ),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isTogglingKnown = false);
    }
  }

  Future<void> _handleAddToReview() async {
    if (_isAddingToReview) return;
    setState(() => _isAddingToReview = true);
    try {
      final provider = widget.provider;
      AddToReviewResult? result;
      if (provider != null) {
        result = await provider.addToReview(_entry);
      } else {
        result = AddToReviewResult(
          entryId: _entry.entryId,
          added: !_entry.inReviewQueue,
          alreadyInReview: _entry.inReviewQueue,
          preservedExistingSchedule: _entry.inReviewQueue,
          sm2Status: _entry.sm2Status ?? 'learning',
          nextReviewAt: _entry.nextReviewAt,
        );
      }
      if (!mounted || result == null) return;
      setState(() {
        _entry = _entry.copyWith(
          inReviewQueue: true,
          sm2Status: result!.sm2Status ?? _entry.sm2Status ?? 'learning',
          nextReviewAt: result.nextReviewAt ?? _entry.nextReviewAt,
        );
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            result.preservedExistingSchedule || result.alreadyInReview
                ? _l10n(
                    context,
                    en: 'Already in SM-2 review — existing schedule preserved.',
                    vi: 'Từ đã có trong ôn tập SM-2 — giữ nguyên lịch ôn hiện tại.',
                  )
                : _l10n(
                    context,
                    en: 'Added "${_entry.word}" to your SM-2 review queue.',
                    vi: 'Đã thêm "${_entry.word}" vào hàng đợi ôn tập SM-2.',
                  ),
          ),
        ),
      );
    } finally {
      if (mounted) setState(() => _isAddingToReview = false);
    }
  }

  Future<void> _showGamePickerAndLaunch() async {
    final vocabGames = [
      GameType.wordScramble,
      GameType.matching,
      GameType.spellingBee,
      GameType.hangman,
      GameType.fillBlank,
    ];
    final selectedGame = await showModalBottomSheet<GameType>(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (pickerContext) {
        final u = pickerContext.universe;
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
              padding: const EdgeInsets.fromLTRB(20, 14, 20, 20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _l10n(
                      pickerContext,
                      en: 'Practice "${_entry.word}" in Game',
                      vi: 'Chọn trò chơi để luyện "${_entry.word}"',
                    ),
                    style: Theme.of(pickerContext).textTheme.titleMedium
                        ?.copyWith(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w700,
                        ),
                  ),
                  const SizedBox(height: 12),
                  ...vocabGames.map(
                    (game) => ListTile(
                      contentPadding: const EdgeInsets.symmetric(horizontal: 8),
                      leading: CircleAvatar(
                        backgroundColor: u.tealContainer,
                        foregroundColor: u.tealText,
                        child: Icon(game.icon, size: 20),
                      ),
                      title: Text(
                        game.displayName,
                        style: TextStyle(
                          color: u.textPrimary,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      trailing: Icon(
                        Icons.arrow_forward_ios_rounded,
                        size: 16,
                        color: u.textMuted,
                      ),
                      onTap: () => Navigator.of(pickerContext).pop(game),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );

    if (selectedGame == null || !mounted) return;
    Navigator.of(context).pop();
    widget.onPracticeInGame?.call(selectedGame, _entry);
  }

  String _formatDateTime(BuildContext context, DateTime? dt) {
    if (dt == null) return _l10n(context, en: 'N/A', vi: 'Chưa có');
    final local = dt.toLocal();
    final d = local.day.toString().padLeft(2, '0');
    final m = local.month.toString().padLeft(2, '0');
    final y = local.year.toString();
    final hh = local.hour.toString().padLeft(2, '0');
    final mm = local.minute.toString().padLeft(2, '0');
    return '$d/$m/$y $hh:$mm';
  }

  String _gameDisplayName(String apiKey) {
    for (final g in GameType.values) {
      if (g.apiKey == apiKey) return g.displayName;
    }
    return apiKey;
  }

  String _sm2StatusLabel(BuildContext context, String? status) {
    return switch ((status ?? '').toLowerCase()) {
      'mastered' => _l10n(context, en: 'Mastered', vi: 'Thành thạo'),
      'review' => _l10n(context, en: 'Scheduled Review', vi: 'Đang ôn SM-2'),
      'learning' => _l10n(context, en: 'Learning', vi: 'Đang học'),
      'new' => _l10n(context, en: 'New in Queue', vi: 'Mới thêm vào ôn'),
      _ => _l10n(context, en: 'SM-2 Linked', vi: 'Đã liên kết SM-2'),
    };
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final theme = Theme.of(context);
    final isKnown = _entry.isKnown;

    return Container(
      decoration: BoxDecoration(
        color: u.surface,
        borderRadius: widget.isDialog
            ? BorderRadius.circular(24)
            : const BorderRadius.vertical(top: Radius.circular(28)),
        border: Border.all(color: u.borderSubtle),
        boxShadow: [
          BoxShadow(
            color: u.shadowColor,
            blurRadius: 24,
            offset: const Offset(0, 10),
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (!widget.isDialog)
            Center(
              child: Container(
                margin: const EdgeInsets.only(top: 12, bottom: 4),
                width: 42,
                height: 4,
                decoration: BoxDecoration(
                  color: u.borderStrong,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ),
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 14, 12, 10),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Wrap(
                        spacing: 8,
                        runSpacing: 6,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          Text(
                            _entry.word,
                            style: theme.textTheme.headlineSmall?.copyWith(
                              color: u.textPrimary,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          _StatusPill(
                            label: _entry.cefrLevel,
                            background: u.tealContainer,
                            foreground: u.tealText,
                          ),
                          if (_entry.partOfSpeech.isNotEmpty)
                            _StatusPill(
                              label: _entry.partOfSpeech,
                              background: u.surfaceAlt,
                              foreground: u.textSecondary,
                            ),
                          _StatusPill(
                            label: isKnown
                                ? _l10n(context, en: 'Known', vi: 'Đã thuộc')
                                : _l10n(
                                    context,
                                    en: 'Not Yet Known',
                                    vi: 'Chưa thuộc',
                                  ),
                            background: isKnown
                                ? u.tealContainer
                                : u.amberContainer,
                            foreground: isKnown ? u.tealText : u.amberText,
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      Wrap(
                        spacing: 10,
                        runSpacing: 8,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          if (_entry.ipa.isNotEmpty)
                            Text(
                              _entry.ipa,
                              style: theme.textTheme.bodyMedium?.copyWith(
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
                          FilledButton.tonalIcon(
                            key: const ValueKey('played-vocab-detail-tts-btn'),
                            onPressed: _isSpeaking ? null : _playPronunciation,
                            icon: _isSpeaking
                                ? SizedBox(
                                    width: 16,
                                    height: 16,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                      color: u.tealText,
                                    ),
                                  )
                                : const Icon(Icons.volume_up_rounded, size: 18),
                            label: Text(
                              _l10n(
                                context,
                                en: 'Listen',
                                vi: 'Nghe phát âm',
                              ),
                            ),
                            style: FilledButton.styleFrom(
                              backgroundColor: u.tealContainer,
                              foregroundColor: u.tealText,
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 6,
                              ),
                              minimumSize: Size.zero,
                              tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                IconButton(
                  tooltip: _l10n(context, en: 'Close', vi: 'Đóng'),
                  onPressed: () => Navigator.of(context).pop(),
                  icon: Icon(Icons.close_rounded, color: u.textMuted),
                ),
              ],
            ),
          ),
          Divider(height: 1, color: u.borderSubtle),
          Flexible(
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // Natural Vietnamese meaning & definition
                  Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: u.surfaceAlt,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: u.borderSubtle),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _l10n(
                            context,
                            en: 'Vietnamese Meaning',
                            vi: 'Nghĩa tiếng Việt',
                          ),
                          style: theme.textTheme.labelMedium?.copyWith(
                            color: u.tealText,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          _entry.vietnameseTranslation.isNotEmpty
                              ? _entry.vietnameseTranslation
                              : (_entry.definition.isNotEmpty
                                    ? _entry.definition
                                    : _l10n(
                                        context,
                                        en: 'Meaning will sync once enriched.',
                                        vi: 'Nghĩa tiếng Việt sẽ được cập nhật thêm.',
                                      )),
                          style: theme.textTheme.titleMedium?.copyWith(
                            color: u.textPrimary,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        if (_entry.definition.isNotEmpty &&
                            _entry.definition !=
                                _entry.vietnameseTranslation) ...[
                          const SizedBox(height: 8),
                          Text(
                            _entry.definition,
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: u.textSecondary,
                              height: 1.4,
                            ),
                          ),
                        ],
                        if (_entry.topics.isNotEmpty) ...[
                          const SizedBox(height: 10),
                          Wrap(
                            spacing: 6,
                            runSpacing: 6,
                            children: _entry.topics
                                .map(
                                  (topic) => _StatusPill(
                                    label: '#$topic',
                                    background: u.surface,
                                    foreground: u.textSecondary,
                                  ),
                                )
                                .toList(),
                          ),
                        ],
                      ],
                    ),
                  ),

                  const SizedBox(height: 14),

                  // Examples EN / VI
                  if (_entry.examples.isNotEmpty) ...[
                    Text(
                      _l10n(
                        context,
                        en: 'Examples (EN / VI)',
                        vi: 'Ví dụ minh họa (EN / VI)',
                      ),
                      style: theme.textTheme.titleSmall?.copyWith(
                        color: u.textPrimary,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 8),
                    ..._entry.examples.map(
                      (ex) => Container(
                        margin: const EdgeInsets.only(bottom: 8),
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: u.surfaceElevated,
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(color: u.borderSubtle),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            if (ex.en.isNotEmpty)
                              Text(
                                ex.en,
                                style: theme.textTheme.bodyMedium?.copyWith(
                                  color: u.textPrimary,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            if (ex.vi.isNotEmpty) ...[
                              const SizedBox(height: 4),
                              Text(
                                ex.vi,
                                style: theme.textTheme.bodySmall?.copyWith(
                                  color: u.textSecondary,
                                  height: 1.35,
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                  ],

                  // Attempt History Summary
                  Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: u.surfaceElevated,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: u.borderSubtle),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Icon(
                              Icons.history_rounded,
                              size: 18,
                              color: u.violetText,
                            ),
                            const SizedBox(width: 6),
                            Expanded(
                              child: Text(
                                _l10n(
                                  context,
                                  en: 'Attempt History Summary',
                                  vi: 'Lịch sử gặp & làm bài',
                                ),
                                style: theme.textTheme.titleSmall?.copyWith(
                                  color: u.textPrimary,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                            if (_entry.lastResult != null)
                              _StatusPill(
                                label: _entry.lastResult == 'correct'
                                    ? _l10n(
                                        context,
                                        en: 'Last: Correct',
                                        vi: 'Lần cuối: Đúng',
                                      )
                                    : _l10n(
                                        context,
                                        en: 'Last: Wrong',
                                        vi: 'Lần cuối: Sai',
                                      ),
                                background: _entry.lastResult == 'correct'
                                    ? u.tealContainer
                                    : u.coralContainer,
                                foreground: _entry.lastResult == 'correct'
                                    ? u.tealText
                                    : u.coralText,
                              ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 10,
                          runSpacing: 10,
                          children: [
                            _StatChip(
                              label: _l10n(
                                context,
                                en: 'Total',
                                vi: 'Tổng lượt',
                              ),
                              value: '${_entry.totalEncounters}',
                              color: u.textPrimary,
                              bg: u.surfaceAlt,
                            ),
                            _StatChip(
                              label: _l10n(
                                context,
                                en: 'Correct',
                                vi: 'Đúng',
                              ),
                              value: '${_entry.correctAttempts}',
                              color: u.tealText,
                              bg: u.tealContainer,
                            ),
                            _StatChip(
                              label: _l10n(
                                context,
                                en: 'Incorrect',
                                vi: 'Sai',
                              ),
                              value: '${_entry.incorrectAttempts}',
                              color: u.coralText,
                              bg: u.coralContainer,
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        _HistoryMetaRow(
                          label: _l10n(
                            context,
                            en: 'First encountered',
                            vi: 'Gặp lần đầu',
                          ),
                          value: _formatDateTime(
                            context,
                            _entry.firstEncounteredAt,
                          ),
                          tokens: u,
                        ),
                        const SizedBox(height: 4),
                        _HistoryMetaRow(
                          label: _l10n(
                            context,
                            en: 'Last encountered',
                            vi: 'Gặp gần nhất',
                          ),
                          value: _formatDateTime(
                            context,
                            _entry.lastEncounteredAt,
                          ),
                          tokens: u,
                        ),
                        if (_entry.gameTypesPlayed.isNotEmpty) ...[
                          const SizedBox(height: 4),
                          _HistoryMetaRow(
                            label: _l10n(
                              context,
                              en: 'Games played',
                              vi: 'Trò chơi đã gặp',
                            ),
                            value: _entry.gameTypesPlayed
                                .map(_gameDisplayName)
                                .join(', '),
                            tokens: u,
                          ),
                        ],
                      ],
                    ),
                  ),

                  // SM-2 Schedule Badge if linked
                  if (_entry.inReviewQueue ||
                      _entry.sm2Status != null ||
                      _entry.nextReviewAt != null) ...[
                    const SizedBox(height: 12),
                    Container(
                      key: const ValueKey('played-vocab-sm2-badge'),
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: u.violetContainer,
                        borderRadius: BorderRadius.circular(14),
                        border: Border.all(
                          color: u.violet.withValues(alpha: 0.35),
                        ),
                      ),
                      child: Row(
                        children: [
                          Icon(
                            Icons.event_repeat_rounded,
                            color: u.violetText,
                            size: 20,
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  _sm2StatusLabel(context, _entry.sm2Status),
                                  style: theme.textTheme.labelLarge?.copyWith(
                                    color: u.violetText,
                                    fontWeight: FontWeight.w700,
                                  ),
                                ),
                                if (_entry.nextReviewAt != null)
                                  Text(
                                    _l10n(
                                      context,
                                      en: 'Next SM-2 review: ${_formatDateTime(context, _entry.nextReviewAt)}',
                                      vi: 'Lịch ôn SM-2 tiếp theo: ${_formatDateTime(context, _entry.nextReviewAt)}',
                                    ),
                                    style: theme.textTheme.bodySmall?.copyWith(
                                      color: u.textSecondary,
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],

                  const SizedBox(height: 18),

                  // Actions
                  Wrap(
                    spacing: 10,
                    runSpacing: 10,
                    children: [
                      OutlinedButton.icon(
                        key: const ValueKey('played-vocab-toggle-known-btn'),
                        onPressed: _isTogglingKnown ? null : _handleToggleKnown,
                        icon: Icon(
                          isKnown
                              ? Icons.check_circle_rounded
                              : Icons.radio_button_unchecked_rounded,
                          size: 18,
                        ),
                        label: Text(
                          isKnown
                              ? _l10n(
                                  context,
                                  en: 'Known (Tap to mark Unknown)',
                                  vi: 'Đã thuộc (Chạm đổi Chưa thuộc)',
                                )
                              : _l10n(
                                  context,
                                  en: 'Mark as Known',
                                  vi: 'Đã thuộc / Chưa thuộc',
                                ),
                        ),
                        style: OutlinedButton.styleFrom(
                          foregroundColor: isKnown ? u.tealText : u.amberText,
                          side: BorderSide(
                            color: isKnown ? u.teal : u.amber,
                          ),
                          padding: const EdgeInsets.symmetric(
                            horizontal: 14,
                            vertical: 11,
                          ),
                        ),
                      ),
                      OutlinedButton.icon(
                        key: const ValueKey('played-vocab-add-review-btn'),
                        onPressed: _isAddingToReview ? null : _handleAddToReview,
                        icon: _isAddingToReview
                            ? const SizedBox(
                                width: 16,
                                height: 16,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                ),
                              )
                            : Icon(
                                _entry.inReviewQueue
                                    ? Icons.bookmark_added_rounded
                                    : Icons.bookmark_add_outlined,
                                size: 18,
                              ),
                        label: Text(
                          _entry.inReviewQueue
                              ? _l10n(
                                  context,
                                  en: 'In Review (Keep Schedule)',
                                  vi: 'Thêm vào ôn tập (Đã lưu)',
                                )
                              : _l10n(
                                  context,
                                  en: 'Add to Review',
                                  vi: 'Thêm vào ôn tập',
                                ),
                        ),
                        style: OutlinedButton.styleFrom(
                          foregroundColor: u.violetText,
                          side: BorderSide(color: u.violet),
                          padding: const EdgeInsets.symmetric(
                            horizontal: 14,
                            vertical: 11,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton.icon(
                      key: const ValueKey('played-vocab-practice-game-btn'),
                      onPressed: _showGamePickerAndLaunch,
                      icon: const Icon(Icons.sports_esports_rounded),
                      label: Text(
                        _l10n(
                          context,
                          en: 'Practice This Word in Game',
                          vi: 'Luyện từ này trong Game',
                        ),
                      ),
                      style: FilledButton.styleFrom(
                        backgroundColor: u.teal,
                        foregroundColor: u.onTeal,
                        padding: const EdgeInsets.symmetric(vertical: 13),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _StatusPill extends StatelessWidget {
  final String label;
  final Color background;
  final Color foreground;

  const _StatusPill({
    required this.label,
    required this.background,
    required this.foreground,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: TextStyle(
          color: foreground,
          fontSize: 12,
          fontWeight: FontWeight.w700,
        ),
      ),
    );
  }
}

class _StatChip extends StatelessWidget {
  final String label;
  final String value;
  final Color color;
  final Color bg;

  const _StatChip({
    required this.label,
    required this.value,
    required this.color,
    required this.bg,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            value,
            style: TextStyle(
              color: color,
              fontSize: 16,
              fontWeight: FontWeight.w800,
            ),
          ),
          Text(
            label,
            style: TextStyle(
              color: color.withValues(alpha: 0.85),
              fontSize: 11,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}

class _HistoryMetaRow extends StatelessWidget {
  final String label;
  final String value;
  final UniverseTokens tokens;

  const _HistoryMetaRow({
    required this.label,
    required this.value,
    required this.tokens,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          width: 132,
          child: Text(
            label,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: tokens.textMuted,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            value,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: tokens.textPrimary,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    );
  }
}
