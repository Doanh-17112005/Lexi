import 'package:flutter/foundation.dart';
import 'package:just_audio/just_audio.dart';

/// Plays short UI sound effects for learning interactions.
///
/// Call [setEnabled] whenever [SettingsProvider.soundEnabled] changes.
/// All play methods are fire-and-forget — errors are silently swallowed
/// so a missing asset or audio focus loss never breaks the UX.
class SoundService {
  SoundService._();
  static final SoundService instance = SoundService._();

  bool _enabled = true;
  bool _seasonalMusicActive = false;

  final AudioPlayer _player = AudioPlayer();
  AudioPlayer? _musicPlayer;

  bool get isSeasonalMusicActive => _seasonalMusicActive;

  void setEnabled(bool enabled) => _enabled = enabled;

  /// Controls gentle seasonal background loop (`winter_chime_loop.wav`).
  /// Defaults to off and stops cleanly whenever deactivated or backgrounded.
  Future<void> setSeasonalMusicActive(bool active) async {
    if (_seasonalMusicActive == active) return;
    _seasonalMusicActive = active;
    if (!active) {
      try {
        await _musicPlayer?.stop();
      } catch (_) {
        // Swallow platform/dispose audio errors safely.
      }
      return;
    }

    try {
      final player = _musicPlayer ??= AudioPlayer();
      await player.setVolume(0.28);
      await player.setLoopMode(LoopMode.one);
      await player.setAsset('assets/sounds/winter_chime_loop.wav');
      await player.play();
    } catch (_) {
      // Swallow autoplay/platform channel failure without interrupting UX.
    }
  }

  Future<void> playCorrect() => _play('assets/sounds/correct.wav');
  Future<void> playWrong()   => _play('assets/sounds/wrong.wav');
  Future<void> playComplete()=> _play('assets/sounds/complete.wav');
  Future<void> playTap()     => _play('assets/sounds/tap.wav');

  Future<void> _play(String asset) async {
    if (!_enabled) return;
    if (kIsWeb) return; // just_audio asset loading unreliable on web
    try {
      await _player.stop();
      await _player.setAsset(asset);
      await _player.play();
    } catch (_) {
      // Swallow — audio failure must never crash the learning flow
    }
  }

  void dispose() {
    _player.dispose();
    _musicPlayer?.dispose();
  }
}
