import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

class OnboardingAnswers {
  final String goal;
  final String level;
  final String interest;

  const OnboardingAnswers({
    required this.goal,
    required this.level,
    required this.interest,
  });

  Map<String, dynamic> toJson() {
    return {'goal': goal, 'level': level, 'interest': interest};
  }
}

class OnboardingPage extends StatefulWidget {
  final Future<void> Function(OnboardingAnswers answers) onComplete;

  const OnboardingPage({super.key, required this.onComplete});

  @override
  State<OnboardingPage> createState() => _OnboardingPageState();
}

class _OnboardingPageState extends State<OnboardingPage> {
  final PageController _pageController = PageController();

  int _currentPage = 0;
  bool _isSubmitting = false;

  String _selectedGoal = 'career';
  String _selectedLevel = 'A1';
  String _selectedInterest = 'daily-life';

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  Future<void> _goNext() async {
    if (_currentPage < 2) {
      await _pageController.nextPage(
        duration: const Duration(milliseconds: 280),
        curve: Curves.easeOutCubic,
      );
      return;
    }

    setState(() => _isSubmitting = true);
    try {
      await widget.onComplete(
        OnboardingAnswers(
          goal: _selectedGoal,
          level: _selectedLevel,
          interest: _selectedInterest,
        ),
      );
    } finally {
      if (mounted) setState(() => _isSubmitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final primaryAccent = isWinter ? u.christmasRed : u.teal;
    final primaryFg = isWinter ? Colors.white : u.onTeal;

    return Scaffold(
      backgroundColor: u.scaffoldBackground,
      body: SafeArea(
        child: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 760),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 20),
              child: Column(
                children: [
                  Row(
                    children: [
                      OtterMascotWidget(
                        expression: OtterExpression.encouraging,
                        santaCostume: isWinter,
                        size: 42,
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Text(
                          'onboarding.personalizeTitle'.tr(),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: theme.textTheme.titleLarge?.copyWith(
                            fontWeight: FontWeight.w700,
                            color: u.textPrimary,
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Text(
                        '${_currentPage + 1}/3',
                        style: theme.textTheme.labelLarge?.copyWith(
                          color: u.textMuted,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(999),
                    child: LinearProgressIndicator(
                      value: (_currentPage + 1) / 3,
                      minHeight: 8,
                      backgroundColor: u.surfaceAlt,
                      valueColor: AlwaysStoppedAnimation(u.teal),
                    ),
                  ),
                  const SizedBox(height: 18),
                  Expanded(
                    child: PageView(
                      controller: _pageController,
                      physics: const NeverScrollableScrollPhysics(),
                      onPageChanged: (index) {
                        setState(() => _currentPage = index);
                      },
                      children: [
                        _buildGoalGridStep(
                          context: context,
                          title: 'onboarding.goalQuestion'.tr(),
                          subtitle: 'onboarding.goalSubtitle'.tr(),
                          value: _selectedGoal,
                          onSelected: (value) {
                            setState(() => _selectedGoal = value);
                          },
                        ),
                        _buildChoiceStep(
                          context: context,
                          title: 'onboarding.levelQuestion'.tr(),
                          subtitle: 'onboarding.levelSubtitle'.tr(),
                          value: _selectedLevel,
                          options: [
                            _OnboardingOption(
                              'A1',
                              'onboarding.levelA1'.tr(),
                              Icons.child_care_rounded,
                            ),
                            _OnboardingOption(
                              'A2',
                              'onboarding.levelA2'.tr(),
                              Icons.directions_walk_rounded,
                            ),
                            _OnboardingOption(
                              'B1',
                              'onboarding.levelB1'.tr(),
                              Icons.directions_run_rounded,
                            ),
                            _OnboardingOption(
                              'B2',
                              'onboarding.levelB2'.tr(),
                              Icons.directions_bike_rounded,
                            ),
                            _OnboardingOption(
                              'C1',
                              'onboarding.levelC1'.tr(),
                              Icons.workspace_premium_rounded,
                            ),
                          ],
                          onSelected: (value) {
                            setState(() => _selectedLevel = value);
                          },
                        ),
                        _buildChoiceStep(
                          context: context,
                          title: 'onboarding.interestQuestion'.tr(),
                          subtitle: 'onboarding.interestSubtitle'.tr(),
                          value: _selectedInterest,
                          options: [
                            _OnboardingOption(
                              'daily-life',
                              'onboarding.interestDailyLife'.tr(),
                              Icons.coffee_rounded,
                            ),
                            _OnboardingOption(
                              'technology',
                              'onboarding.interestTechnology'.tr(),
                              Icons.computer_rounded,
                            ),
                            _OnboardingOption(
                              'culture',
                              'onboarding.interestCulture'.tr(),
                              Icons.palette_rounded,
                            ),
                            _OnboardingOption(
                              'career',
                              'onboarding.interestCareer'.tr(),
                              Icons.business_center_rounded,
                            ),
                          ],
                          onSelected: (value) {
                            setState(() => _selectedInterest = value);
                          },
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 8),
                  SizedBox(
                    width: double.infinity,
                    height: 54,
                    child: ElevatedButton(
                      onPressed: _isSubmitting ? null : _goNext,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: primaryAccent,
                        foregroundColor: primaryFg,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      child: _isSubmitting
                          ? const SizedBox(
                              width: 20,
                              height: 20,
                              child: LottieLoadingWidget.tiny(),
                            )
                          : Text(
                              _currentPage < 2
                                  ? 'onboarding.continueBtn'.tr()
                                  : 'onboarding.createPlan'.tr(),
                              style: const TextStyle(
                                fontWeight: FontWeight.bold,
                              ),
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

  Widget _buildGoalGridStep({
    required BuildContext context,
    required String title,
    required String subtitle,
    required String value,
    required ValueChanged<String> onSelected,
  }) {
    final theme = Theme.of(context);
    final u = context.universe;
    final selectedBorderColor = u.isChristmasWinter ? u.christmasRed : u.teal;

    final goals = [
      (
        id: 'career',
        label: 'onboarding.goalCareer'.tr(),
        icon: Icons.work_outline_rounded,
        scene: LexiIllustrationSceneType.speaking,
      ),
      (
        id: 'travel',
        label: 'onboarding.goalTravel'.tr(),
        icon: Icons.flight_takeoff_rounded,
        scene: LexiIllustrationSceneType.vocabTopic,
      ),
      (
        id: 'exam',
        label: 'onboarding.goalExams'.tr(),
        icon: Icons.menu_book_rounded,
        scene: LexiIllustrationSceneType.grammarCefr,
      ),
      (
        id: 'culture',
        label: 'onboarding.goalCulture'.tr(),
        icon: Icons.theater_comedy_rounded,
        scene: LexiIllustrationSceneType.booksLibrary,
      ),
    ];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SizedBox(height: 16),
        Text(
          title,
          textAlign: TextAlign.center,
          style: theme.textTheme.headlineMedium?.copyWith(
            fontWeight: FontWeight.bold,
            fontSize: 28,
            color: u.textPrimary,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          subtitle,
          textAlign: TextAlign.center,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: u.textSecondary,
            fontSize: 15,
          ),
        ),
        const SizedBox(height: 24),
        Expanded(
          child: GridView.builder(
            physics: const BouncingScrollPhysics(),
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 2,
              crossAxisSpacing: 16,
              mainAxisSpacing: 16,
              childAspectRatio: 1.0,
            ),
            itemCount: goals.length,
            itemBuilder: (context, index) {
              final goal = goals[index];
              final isSelected = value == goal.id;

              return GestureDetector(
                onTap: () => onSelected(goal.id),
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 300),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(
                      color: isSelected ? selectedBorderColor : u.borderSubtle,
                      width: isSelected ? 2.5 : 1.2,
                    ),
                    boxShadow: isSelected
                        ? [
                            BoxShadow(
                              color: selectedBorderColor.withValues(alpha: 0.28),
                              blurRadius: 12,
                              offset: const Offset(0, 4),
                            ),
                          ]
                        : null,
                  ),
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(14),
                    child: Stack(
                      fit: StackFit.expand,
                      children: [
                        LexiLearningIllustration(
                          scene: goal.scene,
                          showDefaultCues: false,
                          borderRadius: BorderRadius.circular(14),
                        ),
                        Container(
                          decoration: BoxDecoration(
                            gradient: LinearGradient(
                              begin: Alignment.bottomCenter,
                              end: Alignment.topCenter,
                              colors: [
                                Colors.black.withValues(alpha: 0.78),
                                Colors.black.withValues(alpha: 0.0),
                              ],
                              stops: const [0.0, 0.62],
                            ),
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.all(16.0),
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.end,
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              AnimatedOpacity(
                                duration: const Duration(milliseconds: 300),
                                opacity: isSelected ? 1.0 : 0.0,
                                child: Icon(
                                  goal.icon,
                                  color: u.isChristmasWinter
                                      ? u.warmGold
                                      : u.teal,
                                  size: 28,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                goal.label,
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildChoiceStep({
    required BuildContext context,
    required String title,
    required String subtitle,
    required String value,
    required List<_OnboardingOption> options,
    required ValueChanged<String> onSelected,
  }) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SizedBox(height: 16),
        Text(
          title,
          textAlign: TextAlign.center,
          style: theme.textTheme.headlineMedium?.copyWith(
            fontWeight: FontWeight.bold,
            fontSize: 28,
            color: isDark ? Colors.white : AppColors.textDark,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          subtitle,
          textAlign: TextAlign.center,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: isDark ? Colors.white70 : AppColors.textGrey,
            fontSize: 15,
          ),
        ),
        const SizedBox(height: 32),
        Expanded(
          child: ListView.separated(
            physics: const BouncingScrollPhysics(),
            itemBuilder: (context, index) {
              final option = options[index];
              final selected = value == option.value;

              return GestureDetector(
                onTap: () => onSelected(option.value),
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 250),
                  padding: const EdgeInsets.symmetric(
                    horizontal: 20,
                    vertical: 18,
                  ),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(16),
                    color: selected
                        ? AppColors.accentMint.withValues(alpha: 0.1)
                        : (isDark
                              ? AppColors.surfaceDarkInput.withValues(
                                  alpha: 0.55,
                                )
                              : Colors.white),
                    border: Border.all(
                      color: selected
                          ? AppColors.accentMint
                          : (isDark
                                ? AppColors.textSlate.withValues(alpha: 0.5)
                                : AppColors.slate200),
                      width: selected ? 2 : 1.5,
                    ),
                    boxShadow: selected
                        ? [
                            BoxShadow(
                              color: AppColors.accentMint.withValues(
                                alpha: 0.2,
                              ),
                              blurRadius: 12,
                              offset: const Offset(0, 4),
                            ),
                          ]
                        : [
                            BoxShadow(
                              color: Colors.black.withValues(
                                alpha: isDark ? 0.2 : 0.02,
                              ),
                              blurRadius: 8,
                              offset: const Offset(0, 2),
                            ),
                          ],
                  ),
                  child: Row(
                    children: [
                      if (option.icon != null) ...[
                        Icon(
                          option.icon,
                          color: selected
                              ? AppColors.accentMint
                              : (isDark ? Colors.white54 : AppColors.textGrey),
                          size: 26,
                        ),
                        const SizedBox(width: 16),
                      ],
                      Expanded(
                        child: Text(
                          option.label,
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: selected
                                ? FontWeight.bold
                                : FontWeight.w500,
                            color: selected
                                ? (isDark ? Colors.white : AppColors.textDark)
                                : (isDark
                                      ? Colors.white70
                                      : AppColors.textSlate),
                            fontSize: 17,
                          ),
                        ),
                      ),
                      AnimatedScale(
                        scale: selected ? 1.1 : 1.0,
                        duration: const Duration(milliseconds: 200),
                        child: AnimatedContainer(
                          duration: const Duration(milliseconds: 200),
                          width: 24,
                          height: 24,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(
                              color: selected
                                  ? AppColors.accentMint
                                  : (isDark
                                        ? Colors.white24
                                        : const Color(0xFFCBD5E1)),
                              width: selected ? 6 : 2,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              );
            },
            separatorBuilder: (_, __) => const SizedBox(height: 16),
            itemCount: options.length,
          ),
        ),
      ],
    );
  }
}

class _OnboardingOption {
  final String value;
  final String label;
  final IconData? icon;

  const _OnboardingOption(this.value, this.label, [this.icon]);
}
