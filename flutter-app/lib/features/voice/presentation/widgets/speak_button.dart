import 'dart:async';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';

import 'package:lexilingo_app/core/services/web_tts_helper.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/tts_settings_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/voice_provider.dart';

/// Builder signature for custom audio trigger surfaces backed by [SpeakIconButton].
typedef SpeakButtonBuilder = Widget Function(
  BuildContext context, {
  required bool isLoading,
  required bool isPlaying,
  required VoidCallback onTap,
});

/// Shared TTS/audio playback controller for [SpeakButton] and [SpeakIconButton].
class _SpeakPlaybackController {
  _SpeakPlaybackController({required this.onStateChanged});

  final VoidCallback onStateChanged;

  AudioPlayer? _player;
  StreamSubscription<PlayerState>? _playerStateSub;
  bool isLoading = false;
  bool isPlaying = false;
  bool _usingWebTts = false;
  bool _disposed = false;

  void _notify() {
    if (!_disposed) {
      onStateChanged();
    }
  }

  AudioPlayer _ensurePlayer() {
    final existing = _player;
    if (existing != null) return existing;
    final player = AudioPlayer();
    _player = player;
    _playerStateSub = player.playerStateStream.listen((state) {
      if (_disposed || _usingWebTts) return;
      final playingNow =
          state.playing && state.processingState != ProcessingState.completed;
      if (isPlaying != playingNow) {
        isPlaying = playingNow;
        _notify();
      }
    });
    return player;
  }

  Future<void> stop() async {
    if (_usingWebTts && kIsWeb) {
      WebTtsHelper.stop();
    }
    _usingWebTts = false;
    final player = _player;
    if (player != null) {
      try {
        await player.stop();
      } catch (_) {}
    }
    isLoading = false;
    isPlaying = false;
    _notify();
  }

  void resetOnSourceChange() {
    if (isPlaying || isLoading || _usingWebTts) {
      unawaited(stop());
    }
  }

  Future<bool> _speakWithWebFallback(String text, double speed) async {
    if (!kIsWeb || !WebTtsHelper.isSupported) return false;
    _usingWebTts = true;
    isLoading = false;
    isPlaying = true;
    _notify();
    final spoken = await WebTtsHelper.speak(text, rate: speed);
    if (!_disposed) {
      _usingWebTts = false;
      isPlaying = false;
      _notify();
    }
    return spoken;
  }

  /// Plays [audioUrl] or synthesizes [text], falling back to browser SpeechSynthesis on Web.
  ///
  /// Returns an error string when playback failed completely and had no fallback.
  Future<String?> togglePlay(
    BuildContext context, {
    required String text,
    String? audioUrl,
  }) async {
    final cleanText = text.trim();
    final cleanUrl = audioUrl?.trim();
    if (isLoading || (cleanText.isEmpty && (cleanUrl == null || cleanUrl.isEmpty))) {
      return null;
    }

    if (isPlaying) {
      await stop();
      return null;
    }

    VoiceProvider? voiceProvider;
    try {
      voiceProvider = context.read<VoiceProvider>();
    } catch (_) {}

    double speed = 1.0;
    try {
      speed = context.read<TtsSettingsProvider>().playbackSpeed;
    } catch (_) {}

    isLoading = true;
    _notify();

    String? errorMessage;
    try {
      if (cleanUrl != null && cleanUrl.isNotEmpty) {
        try {
          final player = _ensurePlayer();
          await player.stop();
          await player.setUrl(cleanUrl);
          await player.setSpeed(speed);
          if (_disposed) return null;
          isLoading = false;
          isPlaying = true;
          _notify();
          await player.play();
          return null;
        } catch (e) {
          errorMessage = e.toString();
          debugPrint('Remote audio failed, falling back to TTS: $e');
        }
      }

      if (cleanText.isNotEmpty && voiceProvider != null) {
        try {
          final result = await voiceProvider.synthesizeAndPlay(text: cleanText);
          if (_disposed) return null;

          if (result != null && result.audioData.isNotEmpty) {
            final player = _ensurePlayer();
            await player.stop();

            File? file;
            if (kIsWeb) {
              final isWav = result.audioData.length >= 4 &&
                  result.audioData[0] == 0x52 &&
                  result.audioData[1] == 0x49 &&
                  result.audioData[2] == 0x46 &&
                  result.audioData[3] == 0x46;
              final audioUri = Uri.dataFromBytes(
                result.audioData,
                mimeType: isWav ? 'audio/wav' : 'audio/mpeg',
              ).toString();
              await player.setUrl(audioUri);
            } else {
              final directory = await getTemporaryDirectory();
              final timestamp = DateTime.now().millisecondsSinceEpoch;
              file = File('${directory.path}/speak_$timestamp.wav');
              await file.writeAsBytes(result.audioData);
              await player.setFilePath(file.path);
            }

            if (_disposed) {
              try {
                file?.deleteSync();
              } catch (_) {}
              return null;
            }

            await player.setSpeed(speed);
            isLoading = false;
            isPlaying = true;
            _notify();
            await player.play();

            if (file != null) {
              final tempFile = file;
              unawaited(
                player.playerStateStream
                    .firstWhere(
                      (s) => s.processingState == ProcessingState.completed,
                    )
                    .then((_) {
                      try {
                        tempFile.deleteSync();
                      } catch (_) {}
                    })
                    .catchError((_) {}),
              );
            }
            return null;
          }
          errorMessage ??= voiceProvider.errorMessage ?? 'Audio unavailable';
        } catch (e) {
          errorMessage = e.toString();
          debugPrint('TTS audio playback failed: $e');
        }
      }

      if (cleanText.isNotEmpty && kIsWeb && WebTtsHelper.isSupported) {
        final ok = await _speakWithWebFallback(cleanText, speed);
        if (ok) return null;
      }

      return errorMessage;
    } finally {
      if (!_disposed && isLoading) {
        isLoading = false;
        _notify();
      }
    }
  }

