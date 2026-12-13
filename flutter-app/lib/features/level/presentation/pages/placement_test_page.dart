import 'dart:async';
import 'dart:io';

import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:lexilingo_app/core/di/service_locator.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/cefr_badge.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/features/level/presentation/providers/placement_test_provider.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/voice/data/datasources/voice_remote_datasource.dart';
import 'package:lexilingo_app/features/voice/data/datasources/web_speech_recognition.dart'
    if (dart.library.io) 'package:lexilingo_app/features/voice/data/datasources/web_speech_recognition_stub.dart';
import 'package:lexilingo_app/features/voice/presentation/widgets/speak_button.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';
import 'package:record/record.dart';

class PlacementTestPage extends StatefulWidget {
  const PlacementTestPage({super.key});

  @override
  State<PlacementTestPage> createState() => _PlacementTestPageState();
}

class _PlacementTestPageState extends State<PlacementTestPage> {
  static const Duration _maxSpeakingRecordDuration = Duration(seconds: 45);

  final TextEditingController _textController = TextEditingController();
  Timer? _timer;
  Timer? _recordingTimer;
  int _currentIndex = 0;
  int _elapsedSeconds = 0;
  bool _showListeningTranscript = false;
  String? _syncedControllerTaskId;

  // Speaking voice capture / dictation state (lazy AudioRecorder for VM test safety)
  AudioRecorder? _recorder;
  WebSpeechRecognition? _webSpeech;
  StreamSubscription<WebSpeechResult>? _webSpeechSub;
  bool _isRecording = false;
  bool _isTranscribing = false;
  bool _usingAudioRecorder = false;
  bool _preferRecorderFallback = false;
  Duration _recordingDuration = Duration.zero;
  String? _activeRecordingTaskId;
  String _baseTextBeforeRecording = '';
  final StringBuffer _committedWebTranscript = StringBuffer();
  String _interimWebTranscript = '';
  String? _recordingStatusMessage;

