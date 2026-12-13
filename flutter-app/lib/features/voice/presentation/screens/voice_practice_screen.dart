import 'dart:async';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:just_audio/just_audio.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/services/content_bank_service.dart';
import 'package:lexilingo_app/core/services/web_tts_helper.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/lottie_animation_widget.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/voice/data/datasources/web_speech_recognition.dart'
    if (dart.library.io) 'package:lexilingo_app/features/voice/data/datasources/web_speech_recognition_stub.dart';
import 'package:lexilingo_app/features/voice/presentation/providers/voice_provider.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/pronunciation_score_card.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/record_button.dart';
import 'package:record/record.dart';

/// 12-Mode Speaking Studio Screen backed by Unified Content Engine.
class VoicePracticeScreen extends StatefulWidget {
  final String? initialPhrase;
  final String? language;
  final String? initialMode;
  final String? initialCefr;
  final ContentBankService? contentBankService;
  final bool? initialRecorderPermission;

  const VoicePracticeScreen({
    super.key,
    this.initialPhrase,
    this.language = 'en',
    this.initialMode,
    this.initialCefr,
    this.contentBankService,
    this.initialRecorderPermission,
  });

  @override
  State<VoicePracticeScreen> createState() => _VoicePracticeScreenState();
}

class _VoicePracticeScreenState extends State<VoicePracticeScreen> {
  static const Duration _maxRecordingDuration = Duration(seconds: 20);
  static const List<double> _speedOptions = [0.75, 1.0, 1.25];

  final TextEditingController _phraseController = TextEditingController();
  final TextEditingController _manualTranscriptController =
      TextEditingController();
  final AudioRecorder _recorder = AudioRecorder();
  final AudioPlayer _player = AudioPlayer();

  late final ContentBankService _contentBank;
  late String _selectedMode;
  late String _selectedCefr;
  String _selectedTopic = 'All';
  double _playbackSpeed = 1.0;
  bool _showVietnamese = true;
  bool _showCustomPromptField = false;

  // Adaptive session queue
  List<ContentBankItem> _sessionItems = [];
  int _currentIndex = 0;
  final Set<String> _seenPromptIds = {};
  final List<ContentBankItem> _mistakePrompts = [];
  bool _reviewMistakesMode = false;
  String? _activeSessionId;
  String? _poolNotice;
  bool _isLoadingSession = false;

  // Recording / Playback state
  Timer? _recordingTimer;
  StreamSubscription<PlayerState>? _playerStateSub;
  Duration _recordingDuration = Duration.zero;
  bool _isRecording = false;
  bool _isPlayingExample = false;
  bool _isPlayingOwnRecording = false;
  bool _isProcessing = false;
  bool _isPreparingExample = false;
  bool _hasRecorderPermission = false;
  Uint8List? _lastRecordingAudioData;
  String _lastRecordingFilename = 'recording.wav';
  WebSpeechRecognition? _webSpeech;
  StreamSubscription<WebSpeechResult>? _webSpeechSub;
  String _webTranscript = '';

  bool get _isBusy => _isProcessing || _isPreparingExample || _isLoadingSession;

  ContentBankItem? get _currentPrompt {
    final list = _activeQueue;
    if (list.isEmpty || _currentIndex < 0 || _currentIndex >= list.length) {
      return null;
    }
    return list[_currentIndex];
  }

  List<ContentBankItem> get _activeQueue =>
      _reviewMistakesMode ? _mistakePrompts : _sessionItems;

  SpeakingModeInfo get _currentModeInfo => kSpeakingStudioModes.firstWhere(
    (m) => m.id == _selectedMode,
    orElse: () => kSpeakingStudioModes.first,
  );

  @override
  void initState() {
    super.initState();
    _contentBank = widget.contentBankService ?? ContentBankService();

    final validModes = kSpeakingStudioModes.map((m) => m.id).toSet();
    _selectedMode =
        (widget.initialMode != null && validModes.contains(widget.initialMode))
        ? widget.initialMode!
        : 'read_aloud';

    final upperCefr = widget.initialCefr?.trim().toUpperCase();
    _selectedCefr = (upperCefr != null && kCefrLevels.contains(upperCefr))
        ? upperCefr
        : 'All';

    if (widget.initialPhrase != null &&
        widget.initialPhrase!.trim().isNotEmpty) {
      _phraseController.text = widget.initialPhrase!.trim();
    }

    if (widget.initialRecorderPermission != null) {
      _hasRecorderPermission = widget.initialRecorderPermission!;
    } else {
      unawaited(_checkPermission());
    }

    try {
      _playerStateSub = _player.playerStateStream.listen((state) {
        if (state.processingState == ProcessingState.completed) {
          if (!mounted) return;
          setState(() {
            _isPlayingExample = false;
            _isPlayingOwnRecording = false;
          });
          _safeVoiceProvider()?.onPlaybackComplete();
        }
      });
    } catch (_) {
      // Headless VM tests may not register just_audio platform channels.
    }

    unawaited(
      _loadAdaptivePrompts(
        preserveInitialPhrase:
            widget.initialPhrase != null &&
            widget.initialPhrase!.trim().isNotEmpty,
      ),
    );
  }

