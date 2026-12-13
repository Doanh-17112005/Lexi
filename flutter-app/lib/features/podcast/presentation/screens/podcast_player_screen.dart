import 'dart:async';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import '../../../../core/di/service_locator.dart';
import '../../../../core/services/podcast_audio_handler.dart';
import '../../../../core/theme/app_theme.dart';
import '../../../../core/widgets/lottie_loading_widget.dart';
import '../../../../core/widgets/seasonal/seasonal_widgets.dart';
import '../../../games/data/repositories/games_repository.dart';
import '../../data/repositories/podcast_repository.dart';
import '../../domain/entities/podcast_entities.dart';
import '../widgets/audio_player_controls.dart';
import '../widgets/transcript_panel.dart';

/// Full podcast player screen.
///
/// Delegates all audio playback to the [PodcastAudioHandler] singleton
/// registered in GetIt. This means playback survives screen pops and the
/// user can control audio from the OS lock-screen / notification shade.
///
/// XP is awarded via [GamesRepository.awardXP] when listen progress
/// exceeds 80 % of total duration (fire-once, silently swallowed on error).
///
/// Phase 4: Podcast — skill: audio-format-optimization.
class PodcastPlayerScreen extends StatefulWidget {
  final PodcastEpisode episode;
  final String artworkUrl;

  const PodcastPlayerScreen({
    super.key,
    required this.episode,
    required this.artworkUrl,
  });

  @override
  State<PodcastPlayerScreen> createState() => _PodcastPlayerScreenState();
}

class _PodcastPlayerScreenState extends State<PodcastPlayerScreen> {
  PodcastAudioHandler? _handler;
  final PodcastRepository _podcastRepository = PodcastRepository();

  Duration _position = Duration.zero;
  Duration _duration = Duration.zero;
  bool _isPlaying = false;
  double _playbackSpeed = 1.0;
  bool _xpAwarded = false;
  bool _transcriptLoading = false;
  String? _transcript;
  bool _transcriptExpanded = false;
  bool _handlerInitializing = false;
  bool _streamsBound = false;
  bool _isPreparingAudio = true;
  String? _audioError;
  ListeningHistory? _listeningHistory;
  Duration _lastObservedPosition = Duration.zero;
  int _sessionListenedSeconds = 0;
  int _lastPersistedPosition = 0;

  final List<StreamSubscription<dynamic>> _subs = [];

  @override
  void initState() {
    super.initState();
    _tryInitHandler();
  }

  void _tryInitHandler({int attempt = 0}) {
    if (!mounted) return;
    if (sl.isRegistered<PodcastAudioHandler>()) {
      _handler = sl<PodcastAudioHandler>();
      if (_handlerInitializing) {
        setState(() => _handlerInitializing = false);
      }
      _setupPlayer();
    } else if (attempt < 20) {
      // Handler still initializing in background — retry after 500 ms
      if (!_handlerInitializing) setState(() => _handlerInitializing = true);
      Future.delayed(const Duration(milliseconds: 500), () {
        _tryInitHandler(attempt: attempt + 1);
      });
    } else {
      setState(() {
        _handlerInitializing = false;
        _isPreparingAudio = false;
        _audioError = 'podcast.audioUnavailable'.tr();
      });
    }
  }

  Future<void> _setupPlayer() async {
    if (_handler == null) {
      if (mounted) {
        setState(() {
          _audioError = null;
          _handlerInitializing = true;
        });
      }
      _tryInitHandler();
      return;
    }
    if (!_streamsBound) {
      _streamsBound = true;
      _subs.add(
        _handler!.positionStream.listen((pos) {
          if (!mounted) return;
          setState(() => _position = pos);
          _trackListeningProgress(pos);
          _checkXpAward(pos);
        }),
      );
      _subs.add(
        _handler!.durationStream.listen((dur) {
          if (!mounted) return;
          if (dur != null) setState(() => _duration = dur);
        }),
      );
      _subs.add(
        _handler!.playerStateStream.listen((state) {
          if (!mounted) return;
          setState(() => _isPlaying = state.playing);
        }),
      );
    }

    // Load episode into the handler (resolves local/remote source)
    if (mounted) {
      setState(() {
        _isPreparingAudio = true;
        _audioError = null;
      });
    }
    try {
      _listeningHistory ??= await _podcastRepository.getListeningHistory(
        widget.episode.guid,
      );
      await _handler!.setEpisode(widget.episode);
      // Restore previous listen position
      final previousSeconds =
          _listeningHistory?.lastPositionSeconds ??
          widget.episode.listenProgress.round();
      final prevMs = previousSeconds * 1000;
      if (prevMs > 0) {
        await _handler!.seek(Duration(milliseconds: prevMs));
      }
    } catch (e) {
      debugPrint('PodcastPlayerScreen: failed to load audio: $e');
      if (mounted) setState(() => _audioError = e.toString());
    } finally {
      if (mounted) setState(() => _isPreparingAudio = false);
    }
  }

