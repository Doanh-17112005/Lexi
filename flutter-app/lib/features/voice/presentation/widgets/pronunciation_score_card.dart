import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/features/voice/domain/entities/pronunciation_score.dart';

/// Pronunciation & Speaking Evaluation Card Widget.
///
/// Clearly separates transcript-based speaking rubric evaluation from acoustic
/// phoneme pronunciation scoring so pure STT never makes unverified phonetic
/// claims.
class PronunciationScoreCard extends StatelessWidget {
  final PronunciationScore score;
  final VoidCallback? onTryAgain;
  final VoidCallback? onListenExample;
  final VoidCallback? onNextPrompt;

  const PronunciationScoreCard({
    super.key,
    required this.score,
    this.onTryAgain,
    this.onListenExample,
    this.onNextPrompt,
  });

  Color _getScoreColor(int value) {
    if (value >= 85) return AppColors.greenSuccessBright;
    if (value >= 70) return AppColors.warning;
    if (value >= 50) return AppColors.orange;
    return AppColors.errorBright;
  }

  @override
  Widget build(BuildContext context) {
    final isTranscriptOnly = !score.acousticPronunciationAvailable;
    final hasRubric =
        score.grammarScore != null ||
        score.vocabularyScore != null ||
        score.clarityScore != null ||
        score.naturalnessScore != null;
    final displayScore = score.acousticPronunciationAvailable &&
            score.pronunciationScore != null
        ? score.pronunciationScore!.round()
        : (score.contentScore?.round() ?? score.overallScore);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: AppColors.grey300.withValues(alpha: 0.7),
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          // Honest Mode Badge
          Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              color: isTranscriptOnly
                  ? AppColors.warning.withValues(alpha: 0.14)
                  : AppColors.greenSuccessBright.withValues(alpha: 0.12),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: isTranscriptOnly
                    ? AppColors.warning.withValues(alpha: 0.45)
                    : AppColors.greenSuccessBright.withValues(alpha: 0.4),
              ),
            ),
            child: Row(
              children: [
                Icon(
                  isTranscriptOnly
                      ? Icons.info_outline_rounded
                      : Icons.graphic_eq_rounded,
                  size: 18,
                  color: isTranscriptOnly
                      ? AppColors.orange
                      : AppColors.greenSuccessBright,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    isTranscriptOnly
                        ? 'Đánh giá nội dung qua văn bản nhận diện (chưa đo phát âm âm vị)'
                        : 'Đánh giá kết hợp căn chỉnh âm thanh & nội dung',
                    style: Theme.of(context).textTheme.labelMedium?.copyWith(
                      fontWeight: FontWeight.w700,
                      color: isTranscriptOnly
                          ? AppColors.deepOrange
                          : AppColors.greenSuccessBright,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),

          // Overall / Content Score Circle + Acoustic Pronunciation Notice
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              _OverallScoreCircle(
                score: displayScore,
                label: isTranscriptOnly ? 'Nội dung' : score.grade,
              ),
              if (isTranscriptOnly) ...[
                const SizedBox(width: 20),
                Flexible(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Phát âm âm vị: Chưa đo',
                        style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        score.honestyDisclaimer ??
                            'Pure STT không đo được âm vị học — điểm bên cạnh đánh giá ngữ pháp, từ vựng, độ rõ ý và độ trôi chảy.',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: AppColors.textGrey,
                          height: 1.35,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ],
          ),
          const SizedBox(height: 16),

          // Transcript display
          if (score.userTranscript.trim().isNotEmpty) ...[
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.05),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'voice.youSaid'.tr(),
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      color: AppColors.textGrey,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    score.userTranscript,
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 14),
          ],

          // Feedback
          if (score.feedback != null && score.feedback!.isNotEmpty) ...[
            Text(
              score.feedback!,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: _getScoreColor(displayScore),
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 16),
          ],

          // 5-Rubric or legacy 3-Score Row
          if (hasRubric)
            Wrap(
              spacing: 14,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: [
                if (score.grammarScore != null)
                  _ScoreItem(
                    label: 'Ngữ pháp',
                    score: score.grammarScore!.round(),
                    icon: Icons.spellcheck_rounded,
                  ),
                if (score.vocabularyScore != null)
                  _ScoreItem(
                    label: 'Từ vựng',
                    score: score.vocabularyScore!.round(),
                    icon: Icons.menu_book_rounded,
                  ),
                if (score.clarityScore != null)
                  _ScoreItem(
                    label: 'Độ rõ ý',
                    score: score.clarityScore!.round(),
                    icon: Icons.lightbulb_outline_rounded,
                  ),
                _ScoreItem(
                  label: 'Trôi chảy',
                  score: score.fluencyScore,
                  icon: Icons.speed_rounded,
                ),
                if (score.naturalnessScore != null)
                  _ScoreItem(
                    label: 'Tự nhiên',
                    score: score.naturalnessScore!.round(),
                    icon: Icons.auto_awesome_rounded,
                  ),
              ],
            )
          else
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                _ScoreItem(
                  label: 'voice.accuracy'.tr(),
                  score: score.accuracyScore,
                  icon: Icons.check_circle_outline,
                ),
                _ScoreItem(
                  label: 'voice.fluency'.tr(),
                  score: score.fluencyScore,
                  icon: Icons.speed,
                ),
                _ScoreItem(
                  label: 'voice.completeness'.tr(),
                  score: score.completenessScore,
                  icon: Icons.format_list_numbered,
                ),
              ],
            ),

          // Grammar suggestions
          if (score.grammarSuggestions.isNotEmpty) ...[
            const SizedBox(height: 18),
            const Divider(),
            const SizedBox(height: 10),
            Align(
              alignment: Alignment.centerLeft,
              child: Text(
                'Gợi ý ngữ pháp',
                style: Theme.of(
                  context,
                ).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.bold),
              ),
            ),
            const SizedBox(height: 8),
            ...score.grammarSuggestions.map(
              (gs) => Container(
                width: double.infinity,
                margin: const EdgeInsets.only(bottom: 8),
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: AppColors.orange.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '"${gs['original'] ?? ''}" → "${gs['suggestion'] ?? ''}"',
                      style: const TextStyle(fontWeight: FontWeight.w700),
                    ),
                    if ((gs['explanation_vi'] ?? '').isNotEmpty) ...[
                      const SizedBox(height: 3),
                      Text(
                        gs['explanation_vi']!,
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ],
                ),
              ),
            ),
          ],

          // Alternative expressions
          if (score.alternativeExpressions.isNotEmpty) ...[
            const SizedBox(height: 12),
            Align(
              alignment: Alignment.centerLeft,
              child: Text(
                'Cách diễn đạt tự nhiên hơn',
                style: Theme.of(
                  context,
                ).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.bold),
              ),
            ),
            const SizedBox(height: 6),
            ...score.alternativeExpressions.map(
              (alt) => Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('• '),
                    Expanded(
                      child: Text(
                        alt,
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],

          // Word breakdown
          if (score.wordScores.isNotEmpty) ...[
            const SizedBox(height: 16),
            const Divider(),
            const SizedBox(height: 10),
            Text(
              isTranscriptOnly
                  ? 'Đối chiếu từ nhận diện'
                  : 'voice.wordBreakdown'.tr(),
              style: Theme.of(
                context,
              ).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              alignment: WrapAlignment.center,
              children: score.wordScores
                  .map((ws) => _WordChip(wordScore: ws))
                  .toList(),
            ),
          ],

          // Evaluation Notes
          if (score.evaluationNotes.isNotEmpty) ...[
            const SizedBox(height: 14),
            ...score.evaluationNotes.map(
              (note) => Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Text(
                  note,
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: AppColors.textGrey,
                  ),
                ),
              ),
            ),
          ],

          // Action buttons
          const SizedBox(height: 20),
          Wrap(
            spacing: 10,
            runSpacing: 10,
            alignment: WrapAlignment.center,
            children: [
              if (onListenExample != null)
                OutlinedButton.icon(
                  onPressed: onListenExample,
                  icon: const Icon(Icons.volume_up, size: 18),
                  label: Text('voice.listen'.tr()),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: AppColors.primary,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 14,
                      vertical: 10,
                    ),
                  ),
                ),
              if (onTryAgain != null)
                ElevatedButton.icon(
                  onPressed: onTryAgain,
                  icon: const Icon(Icons.refresh, size: 18),
                  label: Text('voice.tryAgain'.tr()),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.primary,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 14,
                      vertical: 10,
                    ),
                  ),
                ),
              if (onNextPrompt != null)
                FilledButton.icon(
                  onPressed: onNextPrompt,
                  icon: const Icon(Icons.arrow_forward_rounded, size: 18),
                  label: const Text('Câu tiếp theo'),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

class _OverallScoreCircle extends StatelessWidget {
  final int score;
  final String label;

  const _OverallScoreCircle({required this.score, required this.label});

  Color _getColor() {
    if (score >= 85) return AppColors.greenSuccessBright;
    if (score >= 70) return AppColors.warning;
    if (score >= 50) return AppColors.orange;
    return AppColors.errorBright;
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      alignment: Alignment.center,
      children: [
        SizedBox(
          width: 96,
          height: 96,
          child: CircularProgressIndicator(
            value: score / 100,
            strokeWidth: 8,
            backgroundColor: AppColors.grey200,
            valueColor: AlwaysStoppedAnimation<Color>(_getColor()),
          ),
        ),
        Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              '$score',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.bold,
                color: _getColor(),
              ),
            ),
            Text(
              label,
              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                color: _getColor(),
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _ScoreItem extends StatelessWidget {
  final String label;
  final int score;
  final IconData icon;

  const _ScoreItem({
    required this.label,
    required this.score,
    required this.icon,
  });

  Color _getColor() {
    if (score >= 85) return AppColors.greenSuccessBright;
    if (score >= 70) return AppColors.warning;
    if (score >= 50) return AppColors.orange;
    return AppColors.errorBright;
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 72,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, color: _getColor(), size: 22),
          const SizedBox(height: 4),
          Text(
            '$score%',
            style: Theme.of(context).textTheme.titleSmall?.copyWith(
              fontWeight: FontWeight.bold,
              color: _getColor(),
            ),
          ),
          Text(
            label,
            textAlign: TextAlign.center,
            style: Theme.of(
              context,
            ).textTheme.bodySmall?.copyWith(color: AppColors.textGrey),
          ),
        ],
      ),
    );
  }
}

