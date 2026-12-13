import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:lexilingo_app/core/widgets/language_switcher_button.dart';
import 'package:lexilingo_app/core/widgets/lottie_loading_widget.dart';
import 'package:lexilingo_app/core/widgets/app_back_button.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../providers/auth_provider.dart';
import 'email_verification_pending_page.dart';
import 'forgot_password_page.dart';
import 'register_page.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  static const int _maxFailedAttempts = 5;
  static const String _rememberPasswordKey = 'remember_password';
  static const String _savedEmailKey = 'saved_email';
  static const String _savedPasswordKey = 'saved_password';

  static const _secureStorage = FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _isPasswordVisible = false;
  bool _rememberPassword = false;
  int _failedAttempts = 0;

  bool get _isLockedAfterFailures => _failedAttempts >= _maxFailedAttempts;

  @override
  void initState() {
    super.initState();
    _loadSavedCredentials();
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  bool _isInvalidCredentialMessage(String? message) {
    if (message == null) return false;
    final normalized = message.toLowerCase();
    return normalized.contains('incorrect email or password') ||
        normalized.contains('invalid email or password') ||
        normalized.contains('auth_invalid') ||
        normalized.contains('email hoặc mật khẩu không đúng') ||
        normalized.contains('sai email hoặc mật khẩu') ||
        normalized.contains('mật khẩu không đúng');
  }

  bool _isEmailNotVerifiedMessage(String? message) {
    if (message == null) return false;
    final normalized = message.toLowerCase();
    return normalized.contains('not verified') ||
        normalized.contains('chưa được xác thực') ||
        normalized.contains('chưa xác thực');
  }

  Future<void> _loadSavedCredentials() async {
    final prefs = await SharedPreferences.getInstance();
    final remember = prefs.getBool(_rememberPasswordKey) ?? false;
    if (!remember) return;

    final savedEmail = prefs.getString(_savedEmailKey) ?? '';
    final savedPassword =
        await _secureStorage.read(key: _savedPasswordKey) ?? '';

    if (!mounted) return;
    setState(() {
      _rememberPassword = true;
      _emailController.text = savedEmail;
      _passwordController.text = savedPassword;
    });
  }

  Future<void> _persistCredentialPreference() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(_rememberPasswordKey, _rememberPassword);

    if (_rememberPassword) {
      await Future.wait([
        prefs.setString(_savedEmailKey, _emailController.text.trim()),
        _secureStorage.write(
          key: _savedPasswordKey,
          value: _passwordController.text,
        ),
      ]);
      return;
    }

    await Future.wait([
      prefs.remove(_savedEmailKey),
      _secureStorage.delete(key: _savedPasswordKey),
    ]);
  }

  Future<void> _openForgotPassword() async {
    await Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ForgotPasswordPage(
          initialEmail: _emailController.text.trim().isEmpty
              ? null
              : _emailController.text.trim(),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final canPop = Navigator.of(context).canPop();
    // Subscribe this route to locale changes so String.tr() labels refresh immediately.
    final localeCode = context.locale.languageCode;
    // Fit-to-screen scale: every `gap(full, compact)` call below smoothly
    // interpolates between its two values based on the *actual* usable
    // height (screen height minus safe-area insets minus the on-screen
    // keyboard, when open). This replaces a hard isCompact cutoff that only
    // looked at static screen height and never reacted to the keyboard —
    // which is exactly why the Google login button could end up pushed
    // below the fold while typing on shorter phones. Below `_tightHeight`
    // everything uses the tightest (compact) spacing already tuned to keep
    // the social-login row on screen; above `_roomyHeight` everything uses
    // full spacing; in between it scales continuously so it looks right on
    // every device size, not just two presets.
    const roomyHeight = 900.0;
    const tightHeight = 760.0;
    final mediaQuery = MediaQuery.of(context);
    final usableHeight =
        mediaQuery.size.height -
        mediaQuery.padding.top -
        mediaQuery.padding.bottom -
        mediaQuery.viewInsets.bottom;
    final isKeyboardOpen = mediaQuery.viewInsets.bottom > 0;
    final fitT = ((usableHeight - tightHeight) / (roomyHeight - tightHeight))
        .clamp(0.0, 1.0);
    double gap(double full, double compact) =>
        compact + (full - compact) * fitT;
    final logoHeight = gap(40, 32);
    final heroHeight = isKeyboardOpen ? 0.0 : gap(204, 146);

    final u = context.universe;
    return Scaffold(
      key: ValueKey<String>('login-page-$localeCode'),
      backgroundColor: u.scaffoldBackground,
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
                            child: _buildDesktopStoryPanel(context, isDark),
                          ),
                        ),
                        const SizedBox(width: 36),
                        Expanded(
                          flex: 5,
                          child: Center(
                            child: ConstrainedBox(
                              constraints: const BoxConstraints(maxWidth: 460),
                              child: _buildLoginFormScroll(
                                context: context,
                                authProvider: authProvider,
                                theme: theme,
                                isDark: isDark,
                                canPop: canPop,
                                gap: gap,
                                logoHeight: logoHeight,
                                heroHeight: 0,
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
                child: _buildLoginFormScroll(
                  context: context,
                  authProvider: authProvider,
                  theme: theme,
                  isDark: isDark,
                  canPop: canPop,
                  gap: gap,
                  logoHeight: logoHeight,
                  heroHeight: heroHeight,
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  Widget _buildDesktopStoryPanel(BuildContext context, bool isDark) {
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final isVi = Localizations.localeOf(context).languageCode == 'vi';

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
                expression: OtterExpression.happy,
                santaCostume: isWinter,
                size: 52,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isWinter
                          ? (isVi
                                ? 'Lexi Mùa Đông đã sẵn sàng'
                                : 'Lexi Winter Edition')
                          : 'LexiLingo Universe',
                      style: Theme.of(context).textTheme.labelMedium?.copyWith(
                        color: isWinter ? u.warmGold : u.tealText,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      isVi
                          ? 'Tiếp tục chuỗi học tập cùng trợ lý Lexi!'
                          : 'Keep your English streak going with Lexi!',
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
          scene: LexiIllustrationSceneType.lexiAi,
          illustrationAspectRatio: 16 / 9,
          badgeLabel: isWinter ? 'Christmas Winter' : 'LexiLingo Universe',
          badgeIcon: isWinter
              ? Icons.ac_unit_rounded
              : Icons.auto_awesome_rounded,
          title: isVi
              ? 'Học tiếng Anh thông minh cùng gia sư AI Lexi'
              : 'Learn English with Lexi, your AI companion',
          description: isVi
              ? 'Kết hợp lộ trình CEFR A1–C2, thẻ ghi nhớ SRS, hội thoại 68 chủ đề và phản hồi phát âm tức thì.'
              : 'Structured A1–C2 CEFR courses, spaced-repetition vocabulary, 68 real-world topics, and instant voice feedback.',
          metricLabel: isVi ? 'Đánh giá 6 kỹ năng' : '6-Skill Placement',
          metricIcon: Icons.explore_rounded,
          ctaLabel: null,
          cues: const [
            LexiIllustrationCue(
              label: 'AI Tutor',
              icon: Icons.smart_toy_rounded,
              tone: LexiCueTone.violet,
              alignment: Alignment.topLeft,
            ),
            LexiIllustrationCue(
              label: 'A1 → C2',
              icon: Icons.trending_up_rounded,
              tone: LexiCueTone.teal,
              alignment: Alignment.bottomRight,
            ),
          ],
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: _AuthMiniHighlightCard(
                scene: LexiIllustrationSceneType.vocabTopic,
                title: isVi ? 'Từ vựng theo chủ đề' : 'Topic Vocabulary',
                subtitle: isVi
                    ? 'Ôn tập SRS thông minh'
                    : 'Smart SRS flashcards',
                tokens: u,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _AuthMiniHighlightCard(
                scene: LexiIllustrationSceneType.emptyOrbit,
                title: isVi ? 'Lộ trình cá nhân' : 'Personal Orbit',
                subtitle: isVi
                    ? 'Đồng bộ tiến độ đa thiết bị'
                    : 'Cross-device progress sync',
                tokens: u,
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildLoginFormScroll({
    required BuildContext context,
    required AuthProvider authProvider,
    required ThemeData theme,
    required bool isDark,
    required bool canPop,
    required double Function(double, double) gap,
    required double logoHeight,
    required double heroHeight,
  }) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: 16,
                vertical: gap(8, 4),
              ),
              child: Container(
                padding: isWinter
                    ? const EdgeInsets.symmetric(horizontal: 20, vertical: 18)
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
                    // Top app bar
                    Row(
                      children: [
                        canPop
                            ? AppBackButton(
                                onPressed: () => Navigator.of(context).pop(),
                                icon: Icons.arrow_back,
                                color: u.textPrimary,
                              )
                            : const SizedBox(width: 48),
                        Expanded(
                          child: Center(
                            child: Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 10,
                                vertical: 4,
                              ),
                              decoration: BoxDecoration(
                                color: Colors.white,
                                borderRadius: BorderRadius.circular(999),
                                border: Border.all(color: u.borderSubtle),
                              ),
                              child: Image.asset(
                                'assets/out-app/lexilingo-logo.png',
                                height: (logoHeight * 0.78).clamp(22.0, 32.0),
                                fit: BoxFit.contain,
                              ),
                            ),
                          ),
                        ),
                        const LanguageSwitcherButton(),
                      ],
                    ),

                    if (heroHeight > 0) ...[
                      SizedBox(height: gap(8, 4)),
                      Stack(
                        children: [
                          LexiLearningIllustration(
                            scene: LexiIllustrationSceneType.lexiAi,
                            height: heroHeight,
                            borderRadius: BorderRadius.circular(18),
                            cues: [
                              LexiIllustrationCue(
                                label: isVi ? 'Gia sư AI' : 'AI Tutor',
                                icon: Icons.auto_awesome_rounded,
                                tone: LexiCueTone.violet,
                                alignment: Alignment.topLeft,
                              ),
                              const LexiIllustrationCue(
                                label: 'A1–C2',
                                icon: Icons.school_rounded,
                                tone: LexiCueTone.teal,
                                alignment: Alignment.bottomRight,
                              ),
                            ],
                          ),
                          Positioned(
                            right: 10,
                            top: 10,
                            child: OtterMascotWidget(
                              expression: OtterExpression.happy,
                              santaCostume: isWinter,
                              size: 42,
                            ),
                          ),
                        ],
                      ),
                    ],

                    SizedBox(height: gap(24, 10)),
                    Text(
                      'auth.welcomeBack'.tr(),
                      textAlign: TextAlign.center,
                      style: theme.textTheme.headlineMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: u.textPrimary,
                      ),
                    ),
                    SizedBox(height: gap(24, 12)),

                    Text(
                      'auth.email'.tr(),
                      style: theme.textTheme.bodyMedium?.copyWith(
                        fontWeight: FontWeight.w600,
                        color: u.textPrimary,
                      ),
                    ),
                    const SizedBox(height: 8),
                    TextFormField(
                      controller: _emailController,
                      keyboardType: TextInputType.emailAddress,
                      onChanged: (_) {
                        if (authProvider.errorMessage != null) {
                          authProvider.clearError();
                        }
                      },
                      decoration: InputDecoration(
                        hintText: 'auth.emailHint'.tr(),
                        prefixIcon: Icon(
                          Icons.email_outlined,
                          color: u.textMuted,
                        ),
                        filled: true,
                        fillColor: u.surface,
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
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

                    SizedBox(height: gap(16, 10)),
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            'auth.password'.tr(),
                            style: theme.textTheme.bodyMedium?.copyWith(
                              fontWeight: FontWeight.w600,
                              color: isDark
                                  ? Colors.white
                                  : AppColors.surfaceDarkInput,
                            ),
                          ),
                        ),
                        TextButton(
                          onPressed: _openForgotPassword,
                          child: Text('auth.forgotPassword'.tr()),
                        ),
                      ],
                    ),
                    TextFormField(
                      controller: _passwordController,
                      obscureText: !_isPasswordVisible,
                      onChanged: (_) {
                        if (authProvider.errorMessage != null) {
                          authProvider.clearError();
                        }
                      },
                      decoration: InputDecoration(
                        hintText: 'auth.enterYourPassword'.tr(),
                        prefixIcon: const Icon(Icons.lock_outline),
                        suffixIcon: IconButton(
                          icon: Icon(
                            _isPasswordVisible
                                ? Icons.visibility_outlined
                                : Icons.visibility_off_outlined,
                          ),
                          onPressed: () {
                            setState(() {
                              _isPasswordVisible = !_isPasswordVisible;
                            });
                          },
                        ),
                        filled: true,
                        fillColor: isDark
                            ? AppColors.surfaceDarkInput
                            : Colors.white,
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'auth.pleaseEnterYourPassword'.tr();
                        }
                        return null;
                      },
                    ),

                    SizedBox(height: gap(8, 4)),
                    Row(
                      children: [
                        Checkbox(
                          value: _rememberPassword,
                          onChanged: (value) {
                            setState(() {
                              _rememberPassword = value ?? false;
                            });
                          },
                        ),
                        Expanded(
                          child: Text(
                            'auth.rememberPassword'.tr(),
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: isDark
                                  ? Colors.white70
                                  : AppColors.surfaceDarkInput,
                            ),
                          ),
                        ),
                      ],
                    ),

                    SizedBox(height: gap(20, 10)),
                    if (authProvider.errorMessage != null) ...[
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.red.shade50,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: Colors.red.shade200),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              Icons.error_outline,
                              color: Colors.red.shade700,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                authProvider.errorMessage!,
                                style: TextStyle(
                                  color: Colors.red.shade700,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 12),
                    ],
                    SizedBox(
                      height: gap(56, 48),
                      child: ElevatedButton(
                        onPressed:
                            authProvider.isLoading || _isLockedAfterFailures
                            ? null
                            : () async {
                                if (_formKey.currentState!.validate()) {
                                  final messenger = ScaffoldMessenger.of(
                                    context,
                                  );
                                  final navigator = Navigator.of(context);
                                  await authProvider.signInWithEmailPassword(
                                    _emailController.text.trim(),
                                    _passwordController.text,
                                  );

                                  if (!mounted) return;

                                  if (authProvider.isAuthenticated) {
                                    await _persistCredentialPreference();
                                    if (!mounted) return;
                                    setState(() => _failedAttempts = 0);
                                    if (navigator.canPop()) {
                                      navigator.popUntil(
                                        (route) => route.isFirst,
                                      );
                                    }
                                  } else if (_isEmailNotVerifiedMessage(
                                    authProvider.errorMessage,
                                  )) {
                                    if (!mounted) return;
                                    final email = _emailController.text.trim();
                                    navigator.push(
                                      MaterialPageRoute(
                                        builder: (_) =>
                                            EmailVerificationPendingPage(
                                              email: email,
                                            ),
                                      ),
                                    );
                                  } else {
                                    if (_isInvalidCredentialMessage(
                                      authProvider.errorMessage,
                                    )) {
                                      setState(() => _failedAttempts += 1);
                                    }

                                    if (authProvider.errorMessage != null) {
                                      messenger.hideCurrentSnackBar();
                                      messenger.showSnackBar(
                                        SnackBar(
                                          content: Text(
                                            _isLockedAfterFailures
                                                ? 'auth.wrongPasswordFiveTimes'.tr()
                                                : authProvider.errorMessage!,
                                          ),
                                          backgroundColor: Colors.red.shade700,
                                          behavior: SnackBarBehavior.floating,
                                        ),
                                      );
                                    }

                                    if (_isLockedAfterFailures) {
                                      await _openForgotPassword();
                                    }
                                  }
                                }
                              },
                        style: ElevatedButton.styleFrom(
                          backgroundColor: isWinter ? u.christmasRed : u.teal,
                          foregroundColor: isWinter ? Colors.white : u.onTeal,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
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
                                'auth.signIn'.tr(),
                                style: TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                      ),
                    ),

                    if (!_isLockedAfterFailures && _failedAttempts > 0) ...[
                      const SizedBox(height: 12),
                      Text(
                        'auth.wrongCredentialsAttempts'.tr(
                          namedArgs: {
                            'count': '$_failedAttempts',
                            'max': '$_maxFailedAttempts',
                          },
                        ),
                        textAlign: TextAlign.center,
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: Colors.orange.shade700,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'auth.googleAccountHint'.tr(),
                        textAlign: TextAlign.center,
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: isDark
                              ? Colors.white70
                              : AppColors.textSlateLight,
                        ),
                      ),
                    ],

                    if (_isLockedAfterFailures) ...[
                      const SizedBox(height: 12),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.orange.shade50,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: Colors.orange.shade200),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              Icons.lock_outline,
                              color: Colors.orange.shade700,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                'auth.loginTemporarilyDisabled'.tr(),
                                style: TextStyle(color: Colors.orange.shade800),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],

                    SizedBox(height: gap(24, 12)),
                    Row(
                      children: [
                        Expanded(
                          child: Divider(
                            color: isDark
                                ? AppColors.surfaceDarkMuted
                                : AppColors.slate200,
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 12),
                          child: Text(
                            'auth.orLoginWith'.tr(),
                            style: theme.textTheme.labelSmall?.copyWith(
                              color: isDark
                                  ? AppColors.textMuted
                                  : AppColors.textMuted,
                            ),
                          ),
                        ),
                        Expanded(
                          child: Divider(
                            color: isDark
                                ? AppColors.surfaceDarkMuted
                                : AppColors.slate200,
                          ),
                        ),
                      ],
                    ),

                    SizedBox(height: gap(16, 10)),
                    SizedBox(
                      width: double.infinity,
                      height: gap(56, 44),
                      child: OutlinedButton.icon(
                        onPressed: authProvider.isLoading
                            ? null
                            : () async {
                                await authProvider.signInWithGoogle();
                              },
                        icon: const Icon(Icons.g_mobiledata, size: 26),
                        label: Text('auth.continueWithGoogle'.tr()),
                        style: OutlinedButton.styleFrom(
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                        ),
                      ),
                    ),

                    SizedBox(height: gap(24, 12)),
                    Wrap(
                      alignment: WrapAlignment.center,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Text(
                          'auth.dontHaveAccount'.tr(),
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: isDark
                                ? Colors.white70
                                : AppColors.textSlate,
                          ),
                        ),
                        TextButton(
                          onPressed: () {
                            Navigator.of(context).push(
                              MaterialPageRoute(
                                builder: (_) => const RegisterPage(),
                              ),
                            );
                          },
                          child: Text(
                            'auth.signUpForFree'.tr(),
                            style: TextStyle(fontWeight: FontWeight.bold),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    SizedBox(
                      width: double.infinity,
                      child: TextButton.icon(
                        onPressed: authProvider.isLoading
                            ? null
                            : () async {
                                final nav = Navigator.of(context);
                                await authProvider.enterGuestMode();
                                if (nav.canPop()) {
                                  nav.popUntil((route) => route.isFirst);
                                }
                              },
                        icon: const Icon(Icons.explore_outlined),
                        label: const Text(
                          'Học thử ngay (Không cần đăng nhập)',
                          style: TextStyle(fontWeight: FontWeight.w600),
                        ),
                      ),
                    ),

                    if (authProvider.errorMessage != null) ...[
                      const SizedBox(height: 12),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.red.shade50,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: Colors.red.shade200),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              Icons.error_outline,
                              color: Colors.red.shade700,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                authProvider.errorMessage!,
                                style: TextStyle(color: Colors.red.shade700),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                    SizedBox(height: gap(16, 8)),
                  ],
                ),
              ),
            ),
            );
  }
}

class _AuthMiniHighlightCard extends StatelessWidget {
  const _AuthMiniHighlightCard({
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
