import 'package:dartz/dartz.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/error/failures.dart';
import 'package:lexilingo_app/core/theme/app_theme.dart';
import 'package:lexilingo_app/core/widgets/illustrated/lexi_illustrated_widgets.dart';
import 'package:lexilingo_app/features/achievements/domain/entities/achievement_entity.dart';
import 'package:lexilingo_app/features/achievements/domain/entities/unlocked_achievement.dart';
import 'package:lexilingo_app/features/achievements/domain/repositories/achievement_repository.dart';
import 'package:lexilingo_app/features/achievements/presentation/providers/achievement_provider.dart';
import 'package:lexilingo_app/features/achievements/presentation/screens/achievements_screen.dart';
import 'package:lexilingo_app/features/auth/domain/entities/user_entity.dart';
import 'package:lexilingo_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_category_entity.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/course/domain/repositories/course_repository.dart';
import 'package:lexilingo_app/features/course/domain/usecases/get_courses_usecase.dart';
import 'package:lexilingo_app/features/course/domain/usecases/get_enrolled_courses_usecase.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/inventory_item.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/leaderboard_entry.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/shop_item.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/starter_reward.dart';
import 'package:lexilingo_app/features/gamification/domain/entities/wallet.dart';
import 'package:lexilingo_app/features/gamification/domain/repositories/gamification_repository.dart';
import 'package:lexilingo_app/features/gamification/presentation/providers/gamification_provider.dart';
import 'package:lexilingo_app/features/gamification/presentation/screens/leaderboard_screen.dart';
import 'package:lexilingo_app/features/gamification/presentation/screens/shop_screen.dart';
import 'package:lexilingo_app/features/home/presentation/providers/home_provider.dart';
import 'package:lexilingo_app/features/level/domain/entities/level_entity.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/level_provider.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/premium/presentation/screens/paywall_screen.dart';
import 'package:lexilingo_app/features/profile/presentation/pages/profile_page.dart';
import 'package:lexilingo_app/features/profile/presentation/providers/profile_provider.dart';
import 'package:lexilingo_app/features/progress/domain/entities/content_activity_entity.dart';
import 'package:lexilingo_app/features/progress/domain/entities/user_progress_entity.dart';
import 'package:lexilingo_app/features/progress/domain/entities/weekly_progress_entity.dart';
import 'package:lexilingo_app/features/progress/domain/repositories/progress_repository.dart';
import 'package:lexilingo_app/features/progress/domain/usecases/complete_lesson_usecase.dart';
import 'package:lexilingo_app/features/progress/domain/usecases/get_course_progress_usecase.dart';
import 'package:lexilingo_app/features/progress/domain/usecases/get_my_progress_usecase.dart';
import 'package:lexilingo_app/features/progress/domain/usecases/get_weekly_progress_usecase.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/content_activity_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/providers/progress_provider.dart';
import 'package:lexilingo_app/features/progress/presentation/screens/my_progress_screen.dart';
import 'package:lexilingo_app/features/user/domain/entities/user_stats_entity.dart';
import 'package:lexilingo_app/features/user/domain/entities/weekly_activity_entity.dart';
import 'package:lexilingo_app/features/user/domain/repositories/user_repository.dart';
import 'package:lexilingo_app/features/user/domain/usecases/get_user_stats_usecase.dart';
import 'package:lexilingo_app/features/user/domain/usecases/get_weekly_activity_usecase.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _TestAssetLoader extends AssetLoader {
  const _TestAssetLoader();

  @override
  Future<Map<String, dynamic>> load(String path, Locale locale) async => {
    'common': {'retry': 'Retry', 'cancel': 'Cancel'},
    'course': {'userProgressPercent': '{percent}%'},
    'progress': {
      'title': 'My Progress',
      'loadingProgress': 'Loading progress...',
      'noProgressDataAvailable': 'No progress data available',
      'overallStatistics': 'Overall Statistics',
      'coursesEnrolledStat': 'Courses Enrolled',
      'coursesCompletedStat': 'Courses Completed',
      'lessonsCompletedStat': 'Lessons Completed',
      'weeklyOverview': 'Weekly Overview',
      'weeklySummary': '{xp} XP · {lessons} lessons · {days}/7 days active',
      'tabLessons': 'Lessons',
      'tabActivity': 'Activity',
      'tabContent': 'Content',
      'courseProgressTitle': 'Course Progress',
      'lessonsOfTotal': '{completed}/{total} lessons',
      'lastActivity': 'Last activity: {date}',
    },
    'profile': {
      'title': 'Profile',
      'member': 'Member',
      'memberSince': 'Member since {date}',
      'guestUser': 'Guest User',
      'shop': 'Shop',
      'ranks': 'Ranks',
      'friends': 'Friends',
      'progress': 'Progress',
      'editProfile': 'Edit profile',
      'level': 'Level {level}',
      'levelRange': 'Level {level} → Level {nextLevel}',
      'xpProgress': '{current} / {total} XP',
      'xpToNextLevel': '{xp} XP to Level {level}',
      'percentComplete': '{percent}% complete',
      'yourProficiency': 'Your Proficiency',
      'proficiencyUnlockHint': 'Complete lessons to unlock',
      'startLessons': 'Start Lessons',
      'learningStats': 'Learning Stats',
      'lessons': 'Lessons',
      'completed': 'completed',
      'courses': 'Courses',
      'finished': 'finished',
      'vocabulary': 'Vocabulary',
      'mastered': 'mastered',
      'tests': 'Tests',
      'passed': 'passed',
      'averagePercent': '{percent}% avg',
      'weeklyActivity': 'Weekly Activity',
      'last7Days': 'Last 7 Days',
      'noActivityDataYet': 'No activity data yet',
      'recentBadges': 'Recent Badges',
      'completeLessonsToEarnBadges': 'Complete lessons to earn badges!',
      'totalXp': 'Total XP',
      'currentStreak': 'Current Streak',
      'longestStreak': 'Longest Streak',
      'daysCount': '{count} days',
      'noEnrolledCoursesYet': 'No enrolled courses yet',
      'adminMobile': 'Admin Mobile',
      'switchToAdmin': 'Switch to Admin Panel',
      'adminMobileSubtitle': 'LexiLingo Admin mobile',
    },
    'practiceLab': {'shortTitle': 'Practice'},
    'premium': {'title': 'Go Premium'},
    'achievements': {
      'title': 'Achievements',
      'refresh': 'Refresh',
      'loadingAchievements': 'Loading achievements...',
      'yourProgress': 'Your Progress',
      'unlockedCount': '{unlocked} / {total} Achievements',
      'categoryLessons': 'Lessons',
      'categoryStreaks': 'Streaks',
      'categoryVocabulary': 'Vocabulary',
      'completeToUnlock': 'Complete to unlock!',
      'achievementUnlocked': 'Achievement Unlocked!',
      'share': 'Share Achievement',
      'viewAll': 'View all',
    },
    'leaderboard': {
      'title': 'Leaderboard',
      'aboutLeagues': 'About Leagues',
      'participants': '{count} participants',
      'noRankingsYet': 'No rankings yet',
      'firstToCompete': 'Be the first to compete this week!',
      'bronzeDesc': 'Starting tier',
      'silverDesc': 'Silver tier',
      'goldDesc': 'Gold tier',
      'platinumDesc': 'Platinum tier',
      'sapphireDesc': 'Sapphire tier',
      'rubyDesc': 'Ruby tier',
      'amethystDesc': 'Amethyst tier',
      'masterDesc': 'Master tier',
    },
    'gamification': {
      'rankWeekly': 'Rank #{rank} · {xp} XP',
      'promotionZone': 'Promotion Zone',
      'demotionZone': 'Demotion Zone',
      'weekEndsIn': '{hours}h left',
    },
    'shop': {
      'title': 'Shop',
      'categoryAll': 'All',
      'categoryPowerUps': 'Power-ups',
      'categoryBoosts': 'Boosts',
      'categoryCosmetics': 'Cosmetics',
      'categorySpecial': 'Special',
      'noItemsInCategory': 'No items in this category',
      'confirmPurchase': 'Confirm Purchase',
      'confirmPurchaseQuestion': 'Purchase this item?',
      'purchase': 'Purchase',
    },
  };
}