  void dispose() {
    _disposed = true;
    if (_usingWebTts && kIsWeb) {
      WebTtsHelper.stop();
    }
    _playerStateSub?.cancel();
    _playerStateSub = null;
    _player?.dispose();
    _player = null;
  }
}

/// Speak Button Widget.
/// A reusable button that uses TTS to speak text in flashcards, vocab lists, and lessons.
class SpeakButton extends StatefulWidget {
  final String text;
  final double size;
  final Color? color;
  final Color? iconColor;
  final bool mini;

  const SpeakButton({
    super.key,
    required this.text,
    this.size = 48,
    this.color,
    this.iconColor,
    this.mini = false,
  });

  @override
  State<SpeakButton> createState() => _SpeakButtonState();
}

class _SpeakButtonState extends State<SpeakButton> {
  late final _SpeakPlaybackController _playback;

  @override
  void initState() {
    super.initState();
    _playback = _SpeakPlaybackController(
      onStateChanged: () {
        if (mounted) setState(() {});
      },
    );
  }

  @override
  void didUpdateWidget(covariant SpeakButton oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.text != widget.text) {
      _playback.resetOnSourceChange();
    }
  }

  @override
  void dispose() {
    _playback.dispose();
    super.dispose();
  }

  Future<void> _speak() async {
    final error = await _playback.togglePlay(context, text: widget.text);
    if (error != null && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('voice.playError'.tr(namedArgs: {'error': error})),
          backgroundColor: AppColors.errorBright,
          duration: const Duration(seconds: 2),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final buttonColor = widget.color ?? theme.primaryColor;
    final iconColor = widget.iconColor ?? Colors.white;

    if (widget.mini) {
      return _buildMiniButton(buttonColor, iconColor);
    }

    return _buildStandardButton(buttonColor, iconColor);
  }

  Widget _buildMiniButton(Color buttonColor, Color iconColor) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: _speak,
        borderRadius: BorderRadius.circular(widget.size / 2),
        child: Container(
          width: widget.size,
          height: widget.size,
          decoration: BoxDecoration(
            color: buttonColor.withValues(alpha: 0.1),
            shape: BoxShape.circle,
          ),
          child: _buildIcon(buttonColor),
        ),
      ),
    );
  }

  Widget _buildStandardButton(Color buttonColor, Color iconColor) {
    return Material(
      color: buttonColor,
      borderRadius: BorderRadius.circular(widget.size / 2),
      elevation: 2,
      child: InkWell(
        onTap: _speak,
        borderRadius: BorderRadius.circular(widget.size / 2),
        child: Container(
          width: widget.size,
          height: widget.size,
          decoration: const BoxDecoration(shape: BoxShape.circle),
          child: _buildIcon(iconColor),
        ),
      ),
    );
  }

  Widget _buildIcon(Color color) {
    if (_playback.isLoading) {
      return Center(
        child: SizedBox(
          width: widget.size * 0.4,
          height: widget.size * 0.4,
          child: LottieLoadingWidget.tiny(),
        ),
      );
    }

    return Icon(
      _playback.isPlaying ? Icons.stop : Icons.volume_up,
      color: color,
      size: widget.size * 0.5,
    );
  }
}

/// Speak Icon Button.
/// Compact icon-only or custom-builder variant for inline lesson and vocab audio.
class SpeakIconButton extends StatefulWidget {
  final String text;
  final String? audioUrl;
  final double size;
  final Color? color;
  final bool autoplay;
  final SpeakButtonBuilder? builder;

  const SpeakIconButton({
    super.key,
    required this.text,
    this.audioUrl,
    this.size = 24,
    this.color,
    this.autoplay = false,
    this.builder,
  });

  @override
  State<SpeakIconButton> createState() => _SpeakIconButtonState();
}

class _SpeakIconButtonState extends State<SpeakIconButton> {
  late final _SpeakPlaybackController _playback;

  @override
  void initState() {
    super.initState();
    _playback = _SpeakPlaybackController(
      onStateChanged: () {
        if (mounted) setState(() {});
      },
    );

    if (widget.autoplay) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) _speak();
      });
    }
  }

  @override
  void didUpdateWidget(covariant SpeakIconButton oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.text != widget.text ||
        oldWidget.audioUrl != widget.audioUrl) {
      _playback.resetOnSourceChange();
    }
  }

  @override
  void dispose() {
    _playback.dispose();
    super.dispose();
  }

  Future<void> _speak() async {
    await _playback.togglePlay(
      context,
      text: widget.text,
      audioUrl: widget.audioUrl,
    );
  }

  @override
  Widget build(BuildContext context) {
    final customBuilder = widget.builder;
    if (customBuilder != null) {
      return customBuilder(
        context,
        isLoading: _playback.isLoading,
        isPlaying: _playback.isPlaying,
        onTap: _speak,
      );
    }

    final color = widget.color ?? Theme.of(context).primaryColor;
    return IconButton(
      onPressed: _speak,
      icon: _playback.isLoading
          ? SizedBox(
              width: widget.size,
              height: widget.size,
              child: LottieLoadingWidget.tiny(),
            )
          : Icon(
              _playback.isPlaying ? Icons.stop : Icons.volume_up,
              size: widget.size,
              color: color,
            ),
      tooltip: _playback.isPlaying ? 'voice.stop'.tr() : 'voice.listen'.tr(),
      splashRadius: widget.size * 0.8,
    );
  }
}
