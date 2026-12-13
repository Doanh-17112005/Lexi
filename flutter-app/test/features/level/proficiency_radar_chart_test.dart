import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:lexilingo_app/core/network/api_client.dart';
import 'package:lexilingo_app/features/level/data/datasources/proficiency_data_source.dart';
import 'package:lexilingo_app/features/level/domain/entities/proficiency_entity.dart';
import 'package:lexilingo_app/features/level/presentation/providers/proficiency_provider.dart';
import 'package:lexilingo_app/features/level/presentation/widgets/proficiency_card.dart';
import 'package:lexilingo_app/features/level/presentation/widgets/proficiency_radar_chart.dart';
import 'package:provider/provider.dart';

class _TestProficiencyProvider extends ProficiencyProvider {
  _TestProficiencyProvider(ProficiencyProfile profile)
    : _testProfile = profile,
      super(dataSource: ProficiencyDataSource(apiClient: ApiClient()));

  final ProficiencyProfile _testProfile;

  @override
  ProficiencyProfile get profile => _testProfile;

  @override
  bool get isLoading => false;
}

void main() {
  testWidgets(
    'ProficiencyRadarChart normalizes 0..100 and 0..1 scores without 100x inflation',
    (tester) async {
      await tester.pumpWidget(
        const MaterialApp(
          home: Scaffold(
            body: ProficiencyRadarChart(
              animate: false,
              scores: {
                'Pronunciation': 100.0,
                'Vocabulary': 21.28,
                'Fluency': 60.82,
                'Grammar': 40.64,
                'Intonation': 51.03,
              },
            ),
          ),
        ),
      );
      await tester.pump();

      final semantics = tester.getSemantics(find.byType(ProficiencyRadarChart));
      expect(
        semantics.label,
        'Your proficiency: Pronunciation 100%, Vocabulary 21%, Fluency 61%, Grammar 41%, Intonation 51%',
      );
    },
  );

  testWidgets(
    'ProficiencyCard maps 0..100 SkillScore values cleanly to 0..100% semantics',
    (tester) async {
      final profile = ProficiencyProfile(
        userId: 'u-demo',
        assessedLevel: 'B1',
        overallScore: 62.0,
        totalXp: 500,
        exercisesCompleted: 20,
        correctExercises: 15,
        lessonsCompleted: 18,
        accuracy: 75.0,
        skills: {
          SkillType.speaking: const SkillScore(
            skill: SkillType.speaking,
            score: 100.0,
            confidence: 0.9,
            estimatedLevel: 'B2',
            accuracy: 95.0,
            trend: 'improving',
            exercisesCompleted: 5,
          ),
          SkillType.listening: const SkillScore(
            skill: SkillType.listening,
            score: 2.06,
            confidence: 0.7,
            estimatedLevel: 'A2',
            accuracy: 70.0,
            trend: 'stable',
            exercisesCompleted: 5,
          ),
          SkillType.vocabulary: const SkillScore(
            skill: SkillType.vocabulary,
            score: 21.28,
            confidence: 0.8,
            estimatedLevel: 'B1',
            accuracy: 80.0,
            trend: 'improving',
            exercisesCompleted: 5,
          ),
          SkillType.reading: const SkillScore(
            skill: SkillType.reading,
            score: 21.28,
            confidence: 0.8,
            estimatedLevel: 'B1',
            accuracy: 80.0,
            trend: 'stable',
            exercisesCompleted: 5,
          ),
          SkillType.grammar: const SkillScore(
            skill: SkillType.grammar,
            score: 40.64,
            confidence: 0.8,
            estimatedLevel: 'B1',
            accuracy: 78.0,
            trend: 'stable',
            exercisesCompleted: 5,
          ),
          SkillType.writing: const SkillScore(
            skill: SkillType.writing,
            score: 40.64,
            confidence: 0.7,
            estimatedLevel: 'B1',
            accuracy: 75.0,
            trend: 'stable',
            exercisesCompleted: 5,
          ),
        },
      );

      final provider = _TestProficiencyProvider(profile);
      await tester.pumpWidget(
        ChangeNotifierProvider<ProficiencyProvider>.value(
          value: provider,
          child: const MaterialApp(
            home: Scaffold(body: SingleChildScrollView(child: ProficiencyCard())),
          ),
        ),
      );
      await tester.pump(const Duration(milliseconds: 1300));

      final semantics = tester.getSemantics(find.byType(ProficiencyRadarChart));
      expect(
        semantics.label,
        'Your proficiency: Pronunciation 100%, Vocabulary 21%, Fluency 61%, Grammar 41%, Intonation 51%',
      );
    },
  );
}