  void _trackListeningProgress(Duration position) {
    final delta = position.inSeconds - _lastObservedPosition.inSeconds;
    if (_isPlaying && delta > 0 && delta <= 5) {
      _sessionListenedSeconds += delta;
    }
    _lastObservedPosition = position;
    if ((position.inSeconds - _lastPersistedPosition).abs() >= 10) {
      _lastPersistedPosition = position.inSeconds;
      unawaited(_persistListeningProgress());
    }
  }

  Future<void> _persistListeningProgress() async {
    final old = _listeningHistory;
    final completed =
        _duration > Duration.zero &&
        _position.inMilliseconds / _duration.inMilliseconds >= 0.8;
    final history = ListeningHistory(
      episodeGuid: widget.episode.guid,
      feedUrl: widget.episode.feedUrl,
      lastPositionSeconds: _position.inSeconds,
      totalListenedSeconds:
          (old?.totalListenedSeconds ?? 0) + _sessionListenedSeconds,
      completed: completed || (old?.completed ?? false),
      completedAt: completed
          ? (old?.completedAt ?? DateTime.now())
          : old?.completedAt,
      updatedAt: DateTime.now(),
    );
    _sessionListenedSeconds = 0;
    _listeningHistory = history;
    try {
      await _podcastRepository.saveListeningHistory(history);
    } catch (error) {
      debugPrint('PodcastPlayerScreen: failed to save progress: $error');
    }
  }

  void _checkXpAward(Duration position) {
    if (_xpAwarded) return;
    if (_duration == Duration.zero) return;
    final ratio = position.inMilliseconds / _duration.inMilliseconds;
    if (ratio >= 0.8) {
      _xpAwarded = true;
      _awardXp(position);
    }
  }

  Future<void> _awardXp(Duration listened) async {
    try {
      await sl<GamesRepository>().awardXP(
        source: 'podcast',
        baseXp: 20,
        sourceId: widget.episode.guid,
        // How far they actually got, not the episode's full length — the
        // backend turns this into study-time minutes, and the award fires at
        // 80% played, so the full length would overstate every listen.
        durationSeconds: listened.inSeconds,
      );
    } catch (_) {
      // Silently ignore — XP award must never crash the player.
    }
  }

  void _skipBack() {
    if (_handler != null) _handler!.rewind();
  }

  void _skipForward() {
    if (_handler != null) _handler!.fastForward();
  }

  Future<void> _changeSpeed(double speed) async {
    setState(() => _playbackSpeed = speed);
    await _handler?.setSpeed(speed);
  }

