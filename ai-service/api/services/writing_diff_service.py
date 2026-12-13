"""AI Writing Diff Review service (Vietlish, grammar, word choice, cohesion).

Generates a natural B2/C1 upgrade of a learner's writing submission alongside
an ordered list of diff segments with Vietnamese explanations. Cascades cleanly
through Gemini REST (header key auth) -> Groq -> deterministic Vietnamese
learner fallback while scrubbing any sensitive patterns from output.
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Literal

import httpx
from pydantic import BaseModel, Field, field_validator

from api.core.groq_key_pool import get_available_groq_key, record_groq_key_usage
from api.services.ai_safety import sanitize_learner_input, scrub_sensitive_output
from api.services.trace_cag.llm_client import _throttled_post_json

logger = logging.getLogger(__name__)

WritingDiffCategory = Literal["vietlish", "grammar", "word_choice", "cohesion"]
TargetLevel = Literal["B2", "C1"]

_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
_GEMINI_URL_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)

_SAFE_FALLBACK_NOTICE = (
    "Nội dung chỉnh sửa đã được lọc an toàn. Vui lòng thử lại với đoạn văn khác."
)

_CATEGORY_ALIASES: dict[str, WritingDiffCategory] = {
    "vietlish": "vietlish",
    "vietnamese_calque": "vietlish",
    "calque": "vietlish",
    "literal_translation": "vietlish",
    "grammar": "grammar",
    "syntax": "grammar",
    "spelling": "grammar",
    "word_choice": "word_choice",
    "vocabulary": "word_choice",
    "lexical": "word_choice",
    "collocation": "word_choice",
    "cohesion": "cohesion",
    "coherence": "cohesion",
    "linking": "cohesion",
    "transition": "cohesion",
}


class WritingDiffItem(BaseModel):
    """Single diff replacement from original text to upgraded B2/C1 segment."""

    original_segment: str = Field(..., min_length=1, max_length=600)
    upgraded_segment: str = Field(..., min_length=1, max_length=600)
    category: WritingDiffCategory
    explanation_vi: str = Field(..., min_length=1, max_length=600)


class WritingDiffReviewRequest(BaseModel):
    """Request payload for AI writing diff review."""

    text: str = Field(..., min_length=1, max_length=6000)
    prompt_en: str = Field(default="", max_length=2000)
    target_level: TargetLevel = "B2"
    writing_type: str = Field(default="paragraph", max_length=64)

    @field_validator("text", "prompt_en", "writing_type")
    @classmethod
    def _strip_fields(cls, value: str) -> str:
        return value.strip()

    @field_validator("text")
    @classmethod
    def _require_non_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Writing text cannot be empty")
        return value.strip()


class WritingDiffReviewResponse(BaseModel):
    """Structured two-layer diff review response."""

    original_text: str
    upgraded_text: str
    target_level: TargetLevel
    diffs: list[WritingDiffItem] = Field(default_factory=list)
    source: Literal["gemini", "groq", "deterministic_fallback"] = "deterministic_fallback"


def _normalize_category(raw: Any) -> WritingDiffCategory:
    key = str(raw or "").strip().lower().replace("-", "_").replace(" ", "_")
    return _CATEGORY_ALIASES.get(key, "grammar")


def _extract_json_dict(raw_text: str) -> dict[str, Any]:
    """Parse JSON object cleanly, stripping optional markdown code fences."""
    cleaned = str(raw_text or "").strip()
    if not cleaned:
        return {}
    fenced = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", cleaned)
    if fenced:
        cleaned = fenced.group(1)
    match = re.search(r"\{[\s\S]*\}", cleaned)
    if not match:
        return {}
    try:
        parsed = json.loads(match.group())
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}


def _scrub_field(value: Any, *, fallback: str) -> str:
    return scrub_sensitive_output(str(value or "").strip(), fallback=fallback)


def _normalize_llm_payload(
    raw_json: dict[str, Any],
    *,
    original_text: str,
    target_level: TargetLevel,
    source: Literal["gemini", "groq"],
) -> WritingDiffReviewResponse | None:
    """Validate, order, deduplicate, and scrub an LLM diff payload."""
    if not isinstance(raw_json, dict):
        return None
    upgraded_text = _scrub_field(
        raw_json.get("upgraded_text"),
        fallback=original_text,
    )
    if not upgraded_text:
        return None

    raw_diffs = raw_json.get("diffs")
    if not isinstance(raw_diffs, list):
        raw_diffs = []

    original_lower = original_text.lower()
    seen: set[str] = set()
    staged: list[tuple[int, int, WritingDiffItem]] = []

    for idx, entry in enumerate(raw_diffs):
        if not isinstance(entry, dict):
            continue
        orig_seg = _scrub_field(entry.get("original_segment"), fallback="")
        upg_seg = _scrub_field(entry.get("upgraded_segment"), fallback="")
        exp_vi = _scrub_field(entry.get("explanation_vi"), fallback="")
        if not orig_seg or not upg_seg:
            continue
        if orig_seg.strip() == upg_seg.strip():
            continue
        dedupe_key = orig_seg.strip().lower()
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        if not exp_vi:
            exp_vi = (
                f"Thay cụm '{orig_seg}' bằng '{upg_seg}' để câu tự nhiên hơn ở trình độ {target_level}."
            )

        category = _normalize_category(entry.get("category"))
        pos = original_lower.find(dedupe_key)
        order_pos = pos if pos >= 0 else 10_000_000 + idx
        try:
            item = WritingDiffItem(
                original_segment=orig_seg[:600],
                upgraded_segment=upg_seg[:600],
                category=category,
                explanation_vi=exp_vi[:600],
            )
        except Exception:
            continue
        staged.append((order_pos, idx, item))

    staged.sort(key=lambda tup: (tup[0], tup[1]))
    diffs = [tup[2] for tup in staged[:20]]

    # If the LLM changed nothing at all and returned no diffs, ensure upgraded_text matches nicely.
    return WritingDiffReviewResponse(
        original_text=original_text,
        upgraded_text=upgraded_text,
        target_level=target_level,
        diffs=diffs,
        source=source,
    )


def _suggest_gerund(verb: str) -> str:
    low = verb.lower()
    if low.endswith("ie"):
        return f"{low[:-2]}ying"
    if len(low) > 2 and low.endswith("e") and not low.endswith(("ee", "ye", "oe")):
        return f"{low[:-1]}ing"
    return f"{low}ing"


def _match_case(source_word: str, target: str) -> str:
    if source_word[:1].isupper() and not target[:1].isupper():
        return target[:1].upper() + target[1:]
    return target


def _build_rule_catalog(target_level: TargetLevel) -> list[dict[str, Any]]:
    """Ordered linguistic upgrade rules tailored to Vietnamese English learners."""
    c1 = target_level == "C1"
    return [
        # Vietlish calques & direct VN->EN transfers
        {
            "pattern": re.compile(r"\b(?:am|is|are|was|were)\s+very\s+like\b|\bvery\s+like\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "thoroughly enjoy" if c1 else "really enjoy",
            "explain": (
                "'very like' là cách dịch sát từ tiếng Việt ('rất thích'); "
                "trong tiếng Anh động từ 'like' không đi trực tiếp với 'very', "
                "nên thay bằng 'really enjoy' hoặc 'thoroughly enjoy'."
            ),
        },
        {
            "pattern": re.compile(r"\bopen\s+the\s+light(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"turn on the light{m.group(1) or ''}",
            "explain": (
                "'open the light' là lỗi Vietlish dịch từ 'mở đèn'; "
                "với thiết bị điện tiếng Anh dùng 'turn on' hoặc 'switch on'."
            ),
        },
        {
            "pattern": re.compile(r"\bclose\s+the\s+light(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"turn off the light{m.group(1) or ''}",
            "explain": (
                "'close the light' là lỗi dịch trực tiếp từ 'tắt/đóng đèn'; "
                "nên dùng 'turn off' để tự nhiên với thiết bị điện."
            ),
        },
        {
            "pattern": re.compile(r"\bknow\s+clearly\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "comprehend fully" if c1 else "understand thoroughly",
            "explain": (
                "'know clearly' mang sắc thái dịch từ 'biết rõ'; "
                "người bản xứ thường dùng 'understand thoroughly' hoặc 'have a clear understanding of'."
            ),
        },
        {
            "pattern": re.compile(r"\b(?:have\s+)?many\s+knowledge\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: (
                "acquire an extensive wealth of knowledge" if c1 else "gain extensive knowledge"
            )
            if m.group(0).lower().startswith("have")
            else ("extensive knowledge" if not c1 else "a wealth of knowledge"),
            "explain": (
                "'knowledge' là danh từ không đếm được nên không dùng với 'many'; "
                "kết hợp với 'gain/acquire extensive knowledge' sẽ chuẩn học thuật hơn."
            ),
        },
        {
            "pattern": re.compile(r"\bplay\s+sport(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "participate in physical activities" if c1 else "do sports",
            "explain": (
                "'play sport' là thói quen dịch từ 'chơi thể thao'; "
                "khi nói chung không nêu môn cụ thể, tiếng Anh dùng 'do sports' hoặc 'play + tên môn'."
            ),
        },
        {
            "pattern": re.compile(r"\bgo\s+to\s+travel\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "travel extensively" if c1 else "travel",
            "explain": (
                "'go to travel' thừa động từ 'go to' do ảnh hưởng tiếng Việt ('đi du lịch'); "
                "chỉ cần dùng trực tiếp động từ 'travel' hoặc 'go traveling'."
            ),
        },
        {
            "pattern": re.compile(r"\bdiscuss\s+about\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(m.group(0), "address") if c1 else _match_case(m.group(0), "discuss"),
            "explain": (
                "'discuss' là ngoại động từ đi thẳng với tân ngữ ('thảo luận về' dễ bị thêm nhầm giới từ 'about'); "
                "bỏ 'about' giúp câu chuẩn ngữ pháp ngay."
            ),
        },
        {
            "pattern": re.compile(r"\bin\s+my\s+opinion,?\s+I\s+think\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(m.group(0), "from my perspective,") if c1 else _match_case(m.group(0), "in my view,"),
            "explain": (
                "'In my opinion, I think...' bị lặp nghĩa giữa hai cụm nêu quan điểm; "
                "chỉ cần chọn một cụm gọn gàng như 'in my view' hoặc 'from my perspective'."
            ),
        },
        {
            "pattern": re.compile(r"\bmore\s+and\s+more\s+people\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(
                m.group(0),
                "a growing proportion of the population" if c1 else "an increasing number of people",
            ),
            "explain": (
                "'more and more people' đúng ngữ pháp nhưng khá văn nói và lặp lại nhiều ở bài viết người Việt; "
                "dùng 'an increasing number of people' giúp văn phong chuẩn B2/C1 hơn."
            ),
        },
        {
            "pattern": re.compile(r"\b(help|make)\s+(us|me|them|people|students)\s+can\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"{'enable' if m.group(1).lower() == 'help' else 'allow'} {m.group(2)} to",
            "explain": (
                "Cấu trúc 'help/make + tân ngữ + can' là lỗi dịch từng chữ từ tiếng Việt ('giúp chúng ta có thể'); "
                "tiếng Anh chuẩn dùng 'enable/allow + O + to V'."
            ),
        },
        {
            "pattern": re.compile(r"\bbecause\b([^.!?]{1,90}?),?\s*\bso\b", re.IGNORECASE),
            "category": "cohesion",
            "replace": lambda m: f"{_match_case(m.group(0), 'since' if c1 else 'because')}{m.group(1)},",
            "explain": (
                "Tiếng Việt hay dùng cặp 'vì ... nên ...', nhưng trong tiếng Anh không dùng cả 'because' lẫn 'so' trong cùng một câu; "
                "chỉ giữ một liên từ để câu chuẩn mạch lạc."
            ),
        },
        {
            "pattern": re.compile(r"\b(?:although|though)\b([^.!?]{1,90}?),?\s*\bbut\b", re.IGNORECASE),
            "category": "cohesion",
            "replace": lambda m: f"{_match_case(m.group(0), 'although')}{m.group(1)},",
            "explain": (
                "Cấu trúc 'although ... but ...' bị thừa liên từ do chuyển ngữ từ 'mặc dù ... nhưng ...'; "
                "bỏ 'but' giữa hai mệnh đề giúp câu chuẩn văn viết học thuật."
            ),
        },
        # Grammar rules
        {
            "pattern": re.compile(r"\bI\s+goes\b"),
            "category": "grammar",
            "replace": lambda m: "I go",
            "explain": (
                "Chủ ngữ ngôi thứ nhất 'I' luôn đi với động từ nguyên mẫu 'go' ở thì hiện tại đơn, không thêm '-es'."
            ),
        },
        {
            "pattern": re.compile(r"\b(he|she|it)\s+go\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{m.group(1)} goes",
            "explain": (
                "Với chủ ngữ ngôi thứ ba số ít (he/she/it) ở thì hiện tại đơn, động từ 'go' phải chia thành 'goes'."
            ),
        },
        {
            "pattern": re.compile(r"\bpeople\s+is\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{_match_case(m.group(0), 'people')} are",
            "explain": (
                "'people' là danh từ số nhiều bất quy tắc nên phải đi với động từ to-be 'are', không dùng 'is'."
            ),
        },
        {
            "pattern": re.compile(r"\b(did|didn't|did not)\s+went\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{m.group(1)} go",
            "explain": (
                "Sau trợ động từ 'did/didn't', động từ chính phải trở về dạng nguyên mẫu 'go', không chia quá khứ 'went'."
            ),
        },
        {
            "pattern": re.compile(r"\b(am|is|are)\s+agree\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: "agrees" if m.group(1).lower() == "is" else "agree",
            "explain": (
                "'agree' là động từ thường, không kết hợp với động từ to-be ('is/am/are agree'); chỉ dùng trực tiếp 'agree/agrees'."
            ),
        },
        {
            "pattern": re.compile(r"\bsuggest\s+to\s+([a-z]{2,20})\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"suggest {_suggest_gerund(m.group(1))}",
            "explain": (
                "Động từ 'suggest' không đi với 'to V'; chuẩn ngữ pháp dùng 'suggest + V-ing' hoặc 'suggest that + mệnh đề'."
            ),
        },
        {
            "pattern": re.compile(r"\b(informations|advices|equipments|homeworks)\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: m.group(1)[:-1],
            "explain": (
                "Danh từ này là danh từ không đếm được trong tiếng Anh nên giữ nguyên dạng số ít, không thêm '-s'."
            ),
        },
        {
            "pattern": re.compile(r"(?<![A-Za-z])i(?=\s+(?:am|think|like|love|have|want|will|can|go|went|enjoy|believe)\b)"),
            "category": "grammar",
            "replace": lambda m: "I",
            "explain": (
                "Đại từ nhân xưng 'I' trong tiếng Anh luôn phải viết hoa ở mọi vị trí trong câu."
            ),
        },
        # Word choice upgrades (A2/B1 -> B2/C1)
        {
            "pattern": re.compile(r"\bvery\s+important\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "indispensable" if c1 else "crucial"),
            "explain": (
                "Thay cụm phổ thông 'very important' bằng 'crucial' hoặc 'indispensable' giúp tăng điểm Lexical Resource ở mức B2/C1."
            ),
        },
        {
            "pattern": re.compile(r"\bvery\s+big\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "considerable" if c1 else "substantial"),
            "explain": (
                "'very big' mang tính khẩu ngữ; trong văn viết nên dùng 'substantial' hoặc 'considerable' để diễn đạt trang trọng hơn."
            ),
        },
        {
            "pattern": re.compile(r"\bvery\s+good\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "compelling" if c1 else "effective"),
            "explain": (
                "Thay 'very good' bằng tính từ sắc nét hơn ('effective' hoặc 'compelling') giúp bài viết tránh lặp từ đơn giản."
            ),
        },
        {
            "pattern": re.compile(r"\bvery\s+bad\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "detrimental" if c1 else "harmful"),
            "explain": (
                "Thay 'very bad' bằng 'harmful' hoặc 'detrimental' nâng cao độ chính xác và tính học thuật của câu."
            ),
        },
        {
            "pattern": re.compile(r"\bvery\s+interesting\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "fascinating" if c1 else "engaging"),
            "explain": (
                "'engaging' hoặc 'fascinating' diễn tả sự thu hút giàu sắc thái hơn so với cụm 'very interesting'."
            ),
        },
        {
            "pattern": re.compile(r"\ba\s+lot\s+of\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(
                m.group(0),
                "a broad spectrum of" if c1 else "a wide range of",
            ),
            "explain": (
                "'a lot of' hơi suồng sã trong văn viết; 'a wide range of' mang lại sắc thái trang trọng và chuẩn B2/C1."
            ),
        },
        {
            "pattern": re.compile(r"\bget\s+a\s+job\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: "secure meaningful employment" if c1 else "find a rewarding job",
            "explain": (
                "Thay collocation thông thường 'get a job' bằng 'find a rewarding job' hoặc 'secure employment' để câu viết ấn tượng hơn."
            ),
        },
        # Sentence-initial informal cohesion connectors after sentence breaks
        {
            "pattern": re.compile(r"(?<=[.!?]\s)\b(And|But|So)\s+"),
            "category": "cohesion",
            "replace": lambda m: {
                "and": "Additionally, " if c1 else "Furthermore, ",
                "but": "Nevertheless, " if c1 else "However, ",
                "so": "As a result, " if c1 else "Consequently, ",
            }[m.group(1).lower()],
            "explain": (
                "Hạn chế mở đầu câu bằng liên từ văn nói (And/But/So) trong bài viết; "
                "dùng từ nối học thuật kèm dấu phẩy giúp đoạn văn mạch lạc hơn."
            ),
        },
    ]


def build_deterministic_writing_diff(
    text: str,
    target_level: TargetLevel = "B2",
) -> WritingDiffReviewResponse:
    """Deterministic Vietlish/grammar/word_choice/cohesion diff generator."""
    cleaned, _ = sanitize_learner_input(text, max_chars=4000)
    if not cleaned:
        cleaned = str(text or "").strip()

    rules = _build_rule_catalog(target_level)
    candidates: list[tuple[int, int, str, str, WritingDiffCategory, str]] = []

    for rule in rules:
        pattern: re.Pattern[str] = rule["pattern"]
        for match in pattern.finditer(cleaned):
            start, end = match.span()
            orig = cleaned[start:end]
            repl = rule["replace"](match)
            if not orig or not repl or orig == repl:
                continue
            candidates.append(
                (start, end, orig, repl, rule["category"], rule["explain"])
            )

    # Sort left-to-right; break ties by longest match first
    candidates.sort(key=lambda item: (item[0], -(item[1] - item[0])))

    selected: list[tuple[int, int, str, str, WritingDiffCategory, str]] = []
    last_end = -1
    for cand in candidates:
        start, end = cand[0], cand[1]
        if start < last_end:
            continue
        selected.append(cand)
        last_end = end

    parts: list[str] = []
    cursor = 0
    diffs: list[WritingDiffItem] = []
    seen_pairs: set[str] = set()

    for start, end, orig, repl, category, explain in selected:
        parts.append(cleaned[cursor:start])
        parts.append(repl)
        cursor = end
        dedupe_key = orig.strip().lower()
        if dedupe_key not in seen_pairs:
            seen_pairs.add(dedupe_key)
            diffs.append(
                WritingDiffItem(
                    original_segment=orig.strip(),
                    upgraded_segment=repl.strip(),
                    category=category,
                    explanation_vi=explain,
                )
            )
    parts.append(cleaned[cursor:])
    upgraded_text = "".join(parts).strip() or cleaned

    return WritingDiffReviewResponse(
        original_text=cleaned,
        upgraded_text=_scrub_field(upgraded_text, fallback=_SAFE_FALLBACK_NOTICE),
        target_level=target_level,
        diffs=diffs[:20],
        source="deterministic_fallback",
    )


def _build_llm_prompt(
    *,
    cleaned_text: str,
    cleaned_prompt: str,
    target_level: TargetLevel,
    writing_type: str,
) -> str:
    prompt_section = (
        f"\nTASK PROMPT:\n{cleaned_prompt}\n" if cleaned_prompt else ""
    )
    return (
        f"You are an expert English writing coach helping a Vietnamese learner "
        f"upgrade their {writing_type} writing to CEFR {target_level}.\n"
        f"{prompt_section}"
        f"\nLEARNER WRITING:\n{cleaned_text}\n\n"
        "Instructions:\n"
        "1. Rewrite the text into natural, accurate, idiomatic English at CEFR "
        f"{target_level} while keeping the learner's original ideas.\n"
        "2. Extract concrete edited segments in order of appearance inside LEARNER WRITING.\n"
        "3. Copy each 'original_segment' verbatim from LEARNER WRITING so UI inline diff can match it.\n"
        "4. Classify each edit into exactly one category:\n"
        '   - "vietlish": word-for-word Vietnamese translation or unnatural phrasing\n'
        '   - "grammar": tense, subject-verb agreement, articles, prepositions, word form, spelling\n'
        '   - "word_choice": weak/repetitive words upgraded to natural B2/C1 vocabulary\n'
        '   - "cohesion": sentence linking, transitions, or run-on connector fixes\n'
        "5. Write 'explanation_vi' in clear, natural Vietnamese (1-2 concise sentences) "
        "explaining why the original sounds unnatural/wrong and why the upgrade is better.\n"
        "Return JSON ONLY with this exact schema:\n"
        "{\n"
        '  "upgraded_text": "<complete upgraded English text>",\n'
        '  "diffs": [\n'
        "    {\n"
        '      "original_segment": "<exact substring from learner text>",\n'
        '      "upgraded_segment": "<replacement substring>",\n'
        '      "category": "vietlish | grammar | word_choice | cohesion",\n'
        '      "explanation_vi": "<1-2 câu tiếng Việt dễ hiểu>"\n'
        "    }\n"
        "  ]\n"
        "}"
    )


async def _call_gemini_diff(
    *,
    cleaned_text: str,
    cleaned_prompt: str,
    target_level: TargetLevel,
    writing_type: str,
) -> WritingDiffReviewResponse | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    configured = os.getenv("WRITING_DIFF_GEMINI_MODEL", "").strip()
    candidate_models = [
        configured or "gemini-2.5-flash",
        "gemini-flash-latest",
        "gemini-flash-lite-latest",
    ]
    models: list[str] = []
    for m in candidate_models:
        if m and m not in models:
            models.append(m)

    prompt = _build_llm_prompt(
        cleaned_text=cleaned_text,
        cleaned_prompt=cleaned_prompt,
        target_level=target_level,
        writing_type=writing_type,
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 1800,
            "responseMimeType": "application/json",
        },
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(18.0)) as client:
        for model in models:
            url = _GEMINI_URL_TEMPLATE.format(model=model)
            try:
                resp = await client.post(
                    url,
                    headers={
                        "x-goog-api-key": api_key,
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
            except Exception as exc:
                logger.warning("Writing diff Gemini request error (%s)", type(exc).__name__)
                continue

            if resp.status_code in (429, 500, 502, 503, 504):
                logger.warning("Writing diff Gemini transient HTTP %s on %s", resp.status_code, model)
                continue
            if resp.status_code != 200:
                logger.warning("Writing diff Gemini HTTP %s on %s", resp.status_code, model)
                return None

            try:
                data = resp.json()
                raw_text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                )
            except Exception:
                continue

            parsed = _extract_json_dict(raw_text)
            normalized = _normalize_llm_payload(
                parsed,
                original_text=cleaned_text,
                target_level=target_level,
                source="gemini",
            )
            if normalized is not None:
                return normalized

    return None


async def _call_groq_diff(
    *,
    cleaned_text: str,
    cleaned_prompt: str,
    target_level: TargetLevel,
    writing_type: str,
) -> WritingDiffReviewResponse | None:
    api_key = await get_available_groq_key(estimated_tokens=1800)
    if not api_key:
        return None

    model = (
        os.getenv("WRITING_DIFF_GROQ_MODEL", "").strip()
        or os.getenv("CONTENT_AGENT_GROQ_MODEL", "qwen/qwen3.6-27b")
    )
    prompt = _build_llm_prompt(
        cleaned_text=cleaned_text,
        cleaned_prompt=cleaned_prompt,
        target_level=target_level,
        writing_type=writing_type,
    )
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an English writing coach for Vietnamese learners. "
                    "Reply with strict JSON only."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
        "max_tokens": 1600,
    }
    try:
        resp = await _throttled_post_json(
            provider="groq",
            url=_GROQ_URL,
            payload=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=18.0,
        )
    except Exception as exc:
        logger.warning("Writing diff Groq request error (%s)", type(exc).__name__)
        return None

    if resp is None or resp.status_code != 200:
        logger.warning(
            "Writing diff Groq HTTP %s",
            getattr(resp, "status_code", "none"),
        )
        return None

    try:
        data = resp.json()
        tokens_used = int(data.get("usage", {}).get("total_tokens", 1200) or 1200)
        await record_groq_key_usage(api_key, tokens_used)
        content = data["choices"][0]["message"]["content"]
    except Exception:
        return None

    parsed = _extract_json_dict(content)
    return _normalize_llm_payload(
        parsed,
        original_text=cleaned_text,
        target_level=target_level,
        source="groq",
    )


async def generate_writing_diff_review(
    request: WritingDiffReviewRequest,
) -> WritingDiffReviewResponse:
    """Run safe LLM cascade (Gemini -> Groq -> deterministic fallback) for writing diff."""
    cleaned_text, injection_suspected = sanitize_learner_input(
        request.text, max_chars=4000
    )
    cleaned_prompt, _ = sanitize_learner_input(
        request.prompt_en, max_chars=1200
    )

    if not cleaned_text:
        raise ValueError("Writing text cannot be empty")

    if not injection_suspected:
        gemini_result = await _call_gemini_diff(
            cleaned_text=cleaned_text,
            cleaned_prompt=cleaned_prompt,
            target_level=request.target_level,
            writing_type=request.writing_type,
        )
        if gemini_result is not None:
            return gemini_result

        groq_result = await _call_groq_diff(
            cleaned_text=cleaned_text,
            cleaned_prompt=cleaned_prompt,
            target_level=request.target_level,
            writing_type=request.writing_type,
        )
        if groq_result is not None:
            return groq_result

    return build_deterministic_writing_diff(
        cleaned_text,
        target_level=request.target_level,
    )
