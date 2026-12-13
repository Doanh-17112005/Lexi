import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/features/youtube/presentation/screens/youtube_player_screen.dart';
import 'package:lexilingo_app/features/youtube/presentation/widgets/youtube_web_embed.dart';

void main() {
  group('tokenizeYouTubeCaption', () {
    test('collapses newlines, tabs, and repeated whitespace cleanly', () {
      expect(
        tokenizeYouTubeCaption('Hello\nworld\r\n  from   BBC\tEnglish '),
        ['Hello', 'world', 'from', 'BBC', 'English'],
      );
    });

    test('returns empty list for blank or whitespace-only captions', () {
      expect(tokenizeYouTubeCaption('   \n \t '), isEmpty);
      expect(tokenizeYouTubeCaption(''), isEmpty);
    });
  });

  group('YouTubeWebEmbed stub', () {
    testWidgets('controller and widget work safely in non-web VM tests', (
      tester,
    ) async {
      final controller = YouTubeWebEmbedController(videoId: 'abc123');
      expect(controller.viewType, isEmpty);
      expect(controller.currentTimeSeconds, 0);

      controller.seekTo(12.5);
      controller.setPlaybackRate(1.25);

      await tester.pumpWidget(
        MaterialApp(
          home: YouTubeWebEmbed(controller: controller),
        ),
      );
      expect(find.byType(YouTubeWebEmbed), findsOneWidget);

      controller.dispose();
    });
  });
}
