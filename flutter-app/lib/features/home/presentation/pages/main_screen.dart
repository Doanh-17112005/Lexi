import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';
import '../../../chat/presentation/providers/story_provider.dart';
import '../../../auth/presentation/providers/auth_provider.dart';
import 'home_page.dart';
import '../../../course/presentation/screens/course_list_screen.dart';
import '../../../chat/presentation/pages/story_selection_page.dart';
import '../../../profile/presentation/pages/profile_page.dart';
import '../../../lexi_chat/presentation/pages/lexi_chat_page.dart';
import 'package:lexilingo_app/core/network/api_config.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/seasonal/seasonal_widgets.dart';
import '../../../user/presentation/providers/settings_provider.dart';
import '../../../gamification/presentation/providers/gamification_provider.dart';
import '../../../gamification/presentation/widgets/starter_reward_dialog.dart';

class MainScreen extends StatefulWidget {
  final int initialIndex;

  const MainScreen({super.key, this.initialIndex = 0});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  late int _currentIndex;
  bool _lexiWarmedUp = false;
  bool _starterRewardChecked = false;

  // Pages are built lazily — only when the tab is first visited.
  static const int _pageCount = 5;
  final Map<int, Widget> _pageCache = {};

  Widget _buildPage(int index) {
    switch (index) {
      case 0:
        return const HomePageNew();
      case 1:
        return const CourseListScreen();
      case 2:
        return const LexiChatPage();
      case 3:
        return const StorySelectionPage();
      case 4:
        return const ProfilePage();
      default:
        throw StateError('Unknown page index: $index');
    }
  }

  Widget _getPage(int index) =>
      _pageCache.putIfAbsent(index, () => _buildPage(index));

