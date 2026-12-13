import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import 'package:lexilingo_app/core/widgets/widgets.dart';
import 'package:lexilingo_app/features/gamification/presentation/providers/gamification_provider.dart';
import 'package:lexilingo_app/features/gamification/presentation/widgets/gem_counter.dart';
import 'package:lexilingo_app/features/gamification/presentation/widgets/shop_item_card.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/shop_item.dart';
import 'package:lexilingo_app/features/gamification/presentation/screens/wallet_screen.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/gamification/presentation/widgets/boost_purchase_animation.dart';

/// Shop Screen
/// Browse and purchase items with gems
class ShopScreen extends StatefulWidget {
  const ShopScreen({super.key});

  @override
  State<ShopScreen> createState() => _ShopScreenState();
}

class _ShopScreenState extends State<ShopScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  String? _purchasingItemId;

  final List<_CategoryTab> _categories = [
    _CategoryTab('all', 'shop.categoryAll', Icons.apps),
    _CategoryTab(
      ShopItemEntity.categoryPowerUps,
      'shop.categoryPowerUps',
      Icons.bolt,
    ),
    _CategoryTab(
      ShopItemEntity.categoryBoosts,
      'shop.categoryBoosts',
      Icons.rocket_launch,
    ),
    _CategoryTab(
      ShopItemEntity.categoryCosmetics,
      'shop.categoryCosmetics',
      Icons.palette,
    ),
    _CategoryTab(
      ShopItemEntity.categorySpecial,
      'shop.categorySpecial',
      Icons.star,
    ),
  ];

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: _categories.length, vsync: this);
    _tabController.addListener(_onTabChanged);

    WidgetsBinding.instance.addPostFrameCallback((_) {
      final provider = context.read<GamificationProvider>();
      provider.loadShopItems();
      provider.loadWallet();
      provider.loadInventory();
    });
  }

  void _onTabChanged() {
    if (_tabController.indexIsChanging) return;
    final category = _categories[_tabController.index].id;
    context.read<GamificationProvider>().setCategory(category);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _handlePurchase(ShopItemEntity item) async {
    final provider = context.read<GamificationProvider>();

    // Check if can afford
    if (provider.gems < item.priceGems) {
      _showNotEnoughGemsDialog();
      return;
    }

    // Confirm purchase
    final confirmed = await _showPurchaseConfirmation(item);
    if (!mounted || !confirmed) return;

    setState(() => _purchasingItemId = item.id);

    final success = await provider.purchaseItem(item.id);

    if (!mounted) return;
    setState(() => _purchasingItemId = null);

    if (success) {
      if (item.category == ShopItemEntity.categoryBoosts) {
        await BoostPurchaseAnimation.show(context, item: item, onComplete: () {});
        if (!mounted) return;
      }
      _showPurchaseSuccess(item);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('shop.purchaseFailed'.tr()),
          backgroundColor: AppColors.errorBright,
        ),
      );
    }
  }

  Future<bool> _showPurchaseConfirmation(ShopItemEntity item) async {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return await showDialog<bool>(
          context: context,
          builder: (context) => AlertDialog(
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
            ),
            title: Text('shop.confirmPurchase'.tr()),
            content: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: AppColors.purple.withValues(alpha: 0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Row(
                    children: [
                      Container(
                        width: 48,
                        height: 48,
                        decoration: BoxDecoration(
                          color: AppColors.purple,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: item.isAvatar
                            ? ClipRRect(
                                borderRadius: BorderRadius.circular(12),
                                child: NetworkAvatarImage(
                                  imageUrl: item.avatarUrl,
                                ),
                              )
                            : Icon(
                                Icons.card_giftcard,
                                color: AppColors.surfaceLight,
                              ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              item.name,
                              style: const TextStyle(
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            Row(
                              children: [
                                const Icon(
                                  Icons.diamond,
                                  size: 16,
                                  color: AppColors.purple,
                                ),
                                const SizedBox(width: 4),
                                Text(
                                  '${item.priceGems}',
                                  style: const TextStyle(
                                    color: AppColors.purple,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  'shop.confirmPurchaseQuestion'.tr(),
                  style: TextStyle(color: AppColorRoles.textMuted(isDark)),
                  textAlign: TextAlign.center,
                ),
              ],
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context, false),
                child: Text('common.cancel'.tr()),
              ),
              ElevatedButton(
                onPressed: () => Navigator.pop(context, true),
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.greenSuccessBright,
                  foregroundColor: AppColors.surfaceLight,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                child: Text('shop.purchase'.tr()),
              ),
            ],
          ),
        ) ??
        false;
  }

  void _showPurchaseSuccess(ShopItemEntity item) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final primaryColor = AppColorRoles.primary(isDark);
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                color: AppColors.greenSuccessBright.withValues(alpha: 0.2),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.check_circle,
                color: AppColors.greenSuccessBright,
                size: 48,
              ),
            ),
            const SizedBox(height: 16),
            Text(
              'shop.purchaseSuccessful'.tr(),
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              'shop.addedToInventory'.tr(namedArgs: {'name': item.name}),
              style: TextStyle(color: AppColorRoles.textMuted(isDark)),
              textAlign: TextAlign.center,
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('shop.great'.tr()),
          ),
          if (item.isAvatar)
            ElevatedButton(
              onPressed: () async {
                final navigator = Navigator.of(context);
                final messenger = ScaffoldMessenger.of(this.context);
                final avatarUrl = await this.context
                    .read<GamificationProvider>()
                    .equipAvatar(item.id);
                if (!mounted) return;
                if (avatarUrl != null) {
                  await this.context.read<AuthProvider>().refreshCurrentUser();
                  if (!mounted) return;
                  navigator.pop();
                  messenger.showSnackBar(
                    SnackBar(content: Text('shop.avatarEquipped'.tr())),
                  );
                } else {
                  messenger.showSnackBar(
                    SnackBar(
                      content: Text('shop.avatarEquipFailed'.tr()),
                      backgroundColor: AppColors.errorBright,
                    ),
                  );
                }
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: primaryColor,
                foregroundColor: AppColors.surfaceLight,
              ),
              child: Text('shop.equipNow'.tr()),
            ),
        ],
      ),
    );
  }

  void _showNotEnoughGemsDialog() {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final primaryColor = AppColorRoles.primary(isDark);
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                color: AppColors.orange.withValues(alpha: 0.2),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.diamond_outlined,
                color: AppColors.orange,
                size: 48,
              ),
            ),
            const SizedBox(height: 16),
            Text(
              'shop.notEnoughGems'.tr(),
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              'shop.earnMoreGems'.tr(),
              style: TextStyle(color: AppColorRoles.textMuted(isDark)),
              textAlign: TextAlign.center,
            ),
          ],
        ),
        actions: [
          Center(
            child: ElevatedButton(
              onPressed: () => Navigator.pop(context),
              style: ElevatedButton.styleFrom(
                backgroundColor: primaryColor,
                foregroundColor: AppColors.surfaceLight,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(8),
                ),
              ),
              child: Text('shop.gotIt'.tr()),
            ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final primaryColor = isWinter ? u.teal : AppColorRoles.primary(isDark);
    return Scaffold(
      backgroundColor: isWinter ? Colors.transparent : null,
      appBar: AppBar(
        backgroundColor: isWinter ? u.headerGlassSurface : null,
        title: Text('shop.title'.tr()),
        centerTitle: true,
        actions: [
          Consumer<GamificationProvider>(
            builder: (context, provider, child) {
              return Padding(
                padding: const EdgeInsets.only(right: 16),
                child: GemCounter(
                  gems: provider.gems,
                  onTap: () {
                    // Navigate to wallet
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => const WalletScreen(),
                      ),
                    );
                  },
                ),
              );
            },
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          isScrollable: true,
          labelColor: primaryColor,
          unselectedLabelColor: AppColors.textGrey,
          indicatorColor: primaryColor,
          tabs: _categories.map((cat) {
            return Tab(
              child: Row(
                children: [
                  Icon(cat.icon, size: 18),
                  const SizedBox(width: 6),
                  Text(cat.label.tr()),
                ],
              ),
            );
          }).toList(),
        ),
      ),
      body: Consumer<GamificationProvider>(
        builder: (context, provider, child) {
          if (provider.isLoadingShop && provider.shopItems.isEmpty) {
            return const Center(child: LottieLoadingWidget.medium());
          }

          if (provider.shopError != null && provider.shopItems.isEmpty) {
            return ErrorDisplayWidget.fromMessage(
              message: provider.shopError!,
              onRetry: () => provider.loadShopItems(),
            );
          }

          final items = provider.filteredShopItems;

          return RefreshIndicator(
            onRefresh: () async {
              await provider.loadShopItems();
              await provider.loadWallet();
            },
            child: LayoutBuilder(
              builder: (context, constraints) {
                final maxW = constraints.maxWidth;
                final crossAxisCount = maxW >= 1040
                    ? 4
                    : (maxW >= 680 ? 3 : 2);
                final horizontalPad = maxW > 1112 ? (maxW - 1080) / 2 : 16.0;

                return CustomScrollView(
                  physics: const AlwaysScrollableScrollPhysics(),
                  slivers: [
                    SliverPadding(
                      padding: EdgeInsets.fromLTRB(
                        horizontalPad,
                        16,
                        horizontalPad,
                        12,
                      ),
                      sliver: SliverToBoxAdapter(
                        child: _buildShopShowcaseBanner(context, provider),
                      ),
                    ),
                    if (items.isEmpty)
                      SliverFillRemaining(
                        hasScrollBody: false,
                        child: Center(
                          child: Padding(
                            padding: const EdgeInsets.all(24),
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(
                                  Icons.shopping_bag_outlined,
                                  size: 64,
                                  color: AppColors.grey400,
                                ),
                                const SizedBox(height: 16),
                                Text(
                                  'shop.noItemsInCategory'.tr(),
                                  style: TextStyle(
                                    fontSize: 16,
                                    color: AppColorRoles.textMuted(isDark),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      )
                    else
                      SliverPadding(
                        padding: EdgeInsets.fromLTRB(
                          horizontalPad,
                          4,
                          horizontalPad,
                          24,
                        ),
                        sliver: SliverGrid(
                          gridDelegate:
                              SliverGridDelegateWithFixedCrossAxisCount(
                                crossAxisCount: crossAxisCount,
                                childAspectRatio: maxW >= 680 ? 0.72 : 0.66,
                                crossAxisSpacing: 12,
                                mainAxisSpacing: 12,
                              ),
                          delegate: SliverChildBuilderDelegate((
                            context,
                            index,
                          ) {
                            final item = items[index];
                            return ShopItemCard(
                              item: item,
                              userGems: provider.gems,
                              isOwned: item.isAvatar && provider.ownsItem(item.id),
                              isLoading: _purchasingItemId == item.id,
                              onPurchase: () => _handlePurchase(item),
                            );
                          }, childCount: items.length),
                        ),
                      ),
                  ],
                );
              },
            ),
          );
        },
      ),
    );
  }

  Widget _buildShopShowcaseBanner(
    BuildContext context,
    GamificationProvider provider,
  ) {
    final isVi = Localizations.localeOf(context).languageCode == 'vi';
    final u = context.universe;
    final gems = provider.gems;
    final ownedCount = provider.inventory.length;
    final itemCount = provider.filteredShopItems.length;

    final banner = LexiIllustratedBanner(
      scene: LexiIllustrationSceneType.rewardsMomentum,
      badgeLabel: isVi ? 'Cửa hàng phần thưởng' : 'Collectible Rewards',
      badgeIcon: Icons.diamond_rounded,
      title: isVi
          ? 'Số dư hiện tại: $gems Gems'
          : 'Your Gem Balance: $gems Gems',
      description: isVi
          ? 'Dùng Gems tích lũy từ bài học và chuỗi ngày để mở khóa tăng tốc XP, lá chắn và avatar.'
          : 'Use Gems earned from lessons and streaks to unlock XP boosts, streak shields, and collectible avatars.',
      showDefaultCues: false,
      cues: [
        LexiIllustrationCue(
          label: '$gems Gems',
          icon: Icons.diamond_rounded,
          tone: LexiCueTone.violet,
          alignment: Alignment.topLeft,
        ),
        LexiIllustrationCue(
          label: isVi ? '$ownedCount sở hữu' : '$ownedCount owned',
          icon: Icons.inventory_2_rounded,
          tone: LexiCueTone.amber,
          alignment: Alignment.bottomRight,
        ),
      ],
      metrics: [
        _ShopHeaderPill(
          icon: Icons.diamond_rounded,
          label: '$gems Gems',
          color: u.violetText,
          backgroundColor: u.violetContainer,
          onTap: () => Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const WalletScreen()),
          ),
        ),
        _ShopHeaderPill(
          icon: Icons.inventory_2_rounded,
          label: isVi ? '$ownedCount trong túi đồ' : '$ownedCount in inventory',
          color: u.amberText,
          backgroundColor: u.amberContainer,
        ),
        _ShopHeaderPill(
          icon: Icons.storefront_rounded,
          label: isVi ? '$itemCount vật phẩm' : '$itemCount items',
          color: u.tealText,
          backgroundColor: u.tealContainer,
        ),
      ],
    );

    if (!u.isChristmasWinter) return banner;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        WinterHeroCard(
          badgeLabel: isVi ? 'Cửa hàng Giáng Sinh' : 'Winter Gem Shop',
          title: isVi
              ? 'Trang bị lễ hội cùng Lexi'
              : 'Festive Boosts & Avatars',
          subtitle: isVi
              ? 'Dùng Gems mở khóa tăng tốc XP, khiên chuỗi ngày và khung mùa đông.'
              : 'Spend Gems on XP boosts, streak freezes, and seasonal collectibles.',
          leading: const OtterMascotWidget(
            expression: OtterExpression.happy,
            santaCostume: true,
            size: 50,
          ),
          trailing: Image.asset(
            ChristmasWonderlandArtwork.giftBoxesAsset,
            width: 72,
            height: 50,
            fit: BoxFit.contain,
            errorBuilder: (_, __, ___) => const SizedBox.shrink(),
          ),
          padding: const EdgeInsets.all(16),
        ),
        const SizedBox(height: 12),
        banner,
      ],
    );
  }
}

class _ShopHeaderPill extends StatelessWidget {
  const _ShopHeaderPill({
    required this.icon,
    required this.label,
    required this.color,
    required this.backgroundColor,
    this.onTap,
  });

  final IconData icon;
  final String label;
  final Color color;
  final Color backgroundColor;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final content = Padding(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: color),
          const SizedBox(width: 5),
          Flexible(
            child: Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: TextStyle(
                color: color,
                fontSize: 12,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ],
      ),
    );

    return Material(
      color: backgroundColor,
      borderRadius: BorderRadius.circular(999),
      child: onTap != null
          ? InkWell(
              onTap: onTap,
              borderRadius: BorderRadius.circular(999),
              child: content,
            )
          : content,
    );
  }
}

class _CategoryTab {
  final String id;
  final String label;
  final IconData icon;

  _CategoryTab(this.id, this.label, this.icon);
}