class _FakeAuthProvider extends Fake with ChangeNotifier implements AuthProvider {
  _FakeAuthProvider(this._user);
  final UserEntity? _user;

  @override
  UserEntity? get currentUser => _user;

  @override
  UserEntity? get user => _user;

  @override
  bool get isAuthenticated => _user != null;
}

class _FakeLevelProvider extends Fake with ChangeNotifier implements LevelProvider {
  @override
  int get displayLevel => 4;

  @override
  int get totalXp => 840;

  @override
  int get totalXP => 840;

  @override
  double get displayLevelProgress => 0.45;

  @override
  int get displayXpInLevel => 180;

  @override
  int get displayXpForNextLevel => 400;

  @override
  String get proficiencyLevel => 'B1';

  @override
  String get proficiencyName => 'Intermediate';

  @override
  String get rank => 'silver';

  @override
  String get rankName => 'Silver';

  @override
  LevelTier get currentTier => LevelTiers.b1;

  @override
  Future<Map<String, dynamic>?> fetchLevelFull() async => null;
}

class _FakeProficiencyProvider extends Fake
    with ChangeNotifier
    implements ProficiencyProvider {
  final ProficiencyProfile _profile = const ProficiencyProfile(
    userId: 'u-1',
    assessedLevel: 'B1',
    overallScore: 62.5,
    totalXp: 840,
    skills: {},
    exercisesCompleted: 12,
    correctExercises: 10,
    accuracy: 83.3,
    lessonsCompleted: 14,
  );

  @override
  ProficiencyProfile get profile => _profile;

  @override
  bool get isLoading => false;

  @override
  String get levelCode => 'B1';

  @override
  String get levelName => 'Intermediate';

  @override
  String get displayName => 'B1 Intermediate';

  @override
  String get assessedLevel => 'B1';

  @override
  double get overallScore => 62.5;

  @override
  double get progressToNextLevel => 0.45;

  @override
  bool get isCloseToLevelUp => false;

  @override
  NextLevelInfo? get nextLevel => null;

  @override
  List<SkillScore> get weakestSkills => const [];

  @override
  List<SkillScore> get strongestSkills => const [];

  @override
  Map<SkillType, SkillScore> get skills => _profile.skills;

  @override
  Future<void> loadProfile() async {}
}

