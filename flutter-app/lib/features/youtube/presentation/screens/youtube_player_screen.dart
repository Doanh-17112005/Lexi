import 'dart:async';
import 'dart:math' as math;
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart'
    show TargetPlatform, defaultTargetPlatform, kIsWeb, visibleForTesting;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:lexilingo_app/core/widgets/app_back_button.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/streak_provider.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:youtube_player_iframe/youtube_player_iframe.dart';
import 'package:lexilingo_app/core/services/content_time_tracker.dart';
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/services/known_words_service.dart';
import 'package:lexilingo_app/core/services/quick_save_vocabulary_service.dart';
import '../../../../core/theme/app_theme.dart';
import '../../domain/entities/youtube_entities.dart';
import '../providers/youtube_provider.dart';
import '../widgets/youtube_web_embed.dart';

/// Splits caption text into tappable word tokens after collapsing newlines and extra whitespace.
@visibleForTesting
List<String> tokenizeYouTubeCaption(String raw) {
  final normalized = raw.replaceAll(RegExp(r'\s+'), ' ').trim();
  if (normalized.isEmpty) return const [];
  return normalized.split(' ');
}

/// YouTube Player Screen — player + subtitles with tap-to-translate,
/// save video, speed control, and translation history.
class YouTubePlayerScreen extends StatefulWidget {
  final YouTubeVideo video;

  const YouTubePlayerScreen({super.key, required this.video});

  @override
  State<YouTubePlayerScreen> createState() => _YouTubePlayerScreenState();
}