  AudioRecorder _ensureRecorder() => _recorder ??= AudioRecorder();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadTest(forceNew: false);
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _recordingTimer?.cancel();
    _webSpeechSub?.cancel();
    _webSpeech?.dispose();
    try {
      _recorder?.dispose();
    } catch (_) {}
    _textController.dispose();
    super.dispose();
  }

  Future<void> _loadTest({bool forceNew = false}) async {
    final provider = context.read<PlacementTestProvider>();
    if (forceNew) {
      await _cancelActiveRecording();
      _timer?.cancel();
      _currentIndex = 0;
      _elapsedSeconds = 0;
      _syncedControllerTaskId = null;
      _textController.clear();
      provider.reset();
    }

    await provider.loadTest(forceNew: forceNew);
    if (!mounted) return;

    if (provider.questions.isNotEmpty) {
      _syncControllerForCurrentQuestion(provider);
      _startTimer();
    }
  }

  void _startTimer() {
    _timer?.cancel();
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (!mounted) return;
      setState(() => _elapsedSeconds += 1);
    });
  }

  String _formatElapsedTime() {
    final minutes = (_elapsedSeconds ~/ 60).toString().padLeft(2, '0');
    final seconds = (_elapsedSeconds % 60).toString().padLeft(2, '0');
    return '$minutes:$seconds';
  }

  String _formatRecordingTime() {
    final minutes = (_recordingDuration.inSeconds ~/ 60).toString().padLeft(
      2,
      '0',
    );
    final seconds = (_recordingDuration.inSeconds % 60).toString().padLeft(
      2,
      '0',
    );
    return '$minutes:$seconds';
  }

  void _syncControllerForCurrentQuestion(PlacementTestProvider provider) {
    if (_currentIndex >= provider.questions.length) return;
    final task = provider.questions[_currentIndex];
    final taskId = '${task['id'] ?? _currentIndex + 1}';
    if (_syncedControllerTaskId == taskId) return;
    _syncedControllerTaskId = taskId;
    final savedText =
        provider.draftAnswers[taskId]?['text_response']?.toString() ?? '';
    _textController.value = TextEditingValue(
      text: savedText,
      selection: TextSelection.collapsed(offset: savedText.length),
    );
  }

  Future<void> _goToQuestion(int index, PlacementTestProvider provider) async {
    final total = provider.questions.length;
    if (index < 0 || index >= total) return;
    await _cancelActiveRecording();
    if (!mounted) return;
    setState(() {
      _currentIndex = index;
      _showListeningTranscript = false;
      _syncedControllerTaskId = null;
      _recordingStatusMessage = null;
      _syncControllerForCurrentQuestion(provider);
    });
  }

  Future<void> _cancelActiveRecording() async {
    _recordingTimer?.cancel();
    _recordingTimer = null;
    await _webSpeechSub?.cancel();
    _webSpeechSub = null;
    _webSpeech?.abort();
    if (_usingAudioRecorder && _recorder != null) {
      try {
        await _recorder!.stop();
      } catch (_) {}
    }
    if (mounted) {
      setState(() {
        _isRecording = false;
        _isTranscribing = false;
        _usingAudioRecorder = false;
        _recordingDuration = Duration.zero;
        _activeRecordingTaskId = null;
      });
    } else {
      _isRecording = false;
      _isTranscribing = false;
      _usingAudioRecorder = false;
      _activeRecordingTaskId = null;
    }
  }

  String _mergeTranscriptText(String baseText, String transcript) {
    final base = baseText.trim();
    final spoken = transcript.trim();
    if (base.isEmpty) return spoken;
    if (spoken.isEmpty) return base;
    return '$base $spoken';
  }

  void _applySpokenTranscript(
    String taskId,
    String transcript,
    PlacementTestProvider provider,
  ) {
    final merged = _mergeTranscriptText(_baseTextBeforeRecording, transcript);
    _textController.value = TextEditingValue(
      text: merged,
      selection: TextSelection.collapsed(offset: merged.length),
    );
    provider.saveAnswer(taskId: taskId, textResponse: merged);
  }

  Future<void> _toggleSpeakingRecording(
    String taskId,
    PlacementTestProvider provider,
  ) async {
    if (_isTranscribing) return;
    if (_isRecording) {
      await _stopSpeakingRecording(provider);
      return;
    }
    await _startSpeakingRecording(taskId, provider);
  }

  Future<void> _startSpeakingRecording(
    String taskId,
    PlacementTestProvider provider,
  ) async {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    _recordingTimer?.cancel();
    await _webSpeechSub?.cancel();
    _webSpeechSub = null;

    _activeRecordingTaskId = taskId;
    _baseTextBeforeRecording = _textController.text.trim();
    _committedWebTranscript.clear();
    _interimWebTranscript = '';

    final useWebSpeech =
        kIsWeb && WebSpeechRecognition.isSupported && !_preferRecorderFallback;

    if (useWebSpeech) {
      _webSpeech ??= WebSpeechRecognition();
      _usingAudioRecorder = false;
      setState(() {
        _isRecording = true;
        _recordingDuration = Duration.zero;
        _recordingStatusMessage = isVi
            ? 'Đang nghe tiếng Anh... Hãy nói rõ ràng vào micro.'
            : 'Listening in English... Speak clearly into your microphone.';
      });

      _webSpeechSub = _webSpeech!
          .startListening(language: 'en-US', continuous: true)
          .listen(
            (result) {
              if (!mounted) return;
              final piece = result.transcript.trim();
              if (piece.isNotEmpty) {
                if (result.isFinal) {
                  if (_committedWebTranscript.isNotEmpty) {
                    _committedWebTranscript.write(' ');
                  }
                  _committedWebTranscript.write(piece);
                  _interimWebTranscript = '';
                } else {
                  _interimWebTranscript = piece;
                }
                final live = [
                  if (_committedWebTranscript.isNotEmpty)
                    _committedWebTranscript.toString(),
                  if (_interimWebTranscript.isNotEmpty) _interimWebTranscript,
                ].join(' ');
                _applySpokenTranscript(taskId, live, provider);
              }
            },
            onError: (Object err) {
              if (!mounted) return;
              _recordingTimer?.cancel();
              final msg = err.toString();
              final isNetworkErr = msg.toLowerCase().contains('network');
              if (isNetworkErr) {
                _preferRecorderFallback = true;
              }
              setState(() {
                _isRecording = false;
                _recordingStatusMessage = isNetworkErr
                    ? (isVi
                          ? 'Nhận diện trực tiếp trên trình duyệt không khả dụng; hãy bấm "Ghi âm trả lời" lại để thu âm qua máy chủ AI hoặc nhập văn bản.'
                          : 'Browser speech service unavailable; tap Record again to capture audio for AI transcription or type your answer.')
                    : msg;
              });
            },
          );
      _startRecordingTimer(provider);
      return;
    }

    try {
      final recorder = _ensureRecorder();
      final hasPermission = await recorder.hasPermission();
      if (!mounted) return;
      if (!hasPermission) {
        setState(() {
          _recordingStatusMessage = isVi
              ? 'Chưa có quyền Micro. Hãy cấp quyền Micro trong trình duyệt hoặc nhập câu trả lời bằng bàn phím.'
              : 'Microphone permission denied. Allow microphone access or type your answer below.';
        });
        return;
      }

      String? recordingPath;
      if (!kIsWeb) {
        final dir = await getTemporaryDirectory();
        recordingPath =
            '${dir.path}/placement_speaking_${DateTime.now().millisecondsSinceEpoch}.wav';
      }

      await recorder.start(
        const RecordConfig(encoder: AudioEncoder.wav),
        path: kIsWeb
            ? 'placement_speaking_${DateTime.now().millisecondsSinceEpoch}.wav'
            : recordingPath!,
      );
      if (!mounted) return;

      _usingAudioRecorder = true;
      setState(() {
        _isRecording = true;
        _recordingDuration = Duration.zero;
        _recordingStatusMessage = isVi
            ? 'Đang thu âm... Bấm "Dừng ghi âm" khi nói xong.'
            : 'Recording audio... Tap Stop when finished.';
      });
      _startRecordingTimer(provider);
    } catch (e) {
      if (!mounted) return;
      final lower = e.toString().toLowerCase();
      setState(() {
        _isRecording = false;
        _usingAudioRecorder = false;
        _recordingStatusMessage =
            (lower.contains('notallowed') ||
                lower.contains('permission') ||
                lower.contains('denied'))
            ? (isVi
                  ? 'Quyền micro bị chặn trên trình duyệt. Hãy bật Micro cạnh thanh địa chỉ hoặc nhập câu trả lời.'
                  : 'Microphone access blocked. Enable microphone permission or type your answer.')
            : (isVi
                  ? 'Không thể mở micro trên thiết bị này ($e). Bạn có thể nhập câu trả lời trực tiếp.'
                  : 'Could not start microphone ($e). You can type your response directly.');
      });
    }
  }

  void _startRecordingTimer(PlacementTestProvider provider) {
    _recordingTimer?.cancel();
    _recordingTimer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (!mounted) {
        timer.cancel();
        return;
      }
      final next = _recordingDuration + const Duration(seconds: 1);
      setState(() => _recordingDuration = next);
      if (next >= _maxSpeakingRecordDuration) {
        timer.cancel();
        unawaited(_stopSpeakingRecording(provider));
      }
    });
  }

  Future<void> _stopSpeakingRecording(PlacementTestProvider provider) async {
    if (!_isRecording) return;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final taskId = _activeRecordingTaskId;
    _recordingTimer?.cancel();
    _recordingTimer = null;

    if (!_usingAudioRecorder) {
      _webSpeech?.stopListening();
      await Future<void>.delayed(const Duration(milliseconds: 180));
      await _webSpeechSub?.cancel();
      _webSpeechSub = null;
      if (!mounted) return;
      setState(() {
        _isRecording = false;
        _recordingStatusMessage = _textController.text.trim().isNotEmpty
            ? (isVi
                  ? 'Đã chèn nội dung nói vào ô trả lời. Bạn có thể chỉnh sửa lại nếu cần.'
                  : 'Speech captured into your answer box. You can edit it if needed.')
            : (isVi
                  ? 'Chưa nghe rõ giọng nói. Hãy thử ghi âm lại hoặc nhập câu trả lời.'
                  : 'No clear speech captured. Try recording again or type your answer.');
      });
      return;
    }

    setState(() {
      _isRecording = false;
      _isTranscribing = true;
      _recordingStatusMessage = isVi
          ? 'Đang chuyển giọng nói thành văn bản...'
          : 'Transcribing your recorded speech...';
    });

    try {
      final path = await _recorder?.stop();
      _usingAudioRecorder = false;
      if (!mounted) return;

      if (path == null) {
        setState(() {
          _isTranscribing = false;
          _recordingStatusMessage = isVi
              ? 'Không thu được dữ liệu âm thanh.'
              : 'No recorded audio was returned.';
        });
        return;
      }

      final bytes = await _readRecordedAudio(path);
      if (!mounted) return;
      if (bytes == null || bytes.isEmpty) {
        setState(() {
          _isTranscribing = false;
          _recordingStatusMessage = isVi
              ? 'Không đọc được tệp ghi âm.'
              : 'Recorded audio could not be read.';
        });
        return;
      }

      if (!sl.isRegistered<VoiceRemoteDataSource>()) {
        setState(() {
          _isTranscribing = false;
          _recordingStatusMessage = isVi
              ? 'Dịch vụ nhận diện giọng nói chưa sẵn sàng; hãy nhập câu trả lời vào ô bên dưới.'
              : 'Speech transcription service unavailable; please type your answer below.';
        });
        return;
      }

      final sttResult = await sl<VoiceRemoteDataSource>().transcribeAudio(
        audioData: bytes,
        filename: 'placement_speaking.wav',
        language: 'en',
      );
      if (!mounted) return;
      final transcript = (sttResult['text'] ?? sttResult['transcript'] ?? '')
          .toString()
          .trim();

      if (transcript.isNotEmpty && taskId != null) {
        _applySpokenTranscript(taskId, transcript, provider);
        setState(() {
          _isTranscribing = false;
          _recordingStatusMessage = isVi
              ? 'Đã chuyển giọng nói thành văn bản. Bạn có thể kiểm tra và chỉnh sửa trước khi nộp.'
              : 'Transcription added. Review or edit your answer before submitting.';
        });
      } else {
        setState(() {
          _isTranscribing = false;
          _recordingStatusMessage = isVi
              ? 'Không nhận diện được lời nói từ bản ghi. Vui lòng thử lại hoặc nhập trực tiếp.'
              : 'No speech detected in recording. Please try again or type directly.';
        });
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _isTranscribing = false;
        _usingAudioRecorder = false;
        _recordingStatusMessage = isVi
            ? 'Không thể chuyển giọng nói ($e). Bạn vẫn có thể nhập câu trả lời bằng bàn phím.'
            : 'Transcription failed ($e). You can still type your response.';
      });
    }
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

  void _clearSpeakingText(String taskId, PlacementTestProvider provider) {
    _textController.clear();
    _baseTextBeforeRecording = '';
    _committedWebTranscript.clear();
    _interimWebTranscript = '';
    provider.saveAnswer(taskId: taskId, textResponse: '');
    setState(() {
      _recordingStatusMessage = null;
    });
  }

  Future<void> _submit() async {
    final provider = context.read<PlacementTestProvider>();
    if (_isRecording) {
      await _stopSpeakingRecording(provider);
      if (!mounted) return;
    }
    final total = provider.questions.length;
    if (provider.answeredCount < total) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('assessment.answerAllQuestions'.tr())),
      );
      return;
    }

    final submitted = await provider.submitSixSkillTest(_elapsedSeconds);
    if (!mounted) return;

    if (submitted) {
      _timer?.cancel();
      try {
        await context.read<ProficiencyProvider>().loadProfile();
      } catch (_) {}
    } else if (provider.errorMessage != null) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(provider.errorMessage!)));
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final accent = u.isChristmasWinter ? u.teal : AppColorRoles.primary(isDark);

    return Scaffold(
      backgroundColor: u.isChristmasWinter
          ? Colors.transparent
          : (isDark ? AppColors.backgroundDark : AppColors.backgroundLight),
      appBar: AppBar(
        title: Text('assessment.placementTest'.tr()),
        actions: [
          Padding(
            padding: const EdgeInsetsDirectional.only(end: 16),
            child: Center(
              child: _MetaChip(
                icon: Icons.timer_rounded,
                label: _formatElapsedTime(),
                color: accent,
              ),
            ),
          ),
        ],
      ),
      body: SafeArea(
        child: Consumer<PlacementTestProvider>(
          builder: (context, provider, _) {
            if (provider.isLoading && provider.questions.isEmpty) {
              return const Center(child: CircularProgressIndicator());
            }

            if (provider.errorMessage != null && provider.questions.isEmpty) {
              return _ErrorState(
                message: provider.errorMessage!,
                onRetry: () => _loadTest(forceNew: false),
              );
            }

            if (provider.result != null) {
              return _ResultState(
                result: provider.result!,
                onRetake: () => _loadTest(forceNew: true),
              );
            }

            if (provider.questions.isEmpty) {
              return _EmptyState(onRetry: () => _loadTest(forceNew: true));
            }

            _syncControllerForCurrentQuestion(provider);

            return _QuestionState(
              questions: provider.questions,
              currentIndex: _currentIndex,
              draftAnswers: provider.draftAnswers,
              answeredCount: provider.answeredCount,
              isSubmitting: provider.isSubmitting,
              elapsedLabel: _formatElapsedTime(),
              disclaimer: provider.disclaimer,
              textController: _textController,
              showListeningTranscript: _showListeningTranscript,
              isRecording: _isRecording,
              isTranscribing: _isTranscribing,
              recordingElapsedLabel: _formatRecordingTime(),
              recordingStatusMessage: _recordingStatusMessage,
              onToggleRecording: (taskId) =>
                  _toggleSpeakingRecording(taskId, provider),
              onClearSpeakingText: (taskId) =>
                  _clearSpeakingText(taskId, provider),
              onToggleTranscript: () => setState(
                () => _showListeningTranscript = !_showListeningTranscript,
              ),
              onSelectOption: (taskId, optIndex) => provider.saveAnswer(
                taskId: taskId,
                selectedOption: optIndex,
              ),
              onTextChanged: (taskId, value) => provider.saveAnswer(
                taskId: taskId,
                textResponse: value,
              ),
              onPrevious: () => _goToQuestion(_currentIndex - 1, provider),
              onNext: () => _goToQuestion(_currentIndex + 1, provider),
              onSubmit: _submit,
            );
          },
        ),
      ),
    );
  }
}

