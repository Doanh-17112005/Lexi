"""Rubric-Driven Writing Evaluation Service for Six-Skill Studio.

Evaluates `sentence_construction`, `message`, `email`, `paragraph`, `essay`,
and `report` submissions across CEFR A1-C2 with word-count bounds, checklist
coverage, grammar/spelling/run-on checks, lexical diversity, coherence
transitions, bilingual actionable corrections, and an upgraded sample revision.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from app.services.speaking_evaluation_service import (
    _detect_grammar_suggestions,
    _normalize_word,
    _tokenize_words,
)

WRITING_TYPES: tuple[str, ...] = (
    "sentence_construction",
    "message",
    "email",
    "paragraph",
    "essay",
    "report",
)

_DEFAULT_WORD_BOUNDS: dict[str, tuple[int, int]] = {
    "sentence_construction": (6, 35),
    "message": (20, 85),
    "email": (35, 150),
    "paragraph": (50, 160),
    "essay": (110, 320),
    "report": (90, 280),
}

_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "the",
        "is",
        "are",
        "am",
        "was",
        "were",
        "to",
        "of",
        "in",
        "on",
        "at",
        "for",
        "with",
        "and",
        "or",
        "but",
        "if",
        "so",
        "that",
        "this",
        "it",
        "i",
        "you",
        "we",
        "they",
        "he",
        "she",
        "my",
        "your",
        "our",
        "their",
    }
)

_TRANSITION_WORDS: tuple[str, ...] = (
    "first",
    "firstly",
    "second",
    "secondly",
    "finally",
    "however",
    "therefore",
    "moreover",
    "furthermore",
    "consequently",
    "nevertheless",
    "although",
    "because",
    "since",
    "for example",
    "for instance",
    "in addition",
    "on the other hand",
    "in conclusion",
    "to sum up",
    "meanwhile",
    "instead",
    "as a result",
)

_COMMON_MISSPELLINGS: dict[str, str] = {
    "recieve": "receive",
    "recieved": "received",
    "seperate": "separate",
    "seperated": "separated",
    "definately": "definitely",
    "occured": "occurred",
    "untill": "until",
    "tommorow": "tomorrow",
    "tomorow": "tomorrow",
    "becuase": "because",
    "beacuse": "because",
    "enviroment": "environment",
    "goverment": "government",
    "accomodate": "accommodate",
    "writting": "writing",
    "studing": "studying",
    "languge": "language",
    "importent": "important",
    "diferent": "different",
    "freind": "friend",
    "thier": "their",
    "beleive": "believe",
    "beleived": "believed",
    "acheive": "achieve",
    "acheived": "achieved",
    "grammer": "grammar",
    "bussiness": "business",
    "adress": "address",
    "calender": "calendar",
    "succesful": "successful",
    "profesional": "professional",
    "recomend": "recommend",
    "neccessary": "necessary",
    "immediatly": "immediately",
}

_GREETING_CUES = ("hi ", "hello", "dear ", "good morning", "good afternoon", "good evening", "hey ")
_CLOSING_CUES = ("best", "regards", "sincerely", "thanks", "thank you", "cheers", "yours", "let me know", "see you")
_TIME_CUES_RE = re.compile(
    r"\b(\d{1,2}(:\d{2})?\s*(am|pm)?|tomorrow|today|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|next\s+week)\b",
    re.IGNORECASE,
)


def _check_checklist_item(item: str, response_lower: str, prompt_lower: str) -> tuple[bool, str]:
    item_lower = item.lower()

    if any(k in item_lower for k in ("greeting", "salutation", "chào")):
        matched = [g.strip() for g in _GREETING_CUES if g in response_lower]
        return (bool(matched), matched[0] if matched else "Thiếu lời chào mở đầu phù hợp.")

    if any(k in item_lower for k in ("closing", "sign-off", "confirmation", "kết", "xác nhận")):
        matched = [c for c in _CLOSING_CUES if c in response_lower]
        return (bool(matched), matched[0] if matched else "Thiếu câu kết hoặc lời cảm ơn/xác nhận.")

    if any(k in item_lower for k in ("time", "date", "schedule", "reschedul", "giờ", "ngày", "lịch")):
        m = _TIME_CUES_RE.search(response_lower)
        return (bool(m), m.group(0) if m else "Chưa nêu rõ mốc thời gian hoặc đề xuất giờ cụ thể.")

    if any(k in item_lower for k in ("reason", "explain", "why", "lý do", "giải thích")):
        has_reason = any(
            cue in response_lower
            for cue in ("because", "since", "due to", "have to", "busy", "cannot", "won't", "sorry", "dinner", "urgent", "conflict")
        )
        return (has_reason, "Có nêu nguyên nhân/giải thích." if has_reason else "Chưa giải thích rõ lý do.")

    if any(k in item_lower for k in ("example", "evidence", "ví dụ", "dẫn chứng")):
        has_ex = any(cue in response_lower for cue in ("for example", "for instance", "such as", "specifically"))
        return (has_ex, "Có ví dụ minh họa." if has_ex else "Nên bổ sung ít nhất một ví dụ cụ thể.")

    # General content keyword matching from the checklist description itself
    keywords = [
        _normalize_word(w)
        for w in _tokenize_words(item_lower)
        if len(_normalize_word(w)) >= 4 and _normalize_word(w) not in _STOPWORDS
    ]
    if not keywords:
        return (len(_tokenize_words(response_lower)) >= 5, "Đáp ứng cơ bản.")

    resp_tokens = set(_normalize_word(t) for t in _tokenize_words(response_lower))
    hits = [kw for kw in keywords if kw in resp_tokens or kw[:4] in {t[:4] for t in resp_tokens if len(t) >= 4}]
    covered = len(hits) >= max(1, len(keywords) // 3)
    return (
        covered,
        f"Có từ khóa liên quan: {', '.join(hits[:3])}" if covered else "Chưa thấy ý này thể hiện rõ trong bài viết.",
    )


def _detect_writing_mechanics(text: str) -> tuple[list[dict[str, str]], list[str]]:
    corrections: list[dict[str, str]] = []
    seen: set[str] = set()

    def _add(category: str, original: str, suggestion: str, explanation_vi: str, explanation_en: str) -> None:
        key = f"{category}:{original.lower()}"
        if key in seen:
            return
        seen.add(key)
        corrections.append(
            {
                "category": category,
                "original": original,
                "suggestion": suggestion,
                "explanation_vi": explanation_vi,
                "explanation_en": explanation_en,
            }
        )

    # Shared grammar rules
    for gs in _detect_grammar_suggestions(text):
        _add(
            gs["issue"],
            gs["original"],
            gs["suggestion"],
            gs["explanation_vi"],
            f"Grammar fix: replace '{gs['original']}' with '{gs['suggestion']}'.",
        )

    # Lowercase standalone pronoun 'i'
    if re.search(r"(?<![A-Za-z])i(?![A-Za-z'])", text):
        _add(
            "capitalization",
            "i",
            "I",
            "Đại từ nhân xưng ngôi thứ nhất 'I' luôn phải viết hoa trong mọi vị trí câu.",
            "Always capitalize the pronoun 'I'.",
        )

    # Common spelling mistakes
    for m in re.finditer(r"\b([A-Za-z]+)\b", text):
        raw_w = m.group(1)
        low_w = raw_w.lower()
        if low_w in _COMMON_MISSPELLINGS:
            fixed = _COMMON_MISSPELLINGS[low_w]
            _add(
                "spelling",
                raw_w,
                fixed,
                f"Lỗi chính tả thường gặp: '{raw_w}' viết đúng là '{fixed}'.",
                f"Spelling correction: '{raw_w}' -> '{fixed}'.",
            )

    # Run-on sentences (>35 words without terminal punctuation or semicolon)
    raw_sentences = [s.strip() for s in re.split(r"[.!?;\n]+", text) if s.strip()]
    for sent in raw_sentences:
        words_in_sent = _tokenize_words(sent)
        if len(words_in_sent) >= 35:
            snippet = " ".join(words_in_sent[:8]) + "..."
            _add(
                "run_on_sentence",
                snippet,
                "Tách thành 2 câu ngắn hoặc dùng dấu chấm/từ nối (however, so, therefore).",
                f"Câu dài {len(words_in_sent)} từ dễ bị lỗi câu ghép không dấu (run-on sentence). Hãy tách thành 2 câu rõ ý.",
                f"This {len(words_in_sent)}-word sentence risks a run-on structure; split into shorter clauses.",
            )

    # Missing terminal punctuation
    stripped = text.strip()
    if stripped and stripped[-1] not in ".!?":
        _add(
            "punctuation",
            stripped[-min(20, len(stripped)) :],
            stripped[-min(20, len(stripped)) :] + ".",
            "Nhớ thêm dấu kết thúc câu (., ! hoặc ?) ở cuối đoạn.",
            "End your final sentence with proper punctuation.",
        )

    return corrections, raw_sentences


def _build_upgraded_sample(
    *,
    prompt_en: str,
    response_text: str,
    writing_type: str,
    cefr_level: str,
    corrections: list[dict[str, str]],
) -> str:
    # Apply safe inline mechanical fixes to learner's draft when text is substantial,
    # otherwise provide a crisp CEFR-aligned upgraded version.
    revised = response_text.strip()
    tokens = _tokenize_words(revised)
    if len(tokens) >= 8:
        revised = re.sub(r"(?<![A-Za-z])i(?![A-Za-z'])", "I", revised)
        for corr in corrections:
            orig = corr.get("original", "")
            sugg = corr.get("suggestion", "")
            if orig and sugg and len(sugg.split()) <= 4 and corr.get("category") not in {"run_on_sentence", "punctuation"}:
                revised = re.sub(
                    r"\b" + re.escape(orig) + r"\b",
                    sugg,
                    revised,
                    count=1,
                    flags=re.IGNORECASE,
                )
        if revised and revised[-1] not in ".!?":
            revised += "."
        return revised

    if writing_type == "email":
        return (
            "Hi Minh,\n\n"
            "I'm really sorry for the short notice, but something urgent came up with my family tonight, "
            "so I won't be able to join our call. Could we move our session to tomorrow at 7:30 PM instead? "
            "Please let me know if that works for you.\n\nBest,\nLan"
        )
    if writing_type == "sentence_construction":
        return "Although the deadline was tight, our team communicated clearly and completed the report on time."
    if writing_type == "report":
        return (
            "Summary: This brief report outlines key progress and next steps for the current milestone. "
            "First, core functionality has been verified with positive user feedback. "
            "However, minor improvements in response clarity remain advisable before final sign-off."
        )
    if cefr_level in {"C1", "C2"}:
        return (
            "While automated tools expand access to daily practice, sustainable fluency still depends on "
            "deliberate reflection and authentic communication. Consequently, balancing structured feedback "
            "with real-world dialogue yields the most durable progress."
        )
    return (
        "In my opinion, building a short daily English habit is far more effective than cramming once a week. "
        "For example, practicing for fifteen minutes each morning helps me remember new phrases naturally."
    )


def evaluate_writing_submission(
    *,
    prompt_en: str,
    response_text: str,
    writing_type: str = "paragraph",
    cefr_level: str = "B1",
    min_words: int | None = None,
    max_words: int | None = None,
    checklist: list[str] | None = None,
) -> dict[str, Any]:
    """Evaluate a learner writing response with detailed bilingual diagnostics."""
    norm_type = (writing_type or "paragraph").strip().lower()
    if norm_type not in WRITING_TYPES:
        norm_type = "paragraph"

    norm_cefr = (cefr_level or "B1").strip().upper()
    if norm_cefr not in {"A1", "A2", "B1", "B2", "C1", "C2"}:
        norm_cefr = "B1"

    default_min, default_max = _DEFAULT_WORD_BOUNDS[norm_type]
    eff_min = max(1, int(min_words)) if min_words is not None else default_min
    eff_max = max(eff_min, int(max_words)) if max_words is not None else default_max

    clean_response = (response_text or "").strip()
    clean_prompt = (prompt_en or "").strip()
    tokens = _tokenize_words(clean_response)
    lower_tokens = [_normalize_word(t) for t in tokens if _normalize_word(t)]
    word_count = len(lower_tokens)

    effective_checklist = [c for c in (checklist or []) if str(c).strip()]
    if not effective_checklist:
        if norm_type in {"email", "message"}:
            effective_checklist = [
                "Clear greeting or friendly opening",
                "Main purpose or explanation",
                "Polite closing or next step",
            ]
        elif norm_type in {"essay", "report", "paragraph"}:
            effective_checklist = [
                "Clear main point or topic sentence",
                "Supporting reason or specific example",
                "Logical transition or concluding thought",
            ]

    if word_count == 0:
        return {
            "writing_type": norm_type,
            "cefr_level": norm_cefr,
            "word_count": 0,
            "sentence_count": 0,
            "min_words": eff_min,
            "max_words": eff_max,
            "word_count_status": "empty",
            "word_count_feedback_vi": f"Bạn chưa nhập bài viết. Mục tiêu cho dạng {norm_type} là {eff_min}–{eff_max} từ.",
            "overall_score": 0.0,
            "grammar_score": 0.0,
            "vocabulary_score": 0.0,
            "coherence_score": 0.0,
            "task_achievement_score": 0.0,
            "lexical_diversity": 0.0,
            "checklist_coverage": 0.0,
            "checklist_results": [
                {"item": item, "covered": False, "evidence": "Chưa có nội dung."}
                for item in effective_checklist
            ],
            "corrections": [],
            "strengths": [],
            "next_steps_vi": [f"Viết tối thiểu {eff_min} từ đáp ứng đầy đủ các ý trong checklist."],
            "upgraded_sample": _build_upgraded_sample(
                prompt_en=clean_prompt,
                response_text="",
                writing_type=norm_type,
                cefr_level=norm_cefr,
                corrections=[],
            ),
            "summary_vi": "Chưa có nội dung để chấm điểm.",
        }

    # Word count evaluation
    if word_count < eff_min:
        wc_status = "too_short"
        wc_score = max(25.0, (word_count / eff_min) * 85.0)
        wc_feedback = (
            f"Bài viết hiện có {word_count} từ, còn ngắn hơn mức tối thiểu {eff_min} từ "
            f"(khuyến nghị {eff_min}–{eff_max} từ)."
        )
    elif word_count > eff_max:
        wc_status = "too_long"
        over_ratio = (word_count - eff_max) / max(1, eff_max)
        wc_score = max(65.0, 92.0 - over_ratio * 35.0)
        wc_feedback = (
            f"Bài viết có {word_count} từ, hơi dài so với khung {eff_min}–{eff_max} từ — hãy cô đọng các ý chính."
        )
    else:
        wc_status = "within_range"
        wc_score = 100.0
        wc_feedback = f"Độ dài đạt chuẩn ({word_count} từ, nằm gọn trong khung {eff_min}–{eff_max} từ)."

    # Mechanics & grammar
    corrections, sentences = _detect_writing_mechanics(clean_response)
    sentence_count = max(1, len(sentences))
    grammar_penalty = sum(
        14.0 if c["category"] in {"subject_verb_agreement", "tense_consistency", "auxiliary_verb_form", "run_on_sentence"}
        else 8.0
        for c in corrections
    )
    grammar_score = round(max(25.0, min(100.0, 96.0 - grammar_penalty)), 1)

    # Vocabulary diversity
    unique_words = set(lower_tokens)
    ttr = round(len(unique_words) / word_count, 3)
    non_stop = [w for w in lower_tokens if w not in _STOPWORDS]
    content_counts = Counter(non_stop)
    overused = [w for w, cnt in content_counts.items() if cnt >= 4 and word_count < 120]
    if overused:
        corrections.append(
            {
                "category": "lexical_repetition",
                "original": ", ".join(overused[:3]),
                "suggestion": "Thay thế bằng từ đồng nghĩa hoặc đại từ thay thế.",
                "explanation_vi": f"Từ '{overused[0]}' lặp lại nhiều lần — nên đa dạng hóa cách diễn đạt.",
                "explanation_en": f"Avoid repeating '{overused[0]}' excessively; use synonyms.",
            }
        )
    vocab_raw = 42.0 + (ttr * 48.0) + min(12.0, len(set(non_stop)) * 0.9) - (len(overused) * 6.0)
    vocabulary_score = round(max(30.0, min(100.0, vocab_raw)), 1)

    # Coherence & transitions
    resp_lower = clean_response.lower()
    transition_hits = [tr for tr in _TRANSITION_WORDS if tr in resp_lower]
    coherence_raw = 48.0 + min(24.0, len(transition_hits) * 8.0)
    if sentence_count >= 2:
        coherence_raw += 16.0
    if "\n" in clean_response or norm_type == "sentence_construction":
        coherence_raw += 8.0
    if norm_type in {"email", "message"}:
        has_greet = any(g in resp_lower for g in _GREETING_CUES)
        has_close = any(c in resp_lower for c in _CLOSING_CUES)
        coherence_raw += (6.0 if has_greet else -8.0) + (6.0 if has_close else -8.0)
    coherence_score = round(max(25.0, min(100.0, coherence_raw)), 1)

    # Checklist & Task achievement
    prompt_lower = clean_prompt.lower()
    checklist_results: list[dict[str, Any]] = []
    covered_count = 0
    for item in effective_checklist:
        covered, evidence = _check_checklist_item(item, resp_lower, prompt_lower)
        if covered:
            covered_count += 1
        checklist_results.append({"item": item, "covered": covered, "evidence": evidence})

    checklist_coverage = (
        round(covered_count / len(effective_checklist), 3) if effective_checklist else 1.0
    )
    task_score = round(
        max(25.0, min(100.0, (wc_score * 0.45) + (checklist_coverage * 55.0))),
        1,
    )

    overall_score = round(
        (
            task_score * 0.30
            + grammar_score * 0.25
            + vocabulary_score * 0.22
            + coherence_score * 0.23
        ),
        1,
    )

    strengths: list[str] = []
    next_steps: list[str] = []
    if wc_status == "within_range":
        strengths.append(f"Độ dài bài viết đạt đúng mục tiêu ({word_count} từ).")
    else:
        next_steps.append(wc_feedback)

    if not corrections:
        strengths.append("Không phát hiện lỗi ngữ pháp, chính tả hay dấu câu cơ bản.")
    else:
        next_steps.append(f"Sửa {len(corrections)} điểm được liệt kê ở mục Gợi ý chỉnh sửa.")

    if transition_hits:
        strengths.append(f"Sử dụng tốt từ nối mạch lạc: {', '.join(transition_hits[:3])}.")
    elif norm_type != "sentence_construction":
        next_steps.append("Bổ sung từ nối (first, however, for example, therefore) để liên kết câu mượt hơn.")

    if checklist_coverage < 1.0:
        missing = [r["item"] for r in checklist_results if not r["covered"]]
        if missing:
            next_steps.append(f"Bổ sung ý còn thiếu trong checklist: {missing[0]}")

    summary_vi = (
        f"Điểm tổng {overall_score}/100 ({norm_type}, {norm_cefr}). "
        f"Độ dài {word_count}/{eff_min}-{eff_max} từ; hoàn thành {int(checklist_coverage * 100)}% checklist."
    )

    return {
        "writing_type": norm_type,
        "cefr_level": norm_cefr,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "min_words": eff_min,
        "max_words": eff_max,
        "word_count_status": wc_status,
        "word_count_feedback_vi": wc_feedback,
        "overall_score": overall_score,
        "grammar_score": grammar_score,
        "vocabulary_score": vocabulary_score,
        "coherence_score": coherence_score,
        "task_achievement_score": task_score,
        "lexical_diversity": ttr,
        "checklist_coverage": checklist_coverage,
        "checklist_results": checklist_results,
        "corrections": corrections,
        "strengths": strengths,
        "next_steps_vi": next_steps,
        "upgraded_sample": _build_upgraded_sample(
            prompt_en=clean_prompt,
            response_text=clean_response,
            writing_type=norm_type,
            cefr_level=norm_cefr,
            corrections=corrections,
        ),
        "summary_vi": summary_vi,
    }