  VoiceProvider? _safeVoiceProvider() {
    try {
      return context.read<VoiceProvider>();
    } catch (_) {
      return null;
    }
  }

  Future<void> _checkPermission() async {
    try {
      final hasPermission = await _recorder.hasPermission();
      if (!mounted) return;
      setState(() => _hasRecorderPermission = hasPermission);
    } catch (_) {
      if (!mounted) return;
      setState(() => _hasRecorderPermission = false);
    }
  }

  Future<void> _loadAdaptivePrompts({
    bool excludeCurrent = false,
    bool preserveInitialPhrase = false,
  }) async {
    if (excludeCurrent) {
      for (final item in _sessionItems) {
        _seenPromptIds.add(item.id);
      }
    }

    setState(() {
      _isLoadingSession = true;
      _reviewMistakesMode = false;
    });

    final resp = await _contentBank.fetchAdaptiveSession(
      count: 8,
      skill: 'speaking',
      contentType: 'speaking',
      subMode: _selectedMode,
      cefr: _selectedCefr == 'All' ? null : _selectedCefr,
      topic: _selectedTopic == 'All' ? null : _selectedTopic,
      excludeIds: _seenPromptIds.toList(),
    );

    if (!mounted) return;
    setState(() {
      _isLoadingSession = false;
      _activeSessionId = resp.sessionId;
      _poolNotice = resp.poolNotice;
      _sessionItems = resp.items;
      _currentIndex = 0;
      if (!preserveInitialPhrase) {
        _phraseController.text = resp.items.isNotEmpty
            ? resp.items.first.promptEn
            : '';
      }
      _lastRecordingAudioData = null;
      _manualTranscriptController.clear();
    });
    _safeVoiceProvider()?.clearResults();
  }

  void _selectPromptAt(int index) {
    final queue = _activeQueue;
    if (index < 0 || index >= queue.length) return;
    _stopAllAudio();
    setState(() {
      _currentIndex = index;
      _phraseController.text = queue[index].promptEn;
      _lastRecordingAudioData = null;
      _webTranscript = '';
      _manualTranscriptController.clear();
    });
    _safeVoiceProvider()?.clearResults();
  }

  void _nextPrompt() {
    if (_isBusy || _isRecording) return;
    final queue = _activeQueue;
    if (queue.isEmpty) {
      unawaited(_loadAdaptivePrompts(excludeCurrent: true));
      return;
    }
    if (_currentIndex + 1 < queue.length) {
      _selectPromptAt(_currentIndex + 1);
    } else if (_reviewMistakesMode) {
      _selectPromptAt(0);
    } else {
      unawaited(_loadAdaptivePrompts(excludeCurrent: true));
    }
  }

  void _previousPrompt() {
    if (_isBusy || _isRecording) return;
    if (_currentIndex > 0) {
      _selectPromptAt(_currentIndex - 1);
    }
  }

  void _toggleReviewMistakes() {
    if (_mistakePrompts.isEmpty) return;
    _stopAllAudio();
    setState(() {
      _reviewMistakesMode = !_reviewMistakesMode;
      _currentIndex = 0;
      final q = _activeQueue;
      if (q.isNotEmpty) {
        _phraseController.text = q.first.promptEn;
      }
      _lastRecordingAudioData = null;
      _manualTranscriptController.clear();
    });
    _safeVoiceProvider()?.clearResults();
  }

  @override
  void dispose() {
    _phraseController.dispose();
    _manualTranscriptController.dispose();
    _playerStateSub?.cancel();
    _webSpeechSub?.cancel();
    _webSpeech?.dispose();
    _recordingTimer?.cancel();
    try {
      _recorder.dispose();
    } catch (_) {}
    try {
      _player.dispose();
    } catch (_) {}
    WebTtsHelper.stop();
    super.dispose();
  }

