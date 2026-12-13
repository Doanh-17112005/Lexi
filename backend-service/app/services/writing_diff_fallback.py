"""Backend deterministic fallback for AI Writing Diff Review.

Used seamlessly whenever the standalone AI service (:8001) times out, hits
quota exhaustion, or returns an unexpected response so learners always see a
helpful two-layer comparison with Vietnamese explanations.
"""

from __future__ import annotations

import re
from typing import Any, Literal

from app.services.writing_evaluation_service import _COMMON_MISSPELLINGS

WritingDiffCategory = Literal["vietlish", "grammar", "word_choice", "cohesion"]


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


def _build_rules(target_level: str) -> list[dict[str, Any]]:
    c1 = target_level == "C1"
    rules: list[dict[str, Any]] = [
        {
            "pattern": re.compile(r"\b(?:am|is|are|was|were)\s+very\s+like\b|\bvery\s+like\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "thoroughly enjoy" if c1 else "really enjoy",
            "explain": (
                "'very like' là cách dịch sát từ tiếng Việt ('rất thích'); "
                "động từ 'like' không đi trực tiếp với 'very', hãy dùng 'really enjoy' hoặc 'thoroughly enjoy'."
            ),
        },
        {
            "pattern": re.compile(r"\bopen\s+the\s+light(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"turn on the light{m.group(1) or ''}",
            "explain": "'open the light' dịch sát từ 'mở đèn'; với thiết bị điện tiếng Anh dùng 'turn on'.",
        },
        {
            "pattern": re.compile(r"\bclose\s+the\s+light(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"turn off the light{m.group(1) or ''}",
            "explain": "'close the light' dịch sát từ 'tắt đèn'; tiếng Anh dùng 'turn off' cho thiết bị điện.",
        },
        {
            "pattern": re.compile(r"\bknow\s+clearly\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "comprehend fully" if c1 else "understand thoroughly",
            "explain": "'know clearly' mang sắc thái dịch từ 'biết rõ'; tự nhiên hơn là 'understand thoroughly'.",
        },
        {
            "pattern": re.compile(r"\b(?:have\s+)?many\s+knowledge\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: (
                "acquire an extensive wealth of knowledge" if c1 else "gain extensive knowledge"
            )
            if m.group(0).lower().startswith("have")
            else ("a wealth of knowledge" if c1 else "extensive knowledge"),
            "explain": "'knowledge' không đếm được nên không đi với 'many'; hãy dùng 'gain extensive knowledge'.",
        },
        {
            "pattern": re.compile(r"\bplay\s+sport(s)?\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "participate in physical activities" if c1 else "do sports",
            "explain": "Khi nói chung không nêu môn cụ thể, tiếng Anh dùng 'do sports' thay cho 'play sport'.",
        },
        {
            "pattern": re.compile(r"\bgo\s+to\s+travel\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: "travel extensively" if c1 else "travel",
            "explain": "'go to travel' thừa 'go to' do ảnh hưởng tiếng Việt; dùng trực tiếp 'travel'.",
        },
        {
            "pattern": re.compile(r"\bdiscuss\s+about\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(m.group(0), "address" if c1 else "discuss"),
            "explain": "'discuss' đi thẳng với tân ngữ, không kèm giới từ 'about'.",
        },
        {
            "pattern": re.compile(r"\bin\s+my\s+opinion,?\s+I\s+think\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(m.group(0), "from my perspective," if c1 else "in my view,"),
            "explain": "Cụm gốc bị lặp nghĩa nêu quan điểm; chỉ giữ một cụm gọn gàng chuẩn văn viết.",
        },
        {
            "pattern": re.compile(r"\bmore\s+and\s+more\s+people\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: _match_case(
                m.group(0),
                "a growing proportion of the population" if c1 else "an increasing number of people",
            ),
            "explain": "'an increasing number of people' trang trọng và tự nhiên ở mức B2/C1 hơn 'more and more people'.",
        },
        {
            "pattern": re.compile(r"\b(help|make)\s+(us|me|them|people|students)\s+can\b", re.IGNORECASE),
            "category": "vietlish",
            "replace": lambda m: f"{'enable' if m.group(1).lower() == 'help' else 'allow'} {m.group(2)} to",
            "explain": "Cấu trúc 'help/make + O + can' là lối dịch Việt-Anh; chuẩn phải dùng 'enable/allow + O + to V'.",
        },
        {
            "pattern": re.compile(r"\bbecause\b([^.!?]{1,90}?),?\s*\bso\b", re.IGNORECASE),
            "category": "cohesion",
            "replace": lambda m: f"{_match_case(m.group(0), 'since' if c1 else 'because')}{m.group(1)},",
            "explain": "Trong tiếng Anh không dùng đồng thời 'because' và 'so' trong một câu.",
        },
        {
            "pattern": re.compile(r"\b(?:although|though)\b([^.!?]{1,90}?),?\s*\bbut\b", re.IGNORECASE),
            "category": "cohesion",
            "replace": lambda m: f"{_match_case(m.group(0), 'although')}{m.group(1)},",
            "explain": "Không dùng cả 'although' lẫn 'but' trong cùng một câu; hãy bỏ 'but'.",
        },
        {
            "pattern": re.compile(r"\bI\s+goes\b"),
            "category": "grammar",
            "replace": lambda m: "I go",
            "explain": "Chủ ngữ 'I' dùng động từ nguyên mẫu 'go', không thêm '-es'.",
        },
        {
            "pattern": re.compile(r"\b(he|she|it)\s+go\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{m.group(1)} goes",
            "explain": "Chủ ngữ ngôi thứ ba số ít ở thì hiện tại đơn phải chia thành 'goes'.",
        },
        {
            "pattern": re.compile(r"\bpeople\s+is\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{_match_case(m.group(0), 'people')} are",
            "explain": "'people' là danh từ số nhiều nên đi với 'are', không dùng 'is'.",
        },
        {
            "pattern": re.compile(r"\b(did|didn't|did not)\s+went\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"{m.group(1)} go",
            "explain": "Sau trợ động từ 'did/didn't' phải dùng động từ nguyên mẫu 'go'.",
        },
        {
            "pattern": re.compile(r"\b(am|is|are)\s+agree\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: "agrees" if m.group(1).lower() == "is" else "agree",
            "explain": "'agree' là động từ thường, không đi kèm động từ to-be.",
        },
        {
            "pattern": re.compile(r"\bsuggest\s+to\s+([a-z]{2,20})\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: f"suggest {_suggest_gerund(m.group(1))}",
            "explain": "Động từ 'suggest' đi với danh động từ (V-ing), không dùng 'suggest to V'.",
        },
        {
            "pattern": re.compile(r"\b(informations|advices|equipments|homeworks)\b", re.IGNORECASE),
            "category": "grammar",
            "replace": lambda m: m.group(1)[:-1],
            "explain": "Danh từ không đếm được này không thêm '-s' ở dạng số nhiều.",
        },
        {
            "pattern": re.compile(r"\bvery\s+important\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "indispensable" if c1 else "crucial"),
            "explain": "Thay 'very important' bằng 'crucial/indispensable' để nâng cấp vốn từ B2/C1.",
        },
        {
            "pattern": re.compile(r"\bvery\s+big\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "considerable" if c1 else "substantial"),
            "explain": "Thay 'very big' bằng 'substantial/considerable' cho văn phong trang trọng.",
        },
        {
            "pattern": re.compile(r"\bvery\s+good\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "compelling" if c1 else "effective"),
            "explain": "Thay 'very good' bằng tính từ học thuật rõ nghĩa hơn ('effective/compelling').",
        },
        {
            "pattern": re.compile(r"\bvery\s+bad\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(m.group(0), "detrimental" if c1 else "harmful"),
            "explain": "Thay 'very bad' bằng 'harmful/detrimental' để bài viết chuẩn B2/C1 hơn.",
        },
        {
            "pattern": re.compile(r"\ba\s+lot\s+of\b", re.IGNORECASE),
            "category": "word_choice",
            "replace": lambda m: _match_case(
                m.group(0),
                "a broad spectrum of" if c1 else "a wide range of",
            ),
            "explain": "'a wide range of' mang sắc thái viết học thuật tốt hơn 'a lot of'.",
        },
        {
            "pattern": re.compile(r"(?<=[.!?]\s)\b(And|But|So)\s+"),
            "category": "cohesion",
            "replace": lambda m: {
                "and": "Additionally, " if c1 else "Furthermore, ",
                "but": "Nevertheless, " if c1 else "However, ",
                "so": "As a result, " if c1 else "Consequently, ",
            }[m.group(1).lower()],
            "explain": "Dùng từ nối trang trọng (Furthermore/However/Consequently) thay cho And/But/So đầu câu.",
        },
    ]

    for wrong, right in _COMMON_MISSPELLINGS.items():
        rules.append(
            {
                "pattern": re.compile(rf"\b{re.escape(wrong)}\b", re.IGNORECASE),
                "category": "grammar",
                "replace": lambda m, target=right: _match_case(m.group(0), target),
                "explain": f"Sửa lỗi chính tả từ '{wrong}' thành '{right}'.",
            }
        )
    return rules


def build_backend_writing_diff_fallback(
    text: str,
    target_level: str = "B2",
) -> dict[str, Any]:
    """Produce structured diff review locally when ai-service is unreachable."""
    normalized_lines = [
        line.strip()
        for line in (text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    ]
    cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(normalized_lines)).strip()
    if not cleaned:
        cleaned = str(text or "").strip()
    norm_level = target_level if target_level in {"B2", "C1"} else "B2"

    candidates: list[tuple[int, int, str, str, WritingDiffCategory, str]] = []
    for rule in _build_rules(norm_level):
        for match in rule["pattern"].finditer(cleaned):
            start, end = match.span()
            orig = cleaned[start:end]
            repl = rule["replace"](match)
            if not orig or not repl or orig == repl:
                continue
            candidates.append(
                (start, end, orig, repl, rule["category"], rule["explain"])
            )

    candidates.sort(key=lambda item: (item[0], -(item[1] - item[0])))

    selected: list[tuple[int, int, str, str, WritingDiffCategory, str]] = []
    last_end = -1
    for cand in candidates:
        if cand[0] < last_end:
            continue
        selected.append(cand)
        last_end = cand[1]

    parts: list[str] = []
    cursor = 0
    diffs: list[dict[str, str]] = []
    seen: set[str] = set()
    for start, end, orig, repl, category, explain in selected:
        parts.append(cleaned[cursor:start])
        parts.append(repl)
        cursor = end
        key = orig.strip().lower()
        if key not in seen:
            seen.add(key)
            diffs.append(
                {
                    "original_segment": orig.strip(),
                    "upgraded_segment": repl.strip(),
                    "category": category,
                    "explanation_vi": explain,
                }
            )
    parts.append(cleaned[cursor:])
    upgraded_text = "".join(parts).strip() or cleaned

    return {
        "original_text": cleaned,
        "upgraded_text": upgraded_text,
        "target_level": norm_level,
        "diffs": diffs[:20],
        "source": "backend_fallback",
    }
