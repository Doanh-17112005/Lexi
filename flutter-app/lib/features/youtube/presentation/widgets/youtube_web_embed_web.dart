import 'dart:async';
import 'dart:convert';
import 'dart:js_interop';
import 'dart:ui_web' as ui_web;

import 'package:flutter/widgets.dart';
import 'package:web/web.dart' as web;

/// Direct single-level YouTube iframe embed controller for Flutter Web.
///
/// Uses YouTube's official embed URL and `postMessage` bridge directly instead
/// of nested `srcdoc` frames or Flutter thumbnail network overlays that trigger
/// CORS failures and platform-view compositor clipping artifacts on Web.
class YouTubeWebEmbedController {
  static int _nextViewId = 0;

  final String videoId;
  final bool autoPlay;
  final VoidCallback? onReady;
  final ValueChanged<double>? onTimeUpdate;

  late final String viewType;
  late final web.HTMLIFrameElement _iframe;

  StreamSubscription<web.MessageEvent>? _messageSub;
  StreamSubscription<web.Event>? _loadSub;
  Timer? _handshakeTimer;
  int _handshakeAttempts = 0;
  bool _acknowledged = false;
  bool _disposed = false;
  double _currentTimeSeconds = 0;

  YouTubeWebEmbedController({
    required this.videoId,
    this.autoPlay = true,
    this.onReady,
    this.onTimeUpdate,
  }) {
    viewType = 'lexilingo-yt-${_nextViewId++}-$videoId';

    final origin = Uri.base.origin;
    final originQuery = origin.isNotEmpty
        ? '&origin=${Uri.encodeComponent(origin)}'
        : '';
    final embedUrl =
        'https://www.youtube.com/embed/$videoId'
        '?enablejsapi=1'
        '&autoplay=${autoPlay ? 1 : 0}'
        '&rel=0'
        '&playsinline=1'
        '&fs=1'
        '&modestbranding=1'
        '$originQuery';

    _iframe = web.HTMLIFrameElement()
      ..id = viewType
      ..src = embedUrl
      ..allow =
          'accelerometer; autoplay; clipboard-write; encrypted-media; '
          'gyroscope; picture-in-picture; web-share; fullscreen'
      ..setAttribute('allowfullscreen', '')
      ..setAttribute('referrerpolicy', 'strict-origin-when-cross-origin')
      ..style.display = 'block'
      ..style.width = '100%'
      ..style.height = '100%'
      ..style.border = '0'
      ..style.backgroundColor = '#000000';

    ui_web.platformViewRegistry.registerViewFactory(
      viewType,
      (int _) => _iframe,
    );

    _messageSub = web.window.onMessage.listen(_handleWindowMessage);
    _loadSub = _iframe.onLoad.listen((_) => _sendListeningHandshake());
    _handshakeTimer = Timer.periodic(
      const Duration(milliseconds: 800),
      (_) => _sendListeningHandshake(),
    );
  }

  double get currentTimeSeconds => _currentTimeSeconds;

  void _sendListeningHandshake() {
    if (_disposed || _acknowledged || _handshakeAttempts >= 12) {
      _handshakeTimer?.cancel();
      _handshakeTimer = null;
      return;
    }
    _handshakeAttempts++;
    _postToPlayer({
      'event': 'listening',
      'id': viewType,
      'channel': 'widget',
    });
  }

  void _acknowledgeHandshake() {
    if (_acknowledged) return;
    _acknowledged = true;
    _handshakeTimer?.cancel();
    _handshakeTimer = null;
  }

  void _handleWindowMessage(web.MessageEvent event) {
    if (_disposed) return;
    final origin = event.origin;
    if (!origin.contains('youtube.com') &&
        !origin.contains('youtube-nocookie.com')) {
      return;
    }

    final raw = event.data?.dartify();
    if (raw is! String || raw.isEmpty) return;

    Object? decoded;
    try {
      decoded = jsonDecode(raw);
    } catch (_) {
      return;
    }

    if (decoded is! Map) return;
    final messageId = decoded['id'];
    if (messageId != null && messageId != viewType) return;

    final eventName = decoded['event'];
    if (eventName == 'onReady') {
      _acknowledgeHandshake();
      onReady?.call();
      return;
    }

    if (eventName == 'infoDelivery') {
      final info = decoded['info'];
      if (info is Map) {
        final currentTime = info['currentTime'];
        if (currentTime is num) {
          _acknowledgeHandshake();
          final nextSeconds = currentTime.toDouble();
          _currentTimeSeconds = nextSeconds;
          onTimeUpdate?.call(nextSeconds);
        }
      }
    }
  }

  void seekTo(double seconds) {
    _currentTimeSeconds = seconds;
    _postToPlayer({
      'event': 'command',
      'func': 'seekTo',
      'args': [seconds, true],
      'id': viewType,
      'channel': 'widget',
    });
  }

  void setPlaybackRate(double rate) {
    _postToPlayer({
      'event': 'command',
      'func': 'setPlaybackRate',
      'args': [rate],
      'id': viewType,
      'channel': 'widget',
    });
  }

  void _postToPlayer(Map<String, Object?> payload) {
    if (_disposed) return;
    _iframe.contentWindow?.postMessage(jsonEncode(payload).toJS, '*'.toJS);
  }

  void dispose() {
    if (_disposed) return;
    _disposed = true;
    _handshakeTimer?.cancel();
    _handshakeTimer = null;
    _loadSub?.cancel();
    _loadSub = null;
    _messageSub?.cancel();
    _messageSub = null;
    _iframe.src = 'about:blank';
  }
}

/// Renders the direct YouTube iframe platform view without overlays.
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
    return AspectRatio(
      aspectRatio: aspectRatio,
      child: HtmlElementView(viewType: controller.viewType),
    );
  }
}
