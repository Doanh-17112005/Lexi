"""Honest Rubric-Driven Speaking Evaluation Service.

Evaluates spoken responses from recognized transcripts across all 12 Speaking
Studio modes (`read_aloud`, `repeat_after_audio`, `shadowing`, `answer_questions`,
`describe_pictures`, `story_retelling`, `situational_conversation`,
`free_speaking`, `roleplay`, `interview`, `presentation`, `debate`).

CRITICAL HONESTY INVARIANT:
Pure Speech-to-Text (Web Speech API / Whisper text output) normalizes words and
does NOT measure acoustic phoneme articulation, stress, or intonation. When
`has_acoustic_alignment` is False or no numeric `acoustic_scores` output is
supplied, `pronunciation_score` MUST be `None` and
`acoustic_pronunciation_available` MUST be `False`, accompanied by a clear
bilingual explanation.
"""

from __future__ import annotations

import re
from typing import Any

from app.data.curated_starter_bank import SPEAKING_MODES

SCRIPTED_SPEAKING_MODES: frozenset[str] = frozenset(
    {"read_aloud", "repeat_after_audio", "shadowing"}
)

_CEFR_TARGET_WORDS: dict[str, int] = {
    "A1": 5,
    "A2": 9,
    "B1": 14,
    "B2": 20,
    "C1": 26,
    "C2": 30,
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
        "be",
        "been",
        "being",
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
        "his",
        "her",
        "do",
        "does",
        "did",
        "have",
        "has",
        "had",
        "will",
        "would",
        "can",
        "could",
    }
)

_FILLERS: frozenset[str] = frozenset({"um", "uh", "er", "erm", "hmm", "uhm"})

_DISCOURSE_MARKERS: tuple[str, ...] = (
    "because",
    "since",
    "therefore",
    "however",
    "although",
    "though",
    "first",
    "second",
    "finally",
    "then",
    "after",
    "before",
    "while",
    "moreover",
    "besides",
    "actually",
    "honestly",
    "for example",
    "for instance",
    "on the other hand",
    "in my opinion",
    "to be honest",
    "as a result",
    "in addition",
)

_HONESTY_DISCLAIMER_VI = (
    "Chỉ đánh giá nội dung, ngữ pháp, từ vựng và độ trôi chảy qua văn bản nhận diện (STT). "
    "Chưa chấm điểm phát âm âm vị (phoneme) vì chưa có dữ liệu căn chỉnh âm thanh (acoustic alignment)."
)
_HONESTY_DISCLAIMER_EN = (
    "Evaluated from recognized text transcript only (grammar, vocabulary, clarity, fluency, naturalness). "
    "Acoustic phoneme pronunciation is unavailable without forced-alignment audio scoring."
)

_PAST_BASE_FIXES: dict[str, str] = {
    "go": "went",
    "eat": "ate",
    "see": "saw",
    "buy": "bought",
    "come": "came",
    "make": "made",
    "take": "took",
    "have": "had",
    "meet": "met",
    "visit": "visited",
    "miss": "missed",
    "work": "worked",
    "study": "studied",
    "talk": "talked",
}

_3SG_FIXES: dict[str, str] = {
    "go": "goes",
    "do": "does",
    "have": "has",
    "want": "wants",
    "need": "needs",
    "like": "likes",
    "work": "works",
    "make": "makes",
    "say": "says",
    "know": "knows",
    "think": "thinks",
    "take": "takes",
    "get": "gets",
    "practice": "practices",
    "study": "studies",
}


def _tokenize_words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", (text or "").strip())


def _normalize_word(word: str) -> str:
    return re.sub(r"[^a-z0-9']", "", word.lower())


