"""Quality-gate tests for the 12-section CEFR-adaptive Game Explanation Engine.

Validates:
- Applicable 12 canonical sections (`correct_answer`, `vietnamese_meaning`,
  `why_correct`, `why_others_wrong`, `grammar_rule`, `ipa`, `part_of_speech`,
  `bilingual_examples`, `usage_context`, `alternatives`, `common_mistakes`,
  `memory_tip`)
- Clean key omission when inapplicable (e.g. omit `grammar_rule` on spelling/vocab
  items without a grammar rule; omit `why_others_wrong` when there are no distractors)
- Zero generic boilerplate (`Đây là đáp án đúng...`, `Try using`, etc.)
- Distinct CEFR depth scaling across A1/A2 (foundational), B1/B2 (intermediate),
  and C1/C2 (advanced)
"""

from __future__ import annotations

import re

from app.routes.games import FILL_BLANK_BANK, GAME_WORDS_SEED, GRAMMAR_QUIZ_BANK
from app.services.game_explanation_service import (
    build_choice_explanation,
    build_lesson_exercise_explanation,
    build_matching_explanation,
    build_vocabulary_explanation,
)

DISALLOWED_BOILERPLATE = (
    "Đây là đáp án đúng",
    "Try using",
    "learning how to use",
    "feels natural to",
    "In everyday English (",
    "Câu hoàn chỉnh mang nghĩa phù hợp ngữ cảnh",
    "Theo chế độ '",
    "Ví dụ minh họa cho '",
)

_VI_ACCENT_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)


def _assert_no_boilerplate(text_val: str, ctx: str) -> None:
    for banned in DISALLOWED_BOILERPLATE:
        assert banned not in text_val, f"Boilerplate '{banned}' detected in {ctx}: {text_val}"


def test_choice_games_emit_all_applicable_12_sections_without_boilerplate() -> None:
    """Fill-blank and grammar-quiz choice questions emit complete 12-section explanations."""
    for cefr in ("A1", "A2", "B1", "B2", "C1", "C2"):
        for bank_name, bank in (
            ("fill_blank", FILL_BLANK_BANK[cefr]),
            ("grammar_quiz", GRAMMAR_QUIZ_BANK[cefr]),
        ):
            sample = bank[0]
            prompt = sample.get("sentence") or sample.get("question")
            rule = sample.get("grammar_tip") or sample.get("explanation") or ""
            exp = build_choice_explanation(
                prompt=prompt,
                options=list(sample["options"]),
                correct_answer=sample["correct_answer"],
                rule=rule,
                topic=sample.get("topic"),
                cefr_level=cefr,
            )

            assert exp["correct_answer"] == sample["correct_answer"]
            assert exp["vietnamese_meaning"]
            assert exp["why_correct"] and _VI_ACCENT_RE.search(exp["why_correct"])
            assert exp["grammar_rule"] and _VI_ACCENT_RE.search(exp["grammar_rule"])
            assert isinstance(exp["why_others_wrong"], dict)
            assert sample["correct_answer"] not in exp["why_others_wrong"]
            assert len(exp["why_others_wrong"]) == len(sample["options"]) - 1
            assert isinstance(exp["bilingual_examples"], list) and exp["bilingual_examples"]
            assert all(ex.get("en") and ex.get("vi") for ex in exp["bilingual_examples"])
            assert exp["usage_context"] and _VI_ACCENT_RE.search(exp["usage_context"])
            assert isinstance(exp["common_mistakes"], list) and exp["common_mistakes"]
            assert exp["memory_tip"] and _VI_ACCENT_RE.search(exp["memory_tip"])

            for field_text in (
                exp["summary"],
                exp["why_correct"],
                exp["grammar_rule"],
                exp["usage_context"],
                exp["memory_tip"],
                *exp["why_others_wrong"].values(),
            ):
                _assert_no_boilerplate(field_text, f"{bank_name}/{cefr}")


