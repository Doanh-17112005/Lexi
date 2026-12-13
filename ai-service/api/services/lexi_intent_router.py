"""Context-aware multi-turn intent and mode router for Lexi companion chat.

Supports 9 modes:
  - smart_auto (default): automatically routes between natural casual chat
    (free_chat) and explicit language-learning/assistance modes while honoring
    multi-turn conversation_history[-6:] and previous_mode, and letting
    explicit switch-back phrases or casual Vietnamese/English conversation
    break out of sticky tutor loops immediately.
  - Explicit modes: free_chat, tutor, speaking_partner, grammar_coach,
    writing_assistant, translator, roleplay, interview.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Mapping, Optional, Sequence

LEXI_MODES: tuple[str, ...] = (
    "smart_auto",
    "free_chat",
    "tutor",
    "speaking_partner",
    "grammar_coach",
    "writing_assistant",
    "translator",
    "roleplay",
    "interview",
)

VALID_LEXI_MODE_SET: frozenset[str] = frozenset(LEXI_MODES)
DEFAULT_LEXI_MODE = "smart_auto"

COACHING_MODES: frozenset[str] = frozenset(
    {"tutor", "speaking_partner", "grammar_coach"}
)
ACTIVE_SESSION_MODES: frozenset[str] = frozenset(
    {"roleplay", "interview", "speaking_partner"}
)
FOLLOW_UP_MODES: frozenset[str] = frozenset(
    {"tutor", "grammar_coach", "writing_assistant", "translator"}
)

_VI_DIACRITIC_RE = re.compile(
    r"[ăâđêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class LexiRouteDecision:
    """Result of routing a Lexi chat turn."""

    mode: str
    resolved_mode: str
    detected_intent: str
    reason: str = ""


def normalize_lexi_mode(mode: Optional[str]) -> str:
    """Normalize a requested mode string; unknown/empty defaults to smart_auto."""
    raw = str(mode or "").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in VALID_LEXI_MODE_SET:
        return raw
    return DEFAULT_LEXI_MODE


def is_valid_lexi_mode(mode: Optional[str]) -> bool:
    raw = str(mode or "").strip().lower().replace("-", "_").replace(" ", "_")
    return raw in VALID_LEXI_MODE_SET


def _fold_text(text: str) -> str:
    """Lowercase and strip Vietnamese diacritics for accent-tolerant matching."""
    normalized = str(text or "").strip().lower().replace("đ", "d").replace("Đ", "d")
    decomposed = unicodedata.normalize("NFD", normalized)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.split())


def _norm_lower(text: str) -> str:
    return " ".join(str(text or "").strip().lower().split())


# ── Explicit casual switch-back phrases (always override sticky tutor mode) ──
_SWITCH_TO_FREE_CHAT_EXACT = (
    "thôi giờ nói chuyện bình thường đi",
    "thôi nói chuyện bình thường đi",
    "giờ nói chuyện bình thường đi",
    "nói chuyện bình thường đi",
    "nói chuyện bình thường thôi",
    "nói chuyện bình thường",
    "nói chuyện bth",
    "trò chuyện bình thường",
    "tâm sự bình thường",
    "nói chuyện vui thôi",
    "chỉ nói chuyện thôi",
    "tám chuyện đi",
    "tám chuyện thôi",
    "đừng dạy nữa",
    "thôi đừng dạy",
    "không cần dạy nữa",
    "khỏi dạy nữa",
    "khỏi dạy đi",
    "đừng sửa nữa",
    "không cần sửa nữa",
    "không cần sửa lỗi",
    "ngưng sửa lỗi",
    "đừng chấm lỗi nữa",
    "just chat",
    "let's just chat",
    "lets just chat",
    "switch to free chat",
    "free chat mode",
    "casual chat",
    "stop teaching",
    "no more lessons",
    "stop correcting me",
    "stop correcting",
    "don't correct me",
    "do not correct me",
    "talk normally",
    "chat normally",
    "just talk",
)

_SWITCH_TO_FREE_CHAT_FOLDED = tuple(_fold_text(p) for p in _SWITCH_TO_FREE_CHAT_EXACT)

# ── Explicit language-help triggers ──────────────────────────────────────────
_ROLEPLAY_PATTERNS = (
    re.compile(r"\b(?:nhập vai|đóng vai|nhap vai|dong vai|giả lập tình huống|gia lap tinh huong)\b"),
    re.compile(r"\b(?:roleplay|role-play|role play|pretend you are|act as (?:a|an|my))\b"),
)

_INTERVIEW_PATTERNS = (
    re.compile(r"\b(?:phỏng vấn|luyện phỏng vấn|tập phỏng vấn|phong van|luyen phong van)\b"),
    re.compile(r"\b(?:mock interview|interview practice|job interview|practice interviewing)\b"),
)

_WRITING_PATTERNS = (
    re.compile(
        r"\b(?:viết giúp email|viết email|viết thư|viết giúp đoạn|sửa đoạn văn|"
        r"viết bài luận|chữa bài viết|sửa bài viết|viết cv|viết cover letter|"
        r"viet giup email|viet email|sua doan van|viet bai luan)\b"
    ),
    re.compile(
        r"\b(?:write an essay|write an email|write a cover letter|help me write|"
        r"writing feedback|proofread|edit my paragraph|improve my (?:writing|essay|email)|"
        r"rewrite this (?:email|paragraph|essay))\b"
    ),
)

_GRAMMAR_PATTERNS = (
    re.compile(
        r"\b(?:sửa ngữ pháp|check ngữ pháp|kiểm tra ngữ pháp|sai chỗ nào|sai ở đâu|"
        r"câu này đúng chưa|câu này sai|sửa câu|sửa giúp câu|sửa lỗi|"
        r"sua ngu phap|sai cho nao|cau nay dung chua|sua giup cau|sua loi)\b"
    ),
    re.compile(
        r"\b(?:check grammar|grammar check|check my grammar|fix my sentence|"
        r"correct my sentence|is this sentence correct|grammatically correct|"
        r"any grammar mistake|what(?:'s| is) wrong with this sentence)\b"
    ),
)

_TRANSLATOR_EXACT_PATTERNS = (
    # Careful: avoid false positives on Vietnamese nouns like "dịch vụ", "dịch bệnh",
    # "giao dịch", "mục đích", "du lịch".
    re.compile(r"^(?:hãy\s+|giúp\s+(?:mình|tôi|tui)\s+)?dịch\b(?!\s*(?:vụ|bệnh|tễ|học|chuyển)\b)"),
    re.compile(r"\bdịch\s+(?:giúp|hộ|cho|câu|đoạn|từ|bài|chữ|sang|ra|qua|thành|tiếng|ngay|với|nhé|nha|đi|lại)\b"),
    re.compile(r"\b(?:nói|viết|diễn đạt)\s+(?:bằng\s+)?tiếng\s+anh\s+(?:sao|như\s+thế\s+nào|thế\s+nào|là\s+gì)\b"),
    re.compile(r"\btiếng\s+anh\s+(?:nói|viết|gọi)\s+(?:sao|thế\s+nào|là\s+gì)\b"),
    re.compile(r"\b(?:nghĩa\s+tiếng\s+anh|có\s+nghĩa\s+là\s+gì|nghĩa\s+là\s+gì)\b"),
    re.compile(r"\b(?:translate|how do you say|how to say)\b"),
    re.compile(r"\bwhat does\b.{1,60}\bmean\b"),
)

_TRANSLATOR_FOLDED_PATTERNS = (
    re.compile(r"^(?:hay\s+|giup\s+(?:minh|toi|tui)\s+)?dich\s+(?:giup|ho|cau|doan|tu|sang|ra|qua|tieng\s+(?:anh|viet))\b"),
    re.compile(r"\b(?:noi|viet)\s+(?:bang\s+)?tieng\s+anh\s+(?:sao|the\s+nao|la\s+gi)\b"),
    re.compile(r"\bnghia\s+tieng\s+anh\b"),
)

_SPEAKING_PATTERNS = (
    re.compile(
        r"\b(?:luyện nói|nói tiếng anh cùng|nói tiếng anh với|tập nói tiếng anh|"
        r"luyện giao tiếp|nói chuyện bằng tiếng anh|luyen noi|noi tieng anh cung)\b"
    ),
    re.compile(
        r"\b(?:practice speaking|speaking practice|let(?:'s|s)? speak english|"
        r"speak english with me|talk in english)\b"
    ),
)

_TUTOR_PATTERNS = (
    re.compile(
        r"\b(?:giải thích thì|giải thích ngữ pháp|giải thích cấu trúc|giải thích cách dùng|"
        r"giải thích từ|giải thích câu|khác nhau giữa|phân biệt\s+.+\s+với|học tiếng anh|"
        r"dạy mình|dạy tôi|dạy tui|cách dùng thì|thì hiện tại|thì quá khứ|thì tương lai|"
        r"bài tập tiếng anh|luyện tiếng anh|gợi ý khóa học|nên học khóa|khóa học nào|"
        r"giai thich thi|khac nhau giua|hoc tieng anh)\b"
    ),
    re.compile(
        r"\b(?:teach me|explain grammar|explain the difference|explain\s+['\"]|"
        r"explain\s+(?:present|past|future|grammar|tense|tenses|the word|this word|this phrase|this sentence)|"
        r"explain\s+(?:why|when|how)\s+(?:we\s+use|to\s+use|do\s+we\s+say)|"
        r"difference between|what tense|present perfect|past simple|conditionals?|english lesson|"
        r"quiz me|give me an exercise|practice english|what should i study|recommend a course)\b"
    ),
    # Safety & bilingual tutor requests like "explain 'already' bằng tiếng Việt"
    re.compile(r"\bexplain\b.*\b(?:bằng tiếng|in vietnamese|tiếng việt)\b"),
)

# ── Backward-compatible English learner error cues (for bare English practice) ─
_ENGLISH_ERROR_PATTERNS = (
    re.compile(r"\bi\s+(?:goes|is)\b"),
    re.compile(r"\bi\s+am\s+go\b"),
    re.compile(r"\bi\s+very\s+(?:like|love|enjoy|want|hate)\b"),
    re.compile(r"\b(?:you|we|they)\s+(?:goes|is|was)\b"),
    re.compile(r"(?:^|[.!?]\s+)(?:he|she|it)\s+(?:go|don't|have)\b"),
    re.compile(r"\byesterday\s+(?:i|we|they|he|she)\s+(?:go|come|eat|buy|see|do|have)\b"),
    re.compile(r"\b(?:i|we|they|he|she)\s+(?:go|come|eat|buy|see)\b[^.!?]{0,40}\byesterday\b"),
    re.compile(r"\b(?:have|has)\s+(?:went|came|ate|saw|did|wrote|took)\b"),
    re.compile(r"\ba\s+(?:apple|elephant|hour|umbrella|orange)\b"),
    re.compile(r"\b(?:more\s+better|more\s+worse|more\s+faster|most\s+best)\b"),
    re.compile(r"\b(?:enjoy|finish|avoid|keep|consider)\s+to\s+\w+\b"),
    re.compile(r"\b(?:can|should|must|will|would)\s+to\s+\w+\b"),
)

# ── Everyday casual / companion conversation cues ────────────────────────────
_CASUAL_COMPANION_PATTERNS = (
    re.compile(
        r"\b(?:mệt quá|mệt mỏi|hôm nay tui mệt|hôm nay mình mệt|buồn quá|chán quá|"
        r"stress|áp lực|đau đầu|mất ngủ|kể chuyện cười|chuyện cười|"
        r"đồ án|bài tập lớn|deadline|công việc|ăn cơm|cà phê|trà sữa|cuối tuần|"
        r"thời tiết|tâm sự|tám chuyện|bạn khỏe không|khỏe không|"
        r"met qua|ke chuyen cuoi|do an)\b"
    ),
    re.compile(
        r"\b(?:tell me a joke|make me laugh|funny story|i(?:'m| am)\s+(?:so\s+)?(?:tired|exhausted|stressed|sad|bored)|"
        r"had a (?:rough|hard|long|bad) day|working on my (?:project|thesis|capstone)|"
        r"how are you|how(?:'s| is) it going|what(?:'s| is) up)\b"
    ),
)

_FOLLOW_UP_CUES = (
    "ví dụ thêm",
    "cho thêm ví dụ",
    "thêm ví dụ",
    "tại sao vậy",
    "tại sao lại",
    "còn câu này",
    "còn từ này",
    "câu tiếp theo",
    "giải thích kỹ hơn",
    "giải thích rõ hơn",
    "vi du them",
    "tai sao vay",
    "another example",
    "more examples",
    "explain more",
    "what about",
    "how about",
    "check this too",
    "why?",
)


def _has_vietnamese(text: str) -> bool:
    if _VI_DIACRITIC_RE.search(text or ""):
        return True
    folded = _fold_text(text)
    return bool(
        re.search(
            r"\b(?:tui|minh|ban|khong|duoc|hom nay|met qua|chuyen cuoi|do an|giup|tieng viet|tieng anh)\b",
            folded,
        )
    )


def _matches_any(text: str, patterns: Sequence[re.Pattern[str]]) -> bool:
    return any(p.search(text) for p in patterns)


def _infer_previous_mode_from_history(
    history: Sequence[Mapping[str, Any]],
) -> Optional[str]:
    """Infer last active mode from recent conversation_history[-6:] metadata or text."""
    for turn in reversed(list(history)[-6:]):
        if not isinstance(turn, Mapping):
            continue
        for key in ("resolved_mode", "active_mode", "mode"):
            candidate = turn.get(key)
            if isinstance(candidate, str) and is_valid_lexi_mode(candidate):
                norm = normalize_lexi_mode(candidate)
                if norm != DEFAULT_LEXI_MODE:
                    return norm
        role = str(turn.get("role") or "").lower()
        content = str(turn.get("content") or "")
        if role == "user" and content:
            inferred = _match_explicit_help_trigger(content)
            if inferred is not None:
                return inferred[0]
            if _is_switch_to_free_chat(content):
                return "free_chat"
            if _matches_any(_norm_lower(content), _CASUAL_COMPANION_PATTERNS):
                return "free_chat"
    return None


def _is_switch_to_free_chat(message: str) -> bool:
    lower = _norm_lower(message)
    folded = _fold_text(message)
    return any(p in lower for p in _SWITCH_TO_FREE_CHAT_EXACT) or any(
        p in folded for p in _SWITCH_TO_FREE_CHAT_FOLDED
    )


def _match_explicit_help_trigger(message: str) -> Optional[tuple[str, str]]:
    lower = _norm_lower(message)
    folded = _fold_text(message)

    if _matches_any(lower, _ROLEPLAY_PATTERNS):
        return "roleplay", "roleplay"
    if _matches_any(lower, _INTERVIEW_PATTERNS):
        return "interview", "interview_practice"
    if _matches_any(lower, _WRITING_PATTERNS):
        return "writing_assistant", "writing_help"
    if _matches_any(lower, _GRAMMAR_PATTERNS):
        return "grammar_coach", "grammar_check"
    if _matches_any(lower, _TRANSLATOR_EXACT_PATTERNS) or _matches_any(
        folded, _TRANSLATOR_FOLDED_PATTERNS
    ):
        return "translator", "translate"
    if _matches_any(lower, _SPEAKING_PATTERNS):
        return "speaking_partner", "speaking_practice"
    if _matches_any(lower, _TUTOR_PATTERNS):
        return "tutor", "english_study"
    return None


def route_lexi_turn(
    message: str,
    *,
    mode: Optional[str] = DEFAULT_LEXI_MODE,
    conversation_history: Optional[Sequence[Mapping[str, Any]]] = None,
    previous_mode: Optional[str] = None,
) -> LexiRouteDecision:
    """Resolve effective mode and detected intent for a single Lexi turn."""
    requested_mode = normalize_lexi_mode(mode)
    if requested_mode != DEFAULT_LEXI_MODE:
        return LexiRouteDecision(
            mode=requested_mode,
            resolved_mode=requested_mode,
            detected_intent=f"explicit_{requested_mode}",
            reason="explicit_mode_selected",
        )

    text = str(message or "").strip()
    lower = _norm_lower(text)
    folded = _fold_text(text)
    recent_history = list(conversation_history or [])[-6:]

    # 1. Explicit casual switch-back ALWAYS breaks out of sticky tutor/coach modes.
    if _is_switch_to_free_chat(text):
        return LexiRouteDecision(
            mode=DEFAULT_LEXI_MODE,
            resolved_mode="free_chat",
            detected_intent="switch_to_free_chat",
            reason="explicit_casual_switch_back",
        )

    # 2. Explicit language-help triggers win over sticky free_chat or other modes.
    explicit_help = _match_explicit_help_trigger(text)
    if explicit_help is not None:
        resolved, intent = explicit_help
        return LexiRouteDecision(
            mode=DEFAULT_LEXI_MODE,
            resolved_mode=resolved,
            detected_intent=intent,
            reason="explicit_language_help_trigger",
        )

    # 3. Clear everyday casual / emotional / project conversation resolves to free_chat,
    # even if an earlier turn used tutor mode (prevents sticky-tutor hijacking).
    if _matches_any(lower, _CASUAL_COMPANION_PATTERNS) or _matches_any(
        folded, _CASUAL_COMPANION_PATTERNS
    ):
        return LexiRouteDecision(
            mode=DEFAULT_LEXI_MODE,
            resolved_mode="free_chat",
            detected_intent="casual_chat",
            reason="everyday_companion_cue",
        )

    # 4. Pure English sentence with classic learner grammar errors -> grammar_coach
    # (preserves backward compatibility for English correction prompts without mode).
    has_vi = _has_vietnamese(text)
    if not has_vi and _matches_any(lower, _ENGLISH_ERROR_PATTERNS):
        return LexiRouteDecision(
            mode=DEFAULT_LEXI_MODE,
            resolved_mode="grammar_coach",
            detected_intent="grammar_error_detected",
            reason="english_learner_error_pattern",
        )

    # 5. Context-aware multi-turn continuation from previous_mode / conversation_history[-6:].
    effective_prev = (
        normalize_lexi_mode(previous_mode)
        if previous_mode and is_valid_lexi_mode(previous_mode)
        else None
    )
    if effective_prev in (None, DEFAULT_LEXI_MODE):
        effective_prev = _infer_previous_mode_from_history(recent_history)

    if effective_prev in ACTIVE_SESSION_MODES and not has_vi:
        return LexiRouteDecision(
            mode=DEFAULT_LEXI_MODE,
            resolved_mode=effective_prev,
            detected_intent=f"continue_{effective_prev}",
            reason="active_session_mode_continuation",
        )

    if effective_prev in FOLLOW_UP_MODES:
        is_follow_up = any(cue in lower or cue in folded for cue in _FOLLOW_UP_CUES)
        # Also allow short English practice responses right after grammar_coach/tutor
        short_english_practice = (
            effective_prev in {"tutor", "grammar_coach"}
            and not has_vi
            and len(lower.split()) >= 3
            and not re.match(r"^(?:hi|hello|hey|thanks|thank you|ok|okay|bye)\b", lower)
        )
        if is_follow_up or short_english_practice:
            return LexiRouteDecision(
                mode=DEFAULT_LEXI_MODE,
                resolved_mode=effective_prev,
                detected_intent=f"follow_up_{effective_prev}",
                reason="multi_turn_follow_up",
            )

    # 6. Default everyday Vietnamese/English conversation -> natural free_chat companion.
    return LexiRouteDecision(
        mode=DEFAULT_LEXI_MODE,
        resolved_mode="free_chat",
        detected_intent="casual_chat",
        reason="default_natural_companion",
    )
