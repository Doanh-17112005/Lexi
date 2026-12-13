import 'dart:async';
import 'dart:js_interop';

import 'package:web/web.dart' as web;

/// Browser Web Speech Synthesis fallback for Flutter Web.
///
/// Used when the remote TTS service (port 8001) is unavailable or unreachable.
class WebTtsHelper {
  static bool get isSupported {
    try {
      // Accessing window.speechSynthesis succeeds if supported by the browser.
      web.window.speechSynthesis;
      return true;
    } catch (_) {
      return false;
    }
  }

  static Future<bool> speak(
    String text, {
    String lang = 'en-US',
    double rate = 0.95,
  }) async {
    final trimmed = text.trim();
    if (trimmed.isEmpty || !isSupported) return false;

    final completer = Completer<bool>();
    try {
      final synth = web.window.speechSynthesis;
      synth.cancel();

      final utterance = web.SpeechSynthesisUtterance(trimmed)
        ..lang = lang
        ..rate = rate;

      Timer? safetyTimer;
      void complete(bool ok) {
        safetyTimer?.cancel();
        if (!completer.isCompleted) {
          completer.complete(ok);
        }
      }

      utterance.onend = ((web.Event _) {
        complete(true);
      }).toJS;

      utterance.onerror = ((web.Event _) {
        complete(false);
      }).toJS;

      // Safety timeout so callers never hang if a browser drops onend.
      final estimatedMs = (trimmed.length * 90).clamp(3500, 18000);
      safetyTimer = Timer(Duration(milliseconds: estimatedMs), () {
        complete(true);
      });

      synth.speak(utterance);
      return await completer.future;
    } catch (_) {
      if (!completer.isCompleted) {
        completer.complete(false);
      }
      return false;
    }
  }

  static void stop() {
    try {
      if (isSupported) {
        web.window.speechSynthesis.cancel();
      }
    } catch (_) {
      // Ignore stop failures on unsupported browsers.
    }
  }
}