class _QuestionState extends StatelessWidget {
  const _QuestionState({
    required this.questions,
    required this.currentIndex,
    required this.draftAnswers,
    required this.answeredCount,
    required this.isSubmitting,
    required this.elapsedLabel,
    required this.disclaimer,
    required this.textController,
    required this.showListeningTranscript,
    required this.isRecording,
    required this.isTranscribing,
    required this.recordingElapsedLabel,
    required this.recordingStatusMessage,
    required this.onToggleRecording,
    required this.onClearSpeakingText,
    required this.onToggleTranscript,
    required this.onSelectOption,
    required this.onTextChanged,
    required this.onPrevious,
    required this.onNext,
    required this.onSubmit,
  });

  final List<Map<String, dynamic>> questions;
  final int currentIndex;
  final Map<String, Map<String, dynamic>> draftAnswers;
  final int answeredCount;
  final bool isSubmitting;
  final String elapsedLabel;
  final String? disclaimer;
  final TextEditingController textController;
  final bool showListeningTranscript;
  final bool isRecording;
  final bool isTranscribing;
  final String recordingElapsedLabel;
  final String? recordingStatusMessage;
  final void Function(String taskId) onToggleRecording;
  final void Function(String taskId) onClearSpeakingText;
  final VoidCallback onToggleTranscript;
  final void Function(String taskId, int optionIndex) onSelectOption;
  final void Function(String taskId, String value) onTextChanged;
  final VoidCallback onPrevious;
  final VoidCallback onNext;
  final VoidCallback onSubmit;