def _detect_grammar_suggestions(transcript: str) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []
    seen_originals: set[str] = set()
    text = (transcript or "").strip()
    if not text:
        return suggestions

    def _add(issue: str, original: str, suggestion: str, explanation_vi: str) -> None:
        key = f"{issue}:{original.lower()}"
        if key in seen_originals:
            return
        seen_originals.add(key)
        suggestions.append(
            {
                "issue": issue,
                "original": original,
                "suggestion": suggestion,
                "explanation_vi": explanation_vi,
            }
        )

    # 1. Subject-verb agreement with 3rd person singular
    for m in re.finditer(
        r"\b(he|she|it)\s+(go|do|have|want|need|like|work|make|say|know|think|take|get|practice|study)\b",
        text,
        flags=re.IGNORECASE,
    ):
        subj, verb = m.group(1), m.group(2).lower()
        prefix = text[max(0, m.start() - 18) : m.start()].lower()
        if re.search(r"\b(can|could|will|would|should|must|may|might|does|doesn't|did|didn't|to)\s*$", prefix):
            continue
        fixed = _3SG_FIXES.get(verb, f"{verb}s")
        _add(
            "subject_verb_agreement",
            m.group(0),
            f"{subj} {fixed}",
            f"Với chủ ngữ ngôi thứ 3 số ít '{subj}', động từ ở thì hiện tại đơn cần chia '{fixed}'.",
        )

    # 2. Subject + to be mismatch
    for m in re.finditer(
        r"\b(i)\s+(is|are|were|has)\b|\b(you|we|they|people|friends|students)\s+(is|was|has)\b|\b(everyone|everybody|someone|somebody)\s+(are|were|have)\b",
        text,
        flags=re.IGNORECASE,
    ):
        matched = m.group(0)
        low = matched.lower()
        if low.startswith("i "):
            fixed = "I am" if "is" in low or "are" in low else ("I was" if "were" in low else "I have")
        elif any(low.startswith(p) for p in ("everyone", "everybody", "someone", "somebody")):
            subj = matched.split()[0]
            fixed = f"{subj} {'is' if 'are' in low else ('was' if 'were' in low else 'has')}"
        else:
            subj = matched.split()[0]
            fixed = f"{subj} {'are' if 'is' in low else ('were' if 'was' in low else 'have')}"
        _add(
            "subject_verb_agreement",
            matched,
            fixed,
            f"Động từ chưa khớp ngôi/số của chủ ngữ — nên sửa thành '{fixed}'.",
        )

    # 3. Past time markers with present base verb
    for m in re.finditer(
        r"\b(yesterday|last\s+(?:week|month|year|night)|ago)\b[^.?!]{0,40}\b(i|we|they|he|she|you)\s+(go|eat|see|buy|come|make|take|have|meet|visit|miss|work|study|talk)\b",
        text,
        flags=re.IGNORECASE,
    ):
        subj, verb = m.group(2), m.group(3).lower()
        fixed_v = _PAST_BASE_FIXES.get(verb, f"{verb}ed")
        _add(
            "tense_consistency",
            f"{subj} {m.group(3)}",
            f"{subj} {fixed_v}",
            f"Có mốc thời gian quá khứ ('{m.group(1)}'), động từ cần chia quá khứ '{fixed_v}'.",
        )
    for m in re.finditer(
        r"\b(i|we|they|he|she|you)\s+(go|eat|see|buy|come|make|take|have|meet|visit|miss|work|study|talk)\b[^.?!]{0,40}\b(yesterday|last\s+(?:week|month|year|night)|ago)\b",
        text,
        flags=re.IGNORECASE,
    ):
        subj, verb = m.group(1), m.group(2).lower()
        fixed_v = _PAST_BASE_FIXES.get(verb, f"{verb}ed")
        _add(
            "tense_consistency",
            f"{subj} {m.group(2)}",
            f"{subj} {fixed_v}",
            f"Câu có trạng từ quá khứ '{m.group(3)}', động từ nên chia quá khứ '{fixed_v}'.",
        )

    # 4. Article a/an mismatch
    for m in re.finditer(
        r"\ba\s+(apple|hour|honest|umbrella|email|upgrade|island|engineer|interview|idea|orange|office|order|opportunity)\b",
        text,
        flags=re.IGNORECASE,
    ):
        _add(
            "article_usage",
            m.group(0),
            f"an {m.group(1)}",
            f"'{m.group(1)}' bắt đầu bằng âm nguyên âm nên dùng mạo từ 'an'.",
        )
    for m in re.finditer(
        r"\ban\s+(university|user|useful|book|car|dog|meeting|problem|question|room|train|house|hospital|european)\b",
        text,
        flags=re.IGNORECASE,
    ):
        _add(
            "article_usage",
            m.group(0),
            f"a {m.group(1)}",
            f"'{m.group(1)}' bắt đầu bằng âm phụ âm nên dùng mạo từ 'a'.",
        )

    # 5. Modal + to + V or did/didn't + V-ed
    for m in re.finditer(
        r"\b(can|could|will|would|should|must|may|might)\s+to\s+([a-z]+)\b",
        text,
        flags=re.IGNORECASE,
    ):
        _add(
            "modal_structure",
            m.group(0),
            f"{m.group(1)} {m.group(2)}",
            f"Sau động từ khuyết thiếu '{m.group(1)}' dùng trực tiếp V-nguyên thể (không dùng 'to').",
        )
    for m in re.finditer(
        r"\b(didn't|did\s+not|doesn't|does\s+not|don't|do\s+not)\s+(went|ate|saw|bought|came|made|took|had|liked|worked|studied|practices)\b",
        text,
        flags=re.IGNORECASE,
    ):
        reverse = {v: k for k, v in _PAST_BASE_FIXES.items()}
        reverse.update({"liked": "like", "practices": "practice"})
        base = reverse.get(m.group(2).lower(), m.group(2).lower())
        _add(
            "auxiliary_verb_form",
            m.group(0),
            f"{m.group(1)} {base}",
            f"Sau trợ động từ '{m.group(1)}', động từ phải trở về dạng nguyên mẫu '{base}'.",
        )

    # 6. Repeated adjacent word (stutter/typo)
    for m in re.finditer(r"\b([a-z]{2,})\s+\1\b", text, flags=re.IGNORECASE):
        _add(
            "word_repetition",
            m.group(0),
            m.group(1),
            f"Từ '{m.group(1)}' bị lặp liền hai lần — hãy nói gọn lại một lần.",
        )

    return suggestions


