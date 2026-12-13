import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:purchases_flutter/purchases_flutter.dart';
import 'package:lexilingo_app/core/di/injection_container.dart' as di;
import 'package:lexilingo_app/core/services/entitlement_service.dart';
import 'package:lexilingo_app/core/services/purchases_service.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';

class _PremiumPlanOption {
  final String id;
  final String title;
  final String price;
  final String subtitle;
  final String? badge;

  const _PremiumPlanOption({
    required this.id,
    required this.title,
    required this.price,
    required this.subtitle,
    this.badge,
  });
}

class PaywallScreen extends StatefulWidget {
  const PaywallScreen({super.key});

  @override
  State<PaywallScreen> createState() => _PaywallScreenState();
}

class _PaywallScreenState extends State<PaywallScreen> {
  static const List<_PremiumPlanOption> _defaultPlans = [
    _PremiumPlanOption(
      id: 'annual',
      title: 'Gói Năm',
      price: '799.000đ / năm',
      subtitle: 'Chỉ ~66.500đ/tháng • Tiết kiệm 33%',
      badge: 'Phổ biến nhất',
    ),
    _PremiumPlanOption(
      id: 'monthly',
      title: 'Gói Tháng',
      price: '99.000đ / tháng',
      subtitle: 'Linh hoạt, hủy bất kỳ lúc nào',
    ),
    _PremiumPlanOption(
      id: 'lifetime',
      title: 'Gói Trọn Đời',
      price: '1.499.000đ',
      subtitle: 'Thanh toán một lần, dùng mãi mãi',
      badge: 'Tiết kiệm nhất',
    ),
  ];

  List<Package> _packages = [];
  String _selectedPlanId = 'annual';
  bool _loading = true;
  bool _purchasing = false;
  bool _isAlreadyPremium = false;

  @override
  void initState() {
    super.initState();
    _loadOfferings();
  }

  Future<void> _loadOfferings() async {
    bool isPremium = false;
    if (di.sl.isRegistered<EntitlementService>()) {
      isPremium = await di.sl<EntitlementService>().fetchCached();
    }
    List<Package> packages = [];
    try {
      packages = await PurchasesService.instance.getOfferings();
    } catch (_) {
      packages = [];
    }
    if (mounted) {
      setState(() {
        _isAlreadyPremium = isPremium;
        _packages = packages;
        _loading = false;
      });
    }
  }