def test_irrelevant_keys_cleanly_omitted_on_spelling_and_no_distractor_items() -> None:
    """Spelling-only and distractor-free items cleanly omit irrelevant sections."""
    spelling_only = build_vocabulary_explanation(
        word="accommodation",
        definition="A room, group of rooms, or building in which someone may live or stay.",
        example="We booked quiet hotel accommodation near the beach.",
        translation="chỗ ở, nơi lưu trú",
        ipa="/əˌkɒməˈdeɪʃən/",
        part_of_speech="noun",
        cefr_level="B1",
        category="travel",
        game_type="spelling_bee",
    )
    assert "grammar_rule" not in spelling_only
    assert "why_others_wrong" not in spelling_only
    assert "alternatives" not in spelling_only
    assert spelling_only["correct_answer"] == "accommodation"
    assert spelling_only["vietnamese_meaning"] == "chỗ ở, nơi lưu trú"
    assert spelling_only["ipa"] == "/əˌkɒməˈdeɪʃən/"
    assert spelling_only["part_of_speech"] == "noun"
    assert spelling_only["usage_context"]
    assert spelling_only["memory_tip"]

    sparse_vocab = build_vocabulary_explanation(
        word="brief",
        definition="Lasting only a short time.",
        example=None,
        translation=None,
        ipa=None,
        part_of_speech=None,
        cefr_level="A2",
    )
    assert "grammar_rule" not in sparse_vocab
    assert "why_others_wrong" not in sparse_vocab
    assert "vietnamese_meaning" not in sparse_vocab
    assert "bilingual_examples" not in sparse_vocab
    assert "alternatives" not in sparse_vocab
    assert "part_of_speech" not in sparse_vocab

    no_distractor_choice = build_choice_explanation(
        prompt="He ___ tea every morning.",
        options=["drinks"],
        correct_answer="drinks",
        rule="Present Simple third-person singular.",
        cefr_level="A1",
    )
    assert "why_others_wrong" not in no_distractor_choice
    assert "ipa" not in no_distractor_choice
    assert "part_of_speech" not in no_distractor_choice


def test_distinct_cefr_depth_between_a1_b1_and_c2_explanations() -> None:
    """A1/A2, B1/B2, and C1/C2 produce genuinely distinct explanation depth & register."""
    q_a1 = build_choice_explanation(
        prompt="She ___ a student.",
        options=["is", "are", "am", "be"],
        correct_answer="is",
        rule="To be singular.",
        cefr_level="A1",
        topic="to_be",
    )
    q_b2 = build_choice_explanation(
        prompt="Although she was tired, she ___ the presentation.",
        options=["finished", "finish", "finishing", "finishes"],
        correct_answer="finished",
        rule="Past clause consistency.",
        cefr_level="B2",
        topic="past_simple",
    )
    q_c2 = build_choice_explanation(
        prompt="Were the committee ___ the proposal, funding would start next quarter.",
        options=["to approve", "approving", "approved", "approve"],
        correct_answer="to approve",
        rule="Inverted second conditional.",
        cefr_level="C2",
        topic="advanced_conditionals",
    )

    assert q_a1["explanation_depth"] == "foundational"
    assert q_b2["explanation_depth"] == "intermediate"
    assert q_c2["explanation_depth"] == "advanced"

    assert len({q_a1["why_correct"], q_b2["why_correct"], q_c2["why_correct"]}) == 3
    assert len({q_a1["usage_context"], q_b2["usage_context"], q_c2["usage_context"]}) == 3
    assert len({q_a1["grammar_rule"], q_b2["grammar_rule"], q_c2["grammar_rule"]}) == 3
    assert "nền tảng" in q_a1["usage_context"].lower()
    assert "học thuật" in q_c2["usage_context"].lower() or "trang trọng" in q_c2["usage_context"].lower()

    # Matching & lesson explanations obey the exact same non-boilerplate rules
    seed_word = GAME_WORDS_SEED[0]
    match_exp = build_matching_explanation(
        word=seed_word["word"],
        match_text=seed_word["definition"],
        definition=seed_word["definition"],
        example=seed_word.get("example_sentence"),
        translation=seed_word.get("vietnamese_translation"),
        ipa=seed_word.get("ipa_pronunciation"),
        cefr_level=seed_word["cefr_level"],
        category=seed_word["category"],
        synonyms=seed_word.get("synonyms"),
        variant="definition",
    )
    assert "grammar_rule" not in match_exp
    assert "why_others_wrong" not in match_exp
    _assert_no_boilerplate(match_exp["why_correct"], "matching")

    lesson_exp = build_lesson_exercise_explanation(
        question="Hardly ___ when the storm broke out.",
        correct_answer="had we arrived",
        options=["had we arrived", "we had arrived", "arrived we", "did we arrived"],
        raw_explanation="Negative inversion with Hardly.",
        cefr_level="C1",
        topic="inversion",
    )
    assert lesson_exp["explanation_depth"] == "advanced"
    assert lesson_exp["why_others_wrong"]
    assert lesson_exp["grammar_rule"]