def _mode_alternative_expressions(sub_mode: str, cefr: str, prompt_en: str) -> list[str]:
    mode = (sub_mode or "free_speaking").strip().lower()
    if mode in {"roleplay", "situational_conversation"}:
        return [
            "Could you possibly help me with an alternative option?",
            "I appreciate your help — would it be possible to adjust that?",
            "Just to make sure I understood correctly, could we confirm the details?",
        ]
    if mode == "interview":
        return [
            "In that situation, I prioritized the highest-risk blocker first.",
            "Looking back, the key lesson I applied afterward was building an early check.",
            "As a measurable outcome, our team delivered the milestone on schedule.",
        ]
    if mode == "presentation":
        return [
            "To put this in perspective, let's look at the core trade-off.",
            "Moving on to the next point, this approach cuts wasted effort noticeably.",
            "In short, focusing on measurable retention drives stronger progress.",
        ]
    if mode == "debate":
        return [
            "While I recognize the benefits of automation, human mentorship remains vital.",
            "On the one hand it increases access; on the other hand over-reliance carries risk.",
            "A balanced hybrid approach captures both strengths without losing nuance.",
        ]
    if mode in {"story_retelling", "describe_pictures"}:
        return [
            "What stood out most in the scene was how lively and welcoming it looked.",
            "At first things seemed uncertain, yet shortly afterward everything turned around.",
            "Overall, the moment felt warm, vivid, and memorable.",
        ]
    if cefr in {"A1", "A2"}:
        return [
            "To be honest, I really enjoy doing this in my free time.",
            "Usually, I start early so I can stay relaxed and focused.",
            "For me, this habit is simple, useful, and easy to keep every day.",
        ]
    return [
        "From my perspective, consistency matters far more than perfection.",
        "One practical way I handle this is by breaking it into small daily steps.",
        "That experience taught me how to stay calm and adapt quickly.",
    ]


