import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:lexilingo_app/core/widgets/app_back_button.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import 'login_page.dart';
import 'email_verification_pending_page.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

class RegisterPage extends StatefulWidget {
  const RegisterPage({super.key});

  @override
  State<RegisterPage> createState() => _RegisterPageState();
}

class _RegisterPageState extends State<RegisterPage> {
  final _formKey = GlobalKey<FormState>();
  final _fullNameController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();
  bool _isPasswordVisible = false;
  bool _isConfirmPasswordVisible = false;
  bool _acceptedTerms = false;
  bool _showTermsError = false;

  @override
  void dispose() {
    _fullNameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  String _deriveUsername(String fullName) {
    final normalized = fullName
        .trim()
        .toLowerCase()
        .replaceAll(RegExp(r'[^a-z0-9]+'), '_')
        .replaceAll(RegExp(r'^_+|_+$'), '');

    // Append a short numeric suffix to avoid "Username already taken" collisions
    // when multiple users share the same display name.
    final suffix = (DateTime.now().millisecondsSinceEpoch % 10000)
        .toString()
        .padLeft(4, '0');

    if (normalized.isNotEmpty) {
      return '${normalized}_$suffix';
    }

    return 'learner_${DateTime.now().millisecondsSinceEpoch}';
  }

  InputDecoration _inputDecoration({
    required BuildContext context,
    required String hint,
    required IconData icon,
    Widget? suffixIcon,
  }) {
    final u = context.universe;
    return InputDecoration(
      hintText: hint,
      prefixIcon: Icon(icon, color: u.textMuted),
      suffixIcon: suffixIcon,
      filled: true,
      fillColor: u.surface,
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(24),
        borderSide: BorderSide(color: u.borderSubtle),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(24),
        borderSide: BorderSide(color: u.borderSubtle),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(24),
        borderSide: BorderSide(color: u.teal, width: 1.6),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final theme = Theme.of(context);
    final textTheme = theme.textTheme;
    final u = context.universe;
    final isDark = theme.brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: u.isChristmasWinter ? Colors.transparent : (isDark ? u.canvas : Theme.of(context).colorScheme.surface),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final isWideDesktop = constraints.maxWidth >= 960;
            if (isWideDesktop) {
              return Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 1120),
                  child: Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 28,
                      vertical: 20,
                    ),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.center,
                      children: [
                        Expanded(
                          flex: 6,
                          child: SingleChildScrollView(
                            child: _buildDesktopStoryPanel(context, u),
                          ),
                        ),
                        const SizedBox(width: 36),
                        Expanded(
                          flex: 5,
                          child: Center(
                            child: ConstrainedBox(
                              constraints: const BoxConstraints(maxWidth: 460),
                              child: _buildRegisterFormScroll(
                                context: context,
                                authProvider: authProvider,
                                textTheme: textTheme,
                                u: u,
                                isDark: isDark,
                                showCompactHero: false,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              );
            }

            return Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 480),
                child: _buildRegisterFormScroll(
                  context: context,
                  authProvider: authProvider,
                  textTheme: textTheme,
                  u: u,
                  isDark: isDark,
                  showCompactHero: true,
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  Widget _buildDesktopStoryPanel(BuildContext context, UniverseTokens u) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final isWinter = u.isChristmasWinter;

    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          decoration: BoxDecoration(
            color: isWinter ? u.midnightBlue : u.surface,
            borderRadius: BorderRadius.circular(18),
            border: Border.all(
              color: isWinter
                  ? u.warmGold.withValues(alpha: 0.35)
                  : u.borderSubtle,
            ),
          ),
          child: Row(
            children: [
              OtterMascotWidget(
                expression: OtterExpression.encouraging,
                santaCostume: isWinter,
                size: 50,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isWinter
                          ? (isVi
                                ? 'Chào mừng tới mùa lễ hội!'
                                : 'Welcome to Winter Season!')
                          : 'LexiLingo Universe',
                      style: Theme.of(context).textTheme.labelMedium?.copyWith(
                        color: isWinter ? u.warmGold : u.tealText,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      isVi
                          ? 'Tạo tài khoản miễn phí cùng Lexi để lưu chuỗi ngày học.'
                          : 'Create a free account with Lexi to save your streak.',
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: isWinter ? u.heroTextPrimary : u.textPrimary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        LexiIllustratedCard(
          scene: LexiIllustrationSceneType.vocabTopic,
          illustrationAspectRatio: 16 / 9,
          badgeLabel: isWinter
              ? (isVi ? 'Phiên bản Mùa Đông' : 'Winter Edition')
              : (isVi ? 'Khởi đầu miễn phí' : 'Free Learner Account'),
          badgeIcon: isWinter
              ? Icons.ac_unit_rounded
              : Icons.rocket_launch_rounded,
          title: isVi
              ? 'Xây dựng vốn từ & phản xạ tiếng Anh mỗi ngày'
              : 'Build lasting English fluency every day',
          description: isVi
              ? 'Mở khóa lộ trình A1–C2, sổ tay ôn lỗi sai thông minh, bảng xếp hạng và gia sư AI Lexi 24/7.'
              : 'Unlock A1–C2 guided courses, your Mistake Notebook, streaks & leaderboards, and 24/7 Lexi AI coaching.',
          metricLabel: isVi ? 'Miễn phí bắt đầu' : 'Free to Start',
          metricIcon: Icons.verified_rounded,
          ctaLabel: null,
          cues: const [
            LexiIllustrationCue(
              label: 'Health • Tech',
              icon: Icons.style_rounded,
              tone: LexiCueTone.teal,
              alignment: Alignment.topLeft,
            ),
            LexiIllustrationCue(
              label: 'SRS + XP',
              icon: Icons.bolt_rounded,
              tone: LexiCueTone.amber,
              alignment: Alignment.bottomRight,
            ),
          ],
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: _RegisterMiniHighlight(
                scene: LexiIllustrationSceneType.lexiAi,
                title: isVi ? 'Gia sư AI Lexi' : 'Lexi AI Tutor',
                subtitle: isVi
                    ? 'Sửa ngữ pháp & phát âm'
                    : 'Live grammar & voice tips',
                tokens: u,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _RegisterMiniHighlight(
                scene: LexiIllustrationSceneType.emptyOrbit,
                title: isVi ? 'Kiểm tra đầu vào' : 'Placement Orbit',
                subtitle: isVi
                    ? 'Đánh giá 6 kỹ năng CEFR'
                    : '6-skill CEFR checkup',
                tokens: u,
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildRegisterFormScroll({
    required BuildContext context,
    required AuthProvider authProvider,
    required TextTheme textTheme,
    required UniverseTokens u,
    required bool isDark,
    required bool showCompactHero,
  }) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final isKeyboardOpen = MediaQuery.of(context).viewInsets.bottom > 0;
    final linkColor = isDark
        ? AppColors.accentMint
        : Theme.of(context).colorScheme.primary;
    final isWinter = u.isChristmasWinter;

    return SingleChildScrollView(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
      child: Container(
        padding: isWinter
            ? const EdgeInsets.symmetric(horizontal: 20, vertical: 20)
            : EdgeInsets.zero,
        decoration: isWinter
            ? BoxDecoration(
                color: (isDark ? u.surface : Colors.white).withValues(alpha: 0.94),
                borderRadius: BorderRadius.circular(24),
                border: Border.all(color: u.borderSubtle),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: isDark ? 0.25 : 0.08),
                    blurRadius: 18,
                    offset: const Offset(0, 8),
                  ),
                ],
              )
            : null,
        child: Form(
          key: _formKey,
          child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                AppBackButton(
                  onPressed: () {
                    if (Navigator.of(context).canPop()) {
                      Navigator.of(context).pop();
                      return;
                    }
                    Navigator.of(context).pushReplacement(
                      MaterialPageRoute(
                        builder: (_) => const LoginPage(),
                      ),
                    );
                  },
                  icon: Icons.arrow_back,
                ),
                Expanded(
                  child: Text(
                    'auth.createAccount'.tr(),
                    textAlign: TextAlign.center,
                    style: textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w700,
                      color: u.textPrimary,
                    ),
                  ),
                ),
                const SizedBox(width: 48),
              ],
            ),
            if (showCompactHero && !isKeyboardOpen) ...[
              const SizedBox(height: 12),
              LexiIllustratedBanner(
                scene: LexiIllustrationSceneType.vocabTopic,
                compact: true,
                illustrationWidth: 148,
                illustrationHeight: 96,
                badgeLabel: u.isChristmasWinter
                    ? (isVi ? 'Lexi Mùa Đông' : 'Lexi Winter')
                    : (isVi ? 'Tài khoản LexiLingo' : 'LexiLingo Account'),
                badgeIcon: u.isChristmasWinter
                    ? Icons.ac_unit_rounded
                    : Icons.auto_awesome_rounded,
                title: 'auth.startJourney'.tr(),
                description: 'auth.joinLearners'.tr(),
                trailing: OtterMascotWidget(
                  expression: OtterExpression.encouraging,
                  santaCostume: u.isChristmasWinter,
                  size: 36,
                ),
                cues: const [
                  LexiIllustrationCue(
                    label: 'A1–C2',
                    icon: Icons.school_rounded,
                    tone: LexiCueTone.teal,
                    alignment: Alignment.topRight,
                  ),
                ],
              ),
              const SizedBox(height: 22),
            ] else ...[
              const SizedBox(height: 20),
              Text(
                'auth.startJourney'.tr(),
                style: textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w700,
                  color: u.textPrimary,
                  height: 1.1,
                ),
              ),
              const SizedBox(height: 12),
              Text(
                'auth.joinLearners'.tr(),
                style: textTheme.titleMedium?.copyWith(
                  color: u.textSecondary,
                  height: 1.35,
                ),
              ),
              const SizedBox(height: 30),
            ],

                    Text(
                      'auth.fullName'.tr(),
                      style: textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: _fullNameController,
                      textInputAction: TextInputAction.next,
                      decoration: _inputDecoration(
                        context: context,
                        hint: 'auth.enterYourName'.tr(),
                        icon: Icons.person_outline,
                      ),
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'auth.pleaseEnterName'.tr();
                        }
                        if (value.trim().length < 2) {
                          return 'auth.nameMinLength'.tr();
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 20),
                    Text(
                      'auth.email'.tr(),
                      style: textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: _emailController,
                      keyboardType: TextInputType.emailAddress,
                      textInputAction: TextInputAction.next,
                      decoration: _inputDecoration(
                        context: context,
                        hint: 'auth.emailHint'.tr(),
                        icon: Icons.mail_outline,
                      ),
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'auth.pleaseEnterEmail'.tr();
                        }
                        if (!RegExp(
                          r'^[^@\s]+@[^@\s]+\.[^@\s]+$',
                        ).hasMatch(value.trim())) {
                          return 'auth.invalidEmail'.tr();
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 20),
                    Text(
                      'auth.password'.tr(),
                      style: textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: _passwordController,
                      obscureText: !_isPasswordVisible,
                      textInputAction: TextInputAction.next,
                      decoration: _inputDecoration(
                        context: context,
                        hint: 'auth.createPassword'.tr(),
                        icon: Icons.lock_outline,
                        suffixIcon: IconButton(
                          onPressed: () {
                            setState(() {
                              _isPasswordVisible = !_isPasswordVisible;
                            });
                          },
                          icon: Icon(
                            _isPasswordVisible
                                ? Icons.visibility_outlined
                                : Icons.visibility_off_outlined,
                          ),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'auth.pleaseEnterPassword'.tr();
                        }
                        if (value.length < 8) {
                          return 'auth.passwordMinLength'.tr();
                        }
                        if (!RegExp(r'[A-Z]').hasMatch(value)) {
                          return 'auth.passwordNeedsUppercase'.tr();
                        }
                        if (!RegExp(r'[a-z]').hasMatch(value)) {
                          return 'auth.passwordNeedsLowercase'.tr();
                        }
                        if (!RegExp(r'[0-9]').hasMatch(value)) {
                          return 'auth.passwordNeedsNumber'.tr();
                        }
                        if (!RegExp(
                          r'[!@#\$%^&*(),.?":{}|<>_\-+=\[\]\\/~`]',
                        ).hasMatch(value)) {
                          return 'auth.passwordNeedsSpecial'.tr();
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 20),
                    TextFormField(
                      controller: _confirmPasswordController,
                      obscureText: !_isConfirmPasswordVisible,
                      textInputAction: TextInputAction.done,
                      decoration: _inputDecoration(
                        context: context,
                        hint: 'auth.confirmYourPassword'.tr(),
                        icon: Icons.lock_outline,
                        suffixIcon: IconButton(
                          onPressed: () {
                            setState(() {
                              _isConfirmPasswordVisible =
                                  !_isConfirmPasswordVisible;
                            });
                          },
                          icon: Icon(
                            _isConfirmPasswordVisible
                                ? Icons.visibility_outlined
                                : Icons.visibility_off_outlined,
                          ),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'auth.pleaseConfirmPassword'.tr();
                        }
                        if (value != _passwordController.text) {
                          return 'auth.passwordMismatch'.tr();
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Checkbox(
                          value: _acceptedTerms,
                          onChanged: (value) {
                            setState(() {
                              _acceptedTerms = value ?? false;
                              if (_acceptedTerms) {
                                _showTermsError = false;
                              }
                            });
                          },
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(6),
                          ),
                          side: const BorderSide(color: Color(0xFFB8C7D9)),
                        ),
                        Expanded(
                          child: Padding(
                            padding: const EdgeInsets.only(top: 12),
                            child: RichText(
                              text: TextSpan(
                                style: textTheme.bodyLarge?.copyWith(
                                  color: u.textSecondary,
                                ),
                                children: [
                                  TextSpan(text: 'auth.termsPrefix'.tr()),
                                  TextSpan(
                                    text: 'auth.termsOfService'.tr(),
                                    style: TextStyle(
                                      color: linkColor,
                                      fontWeight: FontWeight.w700,
                                    ),
                                  ),
                                  TextSpan(text: 'auth.termsAnd'.tr()),
                                  TextSpan(
                                    text: 'auth.privacyPolicy'.tr(),
                                    style: TextStyle(
                                      color: linkColor,
                                      fontWeight: FontWeight.w700,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                    if (_showTermsError) ...[
                      const SizedBox(height: 4),
                      Text(
                        'auth.pleaseAcceptTerms'.tr(),
                        style: textTheme.bodyMedium?.copyWith(
                          color: Colors.red.shade700,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],

                    const SizedBox(height: 16),
                    SizedBox(
                      height: 58,
                      child: ElevatedButton(
                        onPressed: authProvider.isLoading
                            ? null
                            : () async {
                                final isValid =
                                    _formKey.currentState?.validate() ?? false;
                                if (!isValid) {
                                  return;
                                }

                                if (!_acceptedTerms) {
                                  setState(() {
                                    _showTermsError = true;
                                  });
                                  return;
                                }

                                final nav = Navigator.of(context);
                                await authProvider.register(
                                  email: _emailController.text.trim(),
                                  username: _deriveUsername(
                                    _fullNameController.text,
                                  ),
                                  password: _passwordController.text,
                                  displayName: _fullNameController.text.trim(),
                                );

                                // Production requires the email-verification
                                // page. Local development can auto-verify when
                                // SMTP is intentionally unavailable.
                                if (authProvider.errorMessage == null &&
                                    context.mounted) {
                                  if (authProvider
                                      .registrationRequiresVerification) {
                                    nav.pushReplacement(
                                      MaterialPageRoute(
                                        builder: (_) =>
                                            EmailVerificationPendingPage(
                                              email: _emailController.text
                                                  .trim(),
                                            ),
                                      ),
                                    );
                                  } else {
                                    ScaffoldMessenger.of(context).showSnackBar(
                                      SnackBar(
                                        content: Text(
                                          'auth.registrationReadyToLogin'.tr(),
                                        ),
                                      ),
                                    );
                                    if (nav.canPop()) {
                                      nav.pop();
                                    } else {
                                      nav.pushReplacement(
                                        MaterialPageRoute(
                                          builder: (_) => const LoginPage(),
                                        ),
                                      );
                                    }
                                  }
                                }
                              },
                        style: ElevatedButton.styleFrom(
                          backgroundColor: u.isChristmasWinter
                              ? u.christmasRed
                              : u.teal,
                          foregroundColor: u.isChristmasWinter
                              ? Colors.white
                              : u.onTeal,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(28),
                          ),
                          elevation: 0,
                        ),
                        child: authProvider.isLoading
                            ? const SizedBox(
                                height: 20,
                                width: 20,
                                child: LottieLoadingWidget.tiny(),
                              )
                            : Text(
                                'auth.createAccount'.tr(),
                                style: const TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.w800,
                                ),
                              ),
                      ),
                    ),

                    const SizedBox(height: 28),
                    Row(
                      children: [
                        const Expanded(
                          child: Divider(color: Color(0xFFD7DEE7)),
                        ),
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 12),
                          child: Text(
                            'auth.orContinueWith'.tr(),
                            style: textTheme.labelLarge?.copyWith(
                              color: u.textSecondary,
                              fontWeight: FontWeight.w700,
                              letterSpacing: 0.5,
                            ),
                          ),
                        ),
                        const Expanded(
                          child: Divider(color: Color(0xFFD7DEE7)),
                        ),
                      ],
                    ),

                    const SizedBox(height: 18),
                    SizedBox(
                      height: 58,
                      child: OutlinedButton.icon(
                        onPressed: authProvider.isLoading
                            ? null
                            : () async {
                                await authProvider.signInWithGoogle();
                              },
                        icon: const Icon(Icons.g_mobiledata, size: 30),
                        label: Text(
                          'auth.continueWithGoogle'.tr(),
                          style: TextStyle(
                            color: u.textPrimary,
                            fontWeight: FontWeight.w700,
                            fontSize: 18,
                          ),
                        ),
                        style: OutlinedButton.styleFrom(
                          backgroundColor: u.surface,
                          side: BorderSide(color: u.borderSubtle),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(28),
                          ),
                        ),
                      ),
                    ),

                    const SizedBox(height: 28),
                    Center(
                      child: Wrap(
                        children: [
                          Text(
                            'auth.alreadyHaveAccount'.tr(),
                            style: textTheme.titleMedium?.copyWith(
                              color: u.textSecondary,
                            ),
                          ),
                          GestureDetector(
                            onTap: () {
                              if (Navigator.of(context).canPop()) {
                                Navigator.of(context).pop();
                                return;
                              }
                              Navigator.of(context).pushReplacement(
                                MaterialPageRoute(
                                  builder: (_) => const LoginPage(),
                                ),
                              );
                            },
                            child: Text(
                              'auth.login'.tr(),
                              style: textTheme.titleMedium?.copyWith(
                                color: linkColor,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),

                    if (authProvider.errorMessage != null) ...[
                      const SizedBox(height: 16),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: const Color(0xFFFFF3F3),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: const Color(0xFFFFCFCF)),
                        ),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Icon(
                              Icons.error_outline,
                              color: AppColors.errorBright,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: SelectableText(
                                authProvider.errorMessage!,
                                style: const TextStyle(
                                  color: AppColors.errorDark,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                    if (kIsWeb) const SizedBox(height: 24),
                  ],
                ),
              ),
            ),
    );
  }
}

class _RegisterMiniHighlight extends StatelessWidget {
  const _RegisterMiniHighlight({
    required this.scene,
    required this.title,
    required this.subtitle,
    required this.tokens,
  });

  final LexiIllustrationSceneType scene;
  final String title;
  final String subtitle;
  final UniverseTokens tokens;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: tokens.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: tokens.borderSubtle),
      ),
      child: Row(
        children: [
          SizedBox(
            width: 58,
            child: LexiLearningIllustration(
              scene: scene,
              height: 50,
              showDefaultCues: false,
              borderRadius: BorderRadius.circular(12),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  title,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                    color: tokens.textPrimary,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  subtitle,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: 11.5,
                    color: tokens.textSecondary,
                    height: 1.25,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