class _YouTubePlayerScreenState extends State<YouTubePlayerScreen>
    with SingleTickerProviderStateMixin {
  YoutubePlayerController? _ytController;
  YouTubeWebEmbedController? _webYtController;
  late final TabController _tabController;
  final ScrollController _captionScrollController = ScrollController();
  final GlobalKey _youtubePlayerKey = GlobalKey();

  int _currentPositionMs = 0;
  Timer? _positionTimer;
  int _activeCaptionIndex = -1;
  double _playbackSpeed = 1.0;
  bool _streakUpdated = false;
  bool _isFullScreen = false;

  bool get _useCustomFullScreenShell =>
      kIsWeb ||
      defaultTargetPlatform == TargetPlatform.windows ||
      defaultTargetPlatform == TargetPlatform.macOS ||
      defaultTargetPlatform == TargetPlatform.linux;

  /// Watch time, credited in idempotent chunks by the shared tracker.
  ///
  /// Fed position *advances* rather than wall-clock ticks: a tick can only ever
  /// contribute as much as a tick covers, so dragging the scrubber forward
  /// credits nothing because the jump is clamped to [_kWatchTickCapMs].
  late final ContentTimeTracker _watchTime;

  static const _kWatchTickCapMs = 1000;

  static const _kSpeeds = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0];

  @override
  void initState() {
    super.initState();

    _tabController = TabController(length: 2, vsync: this);

    if (kIsWeb) {
      _webYtController = YouTubeWebEmbedController(
        videoId: widget.video.videoId,
        autoPlay: true,
      );
    } else {
      final controller = YoutubePlayerController.fromVideoId(
        videoId: widget.video.videoId,
        autoPlay: true,
        params: const YoutubePlayerParams(
          showControls: true,
          showFullscreenButton: true,
          enableCaption: false,
          strictRelatedVideos: true,
          playsInline: true,
        ),
      );
      controller.setFullScreenListener((isFullScreen) {
        if (!mounted || _isFullScreen == isFullScreen) return;
        setState(() => _isFullScreen = isFullScreen);
      });
      _ytController = controller;
    }

    // No start(): the tracker's own ticker would count wall clock, and watching
    // is measured from playback advancing instead.
    _watchTime = ContentTimeTracker(
      source: 'youtube',
      sourceIdPrefix: widget.video.videoId,
      sourceDetail: 'video_watch',
    );

    _positionTimer = Timer.periodic(const Duration(milliseconds: 500), (_) {
      _syncPosition();
    });

    WidgetsBinding.instance.addPostFrameCallback((_) {
      final provider = context.read<YouTubeProvider>();
      provider.loadCaptions(widget.video.videoId);
      provider.addToHistory(widget.video);
    });
  }

  @override
  void dispose() {
    _tabController.dispose();
    _webYtController?.dispose();
    _ytController?.close();
    _positionTimer?.cancel();
    _captionScrollController.dispose();
    super.dispose();
  }

  /// Credit each completed chunk of watching. Fire-and-forget: a learner has
  /// already watched the video by the time this runs, and a failed award must
  /// never interrupt playback.
  Future<void> _syncPosition() async {
    try {
      final seconds = kIsWeb
          ? (_webYtController?.currentTimeSeconds ?? 0.0)
          : await (_ytController?.currentTime ?? Future<double>.value(0.0));
      final posMs = (seconds * 1000).round();
      if (!mounted || posMs == _currentPositionMs) return;

      _watchTime.add(
        Duration(
          milliseconds: (posMs - _currentPositionMs).clamp(0, _kWatchTickCapMs),
        ),
      );

      // Update streak once per session after 30 seconds of watching
      if (!_streakUpdated && posMs >= 30000) {
        _streakUpdated = true;
        context.read<StreakProvider>().updateStreak();
      }

      final provider = context.read<YouTubeProvider>();
      int newIndex = -1;
      for (int i = 0; i < provider.captions.length; i++) {
        if (provider.captions[i].isActiveAt(posMs)) {
          newIndex = i;
          break;
        }
      }

      setState(() {
        _currentPositionMs = posMs;
        _activeCaptionIndex = newIndex;
      });

      if (newIndex >= 0 && _captionScrollController.hasClients) {
        const rowHeight = 60.0;
        final offset = (newIndex * rowHeight).clamp(
          0.0,
          _captionScrollController.position.maxScrollExtent,
        );
        _captionScrollController.animateTo(
          offset,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    } catch (_) {}
  }

  void _onWordTap(String word, {String? contextSentence}) {
    final cleanWord =
        word.replaceAll(RegExp(r"[^\w\s'-]"), '').trim().toLowerCase();
    if (cleanWord.isEmpty) return;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => _WordTranslationSheet(
        word: cleanWord,
        contextSentence: contextSentence,
        videoId: widget.video.videoId,
        provider: context.read<YouTubeProvider>(),
      ),
    );
  }

  void _showSpeedSheet() {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (_) => Container(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
        decoration: BoxDecoration(
          color: isDark ? AppColors.surfaceDark : Colors.white,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Center(
              child: Container(
                width: 36,
                height: 4,
                decoration: BoxDecoration(
                  color: isDark ? Colors.white24 : AppColors.grey300,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              'voice.playbackSpeed'.tr(),
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                  ),
            ),
            const SizedBox(height: 14),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: _kSpeeds.map((speed) {
                final isSelected = speed == _playbackSpeed;
                return GestureDetector(
                  onTap: () {
                    if (kIsWeb) {
                      _webYtController?.setPlaybackRate(speed);
                    } else {
                      _ytController?.setPlaybackRate(speed);
                    }
                    setState(() => _playbackSpeed = speed);
                    Navigator.pop(context);
                  },
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 150),
                    padding: const EdgeInsets.symmetric(
                        horizontal: 20, vertical: 10),
                    decoration: BoxDecoration(
                      color: isSelected
                          ? AppColors.primary
                          : (isDark
                              ? Colors.white.withValues(alpha: 0.08)
                              : AppColors.grey100),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(
                        color: isSelected
                            ? AppColors.primary
                            : (isDark
                                ? Colors.white.withValues(alpha: 0.1)
                                : AppColors.grey200),
                      ),
                    ),
                    child: Text(
                      speed == 1.0 ? 'voice.speedNormal'.tr() : '${speed}x',
                      style: TextStyle(
                        color: isSelected
                            ? Colors.white
                            : (isDark ? Colors.white70 : AppColors.textDark),
                        fontWeight: FontWeight.w600,
                        fontSize: 14,
                      ),
                    ),
                  ),
                );
              }).toList(),
            ),
          ],
        ),
      ),
    );
  }

  void _toggleFullScreen() {
    final next = !_isFullScreen;
    setState(() => _isFullScreen = next);
    if (!kIsWeb) {
      if (next) {
        _ytController?.enterFullScreen();
      } else {
        _ytController?.exitFullScreen();
      }
    }
  }

  void _exitFullScreen() {
    if (!_isFullScreen) return;
    setState(() => _isFullScreen = false);
    if (!kIsWeb) {
      _ytController?.exitFullScreen();
    }
  }

  Widget _buildTappableCaptionWords({
    required String rawText,
    required TextStyle wordStyle,
    double spacing = 4,
    double runSpacing = 4,
  }) {
    final tokens = tokenizeYouTubeCaption(rawText);
    final cleanSentence = tokens.join(' ');
    return Wrap(
      spacing: spacing,
      runSpacing: runSpacing,
      children: tokens.map((word) {
        return GestureDetector(
          onTap: () => _onWordTap(word, contextSentence: cleanSentence),
          child: Text('$word ', style: wordStyle),
        );
      }).toList(),
    );
  }

  Widget _buildYoutubePlayerWidget() {
    final webController = _webYtController;
    if (kIsWeb && webController != null) {
      return YouTubeWebEmbed(
        key: _youtubePlayerKey,
        controller: webController,
        aspectRatio: 16 / 9,
      );
    }
    final controller = _ytController;
    if (controller == null) {
      return const SizedBox.shrink();
    }
    return YoutubePlayer(
      key: _youtubePlayerKey,
      controller: controller,
      aspectRatio: 16 / 9,
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final panelBg = u.isChristmasWinter
        ? u.surface.withValues(alpha: 0.96)
        : (isDark ? AppColors.surfaceDark : Colors.white);
    final borderColor = u.isChristmasWinter
        ? u.frostBorder
        : (isDark
              ? Colors.white.withValues(alpha: 0.08)
              : AppColors.grey200);

    return PopScope(
      canPop: !_isFullScreen,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop && _isFullScreen) {
          _exitFullScreen();
        }
      },
      child: CallbackShortcuts(
        bindings: {
          const SingleActivator(LogicalKeyboardKey.escape): _exitFullScreen,
        },
        child: LayoutBuilder(
          builder: (context, constraints) {
            if (_isFullScreen && _useCustomFullScreenShell) {
              return _buildFullScreenShell(isDark, isVi);
            }

            if (constraints.maxWidth >= 900) {
              return _buildDesktopSplitShell(
                isDark: isDark,
                isVi: isVi,
                u: u,
                panelBg: panelBg,
                borderColor: borderColor,
              );
            }

            return _buildNarrowShell(
              isDark: isDark,
              isVi: isVi,
              u: u,
              panelBg: panelBg,
              borderColor: borderColor,
              constraints: constraints,
            );
          },
        ),
      ),
    );
  }

  Widget _buildFullScreenShell(bool isDark, bool isVi) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: SafeArea(
        child: Column(
          children: [
            Container(
              color: const Color(0xFF111318),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              child: Row(
                children: [
                  Material(
                    color: Colors.transparent,
                    child: InkWell(
                      key: const Key('youtube_exit_fullscreen_button'),
                      onTap: _exitFullScreen,
                      borderRadius: BorderRadius.circular(10),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 12,
                          vertical: 7,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: 0.14),
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(
                            color: Colors.white.withValues(alpha: 0.22),
                          ),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(
                              Icons.fullscreen_exit_rounded,
                              color: Colors.white,
                              size: 18,
                            ),
                            const SizedBox(width: 6),
                            Text(
                              isVi ? 'Thu nhỏ' : 'Exit fullscreen',
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 13,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      widget.video.title,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Material(
                    color: Colors.transparent,
                    child: InkWell(
                      onTap: _showSpeedSheet,
                      borderRadius: BorderRadius.circular(10),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 7,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(
                          _playbackSpeed == 1.0 ? '1.0x' : '${_playbackSpeed}x',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: Container(
                width: double.infinity,
                color: Colors.black,
                alignment: Alignment.center,
                child: _buildYoutubePlayerWidget(),
              ),
            ),
            _buildFullScreenSubtitleStrip(),
          ],
        ),
      ),
    );
  }

  Widget _buildFullScreenSubtitleStrip() {
    return Consumer<YouTubeProvider>(
      builder: (context, provider, _) {
        if (provider.isLoadingCaptions || provider.captions.isEmpty) {
          return const SizedBox.shrink();
        }
        final hasActive =
            _activeCaptionIndex >= 0 &&
            _activeCaptionIndex < provider.captions.length;
        final activeText = hasActive
            ? provider.captions[_activeCaptionIndex].text
            : '';

        return Container(
          width: double.infinity,
          color: const Color(0xFF111318),
          constraints: const BoxConstraints(maxHeight: 72),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
          child: SingleChildScrollView(
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(
                  Icons.subtitles_rounded,
                  size: 18,
                  color: hasActive ? AppColors.primary : Colors.white38,
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: hasActive
                      ? _buildTappableCaptionWords(
                          rawText: activeText,
                          wordStyle: const TextStyle(
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                            color: Colors.white,
                            decoration: TextDecoration.underline,
                            decorationColor: AppColors.primary,
                            decorationStyle: TextDecorationStyle.dashed,
                          ),
                        )
                      : Text(
                          'youtube.subtitlePlaceholder'.tr(),
                          style: const TextStyle(
                            fontSize: 13,
                            fontStyle: FontStyle.italic,
                            color: Colors.white54,
                          ),
                        ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildDesktopSplitShell({
    required bool isDark,
    required bool isVi,
    required dynamic u,
    required Color panelBg,
    required Color borderColor,
  }) {
    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : const Color(0xFFF7F8FC)),
      body: SafeArea(
        child: Column(
          children: [
            _buildTopHeader(isDark, isVi, panelBg: panelBg, isWide: true),
            Expanded(
              child: LayoutBuilder(
                builder: (context, bodyConstraints) {
                  final playerHeight = (bodyConstraints.maxHeight * 0.56)
                      .clamp(240.0, 440.0);

                  return Padding(
                    padding: const EdgeInsets.all(16),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Expanded(
                          flex: 7,
                          child: SingleChildScrollView(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [
                                Container(
                                  width: double.infinity,
                                  height: playerHeight,
                                  color: Colors.black,
                                  alignment: Alignment.center,
                                  child: _buildYoutubePlayerWidget(),
                                ),
                                const SizedBox(height: 12),
                                  _buildActiveSubtitleCard(
                                    isDark,
                                    panelBg: panelBg,
                                    borderColor: borderColor,
                                    margin: EdgeInsets.zero,
                                  ),
                                  const SizedBox(height: 10),
                                  Container(
                                    decoration: BoxDecoration(
                                      color: panelBg,
                                      borderRadius: BorderRadius.circular(16),
                                      border: Border.all(color: borderColor),
                                    ),
                                    child: Column(
                                      children: [
                                        _buildInfoBar(
                                          isDark,
                                          transparentBg: true,
                                        ),
                                        Divider(height: 1, color: borderColor),
                                        const SizedBox(height: 8),
                                        _buildActionBar(
                                          isDark,
                                          isVi,
                                          isNarrow: false,
                                          transparentBg: true,
                                        ),
                                      ],
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            flex: 4,
                            child: Container(
                              decoration: BoxDecoration(
                                color: panelBg,
                                borderRadius: BorderRadius.circular(16),
                                border: Border.all(color: borderColor),
                              ),
                              child: ClipRRect(
                                borderRadius: BorderRadius.circular(16),
                                child: Column(
                                  children: [
                                    Padding(
                                      padding: const EdgeInsets.only(top: 12),
                                      child: _buildTabBar(
                                        isDark,
                                        transparentBg: true,
                                      ),
                                    ),
                                    Expanded(
                                      child: TabBarView(
                                        controller: _tabController,
                                        physics:
                                            const NeverScrollableScrollPhysics(),
                                        children: [
                                          _buildCaptionsTab(isDark, isVi),
                                          _buildVocabTab(isDark),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ),
                      ],
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildNarrowShell({
    required bool isDark,
    required bool isVi,
    required dynamic u,
    required Color panelBg,
    required Color borderColor,
    required BoxConstraints constraints,
  }) {
    final maxPlayerH = math
        .min(constraints.maxWidth * 9 / 16, (constraints.maxHeight - 56) * 0.34)
        .clamp(170.0, 300.0);
    final isWideHeader = constraints.maxWidth >= 520;
    final isNarrowAction = constraints.maxWidth < 500;

    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : const Color(0xFFF7F8FC)),
      body: SafeArea(
        child: Column(
          children: [
            _buildTopHeader(
              isDark,
              isVi,
              panelBg: panelBg,
              isWide: isWideHeader,
            ),
            Container(
              width: double.infinity,
              height: maxPlayerH,
              color: Colors.black,
              alignment: Alignment.center,
              child: _buildYoutubePlayerWidget(),
            ),
            _buildActiveSubtitleCard(
              isDark,
              panelBg: panelBg,
              borderColor: borderColor,
            ),
            _buildInfoBar(isDark, panelBg: panelBg),
            _buildActionBar(
              isDark,
              isVi,
              isNarrow: isNarrowAction,
              panelBg: panelBg,
            ),
            _buildTabBar(isDark, panelBg: panelBg),
            Expanded(
              child: Container(
                color: panelBg,
                child: TabBarView(
                  controller: _tabController,
                  physics: const NeverScrollableScrollPhysics(),
                  children: [
                    _buildCaptionsTab(isDark, isVi),
                    _buildVocabTab(isDark),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Top Header Bar
  // ─────────────────────────────────────────────

  Widget _buildTopHeader(
    bool isDark,
    bool isVi, {
    Color? panelBg,
    bool isWide = false,
  }) {
    return Container(
      color: panelBg ?? (isDark ? AppColors.backgroundDark : Colors.white),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
      child: Row(
        children: [
          AppBackButton(
            onPressed: () => Navigator.pop(context),
            color: isDark ? Colors.white : AppColors.textDark,
            iconSize: 18,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              'youtube.learnThroughVideo'.tr(),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w700,
                letterSpacing: -0.2,
              ),
            ),
          ),
          const SizedBox(width: 8),
          Material(
            color: Colors.transparent,
            child: Tooltip(
              message: isVi ? 'Toàn màn hình' : 'Fullscreen',
              child: InkWell(
                key: const Key('youtube_header_fullscreen_button'),
                onTap: _toggleFullScreen,
                borderRadius: BorderRadius.circular(10),
                child: Container(
                  padding: isWide
                      ? const EdgeInsets.symmetric(horizontal: 10, vertical: 7)
                      : const EdgeInsets.all(7),
                  decoration: BoxDecoration(
                    color: AppColors.primary.withValues(
                      alpha: isDark ? 0.18 : 0.1,
                    ),
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(
                      color: AppColors.primary.withValues(alpha: 0.28),
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(
                        Icons.fullscreen_rounded,
                        size: 18,
                        color: AppColors.primary,
                      ),
                      if (isWide) ...[
                        const SizedBox(width: 5),
                        Text(
                          isVi ? 'Toàn màn hình' : 'Fullscreen',
                          style: const TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                            color: AppColors.primary,
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Subtitle Card
  // ─────────────────────────────────────────────

  Widget _buildActiveSubtitleCard(
    bool isDark, {
    required Color panelBg,
    required Color borderColor,
    EdgeInsetsGeometry margin = const EdgeInsets.fromLTRB(16, 8, 16, 4),
  }) {
    return Consumer<YouTubeProvider>(
      builder: (context, provider, _) {
        if (provider.isLoadingCaptions) {
          return const SizedBox.shrink();
        }
        final captions = provider.captions;
        final hasActive =
            _activeCaptionIndex >= 0 && _activeCaptionIndex < captions.length;
        final activeText = hasActive ? captions[_activeCaptionIndex].text : '';

        return Container(
          margin: margin,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          decoration: BoxDecoration(
            color: panelBg,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: hasActive
                  ? AppColors.primary.withValues(alpha: 0.35)
                  : borderColor,
            ),
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                Icons.subtitles_rounded,
                color: hasActive
                    ? AppColors.primary
                    : (isDark ? Colors.white38 : AppColors.grey400),
                size: 20,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: hasActive
                    ? _buildTappableCaptionWords(
                        rawText: activeText,
                        wordStyle: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w700,
                          color: isDark ? Colors.white : AppColors.textDark,
                          decoration: TextDecoration.underline,
                          decorationColor: AppColors.primary.withValues(
                            alpha: 0.4,
                          ),
                          decorationStyle: TextDecorationStyle.dashed,
                        ),
                      )
                    : Text(
                        'youtube.subtitlePlaceholder'.tr(),
                        style: TextStyle(
                          fontSize: 14,
                          fontStyle: FontStyle.italic,
                          color: isDark ? Colors.white54 : AppColors.textGrey,
                        ),
                      ),
              ),
            ],
          ),
        );
      },
    );
  }

  // ─────────────────────────────────────────────
  //  Info Bar (title + channel)
  // ─────────────────────────────────────────────

  Widget _buildInfoBar(
    bool isDark, {
    Color? panelBg,
    bool transparentBg = false,
  }) {
    return Container(
      color: transparentBg
          ? Colors.transparent
          : (panelBg ?? (isDark ? AppColors.backgroundDark : Colors.white)),
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Channel avatar
          Container(
            width: 34,
            height: 34,
            decoration: BoxDecoration(
              color: AppColors.primary.withValues(alpha: 0.1),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.person_rounded,
              color: AppColors.primary,
              size: 20,
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  widget.video.title,
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w700,
                    color: isDark ? Colors.white : AppColors.textDark,
                    height: 1.3,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 3),
                Row(
                  children: [
                    Flexible(
                      child: Text(
                        widget.video.channelTitle,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontSize: 12,
                          color: isDark ? Colors.white54 : AppColors.textGrey,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ),
                    if (widget.video.cefrLevel.isNotEmpty) ...[
                      const SizedBox(width: 8),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 6,
                          vertical: 1,
                        ),
                        decoration: BoxDecoration(
                          color: _cefrColor(widget.video.cefrLevel),
                          borderRadius: BorderRadius.circular(5),
                        ),
                        child: Text(
                          widget.video.cefrLevel,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 10,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ],
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Action Bar (Save / Speed / Fullscreen / Open / Vocab)
  // ─────────────────────────────────────────────

  Widget _buildActionBar(
    bool isDark,
    bool isVi, {
    bool isNarrow = false,
    Color? panelBg,
    bool transparentBg = false,
  }) {
    return Consumer<YouTubeProvider>(
      builder: (context, provider, _) {
        final isSaved = provider.isVideoSaved(widget.video.videoId);

        return Container(
          color: transparentBg
              ? Colors.transparent
              : (panelBg ??
                    (isDark ? AppColors.backgroundDark : Colors.white)),
          padding: const EdgeInsets.fromLTRB(8, 0, 8, 10),
          child: Row(
            children: [
              _ActionButton(
                icon: isSaved
                    ? Icons.bookmark_rounded
                    : Icons.bookmark_border_rounded,
                label: isSaved ? 'youtube.saved'.tr() : 'youtube.saveVideo'.tr(),
                color: isSaved ? AppColors.primary : null,
                isDark: isDark,
                onTap: () {
                  if (isSaved) {
                    provider.unsaveVideo(widget.video.videoId);
                    _showSnack('youtube.removedFromSaved'.tr());
                  } else {
                    provider.saveVideo(widget.video);
                    _showSnack('youtube.videoSaved'.tr());
                  }
                },
              ),
              _ActionButton(
                icon: Icons.speed_rounded,
                label: _playbackSpeed == 1.0
                    ? 'youtube.speed'.tr()
                    : '${_playbackSpeed}x',
                isDark: isDark,
                color: _playbackSpeed != 1.0 ? AppColors.primary : null,
                onTap: _showSpeedSheet,
              ),
              _ActionButton(
                key: const Key('youtube_action_fullscreen_button'),
                icon: _isFullScreen
                    ? Icons.fullscreen_exit_rounded
                    : Icons.fullscreen_rounded,
                label: isVi
                    ? (isNarrow ? 'Phóng to' : 'Toàn màn hình')
                    : (isNarrow ? 'Full' : 'Fullscreen'),
                isDark: isDark,
                color: _isFullScreen ? AppColors.primary : null,
                onTap: _toggleFullScreen,
              ),
              _ActionButton(
                icon: Icons.open_in_new_rounded,
                label: 'YouTube',
                isDark: isDark,
                onTap: () async {
                  final url = Uri.parse(
                    'https://www.youtube.com/watch?v=${widget.video.videoId}',
                  );
                  if (await canLaunchUrl(url)) {
                    await launchUrl(url, mode: LaunchMode.externalApplication);
                  }
                },
              ),
              Consumer<YouTubeProvider>(
                builder: (context, prov, _) {
                  final histCount = prov
                      .translationHistoryFor(widget.video.videoId)
                      .length;
                  return _ActionButton(
                    icon: Icons.history_edu_rounded,
                    label: histCount > 0
                        ? 'youtube.wordCount'.tr(
                            namedArgs: {'count': '$histCount'},
                          )
                        : 'lesson.vocabulary'.tr(),
                    isDark: isDark,
                    color: histCount > 0 ? AppColors.primary : null,
                    onTap: () => _tabController.animateTo(1),
                  );
                },
              ),
            ],
          ),
        );
      },
    );
  }

  // ─────────────────────────────────────────────
  //  Tab Bar
  // ─────────────────────────────────────────────

  Widget _buildTabBar(
    bool isDark, {
    Color? panelBg,
    bool transparentBg = false,
  }) {
    return Container(
      color: transparentBg
          ? Colors.transparent
          : (panelBg ?? (isDark ? AppColors.backgroundDark : Colors.white)),
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 0),
      child: Column(
        children: [
          Container(
            height: 38,
            decoration: BoxDecoration(
              color: isDark
                  ? Colors.white.withValues(alpha: 0.07)
                  : const Color(0xFFF3F4F6),
              borderRadius: BorderRadius.circular(10),
            ),
            child: TabBar(
              controller: _tabController,
              indicator: BoxDecoration(
                color: AppColors.primary,
                borderRadius: BorderRadius.circular(8),
              ),
              indicatorSize: TabBarIndicatorSize.tab,
              indicatorPadding: const EdgeInsets.all(3),
              labelColor: Colors.white,
              unselectedLabelColor: isDark
                  ? Colors.white54
                  : AppColors.textGrey,
              labelStyle: const TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w600,
              ),
              unselectedLabelStyle: const TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w500,
              ),
              dividerColor: Colors.transparent,
              tabs: [
                Tab(text: 'youtube.subtitles'.tr()),
                Tab(text: 'youtube.lookedUpWords'.tr()),
              ],
            ),
          ),
          const SizedBox(height: 8),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Captions Tab
  // ─────────────────────────────────────────────

  Widget _buildCaptionsTab(bool isDark, bool isVi) {
    return Consumer<YouTubeProvider>(
      builder: (context, provider, _) {
        if (provider.isLoadingCaptions) {
          return const Center(child: LottieLoadingWidget.medium());
        }

        if (provider.captions.isEmpty) {
          return Center(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    Icons.subtitles_off_rounded,
                    size: 52,
                    color: isDark ? Colors.white24 : AppColors.grey300,
                  ),
                  const SizedBox(height: 10),
                  Text(
                    'youtube.noSubtitles'.tr(),
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: isDark ? Colors.white54 : AppColors.textGrey,
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    isVi
                        ? 'Bạn có thể mở Toàn màn hình hoặc bật phụ đề CC trong trình phát YouTube.'
                        : 'You can switch to Fullscreen or toggle CC in the YouTube player.',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: isDark ? Colors.white38 : AppColors.textGrey,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          );
        }

        return Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 6),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(
                        Icons.subtitles_rounded,
                        size: 15,
                        color: AppColors.primary,
                      ),
                      const SizedBox(width: 5),
                      Text(
                        'youtube.segmentCount'.tr(
                          namedArgs: {'count': '${provider.captions.length}'},
                        ),
                        style: TextStyle(
                          fontSize: 12,
                          color: isDark ? Colors.white54 : AppColors.textGrey,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(width: 8),
                  Flexible(
                    child: Text(
                      'youtube.tapWordToLookUp'.tr(),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      textAlign: TextAlign.end,
                      style: TextStyle(
                        fontSize: 11,
                        color: isDark ? Colors.white38 : AppColors.textGrey,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ListView.builder(
                controller: _captionScrollController,
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 24),
                itemCount: provider.captions.length,
                itemBuilder: (context, index) {
                  final segment = provider.captions[index];
                  final isActive = index == _activeCaptionIndex;
                  return _buildCaptionRow(segment, isDark, isActive: isActive);
                },
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildCaptionRow(CaptionSegment segment, bool isDark,
      {required bool isActive}) {
    return AnimatedContainer(
      duration: const Duration(milliseconds: 200),
      margin: const EdgeInsets.only(bottom: 4),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: isActive
            ? AppColors.primary.withValues(alpha: 0.08)
            : Colors.transparent,
        borderRadius: BorderRadius.circular(10),
        border: isActive
            ? Border.all(
                color: AppColors.primary.withValues(alpha: 0.15))
            : null,
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          GestureDetector(
            onTap: () {
              final seconds = segment.startMs / 1000;
              if (kIsWeb) {
                _webYtController?.seekTo(seconds);
              } else {
                _ytController?.seekTo(seconds: seconds, allowSeekAhead: true);
              }
            },
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 2),
              decoration: BoxDecoration(
                color: isActive
                    ? AppColors.primary.withValues(alpha: 0.15)
                    : (isDark
                        ? Colors.white.withValues(alpha: 0.06)
                        : AppColors.grey100),
                borderRadius: BorderRadius.circular(5),
              ),
              child: Text(
                _formatTimestamp(segment.startMs),
                style: TextStyle(
                  color: isActive
                      ? AppColors.primary
                      : (isDark ? Colors.white38 : AppColors.textGrey),
                  fontSize: 10,
                  fontWeight: FontWeight.w700,
                  fontFamily: 'monospace',
                ),
              ),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: _buildTappableCaptionWords(
              rawText: segment.text,
              spacing: 3,
              runSpacing: 3,
              wordStyle: TextStyle(
                fontSize: 14,
                fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
                color: isActive
                    ? (isDark ? Colors.white : AppColors.textDark)
                    : (isDark
                          ? Colors.white70
                          : AppColors.textDark.withValues(alpha: 0.75)),
                decoration: TextDecoration.underline,
                decorationColor: AppColors.primary.withValues(alpha: 0.25),
                decorationStyle: TextDecorationStyle.dotted,
              ),
            ),
          ),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Vocab / History Tab
  // ─────────────────────────────────────────────

  Widget _buildVocabTab(bool isDark) {
    return Consumer<YouTubeProvider>(
      builder: (context, provider, _) {
        final history =
            provider.translationHistoryFor(widget.video.videoId);

        if (history.isEmpty) {
          return Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.translate_rounded,
                    size: 52,
                    color: isDark ? Colors.white24 : AppColors.grey300),
                const SizedBox(height: 10),
                Text(
                  'youtube.noLookupsYet'.tr(),
                  style: TextStyle(
                    color: isDark ? Colors.white38 : AppColors.textGrey,
                    fontSize: 14,
                    fontWeight: FontWeight.w500,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  'youtube.tapWordInSubtitle'.tr(),
                  style: TextStyle(
                    color: isDark ? Colors.white24 : AppColors.grey400,
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          );
        }

        return ListView.separated(
          padding: const EdgeInsets.fromLTRB(12, 4, 12, 32),
          itemCount: history.length,
          separatorBuilder: (_, __) => Divider(
            height: 1,
            indent: 14,
            endIndent: 14,
            color: isDark
                ? Colors.white.withValues(alpha: 0.05)
                : AppColors.grey200,
          ),
          itemBuilder: (context, i) =>
              _buildHistoryItem(history[i], isDark),
        );
      },
    );
  }

  Widget _buildHistoryItem(WordTranslation item, bool isDark) {
    return InkWell(
      onTap: () =>
          _onWordTap(item.word, contextSentence: item.contextSentence),
      borderRadius: BorderRadius.circular(10),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Text(
                        item.word,
                        style: TextStyle(
                          fontSize: 15,
                          fontWeight: FontWeight.w700,
                          color: isDark ? Colors.white : AppColors.textDark,
                        ),
                      ),
                      if (item.phonetic.isNotEmpty) ...[
                        const SizedBox(width: 6),
                        Text(
                          item.phonetic,
                          style: TextStyle(
                            fontSize: 11,
                            color: isDark
                                ? Colors.white38
                                : AppColors.textGrey,
                          ),
                        ),
                      ],
                      if (item.partOfSpeech.isNotEmpty) ...[
                        const SizedBox(width: 6),
                        Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 5, vertical: 1),
                          decoration: BoxDecoration(
                            color:
                                AppColors.primary.withValues(alpha: 0.1),
                            borderRadius: BorderRadius.circular(4),
                          ),
                          child: Text(
                            item.partOfSpeech,
                            style: const TextStyle(
                              fontSize: 9,
                              color: AppColors.primary,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                  if (item.hasTranslation) ...[
                    const SizedBox(height: 2),
                    Text(
                      item.translation,
                      style: TextStyle(
                        fontSize: 13,
                        color: isDark
                            ? AppColors.primary.withValues(alpha: 0.85)
                            : AppColors.primary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                  if (item.contextSentence != null) ...[
                    const SizedBox(height: 2),
                    Text(
                      '"${item.contextSentence}"',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        fontSize: 11,
                        fontStyle: FontStyle.italic,
                        color: isDark ? Colors.white30 : AppColors.textGrey,
                      ),
                    ),
                  ],
                ],
              ),
            ),
            const SizedBox(width: 8),
            Icon(
              Icons.chevron_right_rounded,
              size: 18,
              color: isDark ? Colors.white.withValues(alpha: 0.20) : AppColors.grey300,
            ),
          ],
        ),
      ),
    );
  }

  // ─────────────────────────────────────────────
  //  Helpers
  // ─────────────────────────────────────────────

  void _showSnack(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content: Text(msg),
      behavior: SnackBarBehavior.floating,
      duration: const Duration(seconds: 2),
      backgroundColor: AppColors.primary,
    ));
  }

  String _formatTimestamp(int ms) {
    final totalSeconds = ms ~/ 1000;
    final minutes = totalSeconds ~/ 60;
    final seconds = totalSeconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${seconds.toString().padLeft(2, '0')}';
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

// ─────────────────────────────────────────────────────────────────────────────
//  Action Button widget
// ─────────────────────────────────────────────────────────────────────────────

class _ActionButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;
  final bool isDark;
  final Color? color;

  const _ActionButton({
    super.key,
    required this.icon,
    required this.label,
    required this.onTap,
    required this.isDark,
    this.color,
  });

  @override
  Widget build(BuildContext context) {
    final effectiveColor =
        color ?? (isDark ? Colors.white60 : AppColors.textGrey);

    return Expanded(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 4),
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: onTap,
            borderRadius: BorderRadius.circular(10),
            child: Ink(
              padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 4),
              decoration: BoxDecoration(
                color: isDark
                    ? Colors.white.withValues(alpha: 0.07)
                    : const Color(0xFFF3F4F6),
                borderRadius: BorderRadius.circular(10),
                border: color != null
                    ? Border.all(
                        color: color!.withValues(alpha: 0.25),
                        width: 1,
                      )
                    : null,
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(icon, size: 20, color: effectiveColor),
                  const SizedBox(height: 3),
                  Text(
                    label,
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                      color: effectiveColor,
                    ),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

// ─────────────────────────────────────────────────────────────────────────────
//  Word Translation Bottom Sheet
// ─────────────────────────────────────────────────────────────────────────────

class _WordTranslationSheet extends StatefulWidget {
  final String word;
  final String? contextSentence;
  final String videoId;
  final YouTubeProvider provider;

  const _WordTranslationSheet({
    required this.word,
    required this.videoId,
    required this.provider,
    this.contextSentence,
  });

  @override
  State<_WordTranslationSheet> createState() => _WordTranslationSheetState();
}

class _WordTranslationSheetState extends State<_WordTranslationSheet> {
  late Future<WordTranslation> _translationFuture;
  bool _isSavingWord = false;
  bool _isSavedWord = false;
  String? _saveError;

  @override
  void initState() {
    super.initState();
    _translationFuture = widget.provider.translateWord(
      widget.word,
      videoId: widget.videoId,
      contextSentence: widget.contextSentence,
    );
    _checkAlreadySaved();
  }

  /// Words saved in a previous session must still read as "already saved"
  /// here — otherwise this sheet always starts from a blank slate even
  /// though the backend already has the word in the user's collection.
  Future<void> _checkAlreadySaved() async {
    final known = await sl<KnownWordsService>().getKnownWords();
    if (!mounted) return;
    if (known.contains(widget.word.trim().toLowerCase())) {
      setState(() => _isSavedWord = true);
    }
  }

  Future<void> _quickSave(WordTranslation t) async {
    if (_isSavingWord || _isSavedWord) return;

    setState(() {
      _isSavingWord = true;
      _saveError = null;
    });

    try {
      final service = sl<QuickSaveVocabularyService>();
      final result = await service.quickSaveWord(
        word: t.word,
        sourceType: 'youtube',
        sourceReference: widget.videoId,
        contextSentence: widget.contextSentence,
        definition: t.hasDefinition ? t.definition : null,
        translation: t.hasTranslation ? t.translation : null,
        partOfSpeech: t.partOfSpeech.isNotEmpty ? t.partOfSpeech : null,
      );

      if (!mounted) return;

      setState(() {
        _isSavingWord = false;
        _isSavedWord = true;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(result.alreadyInCollection
              ? 'youtube.wordAlreadySaved'.tr(namedArgs: {'word': result.normalizedWord})
              : 'youtube.wordSaved'.tr(namedArgs: {'word': result.normalizedWord})),
          behavior: SnackBarBehavior.floating,
          backgroundColor: AppColors.greenSuccess,
        ),
      );
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _isSavingWord = false;
        _saveError = 'vocabulary.saveWordFailed'.tr();
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      constraints: BoxConstraints(
        maxHeight: MediaQuery.of(context).size.height * 0.85,
      ),
      padding: EdgeInsets.only(
          bottom: MediaQuery.of(context).viewInsets.bottom),
      decoration: BoxDecoration(
        color: isDark ? AppColors.surfaceDark : Colors.white,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
      ),
      child: FutureBuilder<WordTranslation>(
        future: _translationFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return _buildLoading(isDark);
          }
          final t = snapshot.data ?? WordTranslation(word: widget.word);
          return _buildResult(context, t, isDark);
        },
      ),
    );
  }

  Widget _buildLoading(bool isDark) {
    return Padding(
      padding: const EdgeInsets.all(32),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          _dragHandle(isDark),
          const SizedBox(height: 24),
          Text(
            widget.word,
            style: const TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.w800,
                color: AppColors.primary),
          ),
          const SizedBox(height: 24),
          const LottieLoadingWidget.medium(),
          const SizedBox(height: 8),
          Text(
            'youtube.lookingUp'.tr(),
            style: TextStyle(
                color: isDark ? Colors.white54 : AppColors.textGrey,
                fontSize: 13),
          ),
          const SizedBox(height: 24),
        ],
      ),
    );
  }

  Widget _buildResult(BuildContext context, WordTranslation t, bool isDark) {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(24, 12, 24, 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Center(child: _dragHandle(isDark)),
          const SizedBox(height: 20),

          // Word + phonetic
          Row(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                t.word,
                style: const TextStyle(
                    fontSize: 26,
                    fontWeight: FontWeight.w800,
                    color: AppColors.primary),
              ),
              if (t.hasPhonetic) ...[
                const SizedBox(width: 10),
                Padding(
                  padding: const EdgeInsets.only(bottom: 3),
                  child: Text(
                    t.phonetic,
                    style: TextStyle(
                        fontSize: 14,
                        color: isDark ? Colors.white54 : AppColors.textGrey),
                  ),
                ),
              ],
            ],
          ),

          if (t.partOfSpeech.isNotEmpty) ...[
            const SizedBox(height: 4),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.1),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Text(
                t.partOfSpeech,
                style: const TextStyle(
                    color: AppColors.primary,
                    fontSize: 12,
                    fontWeight: FontWeight.w600),
              ),
            ),
          ],

          const SizedBox(height: 14),

          // Vietnamese translation
          if (t.hasTranslation) ...[
            Container(
              width: double.infinity,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.07),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                    color: AppColors.primary.withValues(alpha: 0.15)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'vocabulary.translationLabel'.tr(),
                    style: TextStyle(
                        fontSize: 11,
                        color: isDark ? Colors.white38 : AppColors.textGrey,
                        fontWeight: FontWeight.w600),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    t.translation,
                    style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                        color: isDark ? Colors.white : AppColors.textDark),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
          ],

          // English definition
          if (t.hasDefinition) ...[
            _sectionLabel('vocabulary.definition'.tr(), isDark),
            const SizedBox(height: 4),
            Text(
              t.definition,
              style: TextStyle(
                  fontSize: 14,
                  color: isDark
                      ? Colors.white.withValues(alpha: 0.87)
                      : AppColors.textDark,
                  height: 1.5),
            ),
            const SizedBox(height: 12),
          ],

          // Examples
          if (t.examples.isNotEmpty) ...[
            _sectionLabel('vocabulary.examples'.tr(), isDark),
            const SizedBox(height: 6),
            ...t.examples.take(2).map(
              (ex) => Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('• ',
                        style: TextStyle(color: AppColors.primary)),
                    Expanded(
                      child: Text(
                        ex,
                        style: TextStyle(
                            fontSize: 13,
                            fontStyle: FontStyle.italic,
                            color: isDark
                                ? Colors.white70
                                : AppColors.textDark,
                            height: 1.45),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
          ],

          // Context sentence
          if (widget.contextSentence != null) ...[
            _sectionLabel('youtube.sentenceInVideo'.tr(), isDark),
            const SizedBox(height: 4),
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: isDark
                    ? Colors.white.withValues(alpha: 0.05)
                    : AppColors.grey100,
                borderRadius: BorderRadius.circular(8),
              ),
              child: _HighlightedSentence(
                sentence: widget.contextSentence!,
                word: t.word,
                isDark: isDark,
              ),
            ),
            const SizedBox(height: 16),
          ],

          if (_saveError != null) ...[
            const SizedBox(height: 10),
            Text(
              _saveError!,
              style: const TextStyle(
                color: AppColors.errorBright,
                fontSize: 12,
                fontWeight: FontWeight.w500,
              ),
            ),
          ],
          const SizedBox(height: 16),
          // Action buttons
          Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () => Navigator.pop(context),
                  icon: const Icon(Icons.close_rounded, size: 16),
                  label: Text('common.close'.tr()),
                  style: OutlinedButton.styleFrom(
                    side: BorderSide(
                        color: isDark ? Colors.white24 : AppColors.grey300),
                    shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12)),
                    padding: const EdgeInsets.symmetric(vertical: 13),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: FilledButton.icon(
                  onPressed: (_isSavingWord || _isSavedWord) ? null : () => _quickSave(t),
                  icon: _isSavingWord
                      ? const SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            color: Colors.white,
                          ),
                        )
                      : Icon(
                          _isSavedWord ? Icons.check_circle_rounded : Icons.bookmark_add_rounded,
                          size: 16,
                        ),
                  label: Text(_isSavingWord
                      ? 'youtube.saving'.tr()
                      : _isSavedWord
                          ? 'youtube.saved'.tr()
                          : 'youtube.saveWord'.tr()),
                  style: FilledButton.styleFrom(
                    backgroundColor: _isSavedWord ? AppColors.greenSuccess : AppColors.primary,
                    disabledBackgroundColor: _isSavedWord ? AppColors.greenSuccess.withValues(alpha: 0.6) : null,
                    shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12)),
                    padding: const EdgeInsets.symmetric(vertical: 13),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _dragHandle(bool isDark) => Container(
        width: 36,
        height: 4,
        decoration: BoxDecoration(
          color: isDark ? Colors.white24 : AppColors.grey300,
          borderRadius: BorderRadius.circular(2),
        ),
      );

  Widget _sectionLabel(String text, bool isDark) => Text(
        text,
        style: TextStyle(
          fontSize: 11,
          fontWeight: FontWeight.w700,
          color: isDark ? Colors.white38 : AppColors.textGrey,
          letterSpacing: 0.5,
        ),
      );
}

// ─────────────────────────────────────────────────────────────────────────────
//  Highlighted Sentence — bolds the tapped word in its context sentence
// ─────────────────────────────────────────────────────────────────────────────

class _HighlightedSentence extends StatelessWidget {
  final String sentence;
  final String word;
  final bool isDark;

  const _HighlightedSentence({
    required this.sentence,
    required this.word,
    required this.isDark,
  });

  @override
  Widget build(BuildContext context) {
    final lowerSentence = sentence.toLowerCase();
    final lowerWord = word.toLowerCase();
    final idx = lowerSentence.indexOf(lowerWord);

    if (idx < 0) {
      return Text(
        sentence,
        style: TextStyle(
            fontSize: 13,
            height: 1.45,
            color: isDark ? Colors.white70 : AppColors.textDark),
      );
    }

    return RichText(
      text: TextSpan(
        style: TextStyle(
            fontSize: 13,
            height: 1.45,
            color: isDark ? Colors.white70 : AppColors.textDark),
        children: [
          TextSpan(text: sentence.substring(0, idx)),
          TextSpan(
            text: sentence.substring(idx, idx + word.length),
            style: const TextStyle(
              color: AppColors.primary,
              fontWeight: FontWeight.w700,
            ),
          ),
          TextSpan(text: sentence.substring(idx + word.length)),
        ],
      ),
    );
  }
}
