class WritingDiffItem {
  final String originalSegment;
  final String upgradedSegment;
  final String category;
  final String explanationVi;

  const WritingDiffItem({
    required this.originalSegment,
    required this.upgradedSegment,
    required this.category,
    required this.explanationVi,
  });

  factory WritingDiffItem.fromJson(Map<String, dynamic> json) {
    return WritingDiffItem(
      originalSegment: json['original_segment']?.toString() ?? '',
      upgradedSegment: json['upgraded_segment']?.toString() ?? '',
      category: json['category']?.toString() ?? 'grammar',
      explanationVi: json['explanation_vi']?.toString() ?? '',
    );
  }
}

class WritingDiffReviewResult {
  final String originalText;
  final String upgradedText;
  final String targetLevel;
  final List<WritingDiffItem> diffs;
  final String source;

  const WritingDiffReviewResult({
    required this.originalText,
    required this.upgradedText,
    required this.targetLevel,
    required this.diffs,
    required this.source,
  });

  factory WritingDiffReviewResult.fromJson(Map<String, dynamic> json) {
    final payload = json['data'] is Map
        ? Map<String, dynamic>.from(json['data'] as Map)
        : json;
    final rawDiffs = payload['diffs'];
    return WritingDiffReviewResult(
      originalText: payload['original_text']?.toString() ?? '',
      upgradedText: payload['upgraded_text']?.toString() ?? '',
      targetLevel: payload['target_level']?.toString() ?? 'B2',
      diffs: rawDiffs is List
          ? rawDiffs
                .whereType<Map>()
                .map((e) => WritingDiffItem.fromJson(Map<String, dynamic>.from(e)))
                .where(
                  (d) =>
                      d.originalSegment.isNotEmpty && d.upgradedSegment.isNotEmpty,
                )
                .toList()
          : const [],
      source: payload['source']?.toString() ?? 'backend_fallback',
    );
  }
}
