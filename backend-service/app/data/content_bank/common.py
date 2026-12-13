"""Shared constructors, attribution, topic mapping, and explanation helpers for content_bank builders."""

from __future__ import annotations

from typing import Any

from app.services.multiskill_factory_service import (
    DEFAULT_BANK_ATTRIBUTION,
    DEFAULT_BANK_LICENSE,
    DEFAULT_SKILL_BY_CONTENT_TYPE,
    DIFFICULTY_BY_CEFR,
    _slugify,
)
from app.services.content_publication_policy import PUBLICATION_DRAFT
from app.services.vocabulary_catalog_policy import CANONICAL_TOPICS, canonical_topic

_SUBTOPIC_TO_CANONICAL: dict[str, str] = {
    "everyday": "daily",
    "shopping": "daily",
    "food": "daily",
    "health": "daily",
    "social": "daily",
    "family": "daily",
    "home": "daily",
    "weather": "daily",
    "work": "business",
    "career": "business",
    "finance": "business",
    "office": "business",
    "school": "general",
    "education": "general",
    "study": "general",
    "culture": "general",
    "tech": "technology",
    "software": "technology",
    "environment": "science",
    "nature": "science",
}


def resolve_topic_and_subtopic(raw_topic: str) -> tuple[str, str]:
    """Map thematic subtopics strictly onto `CANONICAL_TOPICS` while keeping original subtopic."""
    cleaned = raw_topic.strip().lower()
    canon = canonical_topic(cleaned)
    if canon in CANONICAL_TOPICS:
        return canon, cleaned
    mapped = _SUBTOPIC_TO_CANONICAL.get(cleaned, "general")
    return mapped, cleaned


def make_sentence_item(
    slug: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    ipa: str,
    usage_context: str,
    alternatives: list[str],
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "sentence",
        "skill": DEFAULT_SKILL_BY_CONTENT_TYPE["sentence"],
        "sub_mode": subtopic,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "subtopic": subtopic,
            "ipa_focus": ipa,
            "usage_context": usage_context,
            "alternatives": list(alternatives),
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_grammar_item(
    slug: str,
    cefr: str,
    raw_topic: str,
    exercise_type: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    theory: str,
    form: str,
    usage: str,
    common_mistakes: list[str],
    correct_answer: str,
    explanation: dict[str, Any],
    *,
    options: list[str] | None = None,
    accepted_answers: list[str] | None = None,
    ipa: str | None = None,
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    cleaned_exp = {k: v for k, v in explanation.items() if v not in (None, "", [], {})}
    payload: dict[str, Any] = {
        "exercise_type": exercise_type,
        "subtopic": subtopic,
        "theory": theory,
        "form": form,
        "usage": usage,
        "common_mistakes": list(common_mistakes),
        "correct_answer": correct_answer,
        "explanation": cleaned_exp,
    }
    if options is not None:
        payload["options"] = list(options)
    if accepted_answers is not None:
        payload["accepted_answers"] = list(accepted_answers)
    return {
        "slug": _slugify(slug),
        "content_type": "grammar",
        "skill": "grammar",
        "sub_mode": exercise_type,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": payload,
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_speaking_item(
    slug: str,
    mode: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    ipa: str,
    sample_response: str,
    alternatives: list[str],
    focus_criteria: list[str],
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "speaking",
        "skill": "speaking",
        "sub_mode": mode,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "mode": mode,
            "subtopic": subtopic,
            "sample_response": sample_response,
            "alternative_expressions": list(alternatives),
            "focus_criteria": list(focus_criteria),
            "cue_notes": prompt_vi,
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_listening_item(
    slug: str,
    listening_type: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    transcript: str,
    transcript_vi: str,
    dictation_target: str,
    questions: list[dict[str, Any]],
    *,
    ipa: str | None = None,
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "listening",
        "skill": "listening",
        "sub_mode": listening_type,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "listening_type": listening_type,
            "subtopic": subtopic,
            "transcript": transcript,
            "transcript_vi": transcript_vi,
            "dictation_target": dictation_target,
            "recommended_speeds": [0.75, 1.0, 1.25],
            "questions": list(questions),
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_reading_item(
    slug: str,
    reading_type: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    passage: str,
    passage_vi: str,
    contextual_vocabulary: list[dict[str, str]],
    questions: list[dict[str, Any]],
    *,
    ipa: str | None = None,
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "reading",
        "skill": "reading",
        "sub_mode": reading_type,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "reading_type": reading_type,
            "subtopic": subtopic,
            "passage": passage,
            "passage_vi": passage_vi,
            "contextual_vocabulary": list(contextual_vocabulary),
            "questions": list(questions),
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_writing_item(
    slug: str,
    writing_type: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    min_words: int,
    max_words: int,
    checklist: list[str],
    useful_phrases: list[str],
    model_outline: str,
    *,
    ipa: str | None = None,
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "writing",
        "skill": "writing",
        "sub_mode": writing_type,
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "writing_type": writing_type,
            "subtopic": subtopic,
            "min_words": min_words,
            "max_words": max_words,
            "checklist": list(checklist),
            "useful_phrases": list(useful_phrases),
            "model_outline": model_outline,
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }


def make_dialogue_item(
    slug: str,
    cefr: str,
    raw_topic: str,
    title: str,
    prompt_en: str,
    prompt_vi: str,
    context_vi: str,
    turns: list[dict[str, str]],
    key_phrases: list[str],
    *,
    ipa: str | None = None,
) -> dict[str, Any]:
    topic, subtopic = resolve_topic_and_subtopic(raw_topic)
    return {
        "slug": _slugify(slug),
        "content_type": "dialogue",
        "skill": DEFAULT_SKILL_BY_CONTENT_TYPE["dialogue"],
        "sub_mode": f"{subtopic}_dialogue",
        "cefr_level": cefr.upper(),
        "topic": topic,
        "difficulty": DIFFICULTY_BY_CEFR[cefr.upper()],
        "title": title,
        "prompt_en": prompt_en,
        "prompt_vi": prompt_vi,
        "ipa": ipa,
        "payload": {
            "subtopic": subtopic,
            "context_vi": context_vi,
            "turns": list(turns),
            "key_phrases": list(key_phrases),
        },
        "source_attribution": dict(DEFAULT_BANK_ATTRIBUTION),
        "license_provenance": dict(DEFAULT_BANK_LICENSE),
        "generation_origin": "editorial",
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
    }