  Future<void> _startRecording() async {
    if (_phraseController.text.trim().isEmpty) {
      _showError('voice.enterPhraseFirst'.tr());
      return;
    }
    if (_isBusy) return;
    _stopAllAudio();

    if (!_hasRecorderPermission) {
      await _checkPermission();
      if (!mounted) return;
      if (!_hasRecorderPermission) {
        _showError(
          'Micro đang bị chặn. Vui lòng cấp quyền micro trên trình duyệt theo hướng dẫn bên trên.',
        );
        return;
      }
    }

    try {
      String? recordingPath;
      if (!kIsWeb) {
        final directory = await getTemporaryDirectory();
        recordingPath =
            '${directory.path}/recording_${DateTime.now().millisecondsSinceEpoch}.wav';
      }

      await _recorder.start(
        const RecordConfig(encoder: AudioEncoder.wav),
        path: kIsWeb
            ? 'recording_${DateTime.now().millisecondsSinceEpoch}.wav'
            : recordingPath!,
      );

      if (!mounted) return;

      if (kIsWeb && WebSpeechRecognition.isSupported) {
        _webTranscript = '';
        _webSpeechSub?.cancel();
        _webSpeech ??= WebSpeechRecognition();
        final langCode = (widget.language == 'vi') ? 'vi-VN' : 'en-US';
        _webSpeechSub = _webSpeech!
            .startListening(language: langCode, continuous: true)
            .listen(
              (result) {
                if (result.transcript.trim().isNotEmpty) {
                  _webTranscript = result.transcript;
                }
              },
              onError: (_) {},
            );
      }

      setState(() {
        _isRecording = true;
        _recordingDuration = Duration.zero;
      });

      final provider = context.read<VoiceProvider>();
      provider.clearResults();
      provider.startRecording();

      _recordingTimer = Timer.periodic(const Duration(seconds: 1), (timer) {
        if (!mounted) return;
        final duration = _recordingDuration + const Duration(seconds: 1);
        setState(() => _recordingDuration = duration);
        context.read<VoiceProvider>().updateRecordingDuration(duration);
        if (duration >= _maxRecordingDuration) {
          timer.cancel();
          unawaited(_stopRecording());
        }
      });
    } catch (e) {
      final msg = e.toString().toLowerCase();
      if (msg.contains('notallowed') ||
          msg.contains('permission') ||
          msg.contains('denied')) {
        setState(() => _hasRecorderPermission = false);
        _showError(
          'Quyền micro bị từ chối. Hãy mở biểu tượng ổ khóa cạnh URL Chrome để bật lại Micro.',
        );
      } else {
        _showError('voice.failedToStartRecording'.tr(namedArgs: {'error': '$e'}));
      }
    }
  }

