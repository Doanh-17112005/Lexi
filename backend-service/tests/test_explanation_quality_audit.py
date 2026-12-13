"""Automated CEFR A1-C2 pedagogical explanation quality & zero-boilerplate audit."""

from __future__ import annotations

import re

from app.routes.games import FILL_BLANK_BANK, GAME_WORDS_SEED, GRAMMAR_QUIZ_BANK
from app.services.game_explanation_service import (
    _SENTENCE_VI_MAP,
    build_choice_explanation,
    build_lesson_exercise_explanation,
    build_matching_explanation,
    build_vocabulary_explanation,
)

BANNED_BOILERPLATE = (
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


def test_all_bank_questions_across_a1_to_c2_have_clean_deep_explanations() -> None:
    """Every A1-C2 fill-blank and grammar-quiz item produces natural Vietnamese deep explanations with zero boilerplate."""
    for cefr in ("A1", "A2", "B1", "B2", "C1", "C2"):
        expected_depth = (
            "foundational"
            if cefr in {"A1", "A2"}
            else "advanced"
            if cefr in {"C1", "C2"}
            else "intermediate"
        )
        for bank_name, bank in (
            ("fill_blank", FILL_BLANK_BANK[cefr]),
            ("grammar_quiz", GRAMMAR_QUIZ_BANK[cefr]),
        ):
            assert bank, f"{bank_name} missing items for {cefr}"
            for item in bank:
                prompt = item.get("sentence") or item.get("question")
                rule = item.get("grammar_tip") or item.get("explanation") or ""
                assert prompt.strip().casefold() in _SENTENCE_VI_MAP, (
                    f"{bank_name} [{cefr}] missing natural Vietnamese translation for: {prompt}"
                )
                detail = build_choice_explanation(
                    prompt=prompt,
                    options=list(item["options"]),
                    correct_answer=item["correct_answer"],
                    rule=rule,
                    topic=item.get("topic"),
                    cefr_level=cefr,
                )
                assert detail["explanation_depth"] == expected_depth
                assert detail["vietnamese_translation"]
                assert _VI_ACCENT_RE.search(detail["why_correct"])
                assert _VI_ACCENT_RE.search(detail["memory_tip"])
                assert set(detail["option_analysis"].keys()) == set(item["options"])
                for opt, analysis in detail["option_analysis"].items():
                    if opt != item["correct_answer"]:
                        # Distractor analysis must explain why wrong, not just echo answer
                        assert _VI_ACCENT_RE.search(analysis)
                        assert analysis.strip() != item["correct_answer"]

                flat_blob = " ".join(
                    [
                        detail["summary"],
                        detail["why_correct"],
                        detail["memory_tip"],
                        *(detail["common_mistakes"] or []),
                        *(ex["en"] + " " + ex["vi"] for ex in detail["additional_examples"]),
                    ]
                )
                for banned in BANNED_BOILERPLATE:
                    assert banned not in flat_blob, f"Banned boilerplate '{banned}' in {bank_name} {cefr}"


def test_vocabulary_and_matching_explanations_across_all_cefr_levels() -> None:
    """Vocabulary (scramble/spelling/hangman) and matching explanations avoid boilerplate and double-letter falsehoods."""
    for cefr in ("A1", "A2", "B1", "B2", "C1", "C2"):
        sample = next(w for w in GAME_WORDS_SEED if w["cefr_level"] == cefr)
        vocab_exp = build_vocabulary_explanation(
            word=sample["word"],
            definition=sample["definition"],
            example=sample["example_sentence"],
            translation=sample["vietnamese_translation"],
            ipa=sample["ipa_pronunciation"],
            part_of_speech=sample.get("part_of_speech") or "noun",
            cefr_level=cefr,
            category=sample["category"],
            synonyms=sample["synonyms"],
        )
        match_exp = build_matching_explanation(
            word=sample["word"],
            match_text=sample["definition"],
            definition=sample["definition"],
            example=sample["example_sentence"],
            translation=sample["vietnamese_translation"],
            ipa=sample["ipa_pronunciation"],
            part_of_speech=sample.get("part_of_speech") or "noun",
            cefr_level=cefr,
            category=sample["category"],
            synonyms=sample["synonyms"],
            variant="definition",
        )
        assert vocab_exp["ipa"] == sample["ipa_pronunciation"]
        assert vocab_exp["memory_tip"] and _VI_ACCENT_RE.search(vocab_exp["memory_tip"])
        assert match_exp["why_correct"] and not match_exp["why_correct"].startswith("Theo chế độ '")

        has_double = any(
            sample["word"][i].casefold() == sample["word"][i + 1].casefold()
            for i in range(len(sample["word"]) - 1)
        )
        mistakes_blob = " ".join(vocab_exp["common_mistakes"])
        if not has_double:
            assert "ký tự kép" not in mistakes_blob

        for blob in (
            vocab_exp["why_correct"] + " " + " ".join(ex["en"] + " " + ex["vi"] for ex in vocab_exp["additional_examples"]),
            match_exp["why_correct"] + " " + match_exp["summary"],
        ):
            for banned in BANNED_BOILERPLATE:
                assert banned not in blob, f"Banned boilerplate '{banned}' found for word '{sample['word']}'"


def test_missing_optional_fields_never_fabricate_examples_or_translations() -> None:
    """When examples or Vietnamese translations are missing, return honest empty/None rather than inventing prose."""
    vocab_missing = build_vocabulary_explanation(
        word="epiphany",
        definition="A sudden intuitive realization.",
        example=None,
        translation=None,
        ipa=None,
        part_of_speech="noun",
        cefr_level="C2",
    )
    assert vocab_missing["additional_examples"] == []
    assert vocab_missing["vietnamese_translation"] is None
    assert vocab_missing["ipa"] is None

    choice_missing = build_choice_explanation(
        prompt="Unseen sentence ___ carefully.",
        options=["works", "work", "working", "worked"],
        correct_answer="works",
        rule="Third-person singular takes -s.",
        cefr_level="A2",
    )
    assert choice_missing["vietnamese_translation"] is None

    lesson_missing = build_lesson_exercise_explanation(
        question="Custom ___ exercise.",
        correct_answer="reading",
        options=["reading", "read", "reads", "to read"],
        raw_explanation="Enjoy takes gerund V-ing.",
        cefr_level="B1",
    )
    assert lesson_missing["ipa"] is None
    assert lesson_missing["vietnamese_translation"] is None
    assert lesson_missing["part_of_speech"] is None