  @override
  Widget build(BuildContext context) {
    final question = questions[currentIndex];
    final taskId = '${question['id'] ?? currentIndex + 1}';
    final taskType = question['task_type']?.toString() ?? 'mcq';
    final isRubricTask =
        taskType == 'speaking_rubric' || taskType == 'writing_rubric';
    final options = List<String>.from(question['options'] ?? const <String>[]);
    final savedAnswer = draftAnswers[taskId];
    final selectedOption = savedAnswer?['selected_option'] as int?;
    final currentText = savedAnswer?['text_response']?.toString() ?? '';
    final wordCount = currentText
        .trim()
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty)
        .length;
    final minWords = question['min_words'] as int? ?? 15;
    final rubricCriteria = List<String>.from(
      question['rubric_criteria'] ?? const <String>[],
    );
    final passage = question['passage']?.toString();
    final listeningScript = question['listening_script']?.toString();

    final isLast = currentIndex == questions.length - 1;
    final progress = (currentIndex + 1) / questions.length;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final accent = u.isChristmasWinter ? u.teal : AppColorRoles.primary(isDark);
    final surface = u.isChristmasWinter
        ? u.surface
        : (isDark ? AppColors.surfaceDarkMuted : Colors.white);
    final border = u.isChristmasWinter
        ? u.frostBorder
        : (isDark ? AppColors.borderDarkSoft : AppColors.slate200);

    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 860),
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
          children: [
            if (currentIndex == 0) ...[
              LexiIllustratedBanner(
                scene: LexiIllustrationSceneType.placementOrbit,
                compact: true,
                illustrationWidth: 164,
                illustrationHeight: 76,
                titleMaxLines: 1,
                descriptionMaxLines: 2,
                badgeLabel: isVi ? 'Đánh giá 6 kỹ năng' : '6-Skill Placement',
                badgeIcon: Icons.explore_rounded,
                title: isVi
                    ? 'Khám phá trình độ CEFR của bạn'
                    : 'Discover your CEFR level',
                description: isVi
                    ? 'Hoàn thành 6 kỹ năng Nghe, Nói, Đọc, Viết, Ngữ pháp & Từ vựng để cá nhân hóa lộ trình.'
                    : 'Complete Listening, Speaking, Reading, Writing, Grammar & Vocabulary for a tailored roadmap.',
                trailing: u.isChristmasWinter
                    ? const OtterMascotWidget(
                        expression: OtterExpression.encouraging,
                        santaCostume: true,
                        size: 40,
                      )
                    : null,
                cues: const [
                  LexiIllustrationCue(
                    label: 'A1–C2',
                    icon: Icons.compass_calibration_rounded,
                    tone: LexiCueTone.teal,
                    alignment: Alignment.topLeft,
                  ),
                  LexiIllustrationCue(
                    label: '6 Skills',
                    icon: Icons.auto_awesome_rounded,
                    tone: LexiCueTone.violet,
                    alignment: Alignment.bottomRight,
                  ),
                ],
              ),
              const SizedBox(height: 10),
            ],
            if (disclaimer != null && disclaimer!.isNotEmpty) ...[
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: accent.withValues(alpha: 0.08),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Text(
              disclaimer!,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ),
          const SizedBox(height: 10),
        ],
        Row(
          children: [
            Expanded(
              child: Text(
                'assessment.questionCounter'.tr(
                  namedArgs: {
                    'current': '${currentIndex + 1}',
                    'total': '${questions.length}',
                  },
                ),
                style: Theme.of(
                  context,
                ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
              ),
            ),
            _MetaChip(
              icon: Icons.fact_check_rounded,
              label: 'assessment.answeredCount'.tr(
                namedArgs: {
                  'answered': '$answeredCount',
                  'total': '${questions.length}',
                },
              ),
              color: accent,
            ),
          ],
        ),
        const SizedBox(height: 12),
        ClipRRect(
          borderRadius: BorderRadius.circular(999),
          child: LinearProgressIndicator(
            value: progress,
            minHeight: 8,
            backgroundColor: isDark
                ? Colors.white.withValues(alpha: 0.08)
                : AppColors.grey200,
            valueColor: AlwaysStoppedAnimation<Color>(accent),
          ),
        ),
        const SizedBox(height: 18),
        Container(
          padding: const EdgeInsets.all(18),
          decoration: BoxDecoration(
            color: surface,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: border),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  CefrBadge(
                    level: '${question['level'] ?? 'A1'}',
                    size: CefrBadgeSize.large,
                  ),
                  _TextChip(
                    label: '${question['skill'] ?? 'general'}'.toUpperCase(),
                    icon: Icons.psychology_alt_rounded,
                  ),
                  _TextChip(
                    label: 'assessment.points'.tr(
                      namedArgs: {'points': '${question['points'] ?? 0}'},
                    ),
                    icon: Icons.stars_rounded,
                  ),
                  _TextChip(label: elapsedLabel, icon: Icons.timer_rounded),
                ],
              ),
              if (passage != null && passage.isNotEmpty) ...[
                const SizedBox(height: 14),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: isDark
                        ? AppColors.surfaceDarkInput
                        : AppColors.grey50,
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: border),
                  ),
                  child: Text(
                    passage,
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      height: 1.45,
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ),
              ],
              if (listeningScript != null && listeningScript.isNotEmpty) ...[
                const SizedBox(height: 14),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: accent.withValues(alpha: 0.08),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          SpeakIconButton(text: listeningScript, color: accent),
                          const SizedBox(width: 8),
                          const Expanded(
                            child: Text(
                              'Nhấn biểu tượng loa để nghe đoạn hội thoại / thông báo',
                              style: TextStyle(fontWeight: FontWeight.w600),
                            ),
                          ),
                          TextButton(
                            onPressed: onToggleTranscript,
                            child: Text(
                              showListeningTranscript
                                  ? 'Ẩn lời thoại'
                                  : 'Xem lời thoại',
                            ),
                          ),
                        ],
                      ),
                      if (showListeningTranscript) ...[
                        const Divider(),
                        Text(listeningScript),
                      ],
                    ],
                  ),
                ),
              ],
              const SizedBox(height: 18),
              Text(
                '${question['question'] ?? ''}',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.w800,
                  height: 1.25,
                ),
              ),
              const SizedBox(height: 16),
              if (isRubricTask) ...[
                if (question['prompt_hint'] != null) ...[
                  Text(
                    '${question['prompt_hint']}',
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: AppColorRoles.textSecondary(isDark),
                    ),
                  ),
                  const SizedBox(height: 10),
                ],
                if (rubricCriteria.isNotEmpty) ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: isDark
                          ? AppColors.surfaceDarkInput
                          : AppColors.grey50,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Tiêu chí chấm điểm (Deterministic Rubric):',
                          style: TextStyle(fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 6),
                        for (final c in rubricCriteria) Text('• $c'),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
                if (taskType == 'speaking_rubric') ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: isRecording
                          ? AppColors.errorBright.withValues(alpha: 0.08)
                          : accent.withValues(alpha: isDark ? 0.14 : 0.07),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: isRecording
                            ? AppColors.errorBright.withValues(alpha: 0.45)
                            : accent.withValues(alpha: 0.25),
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Wrap(
                          spacing: 10,
                          runSpacing: 8,
                          crossAxisAlignment: WrapCrossAlignment.center,
                          children: [
                            ElevatedButton.icon(
                              key: const Key('placement-speaking-record-button'),
                              onPressed: isTranscribing
                                  ? null
                                  : () => onToggleRecording(taskId),
                              icon: isTranscribing
                                  ? const SizedBox(
                                      width: 16,
                                      height: 16,
                                      child: CircularProgressIndicator(
                                        strokeWidth: 2,
                                        color: Colors.white,
                                      ),
                                    )
                                  : Icon(
                                      isRecording
                                          ? Icons.stop_rounded
                                          : Icons.mic_rounded,
                                    ),
                              label: Text(
                                isTranscribing
                                    ? (isVi
                                          ? 'Đang chuyển giọng nói...'
                                          : 'Transcribing...')
                                    : isRecording
                                    ? (isVi
                                          ? 'Dừng ghi âm ($recordingElapsedLabel)'
                                          : 'Stop Recording ($recordingElapsedLabel)')
                                    : (isVi
                                          ? 'Ghi âm trả lời'
                                          : 'Record Answer'),
                              ),
                              style: ElevatedButton.styleFrom(
                                backgroundColor: isRecording
                                    ? AppColors.errorBright
                                    : accent,
                                foregroundColor: Colors.white,
                              ),
                            ),
                            OutlinedButton.icon(
                              key: const Key('placement-speaking-clear-button'),
                              onPressed:
                                  (isRecording ||
                                      isTranscribing ||
                                      (currentText.trim().isEmpty &&
                                          textController.text.trim().isEmpty))
                                  ? null
                                  : () => onClearSpeakingText(taskId),
                              icon: const Icon(Icons.clear_rounded, size: 18),
                              label: Text(isVi ? 'Xóa' : 'Clear'),
                            ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text(
                          recordingStatusMessage ??
                              (isVi
                                  ? 'Bấm "Ghi âm trả lời" để nói tiếng Anh trực tiếp qua micro, hoặc chỉnh sửa nội dung trong ô bên dưới.'
                                  : 'Tap "Record Answer" to dictate your English answer via microphone, or edit the text below.'),
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: isRecording
                                ? AppColors.errorBright
                                : AppColorRoles.textSecondary(isDark),
                            height: 1.35,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
                TextField(
                  controller: textController,
                  minLines: 4,
                  maxLines: 7,
                  onChanged: (val) => onTextChanged(taskId, val),
                  decoration: InputDecoration(
                    hintText: taskType == 'speaking_rubric'
                        ? 'Nhập hoặc ghi âm phần trả lời nói của bạn bằng tiếng Anh...'
                        : 'Viết đoạn văn ngắn bằng tiếng Anh của bạn tại đây...',
                    border: const OutlineInputBorder(),
                    helperText: 'Số từ hiện tại: $wordCount (khuyến nghị >= $minWords từ)',
                  ),
                ),
              ] else ...[
                for (var i = 0; i < options.length; i++) ...[
                  _AnswerOption(
                    index: i,
                    text: options[i],
                    selected: selectedOption == i,
                    onTap: () => onSelectOption(taskId, i),
                  ),
                  if (i != options.length - 1) const SizedBox(height: 10),
                ],
              ],
            ],
          ),
        ),
        const SizedBox(height: 18),
        Row(
          children: [
            Expanded(
              child: OutlinedButton.icon(
                onPressed: currentIndex == 0 ? null : onPrevious,
                icon: const Icon(Icons.arrow_back_rounded),
                label: Text('assessment.previous'.tr()),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: ElevatedButton.icon(
                onPressed: isSubmitting
                    ? null
                    : isLast
                    ? onSubmit
                    : onNext,
                icon: isSubmitting
                    ? const SizedBox(
                        width: 16,
                        height: 16,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : Icon(
                        isLast
                            ? Icons.check_circle_rounded
                            : Icons.arrow_forward_rounded,
                      ),
                label: Text(
                  isLast
                      ? 'assessment.submitTest'.tr()
                      : 'assessment.next'.tr(),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: accent,
                  foregroundColor: Colors.white,
                ),
              ),
            ),
          ],
        ),
      ],
        ),
      ),
    );
  }
}

