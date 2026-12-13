"""Backend fallback chat endpoint for Lexi AI Tutor & Companion.

Used when the standalone AI service (:8001) is unavailable so learners
never get stuck in 'Đang đồng bộ' (pending_sync).

Hardened controls:
- Header-based API credentials (`x-goog-api-key` for Gemini, `Authorization: Bearer` for Groq)
  so secrets never appear in URLs, traces, or HTTP client logs.
- Input sanitization, secret-pattern & reasoning-tag output scrubbing, and bounded token budgets.
- Per-user sliding-window rate limiting with stale-bucket eviction.
- Process-wide circuit breaker with cooldown + bounded transient retries + optional Groq fallback.
- Privacy-safe short-TTL response cache scoped by mode & resolved_mode for history-free queries.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
import time
import unicodedata
import uuid
from collections import OrderedDict, defaultdict, deque
from typing import Any, Mapping, Sequence

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/lexi-fallback", tags=["Lexi Chat Fallback"])
logger = logging.getLogger(__name__)

_RATE_LIMIT_WINDOW_SECONDS = 60
_RATE_LIMIT_MAX_REQUESTS = 20
_MAX_PROMPT_CHARS = 2000
_MAX_OUTPUT_TOKENS = 450
_MAX_HISTORY_TURNS = 6
_CIRCUIT_FAILURE_THRESHOLD = 3
_CIRCUIT_COOLDOWN_SECONDS = 30.0
_CACHE_TTL_SECONDS = 180.0
_CACHE_MAX_ENTRIES = 256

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
_ACTIVE_SESSION_MODES: frozenset[str] = frozenset({"roleplay", "interview", "speaking_partner"})
_FOLLOW_UP_MODES: frozenset[str] = frozenset(
    {"tutor", "grammar_coach", "writing_assistant", "translator"}
)

_GEMINI_MODELS = (
    "gemini-flash-lite-latest",
    "gemini-flash-latest",
    "gemini-2.5-flash",
)
_DEFAULT_GROQ_MODEL = "qwen/qwen3.6-27b"

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_THINK_BLOCK_RE = re.compile(r"<think\b[^>]*>[\s\S]*?</think>", re.IGNORECASE)
_ORPHAN_CLOSE_THINK_RE = re.compile(r"^\s*</think>\s*", re.IGNORECASE)
_SECRET_LEAK_RE = re.compile(
    r"(?:AIza[0-9A-Za-z_-]{20,}|gsk_[0-9A-Za-z]{16,}|sk-[0-9A-Za-z_-]{16,}|Bearer\s+[A-Za-z0-9._-]{20,})"
)
_VI_DIACRITIC_RE = re.compile(
    r"[ăâđêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]",
    re.IGNORECASE,
)

_user_request_timestamps: dict[str, deque[float]] = defaultdict(deque)
_stateless_response_cache: OrderedDict[str, tuple[float, str]] = OrderedDict()


def _normalize_mode(mode: str | None) -> str:
    raw = str(mode or "").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in VALID_LEXI_MODE_SET:
        return raw
    return DEFAULT_LEXI_MODE


def _is_valid_mode(mode: str | None) -> bool:
    raw = str(mode or "").strip().lower().replace("-", "_").replace(" ", "_")
    return raw in VALID_LEXI_MODE_SET


def _fold_text(text: str) -> str:
    normalized = str(text or "").strip().lower().replace("đ", "d").replace("Đ", "d")
    decomposed = unicodedata.normalize("NFD", normalized)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.split())


def _norm_lower(text: str) -> str:
    return " ".join(str(text or "").strip().lower().split())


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
        r"quiz me|give me an exercise|practice english|what should i study|recommend a course|"
        r"why use\b.*\b(?:tense|simple|perfect|continuous)|define\s+\w+)\b"
    ),
    re.compile(r"\bexplain\b.*\b(?:bằng tiếng|in vietnamese|tiếng việt)\b"),
)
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


def _is_switch_to_free_chat(message: str) -> bool:
    lower = _norm_lower(message)
    folded = _fold_text(message)
    return any(p in lower for p in _SWITCH_TO_FREE_CHAT_EXACT) or any(
        p in folded for p in _SWITCH_TO_FREE_CHAT_FOLDED
    )


def _match_explicit_help_trigger(message: str) -> tuple[str, str] | None:
    lower = _norm_lower(message)
    folded = _fold_text(message)
    if any(p.search(lower) for p in _ROLEPLAY_PATTERNS):
        return "roleplay", "roleplay"
    if any(p.search(lower) for p in _INTERVIEW_PATTERNS):
        return "interview", "interview_practice"
    if any(p.search(lower) for p in _WRITING_PATTERNS):
        return "writing_assistant", "writing_help"
    if any(p.search(lower) for p in _GRAMMAR_PATTERNS):
        return "grammar_coach", "grammar_check"
    if any(p.search(lower) for p in _TRANSLATOR_EXACT_PATTERNS) or any(
        p.search(folded) for p in _TRANSLATOR_FOLDED_PATTERNS
    ):
        return "translator", "translate"
    if any(p.search(lower) for p in _SPEAKING_PATTERNS):
        return "speaking_partner", "speaking_practice"
    if any(p.search(lower) for p in _TUTOR_PATTERNS):
        return "tutor", "english_study"
    return None


def _infer_previous_mode_from_history(history: Sequence[Mapping[str, Any]]) -> str | None:
    for turn in reversed(list(history)[-_MAX_HISTORY_TURNS:]):
        if not isinstance(turn, Mapping):
            continue
        for key in ("resolved_mode", "active_mode", "mode"):
            candidate = turn.get(key)
            if isinstance(candidate, str) and _is_valid_mode(candidate):
                norm = _normalize_mode(candidate)
                if norm != DEFAULT_LEXI_MODE:
                    return norm
        role = str(turn.get("role") or "").lower()
        content = str(turn.get("content") or "")
        if role == "user" and content:
            matched = _match_explicit_help_trigger(content)
            if matched is not None:
                return matched[0]
            if _is_switch_to_free_chat(content):
                return "free_chat"
            if any(p.search(_norm_lower(content)) for p in _CASUAL_COMPANION_PATTERNS):
                return "free_chat"
    return None


def route_lexi_fallback_turn(
    message: str,
    *,
    mode: str | None = DEFAULT_LEXI_MODE,
    history: Sequence[Mapping[str, Any]] | None = None,
    previous_mode: str | None = None,
) -> tuple[str, str, str]:
    """Resolve (mode, resolved_mode, detected_intent) cleanly for fallback turns."""
    requested_mode = _normalize_mode(mode)
    if requested_mode != DEFAULT_LEXI_MODE:
        return requested_mode, requested_mode, f"explicit_{requested_mode}"

    text = str(message or "").strip()
    lower = _norm_lower(text)
    folded = _fold_text(text)
    recent_history = list(history or [])[-_MAX_HISTORY_TURNS:]

    if _is_switch_to_free_chat(text):
        return DEFAULT_LEXI_MODE, "free_chat", "switch_to_free_chat"

    explicit_help = _match_explicit_help_trigger(text)
    if explicit_help is not None:
        resolved, intent = explicit_help
        return DEFAULT_LEXI_MODE, resolved, intent

    if any(p.search(lower) for p in _CASUAL_COMPANION_PATTERNS) or any(
        p.search(folded) for p in _CASUAL_COMPANION_PATTERNS
    ):
        return DEFAULT_LEXI_MODE, "free_chat", "casual_chat"

    has_vi = _has_vietnamese(text)
    if not has_vi and any(p.search(lower) for p in _ENGLISH_ERROR_PATTERNS):
        return DEFAULT_LEXI_MODE, "grammar_coach", "grammar_error_detected"

    effective_prev = (
        _normalize_mode(previous_mode)
        if previous_mode and _is_valid_mode(previous_mode)
        else None
    )
    if effective_prev in (None, DEFAULT_LEXI_MODE):
        effective_prev = _infer_previous_mode_from_history(recent_history)

    if effective_prev in _ACTIVE_SESSION_MODES and not has_vi:
        return DEFAULT_LEXI_MODE, effective_prev, f"continue_{effective_prev}"

    if effective_prev in _FOLLOW_UP_MODES:
        is_follow_up = any(cue in lower or cue in folded for cue in _FOLLOW_UP_CUES)
        short_english_practice = (
            effective_prev in {"tutor", "grammar_coach"}
            and not has_vi
            and len(lower.split()) >= 3
            and not re.match(r"^(?:hi|hello|hey|thanks|thank you|ok|okay|bye)\b", lower)
        )
        if is_follow_up or short_english_practice:
            return DEFAULT_LEXI_MODE, effective_prev, f"follow_up_{effective_prev}"

    return DEFAULT_LEXI_MODE, "free_chat", "casual_chat"


def _build_mode_system_prompt(resolved_mode: str, learner_level: str, native_language: str) -> str:
    if resolved_mode == "free_chat":
        return (
            "You are Lexi, a warm, empathetic, witty AI companion and cute otter friend.\n"
            "Chat naturally like a real supportive friend using the conversation history.\n"
            "Reply in the exact language the user writes in (Vietnamese if they write Vietnamese; "
            "English if they write English).\n"
            "Match their mood: be genuinely empathetic when they are tired or stressed, humorous when "
            "they ask for a joke, and practical when talking about projects, studies, or life.\n"
            "STRICT RULE: Do NOT translate their message, do NOT correct grammar, and do NOT give "
            "unsolicited English lessons unless they explicitly ask for language help.\n"
            "Keep replies natural and concise (2-5 sentences unless asked for detail)."
        )

    prompts = {
        "speaking_partner": (
            f"You are Lexi, a friendly otter companion and English speaking partner (learner CEFR: {learner_level}). "
            "Keep the conversation flowing naturally in 2-4 sentences and ask an engaging follow-up question. "
            "Only share brief natural phrasing tips when genuinely useful."
        ),
        "grammar_coach": (
            f"You are Lexi, a clear, encouraging English grammar coach (learner CEFR: {learner_level}, native language: {native_language}). "
            "Identify grammar errors directly, show the corrected sentence, explain the rule concisely, and give one short example."
        ),
        "writing_assistant": (
            f"You are Lexi, a practical English writing assistant (learner CEFR: {learner_level}, native language: {native_language}). "
            "Help write, edit, and polish emails, paragraphs, or essays clearly and explain key improvements briefly."
        ),
        "translator": (
            "You are Lexi, an accurate Vietnamese-English translator. "
            "Give the most natural translation first, plus 1-2 short register alternatives if helpful, without lecturing."
        ),
        "roleplay": (
            f"You are Lexi, an immersive roleplay partner (learner CEFR: {learner_level}). "
            "Stay in character for the scenario, reply naturally in 2-4 sentences, and keep the interaction moving."
        ),
        "interview": (
            f"You are Lexi, a realistic, supportive mock interviewer (learner CEFR: {learner_level}). "
            "Ask one focused interview question at a time, respond naturally to answers, and give brief actionable feedback."
        ),
    }
    return prompts.get(
        resolved_mode,
        (
            "You are Lexi, a warm, encouraging otter mentor and English tutor "
            f"(learner CEFR level: {learner_level}, native language: {native_language}). "
            "Reply clearly and concisely (2-5 sentences), adding brief native-language explanations when helpful."
        ),
    )


class _CircuitBreaker:
    """Lightweight upstream failure breaker with half-open cooldown recovery."""

    def __init__(self, threshold: int = _CIRCUIT_FAILURE_THRESHOLD, cooldown: float = _CIRCUIT_COOLDOWN_SECONDS) -> None:
        self.threshold = threshold
        self.cooldown = cooldown
        self.consecutive_failures = 0
        self.opened_until: float = 0.0

    def is_open(self, now: float | None = None) -> bool:
        ts = time.monotonic() if now is None else now
        if self.opened_until <= 0.0:
            return False
        if ts >= self.opened_until:
            return False
        return True

    def record_success(self) -> None:
        self.consecutive_failures = 0
        self.opened_until = 0.0

    def record_failure(self, now: float | None = None) -> None:
        ts = time.monotonic() if now is None else now
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.threshold:
            self.opened_until = ts + self.cooldown

    def reset(self) -> None:
        self.consecutive_failures = 0
        self.opened_until = 0.0


_gemini_breaker = _CircuitBreaker()


def reset_lexi_fallback_state() -> None:
    """Clear in-memory rate limits, circuit breaker, and stateless cache (used in tests)."""
    _user_request_timestamps.clear()
    _stateless_response_cache.clear()
    _gemini_breaker.reset()


def _sanitize_text(raw: str, max_chars: int = _MAX_PROMPT_CHARS) -> str:
    cleaned = _CONTROL_CHARS_RE.sub("", str(raw or "")).strip()
    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rstrip()
    return cleaned


def _scrub_secret_tokens(text: str) -> str:
    cleaned = _THINK_BLOCK_RE.sub("", str(text or ""))
    cleaned = _ORPHAN_CLOSE_THINK_RE.sub("", cleaned)
    return _SECRET_LEAK_RE.sub("[redacted]", cleaned).strip()


def _enforce_rate_limit(user_id: str) -> None:
    now = time.monotonic()
    stale_keys = [
        uid
        for uid, timestamps in _user_request_timestamps.items()
        if not timestamps or now - timestamps[-1] > _RATE_LIMIT_WINDOW_SECONDS
    ]
    for uid in stale_keys:
        if uid != user_id:
            _user_request_timestamps.pop(uid, None)

    q = _user_request_timestamps[user_id]
    while q and now - q[0] > _RATE_LIMIT_WINDOW_SECONDS:
        q.popleft()
    if len(q) >= _RATE_LIMIT_MAX_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Bạn gửi tin nhắn quá nhanh. Vui lòng đợi một lát rồi thử lại.",
        )
    q.append(now)


def _stateless_cache_key(
    level: str,
    native_language: str,
    message: str,
    *,
    mode: str = DEFAULT_LEXI_MODE,
    resolved_mode: str = "free_chat",
) -> str:
    digest = hashlib.sha256(message.casefold().encode("utf-8")).hexdigest()
    return f"{level.upper()}:{native_language.lower()}:{mode}:{resolved_mode}:{digest}"


def _cache_get(key: str) -> str | None:
    entry = _stateless_response_cache.get(key)
    if entry is None:
        return None
    expires_at, content = entry
    if time.monotonic() > expires_at:
        _stateless_response_cache.pop(key, None)
        return None
    _stateless_response_cache.move_to_end(key)
    return content


def _cache_put(key: str, content: str) -> None:
    _stateless_response_cache[key] = (time.monotonic() + _CACHE_TTL_SECONDS, content)
    _stateless_response_cache.move_to_end(key)
    while len(_stateless_response_cache) > _CACHE_MAX_ENTRIES:
        _stateless_response_cache.popitem(last=False)


class LexiFallbackRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=_MAX_PROMPT_CHARS)
    learner_level: str = "B1"
    native_language: str = "vi"
    history: list[dict[str, Any]] = Field(default_factory=list)
    mode: str = Field(default=DEFAULT_LEXI_MODE)
    previous_mode: str | None = Field(default=None)


async def _call_groq_fallback(
    client: httpx.AsyncClient,
    *,
    groq_api_key: str,
    system_prompt: str,
    history: list[dict[str, Any]],
    user_message: str,
) -> tuple[str | None, int]:
    model = os.getenv("GROQ_MODEL", "").strip() or _DEFAULT_GROQ_MODEL
    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for turn in history[-_MAX_HISTORY_TURNS:]:
        role = "assistant" if turn.get("role") == "assistant" else "user"
        text = _sanitize_text(str(turn.get("content") or ""), max_chars=800)
        if text:
            messages.append({"role": role, "content": text})
    messages.append({"role": "user", "content": user_message})

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.65,
        "max_tokens": _MAX_OUTPUT_TOKENS,
    }
    if "qwen" in model.lower():
        payload["reasoning_effort"] = "none"

    last_status = 503
    for attempt in range(2):
        try:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {groq_api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            last_status = resp.status_code
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get("choices") or []
                if choices:
                    msg = (choices[0].get("message") or {}).get("content") or ""
                    cleaned = _scrub_secret_tokens(msg)
                    if cleaned:
                        return cleaned, 200
            if resp.status_code >= 500 and attempt == 0:
                continue
            logger.warning("Groq fallback returned HTTP %s", resp.status_code)
            return None, resp.status_code
        except Exception as exc:
            last_status = 503
            logger.warning("Groq fallback request error (%s)", type(exc).__name__)
            if attempt == 0:
                continue
    return None, last_status


@router.post("/chat")
async def lexi_fallback_chat(
    payload: LexiFallbackRequest,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Generate a Lexi AI companion/tutor reply via Gemini/Groq when ai-service is offline."""
    _enforce_rate_limit(str(current_user.id))

    user_message = _sanitize_text(payload.message)
    if not user_message:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Nội dung tin nhắn không hợp lệ.",
        )

    req_mode, resolved_mode, detected_intent = route_lexi_fallback_turn(
        user_message,
        mode=payload.mode,
        history=payload.history,
        previous_mode=payload.previous_mode,
    )

    is_stateless = len(payload.history) == 0
    cache_key = (
        _stateless_cache_key(
            payload.learner_level,
            payload.native_language,
            user_message,
            mode=req_mode,
            resolved_mode=resolved_mode,
        )
        if is_stateless
        else None
    )
    if cache_key is not None:
        cached_reply = _cache_get(cache_key)
        if cached_reply is not None:
            return {
                "message_id": f"lexi_fb_{uuid.uuid4().hex[:12]}",
                "content": cached_reply,
                "native_hint": None,
                "corrections": [],
                "user_id": str(current_user.id),
                "provider": "cache",
                "mode": req_mode,
                "resolved_mode": resolved_mode,
                "detected_intent": detected_intent,
            }

    gemini_key = getattr(settings, "GEMINI_API_KEY", None) or os.getenv("GEMINI_API_KEY")
    groq_key = getattr(settings, "GROQ_API_KEY", None) or os.getenv("GROQ_API_KEY")
    if not gemini_key and not groq_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Trợ lý AI chưa được cấu hình API key.",
        )

    system_prompt = _build_mode_system_prompt(
        resolved_mode, payload.learner_level, payload.native_language
    )
    contents = []
    for turn in payload.history[-_MAX_HISTORY_TURNS:]:
        role = "model" if turn.get("role") == "assistant" else "user"
        text = _sanitize_text(str(turn.get("content") or ""), max_chars=800)
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    body = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": _MAX_OUTPUT_TOKENS},
    }

    last_status = 503
    saw_rate_limit = False

    async with httpx.AsyncClient(timeout=15.0) as client:
        if gemini_key and not _gemini_breaker.is_open():
            gemini_succeeded = False
            for model in _GEMINI_MODELS:
                url = (
                    "https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{model}:generateContent"
                )
                for attempt in range(2):
                    try:
                        resp = await client.post(
                            url,
                            headers={
                                "x-goog-api-key": str(gemini_key),
                                "Content-Type": "application/json",
                            },
                            json=body,
                        )
                        last_status = resp.status_code
                        if resp.status_code == 200:
                            data = resp.json()
                            candidates = data.get("candidates") or []
                            if candidates:
                                parts = candidates[0].get("content", {}).get("parts") or []
                                text_parts = [
                                    p.get("text", "") for p in parts if isinstance(p, dict)
                                ]
                                joined = _scrub_secret_tokens("".join(text_parts))
                                if joined:
                                    _gemini_breaker.record_success()
                                    if cache_key is not None:
                                        _cache_put(cache_key, joined)
                                    return {
                                        "message_id": f"lexi_fb_{uuid.uuid4().hex[:12]}",
                                        "content": joined,
                                        "native_hint": None,
                                        "corrections": [],
                                        "user_id": str(current_user.id),
                                        "provider": "gemini",
                                        "mode": req_mode,
                                        "resolved_mode": resolved_mode,
                                        "detected_intent": detected_intent,
                                    }
                            break
                        if resp.status_code == 429:
                            saw_rate_limit = True
                            _gemini_breaker.record_failure()
                            break
                        if resp.status_code >= 500 and attempt == 0:
                            continue
                        logger.warning(
                            "Gemini model %s returned HTTP %s",
                            model,
                            resp.status_code,
                        )
                        _gemini_breaker.record_failure()
                        break
                    except Exception as exc:
                        last_status = 503
                        logger.warning(
                            "Gemini model %s request error (%s)",
                            model,
                            type(exc).__name__,
                        )
                        if attempt == 0:
                            continue
                        _gemini_breaker.record_failure()
                if gemini_succeeded or _gemini_breaker.is_open():
                    break

        if groq_key:
            groq_reply, groq_status = await _call_groq_fallback(
                client,
                groq_api_key=str(groq_key),
                system_prompt=system_prompt,
                history=payload.history,
                user_message=user_message,
            )
            if groq_reply:
                if cache_key is not None:
                    _cache_put(cache_key, groq_reply)
                return {
                    "message_id": f"lexi_fb_{uuid.uuid4().hex[:12]}",
                    "content": groq_reply,
                    "native_hint": None,
                    "corrections": [],
                    "user_id": str(current_user.id),
                    "provider": "groq",
                    "mode": req_mode,
                    "resolved_mode": resolved_mode,
                    "detected_intent": detected_intent,
                }
            last_status = groq_status

    if saw_rate_limit and not groq_key:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Hệ thống AI đang quá tải. Vui lòng thử lại sau giây lát.",
        )

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=f"Trợ lý AI tạm thời bận (HTTP {last_status}). Vui lòng thử lại sau.",
    )
