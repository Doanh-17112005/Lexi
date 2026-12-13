import 'package:flutter/material.dart';

/// Metadata for a Lexi AI conversation mode.
class LexiChatModeOption {
  final String id;
  final String labelEn;
  final String labelVi;
  final IconData icon;

  const LexiChatModeOption({
    required this.id,
    required this.labelEn,
    required this.labelVi,
    required this.icon,
  });

  String label({required bool isVi}) => isVi ? labelVi : labelEn;
}

/// Shared 9-mode contract across ai-service, backend-service fallback, and Flutter.
abstract final class LexiChatModes {
  static const String smartAuto = 'smart_auto';
  static const String freeChat = 'free_chat';
  static const String tutor = 'tutor';
  static const String speakingPartner = 'speaking_partner';
  static const String grammarCoach = 'grammar_coach';
  static const String writingAssistant = 'writing_assistant';
  static const String translator = 'translator';
  static const String roleplay = 'roleplay';
  static const String interview = 'interview';

  static const List<LexiChatModeOption> all = [
    LexiChatModeOption(
      id: smartAuto,
      labelEn: 'Smart Auto',
      labelVi: 'Tự động',
      icon: Icons.auto_awesome_rounded,
    ),
    LexiChatModeOption(
      id: freeChat,
      labelEn: 'Free Chat',
      labelVi: 'Trò chuyện',
      icon: Icons.chat_bubble_outline_rounded,
    ),
    LexiChatModeOption(
      id: tutor,
      labelEn: 'Tutor',
      labelVi: 'Gia sư',
      icon: Icons.school_outlined,
    ),
    LexiChatModeOption(
      id: speakingPartner,
      labelEn: 'Speaking',
      labelVi: 'Luyện nói',
      icon: Icons.record_voice_over_rounded,
    ),
    LexiChatModeOption(
      id: grammarCoach,
      labelEn: 'Grammar',
      labelVi: 'Ngữ pháp',
      icon: Icons.spellcheck_rounded,
    ),
    LexiChatModeOption(
      id: writingAssistant,
      labelEn: 'Writing',
      labelVi: 'Viết bài',
      icon: Icons.edit_note_rounded,
    ),
    LexiChatModeOption(
      id: translator,
      labelEn: 'Translate',
      labelVi: 'Dịch thuật',
      icon: Icons.translate_rounded,
    ),
    LexiChatModeOption(
      id: roleplay,
      labelEn: 'Roleplay',
      labelVi: 'Nhập vai',
      icon: Icons.theater_comedy_outlined,
    ),
    LexiChatModeOption(
      id: interview,
      labelEn: 'Interview',
      labelVi: 'Phỏng vấn',
      icon: Icons.work_outline_rounded,
    ),
  ];

  static bool isValid(String? mode) {
    if (mode == null) return false;
    return all.any((option) => option.id == mode);
  }

  static LexiChatModeOption byId(String? id) {
    return all.firstWhere(
      (option) => option.id == id,
      orElse: () => all.first,
    );
  }

  static String labelFor(String? id, {required bool isVi}) {
    return byId(id).label(isVi: isVi);
  }
}