class _AnswerOption extends StatelessWidget {
  const _AnswerOption({
    required this.index,
    required this.text,
    required this.selected,
    required this.onTap,
  });

  final int index;
  final String text;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final accent = AppColorRoles.primary(isDark);
    final border = selected
        ? accent
        : isDark
        ? AppColors.borderDarkSoft
        : AppColors.slate200;
    final background = selected
        ? accent.withValues(alpha: isDark ? 0.2 : 0.1)
        : isDark
        ? AppColors.surfaceDarkInput
        : AppColors.grey50;

    return Material(
      color: background,
      borderRadius: BorderRadius.circular(12),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Container(
          width: double.infinity,
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: border, width: selected ? 1.5 : 1),
          ),
          child: Row(
            children: [
              Container(
                width: 28,
                height: 28,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: selected ? accent : Colors.transparent,
                  border: Border.all(color: selected ? accent : border),
                ),
                child: Text(
                  String.fromCharCode(65 + index),
                  style: TextStyle(
                    color: selected
                        ? Colors.white
                        : AppColorRoles.textPrimary(isDark),
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  text,
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
                    height: 1.25,
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ResultState extends StatelessWidget {
  const _ResultState({required this.result, required this.onRetake});

  final Map<String, dynamic> result;
  final VoidCallback onRetake;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final accent = u.isChristmasWinter ? u.teal : AppColorRoles.primary(isDark);
    final level = '${result['assessed_level'] ?? 'A1'}';
    final score = result['score_percentage'] ?? 0;
    final correct = result['correct_count'] ?? 0;
    final total = result['total_questions'] ?? 0;
    final skillScores = result['skill_scores'] is Map
        ? Map<String, dynamic>.from(result['skill_scores'] as Map)
        : const <String, dynamic>{};
    final recommendations = (result['recommendations'] as List?) ?? const [];
    final recCourses = (result['recommended_courses'] as List?) ?? const [];
    final disclaimer = result['disclaimer']?.toString() ?? '';

    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 860),
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 18, 16, 24),
          children: [
            Container(
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                color: u.isChristmasWinter
                    ? u.surface
                    : (isDark ? AppColors.surfaceDarkMuted : Colors.white),
                borderRadius: BorderRadius.circular(18),
                border: Border.all(
                  color: u.isChristmasWinter
                      ? u.warmGold.withValues(alpha: 0.4)
                      : (isDark ? AppColors.borderDarkSoft : AppColors.slate200),
                ),
              ),
              child: Column(
                children: [
                  if (u.isChristmasWinter) ...[
                    const OtterMascotWidget(
                      expression: OtterExpression.celebrating,
                      santaCostume: true,
                      size: 64,
                    ),
                    const SizedBox(height: 12),
                  ],
                  ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 320),
                    child: LexiLearningIllustration(
                      scene: LexiIllustrationSceneType.placementOrbit,
                      height: 124,
                      cues: [
                        LexiIllustrationCue(
                          label: 'CEFR $level',
                          icon: Icons.emoji_events_rounded,
                          tone: LexiCueTone.amber,
                          alignment: Alignment.topRight,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 16),
              Text(
                'assessment.testCompleted'.tr(),
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w900,
                ),
              ),
              const SizedBox(height: 8),
              if (disclaimer.isNotEmpty)
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: Colors.amber.withValues(alpha: 0.12),
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: Text(
                    disclaimer,
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ),
              const SizedBox(height: 16),
              CefrBadge(
                level: level,
                size: CefrBadgeSize.large,
                outlined: true,
              ),
              const SizedBox(height: 10),
              Text(
                'assessment.yourLevelIs'.tr(namedArgs: {'level': level}),
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
              ),
              const SizedBox(height: 20),
              Row(
                children: [
                  Expanded(
                    child: _ResultMetric(
                      label: 'assessment.score'.tr(),
                      value: '$score%',
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: _ResultMetric(
                      label: 'assessment.correct'.tr(),
                      value: '$correct/$total',
                    ),
                  ),
                ],
              ),
              if (skillScores.isNotEmpty) ...[
                const SizedBox(height: 20),
                const Align(
                  alignment: Alignment.centerLeft,
                  child: Text(
                    'Kết quả theo 6 kỹ năng',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                  ),
                ),
                const SizedBox(height: 10),
                for (final entry in skillScores.entries) ...[
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(entry.key.toUpperCase()),
                            Text('${entry.value}%'),
                          ],
                        ),
                        const SizedBox(height: 4),
                        LinearProgressIndicator(
                          value: ((num.tryParse('${entry.value}') ?? 0) / 100.0)
                              .clamp(0.0, 1.0),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
              if (recommendations.isNotEmpty) ...[
                const SizedBox(height: 16),
                const Align(
                  alignment: Alignment.centerLeft,
                  child: Text(
                    'Đề xuất cải thiện',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                  ),
                ),
                const SizedBox(height: 8),
                for (final rec in recommendations.whereType<Map>())
                  ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.lightbulb_outline),
                    title: Text('${rec['skill']}'.toUpperCase()),
                    subtitle: Text('${rec['advice'] ?? ''}'),
                  ),
              ],
              if (recCourses.isNotEmpty) ...[
                const SizedBox(height: 12),
                const Align(
                  alignment: Alignment.centerLeft,
                  child: Text(
                    'Khóa học phù hợp',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                  ),
                ),
                for (final c in recCourses.whereType<Map>())
                  ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.school_outlined),
                    title: Text('${c['title']}'),
                    subtitle: Text('CEFR ${c['level']} • ${c['total_lessons']} bài'),
                  ),
              ],
              const SizedBox(height: 22),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: onRetake,
                      icon: const Icon(Icons.replay_rounded),
                      label: Text('assessment.retakeTest'.tr()),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: () => Navigator.of(context).pop(),
                      icon: const Icon(Icons.check_rounded),
                      label: Text('common.done'.tr()),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: accent,
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ],
        ),
      ),
    );
  }
}

