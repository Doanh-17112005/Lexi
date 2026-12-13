import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/navigation/learner_route.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/universe/universe_widgets.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/level/level.dart';
import 'package:lexilingo_app/features/vocabulary/presentation/pages/vocab_library_page.dart';

T? _maybeWatch<T>(BuildContext context) {
  try {
    return context.watch<T>();
  } catch (_) {
    return null;
  }
}

/// Responsive illustrated learning discovery showcase for Lexi Hub.
///
/// Renders 9 warm, interactive [LexiIllustratedCard] destinations wired to
/// real LexiLingo routes and grounded in live [HomeProvider], [LevelProvider],
/// and [ProficiencyProvider] state (zero synthetic counts):
/// - Desktop (`>= 960px` available width): 3-column grid
/// - Tablet (`600..959px` available width): 2-column grid
/// - Mobile (`< 600px` available width): 1-column vertical stack
class LexiHubIllustratedShowcase extends StatelessWidget {
  const LexiHubIllustratedShowcase({super.key});

  bool _isVi(BuildContext context) =>
      Localizations.localeOf(context).languageCode == 'vi';

  String _l10n(
    BuildContext context, {
    required String en,
    required String vi,
  }) => _isVi(context) ? vi : en;

  @override
  Widget build(BuildContext context) {
    final u = context.universe;
    final home = _maybeWatch<HomeProvider>(context);
    final levelProvider = _maybeWatch<LevelProvider>(context);
    final proficiencyProvider = _maybeWatch<ProficiencyProvider>(context);

    final cefr = (levelProvider?.proficiencyLevel ?? 'A1').toUpperCase();
    final publishedCourseCount = home?.featuredCourses.length ?? 0;
    final weakestSkills = proficiencyProvider?.weakestSkills ?? const [];
    final needsSpeakingFocus = weakestSkills.any(
      (s) => s.skill == SkillType.speaking,
    );
    final needsListeningFocus = weakestSkills.any(
      (s) => s.skill == SkillType.listening,
    );

    final items = <_ShowcaseCardSpec>[
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-grammar-cefr'),
        scene: LexiIllustrationSceneType.grammarCefr,
        badgeLabel: 'CEFR A1–C2',
        badgeIcon: Icons.auto_stories_rounded,
        title: _l10n(
          context,
          en: 'Grammar by CEFR',
          vi: 'Ngữ pháp theo CEFR',
        ),
        description: _l10n(
          context,
          en: 'Structured grammar rules and guided exercises mapped from A1 to C2.',
          vi: 'Hệ thống ngữ pháp và bài tập thực hành phân tầng từ A1 đến C2.',
        ),
        metricLabel: publishedCourseCount > 0
            ? _l10n(
                context,
                en: '$publishedCourseCount courses',
                vi: '$publishedCourseCount khóa học',
              )
            : _l10n(
                context,
                en: 'Level $cefr',
                vi: 'Trình độ $cefr',
              ),
        metricIcon: Icons.school_rounded,
        ctaLabel: _l10n(context, en: 'Explore', vi: 'Khám phá'),
        onTap: () => Navigator.of(context).pushNamed('/courses'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-vocab-topic'),
        scene: LexiIllustrationSceneType.vocabTopic,
        badgeLabel: _l10n(context, en: 'Topics', vi: 'Chủ đề'),
        badgeIcon: Icons.category_rounded,
        title: _l10n(
          context,
          en: 'Vocabulary by Topic',
          vi: 'Từ vựng theo Chủ đề',
        ),
        description: _l10n(
          context,
          en: 'Explore themed word sets for travel, business, technology, and daily life.',
          vi: 'Khám phá bộ từ vựng theo chủ đề du lịch, công việc, công nghệ và đời sống.',
        ),
        metricLabel: _l10n(
          context,
          en: 'Themed library',
          vi: 'Kho từ theo chủ đề',
        ),
        metricIcon: Icons.bookmarks_rounded,
        ctaLabel: _l10n(context, en: 'Browse', vi: 'Mở kho từ'),
        onTap: () =>
            LearnerRoute.push(context, (_) => const VocabLibraryPage()),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-vocab-cefr'),
        scene: LexiIllustrationSceneType.vocabCefr,
        badgeLabel: 'CEFR $cefr',
        badgeIcon: Icons.stairs_rounded,
        title: _l10n(
          context,
          en: 'Vocabulary by CEFR',
          vi: 'Từ vựng theo CEFR',
        ),
        description: _l10n(
          context,
          en: 'Build core vocabulary step by step from A1 foundations to C2 fluency.',
          vi: 'Mở rộng vốn từ từng bước từ nền tảng A1 đến thành thạo C2.',
        ),
        metricLabel: _l10n(
          context,
          en: 'Current: $cefr',
          vi: 'Hiện tại: $cefr',
        ),
        metricIcon: Icons.verified_rounded,
        ctaLabel: _l10n(context, en: 'Explore', vi: 'Khám phá'),
        onTap: () =>
            LearnerRoute.push(context, (_) => const VocabLibraryPage()),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-speaking'),
        scene: LexiIllustrationSceneType.speaking,
        badgeLabel: needsSpeakingFocus
            ? _l10n(context, en: 'Focus skill', vi: 'Ưu tiên luyện')
            : _l10n(context, en: 'Speaking', vi: 'Luyện nói'),
        badgeIcon: Icons.mic_rounded,
        title: _l10n(
          context,
          en: 'Speaking Practice',
          vi: 'Luyện nói & Phát âm',
        ),
        description: _l10n(
          context,
          en: 'Train pronunciation, shadowing, and real-time voice fluency in Practice Lab.',
          vi: 'Rèn phát âm, shadowing và phản xạ giao tiếp trong Phòng Luyện Tập.',
        ),
        metricLabel: _l10n(
          context,
          en: 'Practice Lab',
          vi: 'Phòng luyện tập',
        ),
        metricIcon: Icons.graphic_eq_rounded,
        ctaLabel: _l10n(context, en: 'Practice', vi: 'Luyện ngay'),
        onTap: () => Navigator.of(context).pushNamed('/practice-lab'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-listening'),
        scene: LexiIllustrationSceneType.listening,
        badgeLabel: needsListeningFocus
            ? _l10n(context, en: 'Focus skill', vi: 'Ưu tiên luyện')
            : _l10n(context, en: 'Listening', vi: 'Luyện nghe'),
        badgeIcon: Icons.headphones_rounded,
        title: _l10n(
          context,
          en: 'Listening Practice',
          vi: 'Luyện nghe Podcast',
        ),
        description: _l10n(
          context,
          en: 'Tune into curated English podcasts with transcripts and guided listening.',
          vi: 'Nghe các tập podcast tiếng Anh chọn lọc kèm transcript và luyện nghe.',
        ),
        metricLabel: _l10n(context, en: 'Podcasts', vi: 'Podcast'),
        metricIcon: Icons.podcasts_rounded,
        ctaLabel: _l10n(context, en: 'Listen', vi: 'Nghe ngay'),
        onTap: () => Navigator.of(context).pushNamed('/podcast'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-flashcards'),
        scene: LexiIllustrationSceneType.flashcardsReview,
        badgeLabel: _l10n(
          context,
          en: 'Spaced Repetition',
          vi: 'Lặp lại ngắt quãng',
        ),
        badgeIcon: Icons.style_rounded,
        title: _l10n(
          context,
          en: 'Flashcards & Review',
          vi: 'Flashcard & Ôn tập',
        ),
        description: _l10n(
          context,
          en: 'Reinforce saved vocabulary with smart SRS flashcards and quick recall.',
          vi: 'Ghi nhớ sâu từ vựng đã lưu bằng thẻ flashcard SRS thông minh.',
        ),
        metricLabel: _l10n(context, en: 'Smart SRS', vi: 'SRS thông minh'),
        metricIcon: Icons.bolt_rounded,
        ctaLabel: _l10n(context, en: 'Review', vi: 'Ôn tập'),
        onTap: () => Navigator.of(context).pushNamed('/vocabulary/review'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-books'),
        scene: LexiIllustrationSceneType.booksLibrary,
        badgeLabel: _l10n(context, en: 'Reading', vi: 'Đọc sách'),
        badgeIcon: Icons.menu_book_rounded,
        title: _l10n(
          context,
          en: 'Books Library',
          vi: 'Thư viện Sách',
        ),
        description: _l10n(
          context,
          en: 'Read leveled English stories and bilingual books with tap-to-translate.',
          vi: 'Đọc truyện và sách song ngữ theo cấp độ với tra từ trực tiếp.',
        ),
        metricLabel: _l10n(
          context,
          en: 'Leveled books',
          vi: 'Sách theo cấp độ',
        ),
        metricIcon: Icons.auto_stories_rounded,
        ctaLabel: _l10n(context, en: 'Read', vi: 'Đọc ngay'),
        onTap: () => Navigator.of(context).pushNamed('/books'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-games'),
        scene: LexiIllustrationSceneType.gamesPractice,
        badgeLabel: _l10n(
          context,
          en: 'Challenge Arena',
          vi: 'Đấu trường Game',
        ),
        badgeIcon: Icons.sports_esports_rounded,
        title: _l10n(
          context,
          en: 'English Games',
          vi: 'Trò chơi Tiếng Anh',
        ),
        description: _l10n(
          context,
          en: 'Sharpen vocabulary, grammar, and speed through interactive mini-games.',
          vi: 'Rèn phản xạ từ vựng và ngữ pháp qua các mini-game tương tác.',
        ),
        metricLabel: _l10n(context, en: 'Earn XP', vi: 'Tích lũy XP'),
        metricIcon: Icons.emoji_events_rounded,
        ctaLabel: _l10n(context, en: 'Play', vi: 'Chơi ngay'),
        onTap: () => Navigator.of(context).pushNamed('/games'),
      ),
      _ShowcaseCardSpec(
        key: const ValueKey('showcase-card-lexi-ai'),
        scene: LexiIllustrationSceneType.lexiAi,
        badgeLabel: _l10n(context, en: 'AI Tutor', vi: 'Gia sư AI'),
        badgeIcon: Icons.auto_awesome_rounded,
        title: _l10n(
          context,
          en: 'Lexi AI Companion',
          vi: 'Trợ lý Lexi AI',
        ),
        description: _l10n(
          context,
          en: 'Chat naturally with Lexi for instant explanations, examples, and roleplay.',
          vi: 'Trò chuyện cùng Lexi để giải thích ngữ pháp, ví dụ và nhập vai giao tiếp.',
        ),
        metricLabel: 'CEFR $cefr',
        metricIcon: Icons.chat_bubble_outline_rounded,
        ctaLabel: _l10n(context, en: 'Ask Lexi', vi: 'Hỏi Lexi'),
        onTap: () => Navigator.of(context).pushNamed('/lexi'),
      ),
    ];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        NebulaSectionHeader(
          title: _l10n(
            context,
            en: 'Explore Your Learning Universe',
            vi: 'Khám phá Vũ trụ Học tập',
          ),
          subtitle: _l10n(
            context,
            en: 'Jump into grammar, vocabulary, speaking, reading, games, and Lexi AI',
            vi: 'Chọn nhanh ngữ pháp, từ vựng, luyện nói, đọc sách, trò chơi và trợ lý Lexi AI',
          ),
          icon: u.isChristmasWinter
              ? Icons.ac_unit_rounded
              : Icons.auto_awesome_mosaic_rounded,
          accentColor: u.isChristmasWinter ? u.pineGreenText : u.teal,
          actionLabel: 'home.universeBrowseCourses'.tr(),
          onActionTap: () => Navigator.of(context).pushNamed('/courses'),
        ),
        const SizedBox(height: 14),
        LayoutBuilder(
          builder: (context, constraints) {
            final width = constraints.maxWidth;
            final columns = width >= 960
                ? 3
                : width >= 600
                ? 2
                : 1;
            const gap = 14.0;
            final illustrationHeight = columns == 1 ? 136.0 : 132.0;

            if (columns == 1) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                mainAxisSize: MainAxisSize.min,
                children: [
                  for (int i = 0; i < items.length; i++) ...[
                    if (i > 0) const SizedBox(height: gap),
                    _buildCard(
                      items[i],
                      illustrationHeight: illustrationHeight,
                    ),
                  ],
                ],
              );
            }

            final rows = <List<_ShowcaseCardSpec>>[];
            for (int i = 0; i < items.length; i += columns) {
              rows.add(
                items.sublist(i, (i + columns).clamp(0, items.length)),
              );
            }

            return Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              mainAxisSize: MainAxisSize.min,
              children: [
                for (int r = 0; r < rows.length; r++) ...[
                  if (r > 0) const SizedBox(height: gap),
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      for (int c = 0; c < columns; c++) ...[
                        if (c > 0) const SizedBox(width: gap),
                        if (c < rows[r].length)
                          Expanded(
                            child: _buildCard(
                              rows[r][c],
                              illustrationHeight: illustrationHeight,
                            ),
                          )
                        else
                          const Expanded(child: SizedBox.shrink()),
                      ],
                    ],
                  ),
                ],
              ],
            );
          },
        ),
      ],
    );
  }

  Widget _buildCard(
    _ShowcaseCardSpec item, {
    required double illustrationHeight,
  }) {
    return LexiIllustratedCard(
      key: item.key,
      scene: item.scene,
      badgeLabel: item.badgeLabel,
      badgeIcon: item.badgeIcon,
      title: item.title,
      description: item.description,
      metricLabel: item.metricLabel,
      metricIcon: item.metricIcon,
      ctaLabel: item.ctaLabel,
      illustrationHeight: illustrationHeight,
      titleMaxLines: 1,
      descriptionMaxLines: 2,
      onTap: item.onTap,
    );
  }
}

class _ShowcaseCardSpec {
  const _ShowcaseCardSpec({
    required this.key,
    required this.scene,
    required this.badgeLabel,
    required this.badgeIcon,
    required this.title,
    required this.description,
    required this.metricLabel,
    required this.metricIcon,
    required this.ctaLabel,
    required this.onTap,
  });

  final Key key;
  final LexiIllustrationSceneType scene;
  final String badgeLabel;
  final IconData badgeIcon;
  final String title;
  final String description;
  final String metricLabel;
  final IconData metricIcon;
  final String ctaLabel;
  final VoidCallback onTap;
}