  @override
  void initState() {
    super.initState();
    _currentIndex = widget.initialIndex.clamp(0, _pageCount - 1);
    // Only build the initial page; all other pages are deferred.
    _getPage(_currentIndex);
    if (_currentIndex == 2) {
      _lexiWarmedUp = true;
      _warmupAiModels();
    }
    _triggerPreWarming();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _showPendingStarterReward();
    });
  }

  Future<void> _showPendingStarterReward() async {
    if (_starterRewardChecked || !mounted) return;
    _starterRewardChecked = true;

    final gamification = context.read<GamificationProvider>();
    final reward = await gamification.loadPendingStarterReward();
    if (!mounted) return;
    if (reward == null) {
      if (gamification.wallet == null && !gamification.isLoadingWallet) {
        await gamification.loadWallet();
      }
      return;
    }

    await gamification.loadWallet();
    if (!mounted) return;
    await StarterRewardDialog.show(context, gems: reward.gemsAwarded);
    if (!mounted) return;

    final acknowledged = await gamification.acknowledgeStarterReward();
    if (!mounted || !acknowledged) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 4),
        backgroundColor: Theme.of(context).colorScheme.surfaceContainerHighest,
        content: Row(
          children: [
            const Icon(Icons.diamond_rounded, color: AppColors.accentMint),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                'gamification.starterReward.confirmation'.tr(
                  namedArgs: {'gems': '${reward.gemsAwarded}'},
                ),
                style: TextStyle(
                  color: Theme.of(context).colorScheme.onSurface,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _triggerPreWarming() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      try {
        final auth = context.read<AuthProvider>();
        final storyProvider = context.read<StoryProvider>();
        final userId = auth.user?.id ?? 'guest';

        storyProvider.preWarmRecents(userId);
      } catch (e) {
        debugPrint('Pre-warming skipped: $e');
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final width = MediaQuery.sizeOf(context).width;
    final useRail = width >= 840;
    final u = context.universe;

    final shellContent = useRail
        ? Row(
            children: [
              _buildNavigationRail(context, width),
              Expanded(child: _buildPageStack()),
            ],
          )
        : _buildPageStack();

    return Scaffold(
      resizeToAvoidBottomInset: false,
      backgroundColor: u.scaffoldBackground,
      body: shellContent,
      bottomNavigationBar: useRail ? null : _buildBottomNavigationBar(context),
    );
  }

  Widget _buildPageStack() {
    return IndexedStack(
      index: _currentIndex,
      children: List.generate(_pageCount, (i) {
        // Use a lightweight placeholder until the tab is first visited.
        return _pageCache.containsKey(i)
            ? _pageCache[i]!
            : const SizedBox.shrink();
      }),
    );
  }

  void _selectTab(int index) {
    if (index == 2 && !_lexiWarmedUp) {
      _lexiWarmedUp = true;
      _warmupAiModels();
    }
    setState(() {
      _getPage(index); // build page lazily on first visit
      _currentIndex = index;
    });
  }

  Widget _buildNavigationRail(BuildContext context, double width) {
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    final extended = width >= 1100;
    SettingsProvider? settings;
    try {
      settings = context.watch<SettingsProvider>();
    } catch (_) {
      settings = null;
    }

    return DecoratedBox(
      decoration: BoxDecoration(
        color: isWinter ? u.headerGlassSurface : u.surface,
        border: Border(
          right: BorderSide(
            color: isWinter
                ? u.warmGold.withValues(alpha: 0.35)
                : u.borderSubtle,
            width: 1.5,
          ),
        ),
      ),
      child: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final showBottomDecor = isWinter && constraints.maxHeight >= 520;
            final fallbackGarland = ChristmasGarlandTrim(
              compact: !extended,
              height: extended ? 20 : 16,
              animationsEnabled: settings?.seasonalAnimationsEnabled ?? true,
            );
            return Stack(
              children: [
                NavigationRail(
                  selectedIndex: _currentIndex,
                  backgroundColor: Colors.transparent,
                  leading: isWinter
                      ? Padding(
                          padding: const EdgeInsets.fromLTRB(8, 6, 8, 8),
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              SizedBox(
                                width: extended ? 172 : 56,
                                child: Image.asset(
                                  ChristmasWonderlandArtwork.headerGarlandAsset,
                                  height: extended ? 26 : 18,
                                  fit: BoxFit.contain,
                                  errorBuilder: (_, __, ___) => fallbackGarland,
                                ),
                              ),
                              const SizedBox(height: 6),
                              Container(
                                padding: EdgeInsets.symmetric(
                                  horizontal: extended ? 10 : 8,
                                  vertical: 5,
                                ),
                                decoration: BoxDecoration(
                                  color: u.pineGreenContainer,
                                  borderRadius: BorderRadius.circular(999),
                                  border: Border.all(
                                    color: u.warmGold.withValues(alpha: 0.50),
                                  ),
                                ),
                                child: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    Icon(
                                      Icons.park_rounded,
                                      size: 16,
                                      color: u.pineGreenText,
                                    ),
                                    if (extended) ...[
                                      const SizedBox(width: 6),
                                      Text(
                                        'Winter Wonderland',
                                        style: TextStyle(
                                          color: u.pineGreenText,
                                          fontSize: 11,
                                          fontWeight: FontWeight.w800,
                                        ),
                                      ),
                                    ],
                                  ],
                                ),
                              ),
                            ],
                          ),
                        )
                      : null,
                  indicatorColor: isWinter
                      ? u.pineGreenContainer
                      : u.tealContainer,
                  selectedIconTheme: IconThemeData(
                    color: isWinter ? u.pineGreenText : u.tealText,
                  ),
                  unselectedIconTheme: IconThemeData(color: u.textMuted),
                  selectedLabelTextStyle: TextStyle(
                    color: isWinter ? u.pineGreenText : u.textPrimary,
                    fontWeight: FontWeight.w700,
                  ),
                  unselectedLabelTextStyle: TextStyle(
                    color: u.textMuted,
                    fontWeight: FontWeight.w500,
                  ),
                  extended: extended,
                  minExtendedWidth: 196,
                  labelType: extended
                      ? NavigationRailLabelType.none
                      : NavigationRailLabelType.selected,
                  onDestinationSelected: _selectTab,
                  destinations: [
                    NavigationRailDestination(
                      icon: const Icon(Icons.explore_outlined),
                      selectedIcon: const Icon(Icons.explore),
                      label: Text('home.navDiscovery'.tr()),
                    ),
                    NavigationRailDestination(
                      icon: const Icon(Icons.menu_book_outlined),
                      selectedIcon: const Icon(Icons.menu_book),
                      label: Text('home.navLearning'.tr()),
                    ),
                    NavigationRailDestination(
                      icon: const Icon(Icons.auto_awesome_outlined),
                      selectedIcon: const Icon(Icons.auto_awesome),
                      label: Text('home.navLexi'.tr()),
                    ),
                    NavigationRailDestination(
                      icon: const Icon(Icons.chat_bubble_outline),
                      selectedIcon: const Icon(Icons.chat_bubble),
                      label: Text('home.navTopic'.tr()),
                    ),
                    NavigationRailDestination(
                      icon: const Icon(Icons.account_circle_outlined),
                      selectedIcon: const Icon(Icons.account_circle),
                      label: Text('home.navAccount'.tr()),
                    ),
                  ],
                ),
                if (showBottomDecor)
                  Positioned(
                    left: 6,
                    right: 6,
                    bottom: 12,
                    child: IgnorePointer(
                      child: SizedBox(
                        height: extended ? 112 : 76,
                        child: Stack(
                          alignment: Alignment.bottomCenter,
                          children: [
                            Positioned(
                              bottom: 0,
                              child: Image.asset(
                                ChristmasWonderlandArtwork.christmasTreeAsset,
                                height: extended ? 108 : 74,
                                fit: BoxFit.contain,
                                errorBuilder: (_, __, ___) =>
                                    const SizedBox.shrink(),
                              ),
                            ),
                            if (extended)
                              Positioned(
                                right: 16,
                                bottom: 0,
                                child: Image.asset(
                                  ChristmasWonderlandArtwork.giftBoxesAsset,
                                  width: 68,
                                  height: 48,
                                  fit: BoxFit.contain,
                                  errorBuilder: (_, __, ___) =>
                                      const SizedBox.shrink(),
                                ),
                              ),
                          ],
                        ),
                      ),
                    ),
                  ),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _buildBottomNavigationBar(BuildContext context) {
    final u = context.universe;
    final isWinter = u.isChristmasWinter;
    return SafeArea(
      minimum: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: Container(
        decoration: BoxDecoration(
          color: isWinter ? u.headerGlassSurface : u.surface,
          borderRadius: BorderRadius.circular(22),
          border: Border.all(
            color: isWinter
                ? u.warmGold.withValues(alpha: 0.55)
                : u.borderSubtle,
            width: 1.5,
          ),
          boxShadow: [
            BoxShadow(
              color: u.shadowColor,
              blurRadius: 18,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(21),
          child: BottomNavigationBar(
            currentIndex: _currentIndex,
            type: BottomNavigationBarType.fixed,
            backgroundColor: Colors.transparent,
            selectedItemColor: isWinter ? u.pineGreenText : u.tealText,
            unselectedItemColor: u.textMuted,
            elevation: 0,
            onTap: _selectTab,
            items: [
              BottomNavigationBarItem(
                icon: const Icon(Icons.explore_outlined),
                activeIcon: const Icon(Icons.explore),
                label: 'home.navDiscovery'.tr(),
              ),
              BottomNavigationBarItem(
                icon: const Icon(Icons.menu_book_outlined),
                activeIcon: const Icon(Icons.menu_book),
                label: 'home.navLearning'.tr(),
              ),
              BottomNavigationBarItem(
                icon: const Icon(Icons.auto_awesome_outlined),
                activeIcon: const Icon(Icons.auto_awesome),
                label: 'home.navLexi'.tr(),
              ),
              BottomNavigationBarItem(
                icon: const Icon(Icons.chat_bubble_outline),
                activeIcon: const Icon(Icons.chat_bubble),
                label: 'home.navTopic'.tr(),
              ),
              BottomNavigationBarItem(
                icon: const Icon(Icons.account_circle_outlined),
                activeIcon: const Icon(Icons.account_circle),
                label: 'home.navAccount'.tr(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _warmupAiModels() async {
    final endpoints = ['/ai/warmup', '/warmup'];

    for (final endpoint in endpoints) {
      try {
        final url = Uri.parse('${ApiConfig.aiServiceUrl}$endpoint');
        final response = await http
            .post(url)
            .timeout(const Duration(seconds: 8));

        if (response.statusCode >= 200 && response.statusCode < 300) {
          return;
        }
      } catch (_) {
        // Try next endpoint.
      }
    }
  }
}