class _ResultMetric extends StatelessWidget {
  const _ResultMetric({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
      decoration: BoxDecoration(
        color: isDark ? AppColors.surfaceDarkInput : AppColors.grey50,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        children: [
          Text(
            value,
            textAlign: TextAlign.center,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: AppColorRoles.textSecondary(isDark),
            ),
          ),
        ],
      ),
    );
  }
}

class _ErrorState extends StatelessWidget {
  const _ErrorState({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return _CenteredState(
      icon: Icons.error_outline_rounded,
      title: 'assessment.loadFailed'.tr(),
      message: message,
      actionLabel: 'common.retry'.tr(),
      onAction: onRetry,
    );
  }
}

class _EmptyState extends StatelessWidget {
  const _EmptyState({required this.onRetry});

  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 640),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              LexiIllustratedBanner(
                scene: LexiIllustrationSceneType.placementOrbit,
                badgeLabel: isVi ? 'Đánh giá 6 kỹ năng' : '6-Skill Placement',
                title: 'assessment.noQuestions'.tr(),
                description: 'assessment.noQuestionsSubtitle'.tr(),
                ctaLabel: 'common.retry'.tr(),
                onTap: onRetry,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _CenteredState extends StatelessWidget {
  const _CenteredState({
    required this.icon,
    required this.title,
    required this.message,
    required this.actionLabel,
    required this.onAction,
  });

  final IconData icon;
  final String title;
  final String message;
  final String actionLabel;
  final VoidCallback onAction;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final accent = AppColorRoles.primary(isDark);

    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 44, color: accent),
            const SizedBox(height: 14),
            Text(
              title,
              textAlign: TextAlign.center,
              style: Theme.of(
                context,
              ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 8),
            Text(
              message,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: AppColorRoles.textSecondary(isDark),
                height: 1.35,
              ),
            ),
            const SizedBox(height: 18),
            ElevatedButton.icon(
              onPressed: onAction,
              icon: const Icon(Icons.refresh_rounded),
              label: Text(actionLabel),
            ),
          ],
        ),
      ),
    );
  }
}

class _MetaChip extends StatelessWidget {
  const _MetaChip({
    required this.icon,
    required this.label,
    required this.color,
  });

  final IconData icon;
  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: isDark ? 0.18 : 0.1),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 15, color: color),
          const SizedBox(width: 6),
          Text(
            label,
            style: TextStyle(
              color: color,
              fontWeight: FontWeight.w800,
              fontSize: 12,
            ),
          ),
        ],
      ),
    );
  }
}

class _TextChip extends StatelessWidget {
  const _TextChip({required this.label, required this.icon});

  final String label;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 5),
      decoration: BoxDecoration(
        color: isDark ? AppColors.surfaceDarkInput : AppColors.grey100,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: AppColorRoles.textSecondary(isDark)),
          const SizedBox(width: 5),
          Text(
            label,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
              fontWeight: FontWeight.w700,
              color: AppColorRoles.textSecondary(isDark),
            ),
          ),
        ],
      ),
    );
  }
}