class _FakeProgressRepository extends Fake implements ProgressRepository {
  @override
  Future<Either<Failure, ProgressStatsEntity>> getMyProgress() async => Right(
    ProgressStatsEntity(
      summary: const UserProgressSummary(
        totalXp: 840,
        coursesEnrolled: 2,
        coursesCompleted: 1,
        lessonsCompleted: 14,
        currentStreak: 6,
        longestStreak: 11,
        achievementsUnlocked: 3,
      ),
      courseProgress: [
        CourseProgressDetail(
          courseId: 'c1',
          courseTitle: 'B1 Fluency Core',
          progressPercentage: 65,
          lessonsCompleted: 13,
          totalLessons: 20,
          totalXpEarned: 620,
          startedAt: DateTime.utc(2026, 10, 1),
          lastActivityAt: DateTime.utc(2026, 11, 24),
        ),
      ],
    ),
  );

  @override
  Future<Either<Failure, WeeklyProgressEntity>> getWeeklyProgress() async {
    final days = List.generate(
      7,
      (i) => DailyProgressEntity(
        day: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][i],
        date: DateTime.utc(2026, 11, 18 + i),
        xpEarned: i == 6 ? 120 : 20,
        lessonsCompleted: i == 6 ? 2 : 1,
        studyTimeMinutes: 15,
        vocabularyReviewed: 8,
        goalMet: true,
        isToday: i == 6,
      ),
    );
    return Right(
      WeeklyProgressEntity(
        weekProgress: days,
        totalXP: 240,
        totalLessons: 8,
        totalStudyTime: 105,
        daysActive: 5,
        currentStreak: 6,
        longestStreak: 11,
        weekGoalProgress: 0.7,
      ),
    );
  }

  @override
  Future<Either<Failure, ContentActivityEntity>> getContentActivity({
    int days = 7,
  }) async => const Right(ContentActivityEntity.empty);
}

class _FakeCourseRepository extends Fake implements CourseRepository {
  @override
  Future<Either<Failure, (List<CourseEntity>, int)>> getCourses({
    int page = 1,
    int pageSize = 20,
    String? language,
    String? level,
  }) async => const Right(([], 0));

  @override
  Future<Either<Failure, (List<CourseEntity>, int)>> getEnrolledCourses({
    int page = 1,
    int pageSize = 20,
  }) async => const Right(([], 0));

  @override
  Future<Either<Failure, List<CourseCategoryEntity>>> getCategories({
    bool activeOnly = true,
  }) async => const Right([]);
}

