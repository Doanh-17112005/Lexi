import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Purely visual Christmas Winter Wonderland world region metadata used in the
/// Learning Roadmap and Courses World Map when Christmas Mode is active.
///
/// Preserves all course structure, unit order, lesson IDs, XP, and unlock rules.
@immutable
class ChristmasRoadmapRegion {
  const ChristmasRoadmapRegion({
    required this.id,
    required this.nameEn,
    required this.nameVi,
    required this.icon,
    required this.accentHex,
  });

  final String id;
  final String nameEn;
  final String nameVi;
  final IconData icon;
  final Color accentHex;

  String localizedName(bool isVi) => isVi ? nameVi : nameEn;
}

class ChristmasRoadmapCatalog {
  const ChristmasRoadmapCatalog._();

  static const List<ChristmasRoadmapRegion> regions = [
    ChristmasRoadmapRegion(
      id: 'snowflake_village',
      nameEn: 'Snowflake Village',
      nameVi: 'Làng Bông Tuyết',
      icon: Icons.cottage_rounded,
      accentHex: Color(0xFF176B5B),
    ),
    ChristmasRoadmapRegion(
      id: 'candy_cane_forest',
      nameEn: 'Candy Cane Forest',
      nameVi: 'Rừng Kẹo Bạc Hà',
      icon: Icons.park_rounded,
      accentHex: Color(0xFFC83F47),
    ),
    ChristmasRoadmapRegion(
      id: 'gingerbread_town',
      nameEn: 'Gingerbread Town',
      nameVi: 'Thị Trấn Bánh Gừng',
      icon: Icons.bakery_dining_rounded,
      accentHex: Color(0xFFB45309),
    ),
    ChristmasRoadmapRegion(
      id: 'frozen_lake',
      nameEn: 'Frozen Lake',
      nameVi: 'Hồ Băng Ánh Trăng',
      icon: Icons.ac_unit_rounded,
      accentHex: Color(0xFF0D9488),
    ),
    ChristmasRoadmapRegion(
      id: 'christmas_market',
      nameEn: 'Christmas Market',
      nameVi: 'Chợ Giáng Sinh',
      icon: Icons.storefront_rounded,
      accentHex: Color(0xFFC83F47),
    ),
    ChristmasRoadmapRegion(
      id: 'aurora_mountain',
      nameEn: 'Aurora Mountain',
      nameVi: 'Đỉnh Cực Quang',
      icon: Icons.landscape_rounded,
      accentHex: Color(0xFF176B5B),
    ),
    ChristmasRoadmapRegion(
      id: 'santas_workshop',
      nameEn: "Santa's Workshop",
      nameVi: 'Xưởng Quà Đêm Đông',
      icon: Icons.card_giftcard_rounded,
      accentHex: Color(0xFF946308),
    ),
    ChristmasRoadmapRegion(
      id: 'winter_castle',
      nameEn: 'Winter Castle',
      nameVi: 'Lâu Đài Tuyết',
      icon: Icons.castle_rounded,
      accentHex: Color(0xFF112D4E),
    ),
  ];

  static ChristmasRoadmapRegion regionForIndex(int index) {
    final safe = index < 0 ? 0 : index;
    return regions[safe % regions.length];
  }

  static ChristmasRoadmapRegion regionForCefr(String cefrCode) {
    switch (cefrCode.trim().toUpperCase()) {
      case 'A1':
        return regions[0];
      case 'A2':
        return regions[1];
      case 'B1':
        return regions[2];
      case 'B2':
        return regions[4];
      case 'C1':
        return regions[5];
      case 'C2':
        return regions[7];
      default:
        return regions[0];
    }
  }

  static Color accentFor(UniverseTokens u, int index) {
    switch (index % 3) {
      case 0:
        return u.pineGreen;
      case 1:
        return u.christmasRed;
      default:
        return u.warmGoldText;
    }
  }
}