  Future<void> _purchaseNativePackage(Package pkg) async {
    setState(() => _purchasing = true);
    try {
      final success = await PurchasesService.instance.purchase(pkg);
      if (!mounted) return;
      if (success) {
        await di.sl<EntitlementService>().sync();
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Nâng cấp Premium thành công!'),
          ),
        );
        Navigator.of(context).pop(true);
      }
    } on PlatformException catch (e) {
      if (!mounted) return;
      final msg = (e.message?.isNotEmpty == true)
          ? e.message!
          : 'Thanh toán thất bại. Vui lòng thử lại.';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
    } finally {
      if (mounted) setState(() => _purchasing = false);
    }
  }

  Future<void> _restore() async {
    setState(() => _purchasing = true);
    var success = false;
    try {
      success = await PurchasesService.instance.restore();
    } catch (_) {
      success = false;
    }
    if (!success && di.sl.isRegistered<EntitlementService>()) {
      success = await di.sl<EntitlementService>().fetchCached();
    } else if (success && di.sl.isRegistered<EntitlementService>()) {
      await di.sl<EntitlementService>().sync();
    }
    if (!mounted) return;
    setState(() => _purchasing = false);
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          success
              ? 'Đã khôi phục gói Premium của bạn!'
              : 'Không tìm thấy gói Premium đã mua trước đó.',
        ),
      ),
    );
    if (success && mounted) Navigator.of(context).pop(true);
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final isWinter = u.isChristmasWinter;

    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: isWinter
                ? [
                    u.midnightBlue,
                    Color.lerp(u.midnightBlue, u.pineGreen, 0.35)!,
                  ]
                : (isDark
                      ? [const Color(0xFF1A1A2E), const Color(0xFF16213E)]
                      : [const Color(0xFF5B4FE9), const Color(0xFF321B7A)]),
          ),
        ),
        child: SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 28),
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 720),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Align(
                      alignment: Alignment.topRight,
                      child: IconButton(
                        icon: const Icon(Icons.close, color: Colors.white70),
                        onPressed: () => Navigator.of(context).pop(false),
                      ),
                    ),
                    _buildLexiProBanner(context),
                    if (isWinter) ...[
                      const SizedBox(height: 12),
                      const WinterHeroCard(
                        badgeLabel: 'Winter Holiday Offer',
                        title: 'Learn Deeper with Lexi Pro',
                        subtitle:
                            'Unlimited AI coaching, offline reading packs, and ad-free winter practice.',
                        leading: OtterMascotWidget(
                          expression: OtterExpression.happy,
                          santaCostume: true,
                          size: 50,
                        ),
                        padding: EdgeInsets.all(14),
                      ),
                    ],
                    const SizedBox(height: 18),
                    _buildFeatureList(),
                    const SizedBox(height: 24),
                    if (_loading)
                      const Center(
                        child: CircularProgressIndicator(color: Colors.white),
                      )
                    else if (_isAlreadyPremium)
                      Container(
                        padding: const EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: Colors.green.withValues(alpha: 0.2),
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: const Color(0xFF4ADE80)),
                        ),
                        child: const Row(
                          children: [
                            Icon(
                              Icons.verified_rounded,
                              color: Color(0xFF4ADE80),
                              size: 28,
                            ),
                            SizedBox(width: 12),
                            Expanded(
                              child: Text(
                                'Tài khoản của bạn đang sử dụng gói LexiLingo Premium.',
                                style: TextStyle(
                                  color: Colors.white,
                                  fontWeight: FontWeight.w600,
                                  fontSize: 15,
                                ),
                              ),
                            ),
                          ],
                        ),
                      )
                    else if (_packages.isNotEmpty)
                      ..._packages.map(_buildPackageTile)
                    else ...[
                      ..._defaultPlans.map(_buildPlanCard),
                      const SizedBox(height: 12),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(
                            color: const Color(
                              0xFFFFD700,
                            ).withValues(alpha: 0.45),
                          ),
                        ),
                        child: const Row(
                          children: [
                            Icon(
                              Icons.info_outline_rounded,
                              color: Color(0xFFFFD700),
                              size: 20,
                            ),
                            SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                'Thanh toán Web đang ở chế độ Beta (chưa mở cổng thanh toán trực tuyến). Vui lòng nâng cấp qua App Store / Google Play hoặc liên hệ quản trị viên.',
                                style: TextStyle(
                                  color: Colors.white,
                                  fontSize: 12.5,
                                  height: 1.35,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      FilledButton(
                        onPressed: null,
                        style: FilledButton.styleFrom(
                          backgroundColor: const Color(0xFFFFD700),
                          disabledBackgroundColor: Colors.white.withValues(
                            alpha: 0.22,
                          ),
                          foregroundColor: Colors.black87,
                          disabledForegroundColor: Colors.white70,
                          minimumSize: const Size(double.infinity, 54),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                        ),
                        child: const Text(
                          'Thanh toán Web chưa mở (Beta)',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 15,
                          ),
                        ),
                      ),
                    ],
                    const SizedBox(height: 12),
                    TextButton(
                      onPressed: _purchasing ? null : _restore,
                      child: const Text(
                        'Khôi phục giao dịch đã mua',
                        style: TextStyle(color: Colors.white70),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildLexiProBanner(BuildContext context) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;

    final statusLabel = _loading
        ? (isVi ? 'Đang kiểm tra...' : 'Checking...')
        : _isAlreadyPremium
        ? (isVi ? 'Đang hoạt động' : 'Premium Active')
        : _packages.isNotEmpty
        ? (isVi ? '${_packages.length} gói sẵn sàng' : '${_packages.length} store plans')
        : (isVi ? 'Web Beta' : 'Web Beta');

    final statusColor = _isAlreadyPremium
        ? u.tealText
        : (_packages.isNotEmpty ? u.violetText : u.amberText);
    final statusBg = _isAlreadyPremium
        ? u.tealContainer
        : (_packages.isNotEmpty ? u.violetContainer : u.amberContainer);

    return LexiIllustratedBanner(
      scene: _isAlreadyPremium
          ? LexiIllustrationSceneType.rewardsMomentum
          : LexiIllustrationSceneType.lexiAi,
      badgeLabel: _isAlreadyPremium
          ? (isVi ? 'Gói thành viên' : 'Active Membership')
          : 'Lexi Pro',
      badgeIcon: _isAlreadyPremium
          ? Icons.verified_rounded
          : Icons.workspace_premium_rounded,
      title: 'LexiLingo Premium',
      description: isVi
          ? 'Mở khóa trợ lý AI Lexi 24/7, bài học không giới hạn và tải từ vựng học offline.'
          : 'Unlock 24/7 Lexi AI tutoring, unlimited lessons, and offline vocabulary packs.',
      showDefaultCues: false,
      cues: [
        LexiIllustrationCue(
          label: _isAlreadyPremium ? 'PRO' : 'LEXI AI',
          icon: Icons.workspace_premium_rounded,
          tone: LexiCueTone.violet,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: _isAlreadyPremium
              ? (isVi ? 'Đã kích hoạt' : 'Verified')
              : (_packages.isNotEmpty ? 'Store' : 'Beta'),
          icon: _isAlreadyPremium
              ? Icons.verified_rounded
              : Icons.info_outline_rounded,
          tone: _isAlreadyPremium ? LexiCueTone.teal : LexiCueTone.amber,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
          decoration: BoxDecoration(
            color: statusBg,
            borderRadius: BorderRadius.circular(999),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                _isAlreadyPremium
                    ? Icons.verified_rounded
                    : Icons.info_outline_rounded,
                size: 14,
                color: statusColor,
              ),
              const SizedBox(width: 5),
              Flexible(
                child: Text(
                  statusLabel,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    color: statusColor,
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildFeatureList() {
    const features = [
      ('Học không giới hạn bài học & trò chơi', Icons.all_inclusive_rounded),
      ('Trợ lý AI Lexi giải thích & sửa lỗi 24/7', Icons.psychology_rounded),
      ('Tải sách & từ vựng đọc offline mọi lúc', Icons.download_done_rounded),
      ('Trải nghiệm học tập không quảng cáo', Icons.block_rounded),
    ];

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: features
            .map(
              (f) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 6),
                child: Row(
                  children: [
                    Icon(f.$2, color: const Color(0xFFFFD700), size: 20),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Text(
                        f.$1,
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 14,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            )
            .toList(),
      ),
    );
  }

  Widget _buildPlanCard(_PremiumPlanOption plan) {
    final selected = _selectedPlanId == plan.id;
    return GestureDetector(
      onTap: () => setState(() => _selectedPlanId = plan.id),
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: selected
              ? const Color(0xFFFFD700).withValues(alpha: 0.18)
              : Colors.white.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(
            color: selected ? const Color(0xFFFFD700) : Colors.white24,
            width: selected ? 2 : 1,
          ),
        ),
        child: Row(
          children: [
            Icon(
              selected
                  ? Icons.radio_button_checked_rounded
                  : Icons.radio_button_off_rounded,
              color: selected ? const Color(0xFFFFD700) : Colors.white54,
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Wrap(
                    spacing: 8,
                    runSpacing: 4,
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      Text(
                        plan.title,
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.bold,
                          fontSize: 16,
                        ),
                      ),
                      if (plan.badge != null)
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 2,
                          ),
                          decoration: BoxDecoration(
                            color: const Color(0xFFFFD700),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            plan.badge!,
                            style: const TextStyle(
                              color: Colors.black87,
                              fontSize: 11,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: 2),
                  Text(
                    plan.subtitle,
                    style: const TextStyle(color: Colors.white70, fontSize: 12),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 8),
            Text(
              plan.price,
              style: const TextStyle(
                color: Color(0xFFFFD700),
                fontWeight: FontWeight.bold,
                fontSize: 14,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPackageTile(Package pkg) {
    final price = pkg.storeProduct.priceString;
    final title = pkg.packageType == PackageType.monthly
        ? 'Gói Tháng ($price)'
        : pkg.packageType == PackageType.annual
        ? 'Gói Năm ($price)'
        : price;

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: FilledButton(
        onPressed: _purchasing ? null : () => _purchaseNativePackage(pkg),
        style: FilledButton.styleFrom(
          backgroundColor: const Color(0xFFFFD700),
          foregroundColor: Colors.black87,
          minimumSize: const Size(double.infinity, 52),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
        child: _purchasing
            ? const SizedBox.square(
                dimension: 20,
                child: CircularProgressIndicator(
                  strokeWidth: 2,
                  color: Colors.black54,
                ),
              )
            : Text(
                title,
                style: const TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 16,
                ),
              ),
      ),
    );
  }
}