  @override
  void dispose() {
    unawaited(_persistListeningProgress());
    for (final sub in _subs) {
      sub.cancel();
    }
    // Do NOT dispose the handler — it is a shared singleton and background
    // playback should continue after the screen is popped.
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final cefrColor = _cefrColor(widget.episode.cefrLevel ?? 'B1');

    // Handler not yet available (keep showing spinner while waiting)
    if (_handler == null && _audioError == null) {
      return Scaffold(
        backgroundColor: isWinter
            ? Colors.transparent
            : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
        appBar: AppBar(
          leading: IconButton(
            icon: const Icon(Icons.keyboard_arrow_down_rounded, size: 28),
            onPressed: () => Navigator.pop(context),
          ),
          backgroundColor: Colors.transparent,
          elevation: 0,
        ),
        body: const Center(
          child: Padding(
            padding: EdgeInsets.all(32),
            child: LottieLoadingWidget.medium(),
          ),
        ),
      );
    }

    return Scaffold(
      backgroundColor: isWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(Icons.keyboard_arrow_down_rounded, size: 28),
          onPressed: () => Navigator.pop(context),
          tooltip: 'notifications.tooltipBack'.tr(),
        ),
        title: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (isWinter) ...[
              const OtterMascotWidget(
                expression: OtterExpression.listening,
                santaCostume: true,
                size: 26,
              ),
              const SizedBox(width: 8),
            ],
            Flexible(
              child: Text(
                widget.episode.title,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontSize: 15),
              ),
            ),
          ],
        ),
        centerTitle: true,
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(24, 8, 24, 32),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            // ── Artwork ──
            const SizedBox(height: 8),
            Center(
              child: ClipRRect(
                borderRadius: BorderRadius.circular(20),
                child: widget.artworkUrl.isNotEmpty
                    ? Image.network(
                        widget.artworkUrl,
                        width: 200,
                        height: 200,
                        fit: BoxFit.cover,
                        webHtmlElementStrategy: WebHtmlElementStrategy.never,
                        errorBuilder: (_, __, ___) =>
                            _buildArtworkFallback(cefrColor),
                      )
                    : _buildArtworkFallback(cefrColor),
              ),
            ),
            const SizedBox(height: 20),

            // ── Episode title ──
            Text(
              widget.episode.title,
              textAlign: TextAlign.center,
              style: TextStyle(
                fontWeight: FontWeight.w700,
                fontSize: 18,
                height: 1.3,
                color: isDark ? Colors.white : AppColors.textDark,
              ),
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
            const SizedBox(height: 6),

            // ── CEFR badge ──
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
              decoration: BoxDecoration(
                color: cefrColor,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                widget.episode.cefrLevel ?? 'B1',
                style: TextStyle(
                  color: AppColors.surfaceLight,
                  fontWeight: FontWeight.w700,
                  fontSize: 12,
                ),
              ),
            ),
            const SizedBox(height: 24),

            // ── Audio player controls ──
            if (_isPreparingAudio)
              Semantics(
                label: 'podcast.preparingAudio'.tr(),
                child: const Padding(
                  padding: EdgeInsets.all(24),
                  child: LottieLoadingWidget.small(),
                ),
              )
            else if (_audioError != null)
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Theme.of(
                    context,
                  ).colorScheme.errorContainer.withValues(alpha: 0.55),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  children: [
                    Text(
                      'podcast.audioUnavailable'.tr(),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 10),
                    OutlinedButton.icon(
                      onPressed: _setupPlayer,
                      icon: const Icon(Icons.refresh_rounded),
                      label: Text('podcast.retry'.tr()),
                    ),
                  ],
                ),
              )
            else if (_handler != null)
              AudioPlayerControls(
                onPlay: _handler!.play,
                onPause: _handler!.pause,
                onSkipBack: _skipBack,
                onSkipForward: _skipForward,
                onSpeedChange: _changeSpeed,
                isPlaying: _isPlaying,
                playbackSpeed: _playbackSpeed,
                position: _position,
                duration: _duration,
                episodeTitle: widget.episode.title,
                artworkUrl: widget.artworkUrl,
              ),
            const SizedBox(height: 24),

            // ── Transcript section ──
            _buildTranscriptSection(isDark),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }

  // ──────────────────────────────────────
  //  Transcript section (collapsible)
  // ──────────────────────────────────────

  Widget _buildTranscriptSection(bool isDark) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Collapse/expand header
        InkWell(
          onTap: () =>
              setState(() => _transcriptExpanded = !_transcriptExpanded),
          borderRadius: BorderRadius.circular(12),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: Row(
              children: [
                Text(
                  'podcast.transcriptLabel'.tr(),
                  style: TextStyle(
                    fontWeight: FontWeight.w700,
                    fontSize: 16,
                    color: isDark ? Colors.white : AppColors.textDark,
                  ),
                ),
                const SizedBox(width: 4),
                Icon(
                  _transcriptExpanded
                      ? Icons.expand_less_rounded
                      : Icons.expand_more_rounded,
                  color: isDark ? Colors.white54 : AppColors.textGrey,
                ),
              ],
            ),
          ),
        ),
        if (_transcriptExpanded) ...[
          const SizedBox(height: 10),
          TranscriptPanel(
            transcript: _transcript,
            isLoading: _transcriptLoading,
            onGenerateTranscript: _generateTranscript,
          ),
        ],
      ],
    );
  }

  Future<void> _generateTranscript() async {
    setState(() => _transcriptLoading = true);
    try {
      final transcript = await _podcastRepository.generateTranscript(
        widget.episode,
      );
      if (!mounted) return;
      setState(() => _transcript = transcript);
    } catch (e) {
      debugPrint('PodcastPlayerScreen: failed to generate transcript: $e');
      if (mounted) setState(() => _transcript = null);
    } finally {
      if (mounted) setState(() => _transcriptLoading = false);
    }
  }

  // ──────────────────────────────────────
  //  Helpers
  // ──────────────────────────────────────

  Widget _buildArtworkFallback(Color color) {
    return Container(
      width: 200,
      height: 200,
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Icon(Icons.podcasts_rounded, size: 72, color: color),
    );
  }

  Color _cefrColor(String level) {
    switch (level) {
      case 'A1':
        return AppColors.greenSuccessBright;
      case 'A2':
        return AppColors.greenSuccessSoft;
      case 'B1':
        return AppColors.warning;
      case 'B2':
        return AppColors.orange;
      case 'C1':
        return AppColors.deepOrange;
      case 'C2':
        return AppColors.purple;
      default:
        return AppColors.primary;
    }
  }
}