class _WordChip extends StatelessWidget {
  final WordScore wordScore;

  const _WordChip({required this.wordScore});

  Color _getColor() {
    if (wordScore.status == 'matched' || wordScore.status == 'relevant' || wordScore.score >= 85) {
      return Colors.green.shade100;
    }
    if (wordScore.status == 'reordered' || wordScore.status == 'used' || wordScore.score >= 65) {
      return Colors.amber.shade100;
    }
    return Colors.red.shade100;
  }

  Color _getTextColor() {
    if (wordScore.status == 'matched' || wordScore.status == 'relevant' || wordScore.score >= 85) {
      return Colors.green.shade800;
    }
    if (wordScore.status == 'reordered' || wordScore.status == 'used' || wordScore.score >= 65) {
      return Colors.amber.shade900;
    }
    return Colors.red.shade800;
  }

  @override
  Widget build(BuildContext context) {
    return Tooltip(
      message: wordScore.hasIssue ? wordScore.issue! : 'voice.wordGood'.tr(),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
        decoration: BoxDecoration(
          color: _getColor(),
          borderRadius: BorderRadius.circular(16),
          border: wordScore.hasIssue
              ? Border.all(color: _getTextColor().withValues(alpha: 0.5))
              : null,
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              wordScore.word,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: _getTextColor(),
                fontWeight: FontWeight.w500,
              ),
            ),
            if (wordScore.hasIssue) ...[
              const SizedBox(width: 4),
              Icon(
                _getIssueIcon(wordScore.issue!),
                size: 14,
                color: _getTextColor(),
              ),
            ],
          ],
        ),
      ),
    );
  }

  IconData _getIssueIcon(String issue) {
    switch (issue) {
      case 'mispronunciation':
      case 'substituted':
        return Icons.warning_amber_rounded;
      case 'omission':
      case 'missing':
        return Icons.remove_circle_outline;
      case 'insertion':
        return Icons.add_circle_outline;
      default:
        return Icons.info_outline;
    }
  }
}
