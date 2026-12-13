/// Helper to format beginner-friendly Vietnamese explanations, correct answers,
/// completed sentences, and 12-section pedagogical breakdowns for learning
/// exercises and games.
class VietnameseExplanationHelper {
  static final RegExp _viChars = RegExp(
    r'[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]',
  );

  static bool containsVietnamese(String text) => _viChars.hasMatch(text);

  /// Replaces `{blank}` or `___` placeholders in [question] with [correctAnswer].
  /// Returns `null` if [question] has no blank placeholder or [correctAnswer] is empty.
  static String? buildCompleteSentence(String question, String correctAnswer) {
    final answer = correctAnswer.trim();
    if (answer.isEmpty) return null;

    var cleaned = question.trim();
    final hasBlank = cleaned.contains('___') ||
        cleaned.contains('{blank}') ||
        cleaned.contains('____');
    if (!hasBlank) return null;

    cleaned = cleaned
        .replaceAll('{blank}', answer)
        .replaceAll(RegExp(r'_{3,}'), answer);

    // Strip common instruction prefixes like "Complete: '...'"
    final quoteMatch = RegExp(r'''^[^'"]+:\s*['"](.+)['"]$''').firstMatch(cleaned);
    if (quoteMatch != null && quoteMatch.group(1) != null) {
      return quoteMatch.group(1)!.trim();
    }
    return cleaned;
  }

  /// Formats [question] for display by turning `{blank}` into `______`.
  static String formatQuestionPrompt(String question) {
    return question.replaceAll('{blank}', '______');
  }

  /// Human-readable Vietnamese/English provenance badge label.
  static String sourceBadgeLabel(String sourceType, {bool isVi = true}) {
    if (sourceType == 'ai_generated') {
      return isVi ? 'AI tạo • Tham khảo' : 'AI Generated';
    }
    return isVi ? 'Biên soạn chuẩn' : 'Verified Authored';
  }

  /// Concise fallback Vietnamese summary when backend returns empty summary.
  static String buildConciseSummary({
    required String correctAnswer,
    String? completeSentence,
    String? vietnameseTranslation,
    bool isCorrect = false,
  }) {
    final buffer = StringBuffer();
    if (isCorrect) {
      buffer.write('Chính xác! Đáp án là "$correctAnswer".');
    } else {
      buffer.write('Đáp án đúng là "$correctAnswer".');
    }
    if (completeSentence != null && completeSentence.trim().isNotEmpty) {
      buffer.write(' Câu hoàn chỉnh: "${completeSentence.trim()}".');
    }
    if (vietnameseTranslation != null &&
        vietnameseTranslation.trim().isNotEmpty) {
      buffer.write(' Nghĩa tiếng Việt: ${vietnameseTranslation.trim()}.');
    }
    return buffer.toString();
  }

  /// Produces a beginner-friendly Vietnamese explanation from [rawExplanation].
  static String formatVietnameseExplanation({
    required String correctAnswer,
    String? rawExplanation,
    String? completeSentence,
  }) {
    final raw = (rawExplanation ?? '').trim();
    if (raw.isEmpty) {
      if (completeSentence != null && completeSentence.isNotEmpty) {
        return 'Đáp án đúng là "$correctAnswer" để hoàn thành câu chuẩn ngữ pháp: "$completeSentence".';
      }
      return 'Đáp án đúng là "$correctAnswer". Hãy đọc lại câu hoàn chỉnh và ghi nhớ cách dùng trong ngữ cảnh này.';
    }

    if (containsVietnamese(raw)) {
      return raw;
    }

    // Translate common English grammar tips into beginner-friendly Vietnamese.
    final lower = raw.toLowerCase();
    String viTip;
    if (lower.contains('to be')) {
      viTip = 'Động từ "to be" chia theo chủ ngữ: I am, He/She/It is, You/We/They are.';
    } else if (lower.contains('present simple')) {
      viTip = 'Thì Hiện tại đơn (Present Simple): dùng động từ nguyên thể với I/You/We/They và thêm -s/-es với He/She/It.';
    } else if (lower.contains('past simple')) {
      viTip = 'Thì Quá khứ đơn (Past Simple): diễn tả hành động đã xảy ra và kết thúc trong quá khứ (V2 / V-ed).';
    } else if (lower.contains('present perfect')) {
      viTip = 'Thì Hiện tại hoàn thành (Present Perfect): have/has + V3/ed, thường đi với "since" (mốc thời gian) hoặc "for" (khoảng thời gian).';
    } else if (lower.contains('conditional')) {
      viTip = 'Câu điều kiện (Conditional): kiểm tra đúng thì ở mệnh đề If và mệnh đề chính.';
    } else if (lower.contains('passive')) {
      viTip = 'Câu bị động (Passive): cấu trúc be + V3/ed (quá khứ phân từ).';
    } else if (lower.contains('superlative')) {
      viTip = 'So sánh nhất (Superlative): dùng "the + tính từ ngắn-est" hoặc "the most + tính từ dài" (bất quy tắc: good → best).';
    } else if (lower.contains('possessive')) {
      viTip = 'Tính từ/Đại từ sở hữu: my/your/his/her đi trước danh từ; mine/yours/his/hers đứng độc lập.';
    } else if (lower.contains('vowel') || lower.contains('article')) {
      viTip = 'Mạo từ: dùng "an" trước nguyên âm (a, e, i, o, u), "a" trước phụ âm, và "the" khi đã xác định.';
    } else if (lower.contains('inversion')) {
      viTip = 'Cấu trúc đảo ngữ: khi trạng từ phủ định đứng đầu câu, trợ động từ đảo lên trước chủ ngữ.';
    } else if (lower.contains('subjunctive')) {
      viTip = 'Thức giả định (Subjunctive): sau "insist/recommend/suggest that..." dùng động từ nguyên thể không "to".';
    } else {
      viTip = 'Quy tắc áp dụng: $raw';
    }

    if (completeSentence != null && completeSentence.isNotEmpty) {
      return '$viTip\nCâu hoàn chỉnh: "$completeSentence"';
    }
    return viTip;
  }
}