  Future<void> _stopRecording() async {
    if (!_isRecording) return;

    _recordingTimer?.cancel();
    if (kIsWeb) {
      _webSpeech?.stopListening();
    }
    setState(() {
      _isRecording = false;
      _isProcessing = true;
    });

    try {
      final path = await _recorder.stop();
      if (!mounted) return;

      if (path != null) {
        final audioData = await _readRecordedAudio(path);
        if (!mounted) return;
        if (audioData != null && audioData.isNotEmpty) {
          _lastRecordingAudioData = audioData;
          _lastRecordingFilename = 'recording.wav';
          await _assessPronunciation(audioData, _lastRecordingFilename);
        } else if (kIsWeb && _webTranscript.trim().isNotEmpty) {
          await _evaluateTranscript(_webTranscript);
          if (mounted) setState(() => _isProcessing = false);
        } else {
          setState(() => _isProcessing = false);
          context.read<VoiceProvider>().resetState();
          _showError('voice.recordedAudioUnreadable'.tr());
        }
      } else if (kIsWeb && _webTranscript.trim().isNotEmpty) {
        await _evaluateTranscript(_webTranscript);
        if (mounted) setState(() => _isProcessing = false);
      } else {
        setState(() => _isProcessing = false);
        context.read<VoiceProvider>().resetState();
        _showError('voice.noRecordedAudioReturned'.tr());
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _isRecording = false;
          _isProcessing = false;
        });
        context.read<VoiceProvider>().resetState();
      }
      _showError('voice.failedToStopRecording'.tr(namedArgs: {'error': '$e'}));
    }
  }

  Future<void> _evaluateTranscript(String transcript) async {
    final targetText = _phraseController.text.trim();
    if (targetText.isEmpty) {
      _showError('voice.enterPhraseFirst'.tr());
      return;
    }
    setState(() => _isProcessing = true);
    try {
      final provider = context.read<VoiceProvider>();
      final prompt = _currentPrompt;
      final score = await provider.assessPronunciationFromTranscript(
        userTranscript: transcript,
        targetText: targetText,
        subMode: _selectedMode,
        cefrLevel: prompt?.cefrLevel ??
            (_selectedCefr == 'All' ? 'B1' : _selectedCefr),
        targetIpa: prompt?.ipa,
        contentItemId: prompt?.id,
        sessionId: _activeSessionId,
      );
      if (score != null && score.overallScore < 70 && prompt != null) {
        _captureMistake(prompt);
      }
    } finally {
      if (mounted) setState(() => _isProcessing = false);
    }
  }

  Future<void> _assessPronunciation(
    Uint8List audioData,
    String filename,
  ) async {
    final targetText = _phraseController.text.trim();
    if (targetText.isEmpty) {
      _showError('voice.enterPhraseFirst'.tr());
      return;
    }

    setState(() => _isProcessing = true);

    try {
      final provider = context.read<VoiceProvider>();
      final prompt = _currentPrompt;
      final cefr =
          prompt?.cefrLevel ?? (_selectedCefr == 'All' ? 'B1' : _selectedCefr);
      final score = await provider.assessPronunciation(
        audioData: audioData,
        filename: filename,
        targetText: targetText,
        language: widget.language,
        subMode: _selectedMode,
        cefrLevel: cefr,
        targetIpa: prompt?.ipa,
        contentItemId: prompt?.id,
        sessionId: _activeSessionId,
      );
      if (score == null && kIsWeb && _webTranscript.trim().isNotEmpty) {
        await _evaluateTranscript(_webTranscript);
      } else if (score != null && score.overallScore < 70 && prompt != null) {
        _captureMistake(prompt);
      } else if (score == null && provider.hasError) {
        provider.resetState();
        if (mounted) {
          _showError(
            'Chưa nhận diện được giọng nói. Vui lòng nói to, rõ hơn vào micro và thử lại.',
          );
        }
      }
    } catch (_) {
      if (kIsWeb && _webTranscript.trim().isNotEmpty && mounted) {
        await _evaluateTranscript(_webTranscript);
      } else if (mounted) {
        _showError('voice.assessmentFailed'.tr());
      }
    } finally {
      if (mounted) setState(() => _isProcessing = false);
    }
  }

  void _captureMistake(ContentBankItem prompt) {
    if (_mistakePrompts.any((m) => m.id == prompt.id)) return;
    setState(() => _mistakePrompts.add(prompt));
  }

  Future<void> _playExample() async {
    final textToSpeak = _phraseController.text.trim();
    if (textToSpeak.isEmpty) {
      _showError('voice.enterPhraseFirst'.tr());
      return;
    }

    if (_isPlayingExample) {
      _stopAllAudio();
      return;
    }

    _stopAllAudio();
    setState(() => _isPreparingExample = true);

    final provider = context.read<VoiceProvider>();
    final result = await provider.synthesizeAndPlay(text: textToSpeak);
    if (!mounted) return;

    if (result != null && result.audioData.isNotEmpty) {
      try {
        await _playBytes(result.audioData, speed: _playbackSpeed);
        if (!mounted) return;
        setState(() {
          _isPlayingExample = true;
          _isPreparingExample = false;
        });
        return;
      } catch (e) {
        if (!mounted) return;
        provider.resetState();
        setState(() => _isPreparingExample = false);
        _showError('voice.failedToPlayAudio'.tr(namedArgs: {'error': '$e'}));
        return;
      }
    }

    if (kIsWeb && WebTtsHelper.isSupported) {
      provider.resetState();
      if (mounted) {
        setState(() {
          _isPlayingExample = true;
          _isPreparingExample = false;
        });
      }
      final langCode = (widget.language == 'vi') ? 'vi-VN' : 'en-US';
      final ok = await WebTtsHelper.speak(
        textToSpeak,
        lang: langCode,
        rate: _playbackSpeed,
      );
      if (!mounted) return;
      setState(() => _isPlayingExample = false);
      provider.onPlaybackComplete();
      if (!ok) {
        _showError('Không thể phát âm thanh mẫu trên trình duyệt.');
      }
      return;
    }

    final errMsg = provider.errorMessage;
    provider.resetState();
    setState(() => _isPreparingExample = false);
    if (errMsg != null && errMsg.isNotEmpty) {
      _showError(errMsg);
    }
  }

  Future<void> _playOwnRecording() async {
    final audioData = _lastRecordingAudioData;
    if (audioData == null || audioData.isEmpty) return;

    if (_isPlayingOwnRecording) {
      _stopAllAudio();
      return;
    }

    _stopAllAudio();
    try {
      await _playBytes(audioData, speed: 1.0);
      if (!mounted) return;
      setState(() => _isPlayingOwnRecording = true);
    } catch (e) {
      _showError('Không thể phát lại bản ghi âm của bạn: $e');
    }
  }

  Future<void> _playBytes(Uint8List bytes, {required double speed}) async {
    if (kIsWeb) {
      final isWav =
          bytes.length >= 4 &&
          bytes[0] == 0x52 &&
          bytes[1] == 0x49 &&
          bytes[2] == 0x46 &&
          bytes[3] == 0x46;
      final audioUri = Uri.dataFromBytes(
        bytes,
        mimeType: isWav ? 'audio/wav' : 'audio/mpeg',
      ).toString();
      await _player.setUrl(audioUri);
    } else {
      final directory = await getTemporaryDirectory();
      final file = File(
        '${directory.path}/studio_playback_${DateTime.now().millisecondsSinceEpoch}.wav',
      );
      await file.writeAsBytes(bytes);
      await _player.setFilePath(file.path);
    }
    await _player.setSpeed(speed);
    await _player.play();
  }

  void _stopAllAudio() {
    try {
      _player.stop();
    } catch (_) {}
    WebTtsHelper.stop();
    if (mounted) {
      setState(() {
        _isPlayingExample = false;
        _isPlayingOwnRecording = false;
      });
    }
    _safeVoiceProvider()?.onPlaybackComplete();
  }

  Future<void> _retryAssessment() async {
    final audioData = _lastRecordingAudioData;
    if (audioData == null || audioData.isEmpty) {
      if (_webTranscript.trim().isNotEmpty) {
        await _evaluateTranscript(_webTranscript);
      } else {
        _showError('voice.noRecordedAudioReturned'.tr());
      }
      return;
    }

    context.read<VoiceProvider>().resetState();
    await _assessPronunciation(audioData, _lastRecordingFilename);
  }

  void _showError(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), backgroundColor: AppColors.errorBright),
    );
  }

  Future<Uint8List?> _readRecordedAudio(String path) async {
    if (kIsWeb) {
      final uri = Uri.tryParse(path);
      if (uri == null) return null;
      final response = await http.get(uri);
      if (response.statusCode == 200) {
        return response.bodyBytes;
      }
      return null;
    }

    final file = File(path);
    if (!await file.exists()) return null;
    return file.readAsBytes();
  }

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    return Scaffold(
      backgroundColor: u.isChristmasWinter ? Colors.transparent : null,
      appBar: AppBar(
        title: const Text('Speaking Studio (12 Chế độ)'),
        actions: [
          if (_mistakePrompts.isNotEmpty)
            TextButton.icon(
              onPressed: _isBusy || _isRecording ? null : _toggleReviewMistakes,
              icon: Icon(
                _reviewMistakesMode
                    ? Icons.close_rounded
                    : Icons.history_edu_rounded,
                size: 18,
              ),
              label: Text(
                _reviewMistakesMode
                    ? 'Quay lại luyện tập'
                    : 'Ôn lỗi (${_mistakePrompts.length})',
              ),
            ),
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            onPressed: _isBusy || _isRecording
                ? null
                : () => _loadAdaptivePrompts(excludeCurrent: true),
            tooltip: 'Đổi chủ đề / bộ câu mới',
          ),
        ],
      ),
      body: Consumer<VoiceProvider>(
        builder: (context, voiceProvider, _) {
          return Align(
            alignment: Alignment.topCenter,
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 960),
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildStudioHeaderCard(context, voiceProvider),
                    const SizedBox(height: 14),
                    _buildModeSelector(context),
                    const SizedBox(height: 12),
                    _buildCefrAndTopicFilters(context),
                    if (_poolNotice != null && _poolNotice!.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      _buildNoticeBanner(context, _poolNotice!),
                    ],
                    const SizedBox(height: 14),
                    _buildPromptCard(context, voiceProvider),
                    const SizedBox(height: 14),
                    _buildListenAndPlaybackBar(context),
                    const SizedBox(height: 16),
                    _buildRecordingSection(context, voiceProvider),
                    if (voiceProvider.hasError &&
                        voiceProvider.errorMessage != null) ...[
                      const SizedBox(height: 14),
                      _buildErrorCard(context, voiceProvider),
                    ],
                    if (voiceProvider.lastPronunciationScore != null) ...[
                      const SizedBox(height: 18),
                      PronunciationScoreCard(
                        score: voiceProvider.lastPronunciationScore!,
                        onTryAgain: () {
                          setState(() => _lastRecordingAudioData = null);
                          voiceProvider.clearResults();
                        },
                        onListenExample: _playExample,
                        onNextPrompt: _nextPrompt,
                      ),
                    ],
                    const SizedBox(height: 28),
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildStudioHeaderCard(
    BuildContext context,
    VoiceProvider voiceProvider,
  ) {
    final u = context.universe;
    final modeInfo = _currentModeInfo;
    final guideExpression = _isRecording
        ? OtterExpression.listening
        : (_isProcessing ? OtterExpression.thinking : OtterExpression.happy);

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: u.isChristmasWinter
              ? [
                  u.midnightBlue.withValues(alpha: 0.12),
                  u.pineGreen.withValues(alpha: 0.10),
                ]
              : [
                  AppColors.primary.withValues(alpha: 0.12),
                  AppColors.accentMint.withValues(alpha: 0.08),
                ],
        ),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: u.isChristmasWinter
              ? u.frostBorder
              : AppColors.primary.withValues(alpha: 0.15),
        ),
      ),
      child: Row(
        children: [
          OtterMascotWidget(
            expression: guideExpression,
            santaCostume: u.isChristmasWinter,
            size: 46,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${modeInfo.labelEn} · ${modeInfo.labelVi}',
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  modeInfo.descriptionVi,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildModeSelector(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '12 Chế độ luyện nói',
          style: Theme.of(context).textTheme.titleSmall?.copyWith(
            fontWeight: FontWeight.w700,
          ),
        ),
        const SizedBox(height: 8),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: kSpeakingStudioModes.map((mode) {
              final selected = mode.id == _selectedMode;
              return Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ChoiceChip(
                  label: Text(mode.labelEn),
                  selected: selected,
                  onSelected: _isBusy || _isRecording
                      ? null
                      : (_) {
                          setState(() => _selectedMode = mode.id);
                          unawaited(_loadAdaptivePrompts());
                        },
                ),
              );
            }).toList(),
          ),
        ),
      ],
    );
  }

  Widget _buildCefrAndTopicFilters(BuildContext context) {
    final cefrChoices = ['All', ...kCefrLevels];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: [
              const Text(
                'CEFR: ',
                style: TextStyle(fontWeight: FontWeight.w700, fontSize: 12),
              ),
              ...cefrChoices.map((lvl) {
                final selected = _selectedCefr == lvl;
                return Padding(
                  padding: const EdgeInsets.only(right: 6),
                  child: ChoiceChip(
                    label: Text(lvl),
                    selected: selected,
                    visualDensity: VisualDensity.compact,
                    onSelected: _isBusy || _isRecording
                        ? null
                        : (_) {
                            setState(() => _selectedCefr = lvl);
                            unawaited(_loadAdaptivePrompts());
                          },
                  ),
                );
              }),
            ],
          ),
        ),
        const SizedBox(height: 6),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: [
              const Text(
                'Chủ đề: ',
                style: TextStyle(fontWeight: FontWeight.w700, fontSize: 12),
              ),
              ...kContentTopics.map((topic) {
                final selected = _selectedTopic == topic;
                return Padding(
                  padding: const EdgeInsets.only(right: 6),
                  child: FilterChip(
                    label: Text(topic),
                    selected: selected,
                    visualDensity: VisualDensity.compact,
                    onSelected: _isBusy || _isRecording
                        ? null
                        : (_) {
                            setState(() => _selectedTopic = topic);
                            unawaited(_loadAdaptivePrompts());
                          },
                  ),
                );
              }),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildNoticeBanner(BuildContext context, String notice) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          const Icon(Icons.auto_awesome_rounded, size: 16, color: AppColors.primary),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              notice,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPromptCard(
    BuildContext context,
    VoiceProvider voiceProvider,
  ) {
    final prompt = _currentPrompt;
    final queue = _activeQueue;

    if (_isLoadingSession && queue.isEmpty && _phraseController.text.isEmpty) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: CircularProgressIndicator(),
        ),
      );
    }

    return Material(
      color: Theme.of(context).cardColor,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: AppColors.grey300.withValues(alpha: 0.7)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
          Row(
            children: [
              if (prompt != null) ...[
                CefrBadge(level: prompt.cefrLevel, size: CefrBadgeSize.small),
                const SizedBox(width: 8),
                Chip(
                  label: Text(prompt.topic),
                  visualDensity: VisualDensity.compact,
                ),
              ],
              const Spacer(),
              if (queue.isNotEmpty)
                Text(
                  '${_currentIndex + 1} / ${queue.length}',
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                  ),
                ),
              IconButton(
                tooltip: 'Tự nhập câu khác',
                icon: Icon(
                  _showCustomPromptField
                      ? Icons.edit_off_outlined
                      : Icons.edit_outlined,
                  size: 18,
                ),
                onPressed: _isRecording || _isBusy
                    ? null
                    : () => setState(
                        () => _showCustomPromptField = !_showCustomPromptField,
                      ),
              ),
            ],
          ),
          if (prompt != null && prompt.title.isNotEmpty) ...[
            const SizedBox(height: 6),
            Text(
              prompt.title,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w800,
              ),
            ),
          ],
          const SizedBox(height: 10),
          if (_showCustomPromptField || prompt == null)
            TextField(
              controller: _phraseController,
              enabled: !_isRecording && !_isBusy,
              maxLines: 3,
              decoration: InputDecoration(
                labelText: 'voice.phraseToPractice'.tr(),
                hintText: 'voice.enterPhraseHint'.tr(),
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(14),
                ),
              ),
              onChanged: (_) {
                _lastRecordingAudioData = null;
                voiceProvider.clearResults();
              },
            )
          else
            Text(
              _phraseController.text,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                height: 1.4,
                fontWeight: FontWeight.w700,
              ),
            ),
          if (prompt?.ipa != null && prompt!.ipa!.isNotEmpty) ...[
            const SizedBox(height: 8),
            Text(
              prompt.ipa!,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: AppColors.primary,
                fontStyle: FontStyle.italic,
              ),
            ),
          ],
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              TextButton.icon(
                onPressed: () =>
                    setState(() => _showVietnamese = !_showVietnamese),
                icon: Icon(
                  _showVietnamese
                      ? Icons.visibility_off_outlined
                      : Icons.translate_rounded,
                  size: 16,
                ),
                label: Text(
                  _showVietnamese ? 'Ẩn nghĩa tiếng Việt' : 'Hiện nghĩa tiếng Việt',
                ),
              ),
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  IconButton(
                    tooltip: 'Câu trước',
                    icon: const Icon(Icons.chevron_left_rounded),
                    onPressed: (_currentIndex > 0 && !_isBusy && !_isRecording)
                        ? _previousPrompt
                        : null,
                  ),
                  IconButton(
                    tooltip: 'Câu tiếp theo',
                    icon: const Icon(Icons.chevron_right_rounded),
                    onPressed: !_isBusy && !_isRecording ? _nextPrompt : null,
                  ),
                  OutlinedButton.icon(
                    onPressed: _isBusy || _isRecording
                        ? null
                        : () => _loadAdaptivePrompts(excludeCurrent: true),
                    icon: const Icon(Icons.shuffle_rounded, size: 16),
                    label: const Text('New Topic'),
                  ),
                ],
              ),
            ],
          ),
          if (_showVietnamese &&
              prompt?.promptVi != null &&
              prompt!.promptVi!.isNotEmpty) ...[
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.05),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                prompt.promptVi!,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  fontStyle: FontStyle.italic,
                ),
              ),
            ),
          ],
          if (prompt != null &&
              (prompt.alternativeExpressions.isNotEmpty ||
                  prompt.sampleResponse.isNotEmpty)) ...[
            const SizedBox(height: 6),
            ExpansionTile(
              tilePadding: EdgeInsets.zero,
              title: const Text(
                'Mẫu câu & cách diễn đạt thay thế',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
              ),
              children: [
                if (prompt.sampleResponse.isNotEmpty &&
                    prompt.sampleResponse != prompt.promptEn)
                  ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.chat_bubble_outline, size: 18),
                    title: Text(prompt.sampleResponse),
                  ),
                ...prompt.alternativeExpressions.map(
                  (alt) => ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.swap_horiz_rounded, size: 18),
                    title: Text(alt),
                  ),
                ),
              ],
            ),
          ],
        ],
        ),
      ),
    );
  }

  Widget _buildListenAndPlaybackBar(BuildContext context) {
    final hasOwnAudio =
        _lastRecordingAudioData != null && _lastRecordingAudioData!.isNotEmpty;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Wrap(
          spacing: 10,
          runSpacing: 10,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            ElevatedButton.icon(
              onPressed: _isRecording || _isProcessing || _isPreparingExample
                  ? null
                  : (_isPlayingExample ? _stopAllAudio : _playExample),
              icon: _isPreparingExample
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : Icon(_isPlayingExample ? Icons.stop : Icons.volume_up),
              label: Text(
                _isPlayingExample
                    ? 'voice.stop'.tr()
                    : 'voice.listenToExample'.tr(),
              ),
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
              ),
            ),
            // Playback speed selector: 0.75x / 1.0x / 1.25x
            Row(
              mainAxisSize: MainAxisSize.min,
              children: _speedOptions.map((spd) {
                final selected = _playbackSpeed == spd;
                return Padding(
                  padding: const EdgeInsets.only(right: 6),
                  child: ChoiceChip(
                    label: Text('${spd}x'),
                    selected: selected,
                    visualDensity: VisualDensity.compact,
                    onSelected: (_) => setState(() => _playbackSpeed = spd),
                  ),
                );
              }).toList(),
            ),
            if (hasOwnAudio)
              OutlinedButton.icon(
                onPressed: _isRecording || _isProcessing
                    ? null
                    : _playOwnRecording,
                icon: Icon(
                  _isPlayingOwnRecording
                      ? Icons.stop_circle_outlined
                      : Icons.play_circle_outline_rounded,
                ),
                label: Text(
                  _isPlayingOwnRecording
                      ? 'Dừng phát lại'
                      : 'Nghe lại giọng bạn',
                ),
              ),
          ],
        ),
      ],
    );
  }

  Widget _buildRecordingSection(
    BuildContext context,
    VoiceProvider voiceProvider,
  ) {
    final status = _isProcessing
        ? 'voice.analyzingPronunciation'.tr()
        : (_isRecording
              ? 'voice.recording'.tr()
              : (voiceProvider.lastPronunciationScore != null
                    ? 'voice.goodJob'.tr()
                    : 'voice.tapToRecord'.tr()));

    return Material(
      color: Theme.of(context).cardColor,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(24),
        side: BorderSide(color: AppColors.grey300.withValues(alpha: 0.8)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  'voice.yourTurn'.tr(),
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color:
                      (_isRecording ? AppColors.errorBright : AppColors.primary)
                          .withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Text(
                  status,
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: _isRecording
                        ? AppColors.errorBright
                        : AppColors.primary,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 18),
          if (!_hasRecorderPermission) ...[
            _buildMicrophonePermissionRecoveryCard(context),
          ] else if (_isProcessing)
            _buildProcessingState(context)
          else
            RecordButton(
              isRecording: _isRecording,
              isProcessing: false,
              recordingDuration: _recordingDuration,
              maxDuration: _maxRecordingDuration,
              onPressed: _isRecording ? _stopRecording : _startRecording,
            ),
          const SizedBox(height: 14),
          ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: const Text(
              'Hoặc nhập bản chép tay để đánh giá nội dung',
              style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
            ),
            children: [
              TextField(
                controller: _manualTranscriptController,
                enabled: !_isBusy && !_isRecording,
                maxLines: 2,
                decoration: InputDecoration(
                  hintText: 'Nhập câu bạn vừa nói bằng tiếng Anh...',
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Align(
                alignment: Alignment.centerRight,
                child: FilledButton.icon(
                  onPressed: _isBusy || _isRecording
                      ? null
                      : () => _evaluateTranscript(
                          _manualTranscriptController.text,
                        ),
                  icon: const Icon(Icons.fact_check_outlined, size: 18),
                  label: const Text('Đánh giá nội dung'),
                ),
              ),
            ],
          ),
        ],
        ),
      ),
    );
  }

  Widget _buildMicrophonePermissionRecoveryCard(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.orange.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.orange.withValues(alpha: 0.4)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.mic_off_rounded, color: AppColors.deepOrange),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Chưa có quyền sử dụng Micro trên Chrome / thiết bị',
                  style: Theme.of(context).textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: AppColors.deepOrange,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          const Text(
            'Cách mở khóa trên Chrome:\n'
            '1. Nhấn biểu tượng ổ khóa (hoặc Cài đặt trang) ở bên trái thanh địa chỉ.\n'
            '2. Bật Microphone → Cho phép (Allow).\n'
            '3. Nhấn "Cấp quyền micro" bên dưới để kiểm tra lại.',
            style: TextStyle(fontSize: 13, height: 1.4),
          ),
          const SizedBox(height: 12),
          ElevatedButton.icon(
            onPressed: _checkPermission,
            icon: const Icon(Icons.mic_rounded),
            label: Text('voice.grantMicrophonePermission'.tr()),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.orange,
              foregroundColor: Colors.white,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildProcessingState(BuildContext context) {
    return Column(
      children: [
        const LottieAnimationWidget.pulse(width: 88, height: 88),
        const SizedBox(height: 6),
        Text(
          'voice.analyzingPronunciation'.tr(),
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
            color: AppColors.textGrey,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }

  Widget _buildErrorCard(BuildContext context, VoiceProvider voiceProvider) {
    final canRetry =
        (_lastRecordingAudioData != null || _webTranscript.trim().isNotEmpty) &&
        !_isBusy &&
        !_isRecording;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.errorBg,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: AppColors.errorBright.withValues(alpha: 0.45),
        ),
      ),
      child: Row(
        children: [
          Icon(Icons.error_outline, color: AppColors.errorBright),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              voiceProvider.errorMessage!,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: AppColors.errorDark,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          if (canRetry)
            TextButton(
              onPressed: _retryAssessment,
              child: Text('voice.tryAgain'.tr()),
            ),
          IconButton(
            onPressed: voiceProvider.resetState,
            icon: const Icon(Icons.close),
            color: AppColors.errorDark,
          ),
        ],
      ),
    );
  }
}
