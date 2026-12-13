/// Stub implementation of [WebTtsHelper] for non-web platforms.
class WebTtsHelper {
  static bool get isSupported => false;

  static Future<bool> speak(
    String text, {
    String lang = 'en-US',
    double rate = 0.95,
  }) async {
    return false;
  }

  static void stop() {}
}