def _extract_acoustic_score(
    has_acoustic_alignment: bool,
    acoustic_scores: dict[str, Any] | None,
) -> tuple[bool, float | None]:
    if not has_acoustic_alignment or not isinstance(acoustic_scores, dict) or not acoustic_scores:
        return False, None

    for key in ("pronunciation_score", "overall", "overall_score", "accuracy", "phoneme_score"):
        raw = acoustic_scores.get(key)
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            clamped = round(max(0.0, min(100.0, float(raw))), 1)
            return True, clamped

    return False, None


def evaluate_speaking_attempt(
    *,
    prompt_en: str,
    transcript: str,
    sub_mode: str = "read_aloud",
    cefr_level: str = "B1",
    target_ipa: str | None = None,
    has_acoustic_alignment: bool = False,
    acoustic_scores: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate a learner speaking transcript without fabricating acoustic scores."""
    norm_mode = (sub_mode or "read_aloud").strip().lower()
    if norm_mode not in SPEAKING_MODES:
        norm_mode = "free_speaking"

    norm_cefr = (cefr_level or "B1").strip().upper()
    if norm_cefr not in _CEFR_TARGET_WORDS:
        norm_cefr = "B1"

    clean_prompt = (prompt_en or "").strip()
    clean_transcript = (transcript or "").strip()

    acoustic_available, pronunciation_score = _extract_acoustic_score(
        has_acoustic_alignment, acoustic_scores
    )
    assessment_mode = "acoustic_and_text" if acoustic_available else "transcript_only"

    tokens = _tokenize_words(clean_transcript)
    lower_tokens = [_normalize_word(t) for t in tokens if _normalize_word(t)]
    word_count = len(lower_tokens)

    if word_count == 0:
        return {
            "sub_mode": norm_mode,
            "cefr_level": norm_cefr,
            "target_ipa": target_ipa,
            "transcript": clean_transcript,
            "word_count": 0,
            "assessment_mode": assessment_mode,
            "acoustic_pronunciation_available": False,
            "pronunciation_score": None,
            "content_score": 0.0,
            "grammar_score": 0.0,
            "vocabulary_score": 0.0,
            "clarity_score": 0.0,
            "fluency_score": 0.0,
            "naturalness_score": 0.0,
            "lexical_coverage": 0.0,
            "passed": False,
            "word_comparison": [],
            "grammar_suggestions": [],
            "alternative_expressions": _mode_alternative_expressions(
                norm_mode, norm_cefr, clean_prompt
            ),
            "strengths": [],
            "improvements": [
                "Chưa nhận diện được lời nói từ micro. Hãy kiểm tra quyền micro và nói rõ gần thiết bị hơn."
            ],
            "evaluation_notes": [
                _HONESTY_DISCLAIMER_VI,
                "Không có văn bản nhận diện (transcript rỗng) nên chưa thể chấm điểm nội dung.",
            ],
            "honesty_disclaimer": _HONESTY_DISCLAIMER_VI,
            "honesty_disclaimer_en": _HONESTY_DISCLAIMER_EN,
        }

    prompt_tokens = [_normalize_word(t) for t in _tokenize_words(clean_prompt) if _normalize_word(t)]
    prompt_content = [w for w in prompt_tokens if w not in _STOPWORDS] or prompt_tokens
    user_set = set(lower_tokens)

    filler_count = sum(1 for w in lower_tokens if w in _FILLERS)
    non_filler_tokens = [w for w in lower_tokens if w not in _FILLERS]
    unique_tokens = set(non_filler_tokens)
    content_tokens = [w for w in non_filler_tokens if w not in _STOPWORDS]
    unique_content = set(content_tokens)

    grammar_suggestions = _detect_grammar_suggestions(clean_transcript)

    word_comparison: list[dict[str, Any]] = []
    if norm_mode in SCRIPTED_SPEAKING_MODES and prompt_tokens:
        matched_positions = 0
        for idx, target_w in enumerate(prompt_tokens):
            spoken_w = lower_tokens[idx] if idx < len(lower_tokens) else ""
            if spoken_w == target_w:
                matched_positions += 1
                word_comparison.append({"word": target_w, "status": "matched"})
            elif target_w in user_set:
                matched_positions += 0.65
                word_comparison.append(
                    {
                        "word": target_w,
                        "status": "reordered",
                        "spoken": spoken_w or None,
                        "note": "Có xuất hiện trong câu nói nhưng lệch vị trí.",
                    }
                )
            elif spoken_w:
                word_comparison.append(
                    {
                        "word": target_w,
                        "status": "substituted",
                        "spoken": spoken_w,
                        "note": f"STT ghi nhận thành '{spoken_w}'.",
                    }
                )
            else:
                word_comparison.append(
                    {
                        "word": target_w,
                        "status": "missing",
                        "note": "Chưa nhận diện được từ này trong bản ghi.",
                    }
                )

        content_hits = sum(1 for w in prompt_content if w in user_set)
        lexical_coverage = round(content_hits / len(prompt_content), 3) if prompt_content else 1.0
        order_ratio = matched_positions / len(prompt_tokens)
        vocabulary_score = round(min(100.0, max(20.0, (lexical_coverage * 65.0) + (order_ratio * 35.0))), 1)
    else:
        target_len = _CEFR_TARGET_WORDS[norm_cefr]
        ttr = len(unique_tokens) / max(1, len(non_filler_tokens))
        content_goal = max(4, int(target_len * 0.6))
        lexical_coverage = round(min(1.0, len(unique_content) / content_goal), 3)
        topic_overlap = (
            sum(1 for w in prompt_content if w in user_set) / max(1, min(6, len(prompt_content)))
        )
        vocabulary_score = round(
            min(
                100.0,
                max(
                    30.0,
                    38.0 + (lexical_coverage * 32.0) + (ttr * 20.0) + min(10.0, topic_overlap * 14.0),
                ),
            ),
            1,
        )
        for tok in unique_content:
            word_comparison.append(
                {
                    "word": tok,
                    "status": "relevant" if tok in set(prompt_content) else "used",
                }
            )
        word_comparison = word_comparison[:18]

    # Grammar score
    grammar_penalty = len(grammar_suggestions) * 14.0
    if word_count < 3:
        grammar_penalty += 22.0
    grammar_score = round(max(25.0, min(100.0, 94.0 - grammar_penalty)), 1)

    # Fluency score
    transcript_lower = clean_transcript.lower()
    marker_hits = sum(1 for marker in _DISCOURSE_MARKERS if marker in transcript_lower)
    target_min_words = (
        max(3, int(len(prompt_tokens) * 0.7))
        if norm_mode in SCRIPTED_SPEAKING_MODES
        else _CEFR_TARGET_WORDS[norm_cefr]
    )
    length_ratio = min(1.0, len(non_filler_tokens) / max(1, target_min_words))
    repeat_penalties = sum(
        1 for i in range(1, len(lower_tokens)) if lower_tokens[i] == lower_tokens[i - 1]
    )
    fluency_raw = (
        35.0
        + (length_ratio * 46.0)
        + min(14.0, marker_hits * 5.0)
        - (filler_count * 7.0)
        - (repeat_penalties * 8.0)
    )
    fluency_score = round(max(20.0, min(100.0, fluency_raw)), 1)

    # Clarity score (transcript intelligibility & completeness — NOT acoustic diction)
    if norm_mode in SCRIPTED_SPEAKING_MODES:
        clarity_raw = 35.0 + (lexical_coverage * 58.0) - (filler_count * 4.0)
    else:
        avg_word_len = sum(len(w) for w in non_filler_tokens) / max(1, len(non_filler_tokens))
        clarity_raw = 42.0 + (length_ratio * 35.0) + min(18.0, (avg_word_len - 2.5) * 6.0) - (filler_count * 5.0)
    clarity_score = round(max(25.0, min(100.0, clarity_raw)), 1)

    # Naturalness score
    naturalness_base = 52.0 + min(20.0, marker_hits * 6.0) + (length_ratio * 18.0)
    if norm_mode in {"roleplay", "situational_conversation"} and any(
        polite in transcript_lower for polite in ("could", "would", "please", "appreciate", "thank")
    ):
        naturalness_base += 10.0
    if norm_mode in {"interview", "presentation", "debate"} and marker_hits >= 1:
        naturalness_base += 8.0
    if "'" in clean_transcript:
        naturalness_base += 4.0
    naturalness_base -= len(grammar_suggestions) * 5.0
    naturalness_score = round(max(25.0, min(100.0, naturalness_base)), 1)

    content_score = round(
        (
            grammar_score * 0.24
            + vocabulary_score * 0.24
            + clarity_score * 0.18
            + fluency_score * 0.18
            + naturalness_score * 0.16
        ),
        1,
    )

    strengths: list[str] = []
    improvements: list[str] = []

    if lexical_coverage >= 0.75:
        strengths.append("Bao phủ từ khóa và ý chính tốt theo yêu cầu bài nói.")
    else:
        improvements.append("Mở rộng thêm từ vựng trọng tâm liên quan trực tiếp đến ngữ cảnh câu hỏi.")

    if not grammar_suggestions:
        strengths.append("Không phát hiện lỗi chia động từ, mạo từ hay thì cơ bản trong văn bản nhận diện.")
    else:
        improvements.append(
            f"Lưu ý {len(grammar_suggestions)} điểm ngữ pháp được gợi ý bên dưới để câu chuẩn xác hơn."
        )

    if marker_hits >= 1:
        strengths.append("Có sử dụng từ nối (because, however, first...) giúp mạch nói tự nhiên hơn.")
    elif norm_mode not in SCRIPTED_SPEAKING_MODES:
        improvements.append("Thêm từ nối (because, for example, however) để liên kết ý trôi chảy hơn.")

    if filler_count > 1:
        improvements.append("Giảm từ đệm (um, uh, er) bằng cách ngắt nhịp ngắn thay vì lấp khoảng trống.")

    notes = [_HONESTY_DISCLAIMER_VI if not acoustic_available else "Đã kết hợp dữ liệu căn chỉnh âm thanh (acoustic alignment) và phân tích nội dung."]
    if norm_mode in SCRIPTED_SPEAKING_MODES and lexical_coverage < 0.7:
        notes.append(
            f"Tỉ lệ khớp từ mục tiêu đạt {int(lexical_coverage * 100)}% — hãy nghe lại mẫu ở tốc độ 0.75x rồi đọc theo từng cụm."
        )
    elif norm_mode not in SCRIPTED_SPEAKING_MODES and word_count < _CEFR_TARGET_WORDS[norm_cefr]:
        notes.append(
            f"Ở cấp độ {norm_cefr}, bạn nên phát triển câu trả lời tối thiểu khoảng {_CEFR_TARGET_WORDS[norm_cefr]} từ để thể hiện đủ ý."
        )

    return {
        "sub_mode": norm_mode,
        "cefr_level": norm_cefr,
        "target_ipa": target_ipa,
        "transcript": clean_transcript,
        "word_count": word_count,
        "assessment_mode": assessment_mode,
        "acoustic_pronunciation_available": acoustic_available,
        "pronunciation_score": pronunciation_score,
        "content_score": content_score,
        "grammar_score": grammar_score,
        "vocabulary_score": vocabulary_score,
        "clarity_score": clarity_score,
        "fluency_score": fluency_score,
        "naturalness_score": naturalness_score,
        "lexical_coverage": lexical_coverage,
        "passed": content_score >= 65.0 and word_count >= 2,
        "word_comparison": word_comparison,
        "grammar_suggestions": grammar_suggestions,
        "alternative_expressions": _mode_alternative_expressions(
            norm_mode, norm_cefr, clean_prompt
        ),
        "strengths": strengths,
        "improvements": improvements,
        "evaluation_notes": notes,
        "honesty_disclaimer": _HONESTY_DISCLAIMER_VI,
        "honesty_disclaimer_en": _HONESTY_DISCLAIMER_EN,
    }