class _FakeUserRepository extends Fake implements UserRepository {
  @override
  Future<Either<Failure, UserStatsEntity>> getUserStats() async => const Right(
    UserStatsEntity(
      totalXP: 840,
      currentStreak: 6,
      totalCoursesCompleted: 1,
      totalLessonsCompleted: 14,
      totalVocabularyMastered: 92,
      totalTestsPassed: 4,
      totalCertificatesEarned: 1,
      averageTestScore: 88.5,
    ),
  );

  @override
  Future<Either<Failure, List<WeeklyActivityEntity>>> getWeeklyActivity() async =>
      const Right([
        WeeklyActivityEntity(
          date: '2026-11-24',
          xpEarned: 120,
          lessonsCompleted: 2,
          vocabularyLearned: 12,
        ),
      ]);
}

class _FakeAchievementRepository implements AchievementRepository {
  final List<AchievementEntity> _all = const [
    AchievementEntity(
      id: 'ach-1',
      slug: 'first-lesson',
      name: 'First Steps',
      description: 'Complete your very first lesson.',
      conditionType: 'lessons_completed',
      conditionValue: 1,
      category: 'lessons',
      xpReward: 50,
      gemsReward: 10,
      rarity: 'common',
    ),
    AchievementEntity(
      id: 'ach-2',
      slug: 'streak-7',
      name: 'Week Warrior',
      description: 'Maintain a 7-day learning streak.',
      conditionType: 'streak_days',
      conditionValue: 7,
      category: 'streak',
      xpReward: 100,
      gemsReward: 25,
      rarity: 'rare',
    ),
  ];

  @override
  Future<List<AchievementEntity>> getAllAchievements() async => _all;

  @override
  Future<List<UserAchievementEntity>> getMyAchievements() async => [
    UserAchievementEntity(
      id: 'ua-1',
      achievement: _all.first,
      unlockedAt: DateTime.utc(2026, 11, 20),
      progress: 1,
    ),
  ];

  @override
  Future<List<UserAchievementEntity>> getRecentBadges({int limit = 4}) async =>
      [];

  @override
  Future<List<UnlockedAchievement>> checkAllAchievements() async => [];
}

class _FakeGamificationRepository implements GamificationRepository {
  @override
  Future<WalletEntity> getWallet() async => const WalletEntity(
    id: 'w-1',
    userId: 'u-1',
    gems: 325,
    totalEarned: 500,
    totalSpent: 175,
  );

  @override
  Future<List<WalletTransactionEntity>> getTransactions({int limit = 50}) async =>
      [];

  @override
  Future<StarterRewardEntity?> getPendingStarterReward() async => null;

  @override
  Future<bool> acknowledgeStarterReward() async => false;

  @override
  Future<List<ShopItemEntity>> getShopItems() async => const [
    ShopItemEntity(
      id: 'item-1',
      name: 'Streak Freeze',
      description: 'Protect your streak for 1 missed day.',
      category: ShopItemEntity.categoryPowerUps,
      priceGems: 120,
      iconUrl: '',
      effectType: ShopItemEntity.effectStreakFreeze,
    ),
    ShopItemEntity(
      id: 'item-2',
      name: 'Double XP Boost',
      description: 'Earn 2x XP for the next 24 hours.',
      category: ShopItemEntity.categoryBoosts,
      priceGems: 200,
      iconUrl: '',
      effectType: ShopItemEntity.effectDoubleXP,
      effectDuration: 24,
    ),
  ];

  @override
  Future<bool> purchaseItem(String itemId, {int quantity = 1}) async => true;

  @override
  Future<List<InventoryItemEntity>> getInventory() async => const [];

  @override
  Future<Map<String, dynamic>?> useItem(String inventoryId) async => null;

  @override
  Future<String?> equipAvatar(String inventoryId) async => null;

  @override
  Future<LeaderboardEntity> getLeaderboard(String league) async {
    final now = DateTime.utc(2026, 11, 24);
    return LeaderboardEntity(
      league: league,
      weekStart: now,
      weekEnd: now.add(const Duration(days: 7)),
      totalParticipants: 18,
      currentUserRank: 2,
      entries: [
        LeaderboardEntryEntity(
          rank: 1,
          userId: 'u-top',
          username: 'minh_anh',
          displayName: 'Minh Anh',
          userRank: league,
          xpEarned: 520,
          lessonsCompleted: 11,
        ),
        LeaderboardEntryEntity(
          rank: 2,
          userId: 'u-1',
          username: 'linh_nguyen',
          displayName: 'Linh Nguyen',
          userRank: league,
          xpEarned: 410,
          lessonsCompleted: 9,
          isCurrentUser: true,
        ),
        LeaderboardEntryEntity(
          rank: 3,
          userId: 'u-3',
          username: 'alex_t',
          displayName: 'Alex Tran',
          userRank: league,
          xpEarned: 360,
          lessonsCompleted: 8,
        ),
      ],
    );
  }

