import 'package:flutter/material.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_detail_entity.dart';
import 'package:lexilingo_app/features/course/domain/entities/course_entity.dart';
import 'package:lexilingo_app/features/learning/domain/entities/course_roadmap.dart';

enum GalaxyWorldStatus { completed, active, available, locked, unlinked }

@immutable
class CefrWorldSpec {
  const CefrWorldSpec({
    required this.cefrCode,
    required this.worldName,
    required this.taglineKey,
    required this.planetIndex,
  });

  final String cefrCode;
  final String worldName;
  final String taglineKey;
  final int planetIndex;

  Color primaryAccent(UniverseTokens u) {
    switch (planetIndex) {
      case 0:
        return u.teal;
      case 1:
        return const Color(0xFF0EA5E9);
      case 2:
        return u.tealText;
      case 3:
        return u.violet;
      case 4:
        return u.amber;
      case 5:
      default:
        return u.coral;
    }
  }

  Color secondaryAccent(UniverseTokens u) {
    switch (planetIndex) {
      case 0:
        return const Color(0xFF0F766E);
      case 1:
        return u.teal;
      case 2:
        return u.violet;
      case 3:
        return const Color(0xFF6366F1);
      case 4:
        return u.coral;
      case 5:
      default:
        return u.violet;
    }
  }
}

const List<CefrWorldSpec> kLexiGalaxyWorlds = [
  CefrWorldSpec(
    cefrCode: 'A1',
    worldName: 'Launch Station',
    taglineKey: 'course.galaxyWorldA1Tag',
    planetIndex: 0,
  ),
  CefrWorldSpec(
    cefrCode: 'A2',
    worldName: 'Discovery Moon',
    taglineKey: 'course.galaxyWorldA2Tag',
    planetIndex: 1,
  ),
  CefrWorldSpec(
    cefrCode: 'B1',
    worldName: 'Orbit City',
    taglineKey: 'course.galaxyWorldB1Tag',
    planetIndex: 2,
  ),
  CefrWorldSpec(
    cefrCode: 'B2',
    worldName: 'Nebula Fields',
    taglineKey: 'course.galaxyWorldB2Tag',
    planetIndex: 3,
  ),
  CefrWorldSpec(
    cefrCode: 'C1',
    worldName: 'Stellar Academy',
    taglineKey: 'course.galaxyWorldC1Tag',
    planetIndex: 4,
  ),
  CefrWorldSpec(
    cefrCode: 'C2',
    worldName: 'Infinity Horizon',
    taglineKey: 'course.galaxyWorldC2Tag',
    planetIndex: 5,
  ),
];

@immutable
class GalaxyWorldNode {
  const GalaxyWorldNode({
    required this.spec,
    this.course,
    this.detail,
    this.roadmap,
  });

  final CefrWorldSpec spec;
  final CourseEntity? course;
  final CourseDetailEntity? detail;
  final CourseRoadmap? roadmap;

  bool get hasCourse => course != null;
  bool get isEnrolled => detail?.isEnrolled ?? course?.isEnrolled ?? false;

  int get totalLessons {
    if (roadmap != null && roadmap!.totalLessons > 0) {
      return roadmap!.totalLessons;
    }
    if (detail != null) {
      final unitSum = detail!.units.fold<int>(
        0,
        (acc, u) => acc + u.lessons.length,
      );
      if (unitSum > 0) return unitSum;
      return detail!.totalLessons;
    }
    return course?.totalLessons ?? 0;
  }

  int get completedLessons {
    if (roadmap != null) {
      return roadmap!.completedLessons;
    }
    if (detail != null) {
      return detail!.units.fold<int>(
        0,
        (acc, u) =>
            acc + u.lessons.where((l) => l.isCompleted == true).length,
      );
    }
    return 0;
  }

  double get progressFraction {
    if (roadmap != null && roadmap!.totalLessons > 0) {
      return (roadmap!.completionPercentage / 100).clamp(0.0, 1.0);
    }
    final raw = detail?.userProgress ?? course?.userProgress ?? 0.0;
    return (raw / 100).clamp(0.0, 1.0);
  }

  bool get hasLockedOnlyLessons {
    if (roadmap != null && roadmap!.units.isNotEmpty) {
      final lessons = roadmap!.units.expand((u) => u.lessons).toList();
      return lessons.isNotEmpty && lessons.every((l) => l.isLocked);
    }
    if (detail != null && detail!.units.isNotEmpty) {
      final lessons = detail!.units.expand((u) => u.lessons).toList();
      return lessons.isNotEmpty && lessons.every((l) => l.isLocked == true);
    }
    return false;
  }

  GalaxyWorldStatus get status {
    if (course == null) return GalaxyWorldStatus.unlinked;
    if (progressFraction >= 1.0 ||
        (totalLessons > 0 && completedLessons >= totalLessons)) {
      return GalaxyWorldStatus.completed;
    }
    if (hasLockedOnlyLessons) return GalaxyWorldStatus.locked;
    if (isEnrolled || progressFraction > 0) return GalaxyWorldStatus.active;
    return GalaxyWorldStatus.available;
  }
}

/// Maps real backend courses onto the six CEFR worlds cleanly without inventing
/// missing courses or artificial progression locks.
List<GalaxyWorldNode> buildLexiGalaxyNodes(
  List<CourseEntity> courses, {
  CourseDetailEntity? activeDetail,
  CourseRoadmap? activeRoadmap,
  Map<String, CourseDetailEntity> detailCache = const {},
  Map<String, CourseRoadmap> roadmapCache = const {},
}) {
  return kLexiGalaxyWorlds.map((spec) {
    CourseEntity? matched;
    for (final c in courses) {
      if (c.level.trim().toUpperCase() == spec.cefrCode) {
        matched = c;
        break;
      }
    }

    final detailMatches = matched == null
        ? null
        : (activeDetail != null && activeDetail.id == matched.id)
        ? activeDetail
        : detailCache[matched.id];
    final roadmapMatches = matched == null
        ? null
        : (activeRoadmap != null && activeRoadmap.courseId == matched.id)
        ? activeRoadmap
        : roadmapCache[matched.id];

    return GalaxyWorldNode(
      spec: spec,
      course: matched,
      detail: detailMatches,
      roadmap: roadmapMatches,
    );
  }).toList();
}

/// Chooses the best initial selected world: active enrolled world first, else
/// first available world (typically A1 Launch Station).
String resolveInitialGalaxyCefr(List<GalaxyWorldNode> nodes) {
  for (final n in nodes) {
    if (n.status == GalaxyWorldStatus.active) return n.spec.cefrCode;
  }
  for (final n in nodes) {
    if (n.hasCourse) return n.spec.cefrCode;
  }
  return kLexiGalaxyWorlds.first.cefrCode;
}
