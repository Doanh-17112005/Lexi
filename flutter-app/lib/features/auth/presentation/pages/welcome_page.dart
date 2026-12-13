import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/language_switcher_button.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

/// Get Started page for first-time visitors before authentication.
class WelcomePage extends StatefulWidget {
  final VoidCallback onGetStarted;
  final VoidCallback onSkip;
  final VoidCallback? onTryAsGuest;
  final String? userName;

  const WelcomePage({
    super.key,
    required this.onGetStarted,
    required this.onSkip,
    this.onTryAsGuest,
    this.userName,
  });

  @override
  State<WelcomePage> createState() => _WelcomePageState();
}

class _WelcomePageState extends State<WelcomePage>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 900),
    )..forward();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

    return Scaffold(
      backgroundColor: u.scaffoldBackground,
      body: SafeArea(
        child: Center(
          child: FadeTransition(
            opacity: CurvedAnimation(
              parent: _controller,
              curve: Curves.easeOut,
            ),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 480),
              child: Column(
                children: [
                  Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 12,
                    ),
                    child: Row(
                      children: [
                        GestureDetector(
                          onTap: () =>
                              LanguageSwitcherButton.showLanguageSheet(context),
                          child: Container(
                            height: 40,
                            width: 40,
                            decoration: BoxDecoration(
                              color: u.tealContainer,
                              borderRadius: BorderRadius.circular(12),
                              border: Border.all(
                                color: u.teal.withValues(alpha: 0.25),
                              ),
                            ),
                            child: Icon(
                              Icons.language,
                              color: u.tealText,
                            ),
                          ),
                        ),
                        Expanded(
                          child: Center(
                            child: Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 5,
                              ),
                              decoration: BoxDecoration(
                                color: Colors.white,
                                borderRadius: BorderRadius.circular(999),
                                border: Border.all(color: u.borderSubtle),
                              ),
                              child: Image.asset(
                                'assets/out-app/lexilingo-logo.png',
                                height: 28,
                                fit: BoxFit.contain,
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(width: 40),
                      ],
                    ),
                  ),
                  Expanded(
                    child: SingleChildScrollView(
                      padding: const EdgeInsets.fromLTRB(16, 4, 16, 20),
                      child: Column(
                        children: [
                          Container(
                            width: double.infinity,
                            padding: const EdgeInsets.all(14),
                            decoration: BoxDecoration(
                              color: isWinter ? u.midnightBlue : u.heroSurface,
                              borderRadius: BorderRadius.circular(24),
                              border: Border.all(
                                color: isWinter
                                    ? u.warmGold.withValues(alpha: 0.4)
                                    : u.heroSurfaceBorder,
                                width: 1.5,
                              ),
                            ),
                            child: Column(
                              children: [
                                Row(
                                  children: [
                                    OtterMascotWidget(
                                      expression: OtterExpression.happy,
                                      santaCostume: isWinter,
                                      size: 72,
                                    ),
                                    const SizedBox(width: 14),
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment:
                                            CrossAxisAlignment.start,
                                        children: [
                                          Container(
                                            padding: const EdgeInsets.symmetric(
                                              horizontal: 9,
                                              vertical: 4,
                                            ),
                                            decoration: BoxDecoration(
                                              color: (isWinter
                                                      ? u.warmGold
                                                      : u.teal)
                                                  .withValues(alpha: 0.18),
                                              borderRadius:
                                                  BorderRadius.circular(999),
                                            ),
                                            child: Text(
                                              isWinter
                                                  ? (isVi
                                                        ? 'Lexi Mùa Đông'
                                                        : 'Lexi Winter Edition')
                                                  : 'LexiLingo Universe',
                                              style: theme.textTheme.labelSmall
                                                  ?.copyWith(
                                                    color: isWinter
                                                        ? u.warmGold
                                                        : u.teal,
                                                    fontWeight: FontWeight.w700,
                                                  ),
                                            ),
                                          ),
                                          const SizedBox(height: 6),
                                          Text(
                                            isVi
                                                ? 'Học tiếng Anh cùng Lexi'
                                                : 'Learn English with Lexi',
                                            style: theme.textTheme.titleMedium
                                                ?.copyWith(
                                                  color: u.heroTextPrimary,
                                                  fontWeight: FontWeight.w800,
                                                ),
                                          ),
                                          const SizedBox(height: 2),
                                          Text(
                                            isVi
                                                ? 'Lộ trình CEFR A1–C2, SRS & luyện nói AI'
                                                : 'CEFR A1–C2 paths, SRS & AI speaking coach',
                                            style: theme.textTheme.bodySmall
                                                ?.copyWith(
                                                  color: u.heroTextSecondary,
                                                ),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                                const SizedBox(height: 12),
                                LexiIllustratedBanner(
                                  scene: LexiIllustrationSceneType.lexiAi,
                                  compact: true,
                                  title: isVi
                                      ? 'Gia sư AI đồng hành mỗi ngày'
                                      : 'Your Daily AI English Companion',
                                  description: isVi
                                      ? 'Luyện phát âm, hội thoại chủ đề và ghi nhớ từ vựng thông minh.'
                                      : 'Practice pronunciation, topic dialogues, and smart vocabulary recall.',
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(height: 20),
                          Text(
                            'onboarding.welcome'.tr(),
                            textAlign: TextAlign.center,
                            style: theme.textTheme.headlineMedium?.copyWith(
                              fontWeight: FontWeight.bold,
                              color: u.textPrimary,
                            ),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            'app.tagline'.tr(),
                            textAlign: TextAlign.center,
                            style: theme.textTheme.bodyLarge?.copyWith(
                              color: u.textSecondary,
                            ),
                          ),
                          const SizedBox(height: 24),
                          SizedBox(
                            width: double.infinity,
                            height: 56,
                            child: ElevatedButton.icon(
                              onPressed: widget.onGetStarted,
                              icon: const Icon(Icons.arrow_forward),
                              label: Text(
                                'onboarding.getStarted'.tr(),
                                style: const TextStyle(
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              style: ElevatedButton.styleFrom(
                                backgroundColor: isWinter
                                    ? u.christmasRed
                                    : u.teal,
                                foregroundColor: isWinter
                                    ? Colors.white
                                    : u.onTeal,
                                shape: RoundedRectangleBorder(
                                  borderRadius: BorderRadius.circular(14),
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(height: 12),
                          SizedBox(
                            width: double.infinity,
                            height: 56,
                            child: OutlinedButton(
                              onPressed: widget.onSkip,
                              style: OutlinedButton.styleFrom(
                                foregroundColor: u.textPrimary,
                                side: BorderSide(color: u.borderStrong),
                                shape: RoundedRectangleBorder(
                                  borderRadius: BorderRadius.circular(14),
                                ),
                              ),
                              child: Text(
                                'auth.alreadyHaveAccount'.tr(),
                                style: const TextStyle(
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                          ),
                          if (widget.onTryAsGuest != null) ...[
                            const SizedBox(height: 8),
                            TextButton.icon(
                              onPressed: widget.onTryAsGuest,
                              icon: const Icon(Icons.explore_outlined),
                              label: const Text(
                                'Học thử không cần đăng nhập',
                                style: TextStyle(fontWeight: FontWeight.w600),
                              ),
                            ),
                          ],
                          const SizedBox(height: 28),
                          Wrap(
                            alignment: WrapAlignment.center,
                            spacing: 20,
                            runSpacing: 12,
                            children: [
                              _buildStatItem(
                                context,
                                'onboarding.activeUsers'.tr(),
                                '50k+',
                              ),
                              _buildStatItem(
                                context,
                                'onboarding.dailyLessons'.tr(),
                                '12k+',
                              ),
                            ],
                          ),
                          const SizedBox(height: 14),
                          Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              _buildAvatar(
                                u.tealContainer,
                                u.tealText,
                                'A',
                              ),
                              Transform.translate(
                                offset: const Offset(-10, 0),
                                child: _buildAvatar(
                                  u.violetContainer,
                                  u.violetText,
                                  'M',
                                ),
                              ),
                              Transform.translate(
                                offset: const Offset(-20, 0),
                                child: _buildAvatar(
                                  u.amberContainer,
                                  u.amberText,
                                  'L',
                                ),
                              ),
                              Flexible(
                                child: Text(
                                  'onboarding.globalCommunity'.tr(),
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: theme.textTheme.bodySmall?.copyWith(
                                    color: u.textMuted,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildStatItem(BuildContext context, String label, String value) {
    final theme = Theme.of(context);
    final u = context.universe;

    return Column(
      children: [
        Text(
          label,
          style: theme.textTheme.labelSmall?.copyWith(color: u.textMuted),
        ),
        const SizedBox(height: 4),
        Text(
          value,
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.bold,
            color: u.textPrimary,
          ),
        ),
      ],
    );
  }

  Widget _buildAvatar(Color bg, Color fg, String initial) {
    return Container(
      width: 32,
      height: 32,
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(
          color: Theme.of(context).colorScheme.surface,
          width: 1.5,
        ),
      ),
      child: Center(
        child: Text(
          initial,
          style: TextStyle(
            color: fg,
            fontSize: 12,
            fontWeight: FontWeight.w800,
          ),
        ),
      ),
    );
  }
}