  @override
  Future<LeagueStatusEntity> getLeagueStatus() async => const LeagueStatusEntity(
    league: 'silver',
    rankName: 'Silver',
    rankScore: 410,
    totalXp: 840,
    numericLevel: 4,
    proficiencyLevel: 'B1',
    currentRank: 2,
    xpEarned: 410,
    lessonsCompleted: 9,
    isInPromotionZone: true,
    weekEndsInHours: 36,
  );
}

Widget _buildHarness({
  required Widget child,
  required bool isDark,
  required ProgressProvider progressProvider,
  required HomeProvider homeProvider,
  required ContentActivityProvider contentActivityProvider,
  required AuthProvider authProvider,
  required LevelProvider levelProvider,
  required ProficiencyProvider proficiencyProvider,
  required ProfileProvider profileProvider,
  required AchievementProvider achievementProvider,
  required GamificationProvider gamificationProvider,
}) {
  return EasyLocalization(
    supportedLocales: const [Locale('en')],
    path: 'assets/i18n',
    fallbackLocale: const Locale('en'),
    startLocale: const Locale('en'),
    useOnlyLangCode: true,
    assetLoader: const _TestAssetLoader(),
    child: MultiProvider(
      providers: [
        ChangeNotifierProvider<ProgressProvider>.value(value: progressProvider),
        ChangeNotifierProvider<HomeProvider>.value(value: homeProvider),
        ChangeNotifierProvider<ContentActivityProvider>.value(
          value: contentActivityProvider,
        ),
        ChangeNotifierProvider<AuthProvider>.value(value: authProvider),
        ChangeNotifierProvider<LevelProvider>.value(value: levelProvider),
        ChangeNotifierProvider<ProficiencyProvider>.value(
          value: proficiencyProvider,
        ),
        ChangeNotifierProvider<ProfileProvider>.value(value: profileProvider),
        ChangeNotifierProvider<AchievementProvider>.value(
          value: achievementProvider,
        ),
        ChangeNotifierProvider<GamificationProvider>.value(
          value: gamificationProvider,
        ),
      ],
      child: Builder(
        builder: (context) => MaterialApp(
          locale: context.locale,
          supportedLocales: context.supportedLocales,
          localizationsDelegates: context.localizationDelegates,
          theme: AppTheme.lightTheme,
          darkTheme: AppTheme.darkTheme,
          themeMode: isDark ? ThemeMode.dark : ThemeMode.light,
          home: child,
        ),
      ),
    ),
  );
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    EasyLocalization.logger.enableLevels = [];
    await EasyLocalization.ensureInitialized();
  });

  final testUser = UserEntity(
    id: 'u-1',
    email: 'linh@lexilingo.app',
    username: 'linh_nguyen',
    displayName: 'Linh Nguyen',
    cefrLevel: 'B1',
    totalXp: 840,
    numericLevel: 4,
    currentStreak: 6,
    createdAt: DateTime.utc(2026, 1, 15),
  );

  Future<void> pumpScreen({
    required WidgetTester tester,
    required Size size,
    required bool isDark,
    required Widget screen,
    TextScaler? textScaler,
  }) async {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    final progressRepo = _FakeProgressRepository();
    final courseRepo = _FakeCourseRepository();
    final userRepo = _FakeUserRepository();
    final achievementRepo = _FakeAchievementRepository();
    final gamificationRepo = _FakeGamificationRepository();

    final progressProvider = ProgressProvider(
      getMyProgressUseCase: GetMyProgressUseCase(progressRepo),
      getCourseProgressUseCase: GetCourseProgressUseCase(progressRepo),
      completeLessonUseCase: CompleteLessonUseCase(progressRepo),
    );
    final homeProvider = HomeProvider(
      getCoursesUseCase: GetCoursesUseCase(courseRepo),
      getEnrolledCoursesUseCase: GetEnrolledCoursesUseCase(courseRepo),
      getWeeklyProgressUseCase: GetWeeklyProgressUseCase(progressRepo),
    );
    final contentActivityProvider = ContentActivityProvider(
      repository: progressRepo,
    );
    final profileProvider = ProfileProvider(
      getUserStatsUseCase: GetUserStatsUseCase(userRepo),
      getWeeklyActivityUseCase: GetWeeklyActivityUseCase(userRepo),
    );
    final achievementProvider = AchievementProvider(repository: achievementRepo);
    final gamificationProvider = GamificationProvider(
      repository: gamificationRepo,
      enableStarterReward: false,
    );

    final harness = _buildHarness(
      child: KeyedSubtree(key: UniqueKey(), child: screen),
      isDark: isDark,
      progressProvider: progressProvider,
      homeProvider: homeProvider,
      contentActivityProvider: contentActivityProvider,
      authProvider: _FakeAuthProvider(testUser),
      levelProvider: _FakeLevelProvider(),
      proficiencyProvider: _FakeProficiencyProvider(),
      profileProvider: profileProvider,
      achievementProvider: achievementProvider,
      gamificationProvider: gamificationProvider,
    );

    await tester.pumpWidget(
      textScaler == null
          ? harness
          : MediaQuery(
              data: MediaQueryData(size: size, textScaler: textScaler),
              child: harness,
            ),
    );
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 50));
    await tester.pump(const Duration(milliseconds: 250));
    await tester.pump(const Duration(milliseconds: 350));
  }

  const viewports = [
    Size(1440, 900),
    Size(1280, 800),
    Size(768, 1024),
    Size(390, 844),
  ];

  group('Account, Rewards & Progression Illustrated Screens', () {
    testWidgets('MyProgressScreen renders illustrated momentum banner with real stats in Light & Dark', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const MyProgressScreen(),
            textScaler: size.width <= 400
                ? const TextScaler.linear(0.75)
                : null,
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('6-Day Learning Momentum'), findsOneWidget);
          expect(find.text('840 XP'), findsWidgets);
        }
      }
    });

    testWidgets('ProfilePage renders illustrated learner summary banner with real user, CEFR & shortcuts', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          // On 390px under test Ahem square glyphs, scale text slightly so
          // pre-existing unowned child rows match real sans-serif proportions.
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const ProfilePage(),
            textScaler: size.width <= 400
                ? const TextScaler.linear(0.65)
                : null,
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('Learner Summary · B1'), findsOneWidget);
          expect(find.text('Linh Nguyen'), findsWidgets);
          expect(find.text('Achievements'), findsOneWidget);
        }
      }
    });

    testWidgets('AchievementsScreen renders illustrated milestone banner with real unlocked/total counts', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const AchievementsScreen(),
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('1 / 2 Achievements'), findsOneWidget);
          expect(find.text('First Steps'), findsOneWidget);

          // Badge bottom sheet still opens cleanly
          await tester.tap(find.text('First Steps'));
          await tester.pump();
          await tester.pump(const Duration(milliseconds: 300));
          expect(find.text('Complete your very first lesson.'), findsOneWidget);
          expect(find.text('First Steps'), findsAtLeastNWidgets(1));
          expect(tester.takeException(), isNull);
          Navigator.of(tester.element(find.byType(AchievementsScreen))).pop();
          await tester.pump();
          await tester.pump(const Duration(milliseconds: 250));
        }
      }
    });

    testWidgets('LeaderboardScreen renders illustrated league hero header above podium in Light & Dark', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const LeaderboardScreen(),
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('Silver League Standings'), findsOneWidget);
          expect(find.text('Rank #2'), findsOneWidget);
        }
      }
    });

    testWidgets('ShopScreen renders illustrated reward showcase header with real Gem balance', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const ShopScreen(),
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('Your Gem Balance: 325 Gems'), findsOneWidget);
          expect(find.text('Streak Freeze'), findsOneWidget);
        }
      }
    });

    testWidgets('PaywallScreen renders Beta-safe illustrated Lexi Pro showcase without faking payment', (
      tester,
    ) async {
      for (final isDark in [false, true]) {
        for (final size in viewports) {
          await pumpScreen(
            tester: tester,
            size: size,
            isDark: isDark,
            screen: const PaywallScreen(),
          );
          expect(tester.takeException(), isNull);
          expect(find.byType(LexiIllustratedBanner), findsOneWidget);
          expect(find.text('LexiLingo Premium'), findsOneWidget);
          expect(find.text('Thanh toán Web chưa mở (Beta)'), findsOneWidget);
          final cta = tester.widget<FilledButton>(find.byType(FilledButton));
          expect(cta.onPressed, isNull);
        }
      }
    });
  });
}
