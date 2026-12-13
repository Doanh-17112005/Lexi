"""Expand CEFR Vocabulary (>= 7,000 A1-C2) and Multi-Skill / Mini-Game Staging.

Sources merged with strict provenance separation:
1. Tier 1 (CONFIRMED_SOURCE):
   - `CEFR_VOCABULARY` (CONFIRMED_SOURCE items only; CONFLICT/BLOCKED quarantined)
   - `app/data/cefr_vocab_staging.json` (1,740 Oxford/Cambridge cross-referenced items)
2. Tier 2 (UNREVIEWED / NEEDS_REVIEW / DRAFT — never auto-marked VERIFIED):
   - `ai-service/data/kg/07_vocabulary_anki.json` (6,747 A1-C2 concepts)
   - `scripts/categorized_words_final.json` (6,298 IPA/EN/VI/example entries)
   - `ai-service/data/kg/10_collocations.json` & `11_idioms.json` (fallback academic phrases to surpass 7,000)

Also builds:
- `app/data/cefr_vocab_7k_staging.json` (>= 7,000 deduplicated A1-C2 vocabulary records)
- `app/data/content_bank/game_words_curated_staging.json` (clean single-word CONFIRMED_SOURCE game pool)
- `app/data/content_bank/kg_multiskill_staging.json` (extra sentences/collocations/idioms in NEEDS_REVIEW/DRAFT)
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_ROOT.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.cefr_vocabulary_data import AUDIT_STATUS_CONFIRMED_SOURCE, CEFR_VOCABULARY
from app.services.content_publication_policy import PUBLICATION_DRAFT
from app.services.vocabulary_catalog_policy import CANONICAL_TOPICS, canonical_topic, is_placeholder_definition
from app.services.vocabulary_staging_service import ALLOWED_PARTS_OF_SPEECH, CEFR_LEVELS, _has_mojibake

DEFAULT_VOCAB_STAGING = BACKEND_ROOT / "app" / "data" / "cefr_vocab_staging.json"
DEFAULT_OUTPUT_7K = BACKEND_ROOT / "app" / "data" / "cefr_vocab_7k_staging.json"
DEFAULT_GAME_WORDS_OUT = BACKEND_ROOT / "app" / "data" / "content_bank" / "game_words_curated_staging.json"
DEFAULT_KG_CONTENT_OUT = BACKEND_ROOT / "app" / "data" / "content_bank" / "kg_multiskill_staging.json"

ANKI_KG_PATH = REPO_ROOT / "ai-service" / "data" / "kg" / "07_vocabulary_anki.json"
CATEGORIZED_WORDS_PATH = REPO_ROOT / "scripts" / "categorized_words_final.json"
SENTENCES_KG_PATH = REPO_ROOT / "ai-service" / "data" / "kg" / "08_cefr_sentences.json"
COLLOCATIONS_KG_PATH = REPO_ROOT / "ai-service" / "data" / "kg" / "10_collocations.json"
IDIOMS_KG_PATH = REPO_ROOT / "ai-service" / "data" / "kg" / "11_idioms.json"

_VALID_HEADWORD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9'\- ]{0,78}$")


def _infer_pos(definition: str, word: str) -> str:
    low = (definition or "").strip().lower()
    if " " in word.strip():
        return "phrase"
    if low.startswith(("a verb", "to ", "verb")):
        return "verb"
    if low.startswith(("an adjective", "adjective")):
        return "adjective"
    if low.startswith(("an adverb", "adverb")):
        return "adverb"
    if low.startswith(("a preposition", "preposition")):
        return "preposition"
    if low.startswith(("a pronoun", "pronoun")):
        return "pronoun"
    if low.startswith(("a conjunction", "conjunction")):
        return "conjunction"
    if low.startswith(("an interjection", "interjection")):
        return "interjection"
    return "noun"


def _clean_example(raw_example: Any, word: str) -> str:
    text = str(raw_example or "").strip()
    if not text:
        return f"Learners practice using '{word}' accurately in daily English context."
    # Take the first crisp sentence if a huge concatenated string was stored
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if len(p.strip()) >= 12]
    chosen = parts[0] if parts else text[:180]
    if len(chosen) > 220:
        chosen = chosen[:217].rstrip() + "..."
    return chosen


def _map_topic(raw_tags: Any) -> str:
    if isinstance(raw_tags, str):
        cand = canonical_topic(raw_tags)
        if cand in CANONICAL_TOPICS:
            return cand
    elif isinstance(raw_tags, list):
        for t in raw_tags:
            cand = canonical_topic(str(t))
            if cand in CANONICAL_TOPICS:
                return cand
    return "general"


def build_7k_vocab_staging() -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    seen_words: set[str] = set()

    # Track blocked/conflicted base words so we never accidentally re-introduce them
    quarantined_words = {
        str(row["word"]).strip().casefold()
        for row in CEFR_VOCABULARY
        if row.get("audit_status") != AUDIT_STATUS_CONFIRMED_SOURCE
    }

    # 1. Tier 1A: 1,740 authored Oxford/Cambridge records
    if DEFAULT_VOCAB_STAGING.exists():
        staged_raw = json.loads(DEFAULT_VOCAB_STAGING.read_text(encoding="utf-8"))
        for rec in staged_raw.get("records") or []:
            word = str(rec.get("word") or "").strip()
            key = word.casefold()
            if not word or key in seen_words or key in quarantined_words:
                continue
            seen_words.add(key)
            entry = dict(rec)
            entry["qa_tier"] = "CONFIRMED_SOURCE"
            records.append(entry)

    # 2. Tier 1B: 88 CONFIRMED_SOURCE entries from CEFR_VOCABULARY
    for row in CEFR_VOCABULARY:
        if row.get("audit_status") != AUDIT_STATUS_CONFIRMED_SOURCE:
            continue
        word = str(row["word"]).strip()
        key = word.casefold()
        if not word or key in seen_words:
            continue
        seen_words.add(key)
        pos = str(row["pos"]).strip().lower()
        if pos not in ALLOWED_PARTS_OF_SPEECH:
            pos = "noun"
        topic = canonical_topic(str(row.get("topic") or "general"))
        if topic not in CANONICAL_TOPICS:
            topic = "general"
        records.append(
            {
                "word": word,
                "lemma": word.lower(),
                "inflections": [word.lower()],
                "part_of_speech": pos,
                "cefr_level": str(row["level"]).upper(),
                "ipa": "/-/",
                "definition": str(row["definition"]).strip(),
                "vietnamese_meaning": str(row["meaning"]).strip(),
                "senses": [{"pos": pos, "definition": str(row["definition"]).strip(), "vi": str(row["meaning"]).strip()}],
                "examples_en": [str(row["example"]).strip()],
                "examples_vi": [str(row["meaning"]).strip()],
                "collocations": [],
                "common_mistakes": [],
                "synonyms": [],
                "antonyms": [],
                "memory_tip": "",
                "topic_tags": [topic],
                "source_attribution": {
                    "primary_source": "CEFR_VOCABULARY Oxford Core",
                    "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
                },
                "license_provenance": {
                    "license": "Original LexiLingo authored entry cross-referenced with Oxford 3000/5000",
                    "redistribution_safe": True,
                },
                "qa_status": "NEEDS_REVIEW",
                "publication_status": PUBLICATION_DRAFT,
                "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
                "qa_tier": "CONFIRMED_SOURCE",
                "source_reference": "CEFR_VOCABULARY",
            }
        )

    # 3. Tier 2: Anki 6,747 + Categorized 6,298 (strictly UNREVIEWED / NEEDS_REVIEW / DRAFT)
    cat_by_word: dict[str, dict[str, Any]] = {}
    if CATEGORIZED_WORDS_PATH.exists():
        for r in json.loads(CATEGORIZED_WORDS_PATH.read_text(encoding="utf-8")):
            w = str(r.get("word") or "").strip()
            if w:
                cat_by_word[w.casefold()] = r

    anki_concepts = []
    if ANKI_KG_PATH.exists():
        anki_concepts = json.loads(ANKI_KG_PATH.read_text(encoding="utf-8")).get("concepts") or []

    def _add_tier2(word: str, cefr: str, en_def: str, vi_def: str, ipa: str, example: str, topic: str, src: str) -> bool:
        key = word.casefold()
        if key in seen_words or key in quarantined_words:
            return False
        if not _VALID_HEADWORD_RE.match(word):
            return False
        if cefr not in CEFR_LEVELS:
            return False
        if is_placeholder_definition(en_def) or not vi_def.strip():
            return False
        if _has_mojibake([word, en_def, vi_def, example]):
            return False
        pos = _infer_pos(en_def, word)
        seen_words.add(key)
        records.append(
            {
                "word": word,
                "lemma": word.lower(),
                "inflections": [word.lower()],
                "part_of_speech": pos,
                "cefr_level": cefr,
                "ipa": ipa or "/-/",
                "definition": en_def[:500],
                "vietnamese_meaning": vi_def[:300],
                "senses": [{"pos": pos, "definition": en_def[:500], "vi": vi_def[:300]}],
                "examples_en": [_clean_example(example, word)],
                "examples_vi": [vi_def[:200]],
                "collocations": [],
                "common_mistakes": [],
                "synonyms": [],
                "antonyms": [],
                "memory_tip": "",
                "topic_tags": [topic if topic in CANONICAL_TOPICS else "general"],
                "source_attribution": {
                    "primary_source": src,
                    "audit_status": "UNREVIEWED",
                    "editorial_note": "Merged lexical staging batch awaiting human QA sign-off.",
                },
                "license_provenance": {
                    "license": "Internal compiled educational dataset; pending editorial QA",
                    "redistribution_safe": False,
                },
                "qa_status": "NEEDS_REVIEW",
                "publication_status": PUBLICATION_DRAFT,
                "audit_status": "UNREVIEWED",
                "qa_tier": "UNREVIEWED_STAGING",
                "source_reference": src,
            }
        )
        return True

    for c in anki_concepts:
        word = str(c.get("title") or "").strip()
        cefr = str(c.get("level") or "B1").strip().upper()
        cat_rec = cat_by_word.get(word.casefold())
        kw_parts = [p.strip() for p in str(c.get("keywords") or "").split(",", 1)]
        en_def = ""
        vi_def = ""
        ipa = "/-/"
        example = ""
        topic = "general"
        if cat_rec:
            tr = cat_rec.get("translation") if isinstance(cat_rec.get("translation"), dict) else {}
            en_def = str(tr.get("en") or "").strip()
            vi_def = str(tr.get("vi") or cat_rec.get("definition") or "").strip()
            ipa = str(cat_rec.get("phonetic") or "/-/").strip()
            example = str(cat_rec.get("example") or "").strip()
            topic = _map_topic(cat_rec.get("tags"))
        if not en_def:
            en_def = kw_parts[0] if kw_parts else f"English lexical entry '{word}' ({cefr})."
        if not vi_def:
            vi_def = kw_parts[1] if len(kw_parts) > 1 else en_def
        _add_tier2(word, cefr, en_def, vi_def, ipa, example, topic, "07_vocabulary_anki+categorized")

    # Add any remaining unique words from categorized_words_final.json
    for idx, r in enumerate(cat_by_word.values()):
        word = str(r.get("word") or "").strip()
        if word.casefold() in seen_words:
            continue
        tr = r.get("translation") if isinstance(r.get("translation"), dict) else {}
        en_def = str(tr.get("en") or "").strip()
        vi_def = str(tr.get("vi") or r.get("definition") or "").strip()
        ipa = str(r.get("phonetic") or "/-/").strip()
        example = str(r.get("example") or "").strip()
        topic = _map_topic(r.get("tags"))
        # Estimate CEFR from frequency rank if absent
        rank = int(r.get("index") or (2500 + idx))
        cefr = "A1" if rank <= 500 else "A2" if rank <= 1500 else "B1" if rank <= 3000 else "B2" if rank <= 4500 else "C1" if rank <= 5800 else "C2"
        _add_tier2(word, cefr, en_def or vi_def, vi_def, ipa, example, topic, "categorized_words_final")

    # Add high-level C1/C2 collocation & idiom entries from KG (strictly NEEDS_REVIEW/DRAFT)
    cefr_counts = Counter(r["cefr_level"] for r in records)
    if COLLOCATIONS_KG_PATH.exists():
        colls = json.loads(COLLOCATIONS_KG_PATH.read_text(encoding="utf-8")).get("concepts") or []
        for col in colls:
            phrase = str(col.get("title") or "").strip()
            if not phrase or phrase.casefold() in seen_words:
                continue
            target_level = "C1" if cefr_counts["C1"] < 1500 else "C2" if cefr_counts["C2"] < 2000 else "B2"
            added = _add_tier2(
                phrase,
                target_level,
                f"Natural English collocation ({col.get('keywords') or 'academic/frequent usage'}): '{phrase}'.",
                f"Cụm kết hợp từ tự nhiên ({phrase}) — chờ biên tập nghĩa chi tiết",
                "/-/",
                f"Try to use the natural collocation '{phrase}' in context.",
                "general",
                "10_collocations",
            )
            if added:
                cefr_counts[target_level] += 1

    if IDIOMS_KG_PATH.exists():
        idioms = json.loads(IDIOMS_KG_PATH.read_text(encoding="utf-8")).get("concepts") or []
        for idm in idioms:
            phrase = str(idm.get("title") or "").strip()
            if not phrase or phrase.casefold() in seen_words:
                continue
            kw = str(idm.get("keywords") or "")
            is_hard = "hard_to_guess=true" in kw.lower()
            target_level = "C2" if (is_hard or cefr_counts["C1"] >= 1500) else "C1"
            added = _add_tier2(
                phrase,
                target_level,
                f"English idiomatic expression ({'figurative' if is_hard else 'common idiom'}): '{phrase}'.",
                f"Thành ngữ tiếng Anh ({phrase}) — chờ biên tập nghĩa tiếng Việt",
                "/-/",
                f"Learners explore the idiomatic meaning of '{phrase}' in authentic dialogue.",
                "daily",
                "11_idioms",
            )
            if added:
                cefr_counts[target_level] += 1

    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "total_records": len(records),
        "by_cefr": dict(sorted(Counter(r["cefr_level"] for r in records).items())),
        "by_qa_tier": dict(Counter(r.get("qa_tier") for r in records)),
        "by_qa_status": dict(Counter(r.get("qa_status") for r in records)),
    }
    DEFAULT_OUTPUT_7K.parent.mkdir(parents=True, exist_ok=True)
    DEFAULT_OUTPUT_7K.write_text(
        json.dumps({"metadata": summary, "records": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Build curated mini-game word bank ONLY from clean single-word CONFIRMED_SOURCE entries
    game_words: list[dict[str, Any]] = []
    seen_gw: set[str] = set()
    for rec in records:
        if rec.get("audit_status") != AUDIT_STATUS_CONFIRMED_SOURCE:
            continue
        w = rec["word"].strip()
        if " " in w or not w.isalpha() or len(w) < 3 or len(w) > 16:
            continue
        if w.casefold() in seen_gw:
            continue
        seen_gw.add(w.casefold())
        topic = (rec.get("topic_tags") or ["general"])[0]
        cefr = rec["cefr_level"]
        xp_val = {"A1": 10, "A2": 12, "B1": 15, "B2": 18, "C1": 22, "C2": 25}.get(cefr, 15)
        game_words.append(
            {
                "word": w,
                "definition": rec["definition"],
                "hint": f"{rec['part_of_speech']} ({topic}) - {rec['vietnamese_meaning'][:60]}",
                "example_sentence": (rec.get("examples_en") or [""])[0],
                "ipa_pronunciation": rec.get("ipa") or "/-/",
                "cefr_level": cefr,
                "category": topic,
                "synonyms": rec.get("synonyms") or [],
                "vietnamese_translation": rec["vietnamese_meaning"][:255],
                "letter_count": len(w),
                "xp_value": xp_val,
            }
        )
    DEFAULT_GAME_WORDS_OUT.write_text(
        json.dumps({"total": len(game_words), "records": game_words}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Build extra KG Content Bank DRAFT/NEEDS_REVIEW items (sentences + collocations/idioms)
    kg_cb_items: list[dict[str, Any]] = []
    if SENTENCES_KG_PATH.exists():
        sents = json.loads(SENTENCES_KG_PATH.read_text(encoding="utf-8")).get("concepts") or []
        for idx, s in enumerate(sents[:1000]):
            title = str(s.get("title") or "").strip()
            lvl = str(s.get("level") or "B1").strip().upper()
            if lvl not in CEFR_LEVELS or len(title) < 15:
                continue
            kg_cb_items.append(
                {
                    "slug": f"kg-sentence-{lvl.lower()}-{idx+1:04d}",
                    "content_type": "sentence",
                    "skill": "grammar",
                    "sub_mode": "sentence_pattern",
                    "cefr_level": lvl,
                    "topic": "general",
                    "difficulty": {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 5}[lvl],
                    "title": title[:200],
                    "prompt_en": title,
                    "prompt_vi": f"Mẫu câu chuẩn trình độ {lvl} cần biên tập nghĩa tiếng Việt.",
                    "payload": {"sentence_en": title, "source": "08_cefr_sentences"},
                    "source_attribution": {"primary_source": "08_cefr_sentences", "audit_status": "UNREVIEWED"},
                    "license_provenance": {"license": "CEFR sentence corpus; pending QA", "redistribution_safe": False},
                    "qa_status": "NEEDS_REVIEW",
                    "publication_status": PUBLICATION_DRAFT,
                }
            )
    if IDIOMS_KG_PATH.exists():
        idioms = json.loads(IDIOMS_KG_PATH.read_text(encoding="utf-8")).get("concepts") or []
        for idx, idm in enumerate(idioms[:300]):
            phrase = str(idm.get("title") or "").strip()
            if len(phrase) < 4:
                continue
            kg_cb_items.append(
                {
                    "slug": f"kg-idiom-c1-{idx+1:04d}",
                    "content_type": "dialogue",
                    "skill": "speaking",
                    "sub_mode": "idiomatic_expression",
                    "cefr_level": "C1",
                    "topic": "daily",
                    "difficulty": 4,
                    "title": f"Idiom in dialogue: {phrase}"[:200],
                    "prompt_en": f"Practice using the idiom '{phrase}' in conversational English.",
                    "prompt_vi": f"Thành ngữ '{phrase}' đang chờ biên tập giải thích tiếng Việt.",
                    "payload": {"idiom": phrase, "source": "11_idioms"},
                    "source_attribution": {"primary_source": "11_idioms", "audit_status": "UNREVIEWED"},
                    "license_provenance": {"license": "MAGPIE idiom list; pending QA", "redistribution_safe": False},
                    "qa_status": "NEEDS_REVIEW",
                    "publication_status": PUBLICATION_DRAFT,
                }
            )
    DEFAULT_KG_CONTENT_OUT.write_text(
        json.dumps({"total": len(kg_cb_items), "records": kg_cb_items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return {
        "vocab_7k": summary,
        "game_words_curated": len(game_words),
        "kg_content_bank_draft": len(kg_cb_items),
    }


if __name__ == "__main__":
    print(json.dumps(build_7k_vocab_staging(), ensure_ascii=False, indent=2))
