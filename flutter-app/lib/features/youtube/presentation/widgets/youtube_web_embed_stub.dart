import 'package:flutter/widgets.dart';

/// Non-web stub for [YouTubeWebEmbedController].
class YouTubeWebEmbedController {
  final String videoId;
  final bool autoPlay;
  final VoidCallback? onReady;
  final ValueChanged<double>? onTimeUpdate;

  YouTubeWebEmbedController({
    required this.videoId,
    this.autoPlay = true,
    this.onReady,
    this.onTimeUpdate,
  });

  String get viewType => '';

  double get currentTimeSeconds => 0;

  void seekTo(double seconds) {}

  void setPlaybackRate(double rate) {}

  void dispose() {}
}

/// Non-web stub for [YouTubeWebEmbed].
class YouTubeWebEmbed extends StatelessWidget {
  final YouTubeWebEmbedController controller;
  final double aspectRatio;

  const YouTubeWebEmbed({
    super.key,
    required this.controller,
    this.aspectRatio = 16 / 9,
  });

  @override
  Widget build(BuildContext context) {
    return const SizedBox.shrink();
  }
}
