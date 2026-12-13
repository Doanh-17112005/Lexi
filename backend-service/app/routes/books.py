"""
Book API Routes — English Book Reading for Language Learners

Endpoints search Gutendex (Project Gutenberg) and Open Library for free,
public-domain books. CEFR levels are estimated from description text.
Comprehension quizzes are generated from book metadata and chapter context.
Curated recommendations are served from hardcoded data (no API cost).

Phase 5: Book Reading Feature.
"""

import asyncio
import base64
import hashlib
import logging
import re
import struct
import zlib
from typing import Optional
from urllib.parse import quote

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.redis import RedisClient
from app.core.safe_http import safe_get, validate_public_url
from app.data.curated_book_excerpts import extract_gutenberg_book_id, get_curated_book_text
from app.services.api_cache_service import (
    APICacheService,
    QuotaExhaustedError,
    QuotaNearLimitError,
)
from app.services.quota_manager import Priority

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/books", tags=["Books"])

GUTENDEX_BASE = "https://gutendex.com/books"
OPEN_LIBRARY_BASE = "https://openlibrary.org"

# ── CEFR Level Definitions ───────────────────────────────────────
CEFR_LEVELS = {
    "A1": {"label": "Beginner", "color": "#4CAF50"},
    "A2": {"label": "Elementary", "color": "#8BC34A"},
    "B1": {"label": "Intermediate", "color": "#FFC107"},
    "B2": {"label": "Upper Intermediate", "color": "#FF9800"},
    "C1": {"label": "Advanced", "color": "#FF5722"},
    "C2": {"label": "Proficiency", "color": "#9C27B0"},
}

# ── CEFR by Subject (ordered list — more specific keywords checked first) ──
_CEFR_BY_SUBJECT: list[tuple[str, str]] = [
    # A1 — Beginner
    ("easy reader", "A1"), ("fairy tale", "A1"), ("picture book", "A1"), ("nursery", "A1"),
    # A2 — Elementary
    ("children", "A2"), ("juvenile fiction", "A2"), ("fable", "A2"), ("folk tale", "A2"),
    # B1 — Intermediate
    ("short stories", "B1"), ("adventure", "B1"), ("romance", "B1"),
    ("mystery", "B1"), ("detective", "B1"), ("science fiction", "B1"),
    # B2 — Upper Intermediate
    ("historical fiction", "B2"), ("historical", "B2"), ("literary fiction", "B2"),
    ("classic", "B2"), ("drama", "B2"), ("comedy", "B2"), ("gothic", "B2"),
    # C1 — Advanced
    ("philosophy", "C1"), ("essay", "C1"), ("poetry", "C1"),
    ("satire", "C1"), ("tragedy", "C1"), ("criticism", "C1"),
    # C2 — Proficiency
    ("epic poem", "C2"), ("metaphysics", "C2"), ("existentialism", "C2"),
]

_QUIZ_COMMON_WORDS = {
    "about", "after", "again", "against", "also", "because", "before",
    "between", "chapter", "could", "every", "first", "great", "little",
    "other", "people", "should", "there", "these", "thing", "through",
    "under", "where", "which", "while", "would",
}

_VOCAB_DECOYS = [
    "ordinary",
    "careful",
    "sudden",
    "private",
    "distant",
    "curious",
    "certain",
    "gentle",
]


def _clean_quiz_context(text: Optional[str], max_chars: int = 3000) -> str:
    """Normalize optional chapter text sent by a client reader."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_chars]


def _split_quiz_sentences(text: str) -> list[str]:
    sentences = [
        re.sub(r"\s+", " ", sentence).strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text)
    ]
    return [s for s in sentences if 20 <= len(s) <= 220]


def _display_book_title(book_id: str, book_title: Optional[str]) -> str:
    if book_title and book_title.strip():
        return book_title.strip()[:120]
    return book_id.replace("-", " ").replace("_", " ").title()


def _infer_quiz_theme(text: str) -> str:
    lowered = text.lower()
    theme_map = [
        (("journey", "adventure", "road", "sail", "travel"), "a journey or adventure"),
        (("friend", "loyal", "family", "sister", "brother"), "relationships and loyalty"),
        (("mystery", "secret", "detective", "clue", "strange"), "a mystery or hidden clue"),
        (("fear", "danger", "escape", "fight", "risk"), "danger and difficult choices"),
        (("dream", "wonder", "magic", "curious", "fantasy"), "imagination and discovery"),
        (("love", "marriage", "heart", "feeling"), "personal feelings and social expectations"),
    ]
    for words, label in theme_map:
        if any(word in lowered for word in words):
            return label
    return "the chapter's central conflict"


def _select_learning_word(text: str, fallback: str) -> str:
    candidates = re.findall(r"[A-Za-z][A-Za-z'-]{5,}", text)
    seen: set[str] = set()
    for raw in candidates:
        word = raw.strip("'").lower()
        if word in seen or word in _QUIZ_COMMON_WORDS:
            continue
        seen.add(word)
        if 6 <= len(word) <= 14:
            return word
    return fallback


def _vocab_options(correct: str) -> list[str]:
    options = [correct]
    for decoy in _VOCAB_DECOYS:
        if decoy.lower() != correct.lower():
            options.append(decoy)
        if len(options) == 4:
            break
    return options


def _generate_contextual_book_quiz(
    *,
    book_id: str,
    chapter: int,
    book_title: Optional[str] = None,
    cefr_level: Optional[str] = None,
    chapter_text: Optional[str] = None,
) -> dict:
    """Build objective cloze questions from text the reader actually opened."""
    context = _clean_quiz_context(chapter_text)
    if len(context) < 40:
        raise ValueError("A real chapter excerpt is required to build this quiz")
    sentences = _split_quiz_sentences(context)
    if not sentences:
        sentences = [context[:220]]

    questions = []
    for index in range(3):
        sentence = sentences[index % len(sentences)]
        candidates = [
            word for word in re.findall(r"[A-Za-z][A-Za-z'-]{3,}", sentence)
            if word.lower() not in _QUIZ_COMMON_WORDS
        ]
        if not candidates:
            candidates = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", sentence)
        if not candidates:
            raise ValueError("The chapter excerpt has no usable English words")
        answer = candidates[index % len(candidates)]
        masked_sentence = re.sub(
            rf"\b{re.escape(answer)}\b",
            "_____",
            sentence,
            count=1,
            flags=re.IGNORECASE,
        )
        context_words = {word.lower() for word in re.findall(r"[A-Za-z'-]+", context)}
        decoys = [
            word for word in _VOCAB_DECOYS
            if word.lower() != answer.lower() and word.lower() not in context_words
        ][:3]
        fallback_decoys = ["simple", "modern", "silent", "bright", "narrow"]
        for decoy in fallback_decoys:
            if len(decoys) == 3:
                break
            if decoy.lower() != answer.lower() and decoy.lower() not in context_words:
                decoys.append(decoy)
        options = [answer, *decoys]
        shift = index % len(options)
        options = options[shift:] + options[:shift]
        correct_index = options.index(answer)
        questions.append({
            "id": f"{book_id}_ch{chapter}_text_{index + 1}",
            "question": (
                "Complete the exact sentence from the chapter excerpt: "
                f"“{masked_sentence}”"
            ),
            "options": options,
            "correct_index": correct_index,
            "explanation": (
                f"The source excerpt says: “{sentence}” The missing word is "
                f"'{answer}'. The other choices do not occur in this position "
                "in the text, so they cannot reproduce the original sentence."
            ),
        })

    return {
        "questions": questions,
        "xp_reward": 25,
        "is_stub": False,
        "generator": "lexilingo-excerpt-cloze-v2",
        "source": "chapter_excerpt",
        "skills": ["close_reading", "vocabulary", "text_evidence"],
    }

# ── Curated English-Learning Books by CEFR Level (4 per level) ───
CURATED_BOOKS = [
    # ── A1 — Beginner ────────────────────────────────────────────
    {
        "id": "gutenberg-2591", "source": "gutenberg",
        "title": "Grimms' Fairy Tales", "author": "Brothers Grimm",
        "description": "Classic fairy tales including Cinderella, Snow White, and Hansel and Gretel — perfect for beginner English learners.",
        "cover_url": "https://www.gutenberg.org/cache/epub/2591/pg2591.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/2591/pg2591.txt",
        "language": "en", "cefr_level": "A1", "subject": "Fairy Tales", "topic": "Fantasy",
        "chapter_count": 45, "word_count": 55000,
    },
    {
        "id": "gutenberg-11339", "source": "gutenberg",
        "title": "Aesop's Fables", "author": "Aesop",
        "description": "Short moral fables featuring animals — ideal for beginners learning through simple, repeated story patterns.",
        "cover_url": "https://www.gutenberg.org/cache/epub/11339/pg11339.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/11339/pg11339.txt",
        "language": "en", "cefr_level": "A1", "subject": "Fables", "topic": "Children",
        "chapter_count": 60, "word_count": 18000,
    },
    {
        "id": "gutenberg-16", "source": "gutenberg",
        "title": "Peter Pan", "author": "J. M. Barrie",
        "description": "The classic tale of a boy who never grows up and takes three children on an adventure to Neverland.",
        "cover_url": "https://www.gutenberg.org/cache/epub/16/pg16.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/16/pg16.txt",
        "language": "en", "cefr_level": "A1", "subject": "Fantasy", "topic": "Fantasy",
        "chapter_count": 17, "word_count": 28000,
    },
    {
        "id": "gutenberg-55", "source": "gutenberg",
        "title": "The Wonderful Wizard of Oz", "author": "L. Frank Baum",
        "description": "Dorothy is swept away to the magical land of Oz and follows the yellow brick road to find her way home.",
        "cover_url": "https://www.gutenberg.org/cache/epub/55/pg55.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/55/pg55.txt",
        "language": "en", "cefr_level": "A1", "subject": "Fantasy", "topic": "Fantasy",
        "chapter_count": 24, "word_count": 39000,
    },
    # ── A2 — Elementary ──────────────────────────────────────────
    {
        "id": "gutenberg-11", "source": "gutenberg",
        "title": "Alice's Adventures in Wonderland", "author": "Lewis Carroll",
        "description": "A young girl named Alice falls into a rabbit hole and embarks on a fantastical adventure in a world of nonsense.",
        "cover_url": "https://www.gutenberg.org/cache/epub/11/pg11.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/11/pg11.txt",
        "language": "en", "cefr_level": "A2", "subject": "Fantasy", "topic": "Fantasy",
        "chapter_count": 12, "word_count": 26500,
    },
    {
        "id": "gutenberg-120", "source": "gutenberg",
        "title": "Treasure Island", "author": "Robert Louis Stevenson",
        "description": "Young Jim Hawkins discovers a treasure map and sets sail on a dangerous adventure with pirates.",
        "cover_url": "https://www.gutenberg.org/cache/epub/120/pg120.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/120/pg120.txt",
        "language": "en", "cefr_level": "A2", "subject": "Adventure", "topic": "Adventure",
        "chapter_count": 34, "word_count": 68000,
    },
    {
        "id": "gutenberg-76", "source": "gutenberg",
        "title": "Adventures of Huckleberry Finn", "author": "Mark Twain",
        "description": "Huck Finn escapes his abusive father and rafts down the Mississippi River with the escaped slave Jim.",
        "cover_url": "https://www.gutenberg.org/cache/epub/76/pg76.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/76/pg76.txt",
        "language": "en", "cefr_level": "A2", "subject": "Adventure", "topic": "Adventure",
        "chapter_count": 43, "word_count": 109000,
    },
    {
        "id": "gutenberg-161", "source": "gutenberg",
        "title": "Sense and Sensibility", "author": "Jane Austen",
        "description": "Two sisters navigate love and heartbreak in 19th-century England with clearer prose than Austen's later works.",
        "cover_url": "https://www.gutenberg.org/cache/epub/161/pg161.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/161/pg161.txt",
        "language": "en", "cefr_level": "A2", "subject": "Romance", "topic": "Romance",
        "chapter_count": 50, "word_count": 119000,
    },
    # ── B1 — Intermediate ────────────────────────────────────────
    {
        "id": "gutenberg-74", "source": "gutenberg",
        "title": "The Adventures of Tom Sawyer", "author": "Mark Twain",
        "description": "The story of a young boy growing up along the Mississippi River, exploring caves and getting into mischief.",
        "cover_url": "https://www.gutenberg.org/cache/epub/74/pg74.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/74/pg74.txt",
        "language": "en", "cefr_level": "B1", "subject": "Adventure", "topic": "Adventure",
        "chapter_count": 35, "word_count": 70000,
    },
    {
        "id": "gutenberg-1342", "source": "gutenberg",
        "title": "Pride and Prejudice", "author": "Jane Austen",
        "description": "A classic novel about manners, morality, and marriage in early 19th-century England.",
        "cover_url": "https://www.gutenberg.org/cache/epub/1342/pg1342.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/1342/pg1342.txt",
        "language": "en", "cefr_level": "B1", "subject": "Romance", "topic": "Romance",
        "chapter_count": 61, "word_count": 122000,
    },
    {
        "id": "gutenberg-1661", "source": "gutenberg",
        "title": "The Adventures of Sherlock Holmes", "author": "Arthur Conan Doyle",
        "description": "Twelve gripping detective stories featuring the brilliant Sherlock Holmes and his faithful companion Dr. Watson.",
        "cover_url": "https://www.gutenberg.org/cache/epub/1661/pg1661.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/1661/pg1661.txt",
        "language": "en", "cefr_level": "B1", "subject": "Mystery", "topic": "Mystery",
        "chapter_count": 12, "word_count": 107000,
    },
    {
        "id": "gutenberg-35", "source": "gutenberg",
        "title": "The Time Machine", "author": "H. G. Wells",
        "description": "A Victorian scientist builds a machine that carries him 800,000 years into the future.",
        "cover_url": "https://www.gutenberg.org/cache/epub/35/pg35.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/35/pg35.txt",
        "language": "en", "cefr_level": "B1", "subject": "Science Fiction", "topic": "Science Fiction",
        "chapter_count": 16, "word_count": 33000,
    },
    # ── B2 — Upper Intermediate ──────────────────────────────────
    {
        "id": "gutenberg-5200", "source": "gutenberg",
        "title": "Metamorphosis", "author": "Franz Kafka",
        "description": "Gregor Samsa wakes to find he has transformed into a monstrous insect — a profound exploration of alienation.",
        "cover_url": "https://www.gutenberg.org/cache/epub/5200/pg5200.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/5200/pg5200.txt",
        "language": "en", "cefr_level": "B2", "subject": "Literary Fiction", "topic": "Fiction",
        "chapter_count": 3, "word_count": 22000,
    },
    {
        "id": "gutenberg-98", "source": "gutenberg",
        "title": "A Tale of Two Cities", "author": "Charles Dickens",
        "description": "Set during the French Revolution, this novel follows characters whose lives are intertwined across London and Paris.",
        "cover_url": "https://www.gutenberg.org/cache/epub/98/pg98.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/98/pg98.txt",
        "language": "en", "cefr_level": "B2", "subject": "Historical Fiction", "topic": "History",
        "chapter_count": 45, "word_count": 135000,
    },
    {
        "id": "gutenberg-174", "source": "gutenberg",
        "title": "The Picture of Dorian Gray", "author": "Oscar Wilde",
        "description": "A vain young man wishes his portrait would age instead of him — with devastating moral consequences.",
        "cover_url": "https://www.gutenberg.org/cache/epub/174/pg174.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/174/pg174.txt",
        "language": "en", "cefr_level": "B2", "subject": "Gothic Fiction", "topic": "Fiction",
        "chapter_count": 20, "word_count": 78000,
    },
    {
        "id": "gutenberg-244", "source": "gutenberg",
        "title": "A Study in Scarlet", "author": "Arthur Conan Doyle",
        "description": "The first Sherlock Holmes novel — a murder mystery that introduces the famous detective and Dr. Watson.",
        "cover_url": "https://www.gutenberg.org/cache/epub/244/pg244.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/244/pg244.txt",
        "language": "en", "cefr_level": "B2", "subject": "Mystery", "topic": "Mystery",
        "chapter_count": 14, "word_count": 43000,
    },
    # ── C1 — Advanced ────────────────────────────────────────────
    {
        "id": "gutenberg-1080", "source": "gutenberg",
        "title": "A Modest Proposal", "author": "Jonathan Swift",
        "description": "A satirical essay suggesting the Irish eat their children — a masterclass in irony and persuasive argument.",
        "cover_url": "https://www.gutenberg.org/cache/epub/1080/pg1080.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/1080/pg1080.txt",
        "language": "en", "cefr_level": "C1", "subject": "Essay", "topic": "Philosophy",
        "chapter_count": 1, "word_count": 3700,
    },
    {
        "id": "gutenberg-219", "source": "gutenberg",
        "title": "Heart of Darkness", "author": "Joseph Conrad",
        "description": "A sailor's voyage up the Congo River becomes a descent into colonial horror and moral ambiguity.",
        "cover_url": "https://www.gutenberg.org/cache/epub/219/pg219.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/219/pg219.txt",
        "language": "en", "cefr_level": "C1", "subject": "Literary Fiction", "topic": "Fiction",
        "chapter_count": 3, "word_count": 38000,
    },
    {
        "id": "gutenberg-1399", "source": "gutenberg",
        "title": "Anna Karenina", "author": "Leo Tolstoy",
        "description": "A tragic portrait of Russian aristocracy — one of the greatest novels ever written about love and society.",
        "cover_url": "https://www.gutenberg.org/cache/epub/1399/pg1399.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/1399/pg1399.txt",
        "language": "en", "cefr_level": "C1", "subject": "Literary Fiction", "topic": "Romance",
        "chapter_count": 239, "word_count": 349000,
    },
    {
        "id": "gutenberg-766", "source": "gutenberg",
        "title": "David Copperfield", "author": "Charles Dickens",
        "description": "Dickens' autobiographical masterpiece — the life of David Copperfield from childhood to maturity.",
        "cover_url": "https://www.gutenberg.org/cache/epub/766/pg766.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/766/pg766.txt",
        "language": "en", "cefr_level": "C1", "subject": "Literary Fiction", "topic": "Fiction",
        "chapter_count": 64, "word_count": 358000,
    },
    # ── C2 — Proficiency ─────────────────────────────────────────
    {
        "id": "gutenberg-2701", "source": "gutenberg",
        "title": "Moby Dick", "author": "Herman Melville",
        "description": "Captain Ahab's obsessive quest to hunt the great white whale — a monumental work of American literature.",
        "cover_url": "https://www.gutenberg.org/cache/epub/2701/pg2701.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/2701/pg2701.txt",
        "language": "en", "cefr_level": "C2", "subject": "Literary Fiction", "topic": "Adventure",
        "chapter_count": 135, "word_count": 206000,
    },
    {
        "id": "gutenberg-2554", "source": "gutenberg",
        "title": "Crime and Punishment", "author": "Fyodor Dostoevsky",
        "description": "A student murders a pawnbroker and grapples with guilt, philosophy, and redemption in 19th-century St. Petersburg.",
        "cover_url": "https://www.gutenberg.org/cache/epub/2554/pg2554.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/2554/pg2554.txt",
        "language": "en", "cefr_level": "C2", "subject": "Literary Fiction", "topic": "Fiction",
        "chapter_count": 52, "word_count": 211000,
    },
    {
        "id": "gutenberg-2600", "source": "gutenberg",
        "title": "War and Peace", "author": "Leo Tolstoy",
        "description": "An epic portrayal of Russian society during the Napoleonic Wars — one of the longest and most complex novels ever written.",
        "cover_url": "https://www.gutenberg.org/cache/epub/2600/pg2600.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/2600/pg2600.txt",
        "language": "en", "cefr_level": "C2", "subject": "Historical Fiction", "topic": "History",
        "chapter_count": 365, "word_count": 580000,
    },
    {
        "id": "gutenberg-26", "source": "gutenberg",
        "title": "Paradise Lost", "author": "John Milton",
        "description": "An epic poem retelling the Biblical story of the Fall of Man — the pinnacle of English literary achievement.",
        "cover_url": "https://www.gutenberg.org/cache/epub/26/pg26.cover.medium.jpg",
        "download_url": "https://www.gutenberg.org/cache/epub/26/pg26.txt",
        "language": "en", "cefr_level": "C2", "subject": "Poetry", "topic": "Poetry",
        "chapter_count": 12, "word_count": 80000,
    },
]


# ── Helper Functions ──────────────────────────────────────────────

def _estimate_cefr_from_description(text: str) -> str:
    """Estimate CEFR from sentence and word complexity (Flesch-Kincaid proxy)."""
    if not text:
        return "B1"
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    sentence_count = max(len(sentences), 1)
    words = [w.strip(".,;:!?\"'()[]") for w in text.split()]
    words = [w for w in words if w]
    word_count = len(words)
    if word_count == 0:
        return "B1"
    avg_word_len = sum(len(w) for w in words) / word_count
    avg_sent_len = word_count / sentence_count
    # Syllable proxy: words with 8+ chars ≈ 3+ syllables
    complex_ratio = sum(1 for w in words if len(w) >= 8) / word_count
    # Weighted score calibrated to CEFR ranges
    score = avg_word_len * 4.8 + complex_ratio * 24.0 + avg_sent_len * 0.3
    if score < 9:
        return "A1"
    elif score < 15:
        return "A2"
    elif score < 22:
        return "B1"
    elif score < 31:
        return "B2"
    elif score < 48:
        return "C1"
    return "C2"


def _estimate_cefr_from_subjects(subjects: list) -> Optional[str]:
    """Try to map book subjects to a CEFR level (first specific match wins)."""
    for subject in subjects:
        normalized = subject.lower()
        for keyword, level in _CEFR_BY_SUBJECT:
            if keyword in normalized:
                return level
    return None


# ── Topic / Genre normalization ────────────────────────────────────
_TOPIC_MAP: list[tuple[str, str]] = [
    ("children", "Children"), ("juvenile", "Children"),
    ("fairy", "Fantasy"), ("fantasy", "Fantasy"), ("magic", "Fantasy"),
    ("mystery", "Mystery"), ("detective", "Mystery"), ("crime", "Mystery"),
    ("romance", "Romance"),
    ("adventure", "Adventure"), ("travel", "Adventure"),
    ("science fiction", "Science Fiction"), ("sci-fi", "Science Fiction"),
    ("historical", "History"), ("history", "History"),
    ("biography", "Biography"), ("autobiography", "Biography"), ("memoir", "Biography"),
    ("philosophy", "Philosophy"), ("essay", "Philosophy"),
    ("poetry", "Poetry"), ("poem", "Poetry"), ("verse", "Poetry"),
    ("fiction", "Fiction"), ("novel", "Fiction"),
]


def _normalize_topic(subjects: list[str]) -> str:
    """Map subjects list to a normalized genre label."""
    for subject in subjects:
        s = subject.lower()
        for keyword, topic in _TOPIC_MAP:
            if keyword in s:
                return topic
    return "Fiction"


def _normalize_gutendex_book(book: dict) -> dict:
    """Convert a Gutendex API result to our Book schema."""
    authors = [a.get("name", "") for a in book.get("authors", [])]
    subjects = book.get("subjects", []) + book.get("bookshelves", [])
    description = "; ".join(book.get("bookshelves", [])[:3]) or ""
    formats = book.get("formats", {})

    download_url = (
        formats.get("text/plain; charset=utf-8")
        or formats.get("text/plain")
        or formats.get("text/html; charset=utf-8")
        or formats.get("text/html")
        or ""
    )
    cover_url = formats.get("image/jpeg") or ""

    # Convert Gutenberg ebooks URL to direct cache URL to avoid 302 redirects
    # e.g., https://www.gutenberg.org/ebooks/11.txt.utf-8 → https://www.gutenberg.org/cache/epub/11/pg11.txt
    book_id = book.get("id", "")
    if book_id and download_url and "gutenberg.org" in download_url:
        download_url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"

    cefr = _estimate_cefr_from_subjects(subjects) or _estimate_cefr_from_description(description)
    topic = _normalize_topic(subjects)

    return {
        "id": f"gutenberg-{book.get('id', '')}",
        "source": "gutenberg",
        "title": book.get("title", ""),
        "author": ", ".join(authors) if authors else "Unknown",
        "description": description,
        "cover_url": cover_url,
        "download_url": download_url,
        "language": "en",
        "cefr_level": cefr,
        "cefr_info": CEFR_LEVELS.get(cefr, {}),
        "subject": subjects[0] if subjects else "",
        "topic": topic,
        "download_count": book.get("download_count", 0),
        "chapter_count": 0,
        "word_count": 0,
    }


def _normalize_open_library_book(work: dict) -> dict:
    """Convert an Open Library search result to our Book schema."""
    ol_key = work.get("key", "").replace("/works/", "")
    authors = work.get("author_name", [])
    first_sentence = work.get("first_sentence", [])
    description = first_sentence[0] if isinstance(first_sentence, list) and first_sentence else ""
    subjects = work.get("subject", [])[:5]

    cover_id = work.get("cover_i")
    cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg" if cover_id else ""

    cefr = _estimate_cefr_from_subjects(subjects) or _estimate_cefr_from_description(
        description or work.get("title", "")
    )
    topic = _normalize_topic(subjects)

    return {
        "id": f"ol-{ol_key}",
        "source": "open_library",
        "title": work.get("title", ""),
        "author": ", ".join(authors[:2]) if authors else "Unknown",
        "description": description,
        "cover_url": cover_url,
        "download_url": f"https://openlibrary.org/works/{ol_key}",
        "language": "en",
        "cefr_level": cefr,
        "cefr_info": CEFR_LEVELS.get(cefr, {}),
        "subject": subjects[0] if subjects else "",
        "topic": topic,
        "download_count": work.get("edition_count", 0),
        "chapter_count": work.get("number_of_pages_median", 0),
        "word_count": 0,
    }


async def _fetch_books(q: str, page: int, topic: Optional[str] = None) -> dict:
    """Fetch books from Gutendex and Open Library, merge, deduplicate."""
    books: list[dict] = []
    timeout = httpx.Timeout(4.0, connect=2.5)

    async def _fetch_gutendex(client: httpx.AsyncClient) -> list[dict]:
        items: list[dict] = []
        try:
            gutendex_params: dict = {"mime_type": "text%2F", "page": page, "languages": "en"}
            if q:
                gutendex_params["search"] = q
            if topic:
                gutendex_params["topic"] = topic
            resp = await client.get(GUTENDEX_BASE, params=gutendex_params)
            if resp.status_code == 200:
                for book in resp.json().get("results", []):
                    if "en" in book.get("languages", []):
                        items.append(_normalize_gutendex_book(book))
        except Exception as e:
            logger.warning("Gutendex error: %s", e)
        return items

    async def _fetch_open_library(client: httpx.AsyncClient) -> list[dict]:
        if not (q and q.strip()):
            return []
        items: list[dict] = []
        try:
            resp = await client.get(
                f"{OPEN_LIBRARY_BASE}/search.json",
                params={"q": q, "lang": "eng", "limit": 10, "page": page},
            )
            if resp.status_code == 200:
                for work in resp.json().get("docs", []):
                    items.append(_normalize_open_library_book(work))
        except Exception as e:
            logger.warning("Open Library error: %s", e)
        return items

    async with httpx.AsyncClient(timeout=timeout) as client:
        gutendex_items, ol_items = await asyncio.gather(
            _fetch_gutendex(client),
            _fetch_open_library(client),
        )
        books.extend(gutendex_items)
        books.extend(ol_items)

    # Deduplicate by normalized title
    seen: set = set()
    unique: list[dict] = []
    for book in books:
        key = book["title"].lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(book)

    return {"books": unique}


# ── CORS Proxy for Gutenberg and Book Sources ────────────────────

ALLOWED_PROXY_DOMAINS = {
    "www.gutenberg.org",
    "gutenberg.org",
    "gutenberg.pglaf.org",
    "gutendex.com",
    "openlibrary.org",
    "covers.openlibrary.org",
}


def _mirror_candidates(url: str) -> list[str]:
    """Return ordered URL candidates, falling back to official PGLAF Gutenberg mirror."""
    candidates = [url]
    for prefix in ("https://www.gutenberg.org/", "https://gutenberg.org/"):
        if url.startswith(prefix):
            candidates.append("https://gutenberg.pglaf.org/" + url[len(prefix):])
            break
    return candidates


async def _safe_get_with_mirror(
    client: httpx.AsyncClient,
    url: str,
    *,
    headers: dict[str, str],
) -> httpx.Response:
    """Fetch URL via safe_get with bounded retry on official Gutenberg mirror."""
    last_resp: httpx.Response | None = None
    last_exc: Exception | None = None
    for candidate in _mirror_candidates(url):
        try:
            resp = await safe_get(
                client,
                candidate,
                allowed_hosts=ALLOWED_PROXY_DOMAINS,
                headers=headers,
            )
            if resp.status_code == 200:
                return resp
            last_resp = resp
            if resp.status_code not in {429, 500, 502, 503, 504}:
                return resp
        except httpx.RequestError as exc:
            last_exc = exc
            continue
    if last_resp is not None:
        return last_resp
    assert last_exc is not None
    raise last_exc

def _proxy_book_urls(book: dict, request: Request) -> dict:
    """Rewrite book cover_url and download_url to go through backend proxy to avoid CORS."""
    proxied = book.copy()
    base_url = str(request.base_url).rstrip("/")
    api_prefix = settings.API_V1_PREFIX.strip("/")
    books_prefix = router.prefix.strip("/")
    path_prefix = f"{api_prefix}/{books_prefix}".strip("/")
    
    if book.get("cover_url"):
        cover_url = book["cover_url"]
        if "gutenberg.org" in cover_url:
            proxied["cover_url"] = f"{base_url}/{path_prefix}/proxy/image?url={quote(cover_url)}"
            
    if book.get("download_url"):
        download_url = book["download_url"]
        if "gutenberg.org" in download_url:
            proxied["download_url"] = f"{base_url}/{path_prefix}/proxy/text?url={quote(download_url)}"
            
    return proxied


_CEFR_COVER_COLORS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "A1": ((38, 132, 102), (22, 86, 66)),
    "A2": ((45, 145, 118), (28, 96, 80)),
    "B1": ((212, 138, 28), (156, 94, 16)),
    "B2": ((218, 108, 36), (160, 72, 22)),
    "C1": ((204, 72, 54), (144, 44, 34)),
    "C2": ((118, 66, 176), (76, 38, 122)),
}
_COVER_PNG_CACHE: dict[str, bytes] = {}


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return struct.pack("!I", len(data)) + chunk + struct.pack("!I", zlib.crc32(chunk) & 0xFFFFFFFF)


def _render_fallback_book_cover_png(book_id: Optional[str], book_meta: Optional[dict] = None) -> bytes:
    """Render a valid crisp PNG book cover (no Pillow dependency) when external cover hosts fail."""
    cache_key = book_id or "default"
    if cache_key in _COVER_PNG_CACHE:
        return _COVER_PNG_CACHE[cache_key]

    cefr = str((book_meta or {}).get("cefr_level") or "A1").upper()
    primary, spine = _CEFR_COVER_COLORS.get(cefr, _CEFR_COVER_COLORS["A1"])
    width, height = 160, 240
    raw = bytearray()

    for y in range(height):
        raw.append(0)  # filter type 0
        # Slight vertical shading
        t = y / max(1, height - 1)
        bg_r = int(primary[0] * (1.0 - 0.14 * t))
        bg_g = int(primary[1] * (1.0 - 0.14 * t))
        bg_b = int(primary[2] * (1.0 - 0.14 * t))
        for x in range(width):
            if x < 16:
                r, g, b = spine
            elif x == 16 or x == 17:
                r, g, b = (242, 224, 178)
            elif (14 <= y <= 16 or height - 17 <= y <= height - 15) and 28 <= x <= width - 14:
                r, g, b = (242, 224, 178)
            elif (28 <= x <= 30 or width - 16 <= x <= width - 14) and 14 <= y <= height - 15:
                r, g, b = (242, 224, 178)
            elif 48 <= y <= 122 and 36 <= x <= width - 22:
                # Warm parchment title plaque
                if 51 <= y <= 119 and 39 <= x <= width - 25:
                    if y in (68, 70, 88, 90) and 48 <= x <= width - 34:
                        r, g, b = spine
                    else:
                        r, g, b = (250, 246, 236)
                else:
                    r, g, b = (212, 186, 128)
            elif 154 <= y <= 162 and 52 <= x <= width - 38:
                r, g, b = (242, 224, 178)
            else:
                r, g, b = (bg_r, bg_g, bg_b)
            raw.extend((r, g, b))

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
    _COVER_PNG_CACHE[cache_key] = png_bytes
    return png_bytes


def _find_curated_book_by_id(book_id: Optional[str]) -> Optional[dict]:
    if not book_id:
        return None
    for b in CURATED_BOOKS:
        if b.get("id") == book_id:
            return b
    return None


@router.get("/proxy/image", summary="Proxy book cover images to bypass CORS")
async def proxy_image(url: str = Query(..., description="The image URL to proxy")):
    """
    Proxy book cover images from Gutenberg or Open Library to bypass browser CORS.
    Falls back to a clean generated PNG cover when upstream Gutenberg hosts return 503/timeout.
    """
    validate_public_url(url, allowed_hosts=ALLOWED_PROXY_DOMAINS)
    use_redis = getattr(settings, "APP_ENV", "") != "testing"
    url_hash = hashlib.sha1(url.encode("utf-8")).hexdigest()
    redis_key = f"books:proxy_img:v1:{url_hash}"

    if use_redis:
        try:
            redis = await RedisClient.get_instance()
            if redis is not None:
                cached = await redis.get(redis_key)
                if cached:
                    payload = cached.decode("utf-8") if isinstance(cached, bytes) else cached
                    media_type, b64_data = payload.split("|", 1)
                    return Response(
                        content=base64.b64decode(b64_data),
                        media_type=media_type,
                        headers={"Cache-Control": "public, max-age=86400"},
                    )
        except Exception:
            pass

    book_id = extract_gutenberg_book_id(url)
    book_meta = _find_curated_book_by_id(book_id)

    async def _serve_fallback_cover() -> Response:
        png_bytes = _render_fallback_book_cover_png(book_id, book_meta)
        if use_redis:
            try:
                redis = await RedisClient.get_instance()
                if redis is not None:
                    encoded = f"image/png|{base64.b64encode(png_bytes).decode('ascii')}"
                    await redis.set(redis_key, encoded, ex=1800)
            except Exception:
                pass
        return Response(
            content=png_bytes,
            media_type="image/png",
            headers={
                "Cache-Control": "public, max-age=3600",
                "X-Cover-Source": "generated_fallback",
            },
        )

    async with httpx.AsyncClient(timeout=httpx.Timeout(4.0, connect=2.5)) as client:
        try:
            resp = await asyncio.wait_for(
                _safe_get_with_mirror(
                    client,
                    url,
                    headers={"User-Agent": "LexiLingo/1.0 (English learning app; cover-proxy)"},
                ),
                timeout=5.5,
            )
            if resp.status_code != 200 or not resp.content:
                logger.warning("Book cover upstream HTTP %s for %s; serving fallback PNG", resp.status_code, url)
                return await _serve_fallback_cover()
            media_type = resp.headers.get("content-type", "image/jpeg")
            if use_redis:
                try:
                    redis = await RedisClient.get_instance()
                    if redis is not None:
                        encoded = f"{media_type}|{base64.b64encode(resp.content).decode('ascii')}"
                        await redis.set(redis_key, encoded, ex=86400)
                except Exception:
                    pass
            return Response(
                content=resp.content,
                media_type=media_type,
                headers={"Cache-Control": "public, max-age=86400"},
            )
        except HTTPException:
            raise
        except (httpx.RequestError, asyncio.TimeoutError, TimeoutError) as e:
            logger.warning("HTTP request error proxying image %s: %s; serving fallback PNG", url, e)
            return await _serve_fallback_cover()
        except Exception as e:
            logger.error("Unexpected error proxying image %s: %s", url, e)
            return await _serve_fallback_cover()


@router.get("/proxy/text", summary="Proxy book plain-text content to bypass CORS")
async def proxy_text(url: str = Query(..., description="The text URL to proxy")):
    """
    Proxy book plain-text content from Gutenberg to bypass browser CORS.
    Falls back to bundled public-domain chapters when upstream Gutenberg hosts return 503/timeout.
    """
    validate_public_url(url, allowed_hosts=ALLOWED_PROXY_DOMAINS)
    use_redis = getattr(settings, "APP_ENV", "") != "testing"
    url_hash = hashlib.sha1(url.encode("utf-8")).hexdigest()
    redis_key = f"books:proxy_txt:v1:{url_hash}"

    if use_redis:
        try:
            redis = await RedisClient.get_instance()
            if redis is not None:
                cached = await redis.get(redis_key)
                if cached:
                    text_bytes = cached.encode("utf-8") if isinstance(cached, str) else cached
                    return Response(
                        content=text_bytes,
                        media_type="text/plain; charset=utf-8",
                        headers={"Cache-Control": "public, max-age=86400"},
                    )
        except Exception:
            pass

    book_id = extract_gutenberg_book_id(url)
    book_meta = _find_curated_book_by_id(book_id)

    async def _serve_fallback_text() -> Response:
        fallback_txt = get_curated_book_text(book_id, book_meta)
        txt_bytes = fallback_txt.encode("utf-8")
        if use_redis:
            try:
                redis = await RedisClient.get_instance()
                if redis is not None:
                    await redis.set(redis_key, fallback_txt, ex=1800)
            except Exception:
                pass
        return Response(
            content=txt_bytes,
            media_type="text/plain; charset=utf-8",
            headers={
                "Cache-Control": "public, max-age=3600",
                "X-Book-Source": "bundled_public_domain_fallback",
            },
        )

    async with httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=2.5)) as client:
        try:
            resp = await asyncio.wait_for(
                _safe_get_with_mirror(
                    client,
                    url,
                    headers={"User-Agent": "LexiLingo/1.0 (English learning app; text-proxy)"},
                ),
                timeout=6.5,
            )
            if resp.status_code != 200 or not resp.content:
                logger.warning("Book text upstream HTTP %s for %s; serving bundled text", resp.status_code, url)
                return await _serve_fallback_text()
            content_type = resp.headers.get("content-type", "text/plain; charset=utf-8")
            if use_redis:
                try:
                    redis = await RedisClient.get_instance()
                    if redis is not None and len(resp.content) <= 2_500_000:
                        await redis.set(
                            redis_key,
                            resp.content.decode("utf-8", errors="replace"),
                            ex=86400,
                        )
                except Exception:
                    pass
            return Response(
                content=resp.content,
                media_type=content_type,
                headers={"Cache-Control": "public, max-age=86400"},
            )
        except HTTPException:
            raise
        except (httpx.RequestError, asyncio.TimeoutError, TimeoutError) as e:
            logger.warning("HTTP request error proxying text %s: %s; serving bundled text", url, e)
            return await _serve_fallback_text()
        except Exception as e:
            logger.error("Unexpected error proxying text %s: %s", url, e)
            return await _serve_fallback_text()


# ── Endpoints ────────────────────────────────────────────────────

@router.get("/recommended", summary="Get curated books by CEFR level")
async def get_recommended_books(
    request: Request,
    level: Optional[str] = Query(None, description="CEFR level filter: A1/A2/B1/B2/C1/C2"),
):
    """
    Return a curated list of high-quality public-domain books for English learners.

    Served from hardcoded data — zero API cost, always available offline.
    """
    books = CURATED_BOOKS
    if level and level.upper() in CEFR_LEVELS:
        books = [b for b in CURATED_BOOKS if b["cefr_level"] == level.upper()]

    return {
        "books": [
            _proxy_book_urls({**b, "cefr_info": CEFR_LEVELS.get(b["cefr_level"], {})}, request)
            for b in books
        ],
        "total": len(books),
        "source": "curated",
    }


@router.get("/search", summary="Search books from Gutendex + Open Library")
async def search_books(
    request: Request,
    q: str = Query(..., min_length=2, description="Search query"),
    level: Optional[str] = Query(None, description="CEFR level filter"),
    topic: Optional[str] = Query(None, description="Genre filter (Fiction/Fantasy/Mystery/etc.)"),
    page: int = Query(1, ge=1, description="Page number"),
    db: AsyncSession = Depends(get_db),
):
    """
    Search for English books across Gutendex (Project Gutenberg) and Open Library.

    Results are merged, deduplicated by title, and CEFR-estimated from subjects
    and descriptions. Responses are cached 24h (Redis) + 7d (DB).
    """
    if level and level.upper() not in CEFR_LEVELS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid CEFR level. Valid: {list(CEFR_LEVELS.keys())}",
        )

    cache_key = f"books:search:{q.lower().strip()}:t:{topic or 'all'}:p:{page}"
    cache_service = APICacheService(db)

    def _curated_search_fallback() -> dict:
        q_lower = q.strip().lower()
        fallback = [
            b for b in CURATED_BOOKS
            if (not level or b.get("cefr_level") == level.upper())
            and (
                not q_lower
                or q_lower in b.get("title", "").lower()
                or q_lower in b.get("author", "").lower()
                or q_lower in b.get("description", "").lower()
            )
        ]
        # If query is too specific and nothing matched, return all curated for the level
        if not fallback:
            fallback = [
                b for b in CURATED_BOOKS
                if not level or b.get("cefr_level") == level.upper()
            ]
        return {
            "books": [
                _proxy_book_urls({**b, "cefr_info": CEFR_LEVELS.get(b["cefr_level"], {})}, request)
                for b in fallback
            ],
            "total": len(fallback),
            "page": 1,
            "query": q,
            "source": "curated_fallback",
            "is_stale": False,
        }

    async def _fetch_nonempty_search() -> dict:
        data = await _fetch_books(q=q, page=page, topic=topic)
        if not data.get("books"):
            raise RuntimeError("External book providers returned no search results")
        return data

    try:
        result = await cache_service.get_or_fetch(
            cache_key=cache_key,
            api_name="gutendex",
            fetch_fn=_fetch_nonempty_search,
            priority=Priority.MEDIUM,
            redis_ttl=86400,    # 24 hours
            db_ttl=604800,      # 7 days
        )

        books: list[dict] = result.data.get("books", [])

        # Filter by CEFR level if requested
        if level:
            books = [b for b in books if b.get("cefr_level") == level.upper()]
        # Filter by genre/topic if requested
        if topic:
            books = [b for b in books if b.get("topic", "").lower() == topic.lower()]

        if not books and page == 1:
            return _curated_search_fallback()

        return {
            "books": [_proxy_book_urls(b, request) for b in books],
            "total": len(books),
            "page": page,
            "query": q,
            "source": result.source,
            "is_stale": result.is_stale,
        }

    except QuotaExhaustedError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e),
            headers={"Retry-After": e.reset_time},
        )
    except QuotaNearLimitError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e),
        )
    except Exception as e:
        logger.warning("Book search error (falling back to curated): %s", e)
        return _curated_search_fallback()


# ── Browse defaults per CEFR level ───────────────────────────────
LEVEL_DEFAULT_TOPICS = {
    "A1": "children",
    "A2": "adventure",
    "B1": "fiction",
    "B2": "historical",
    "C1": "philosophy",
    "C2": "classic",
}


@router.get("/browse", summary="Browse books by CEFR level with lazy pagination")
async def browse_books(
    request: Request,
    level: str = Query(..., description="CEFR level: A1/A2/B1/B2/C1/C2"),
    page: int = Query(1, ge=1, description="Page number"),
    topic: Optional[str] = Query(None, description="Genre override"),
    db: AsyncSession = Depends(get_db),
):
    """
    Browse public-domain books by CEFR level with index-based pagination.

    Used by the Flutter app to lazy-load additional books as the user
    scrolls to the end of a level section. Cached 24h (Redis) + 7d (DB).
    """
    level = level.upper()
    if level not in CEFR_LEVELS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid level. Valid: {list(CEFR_LEVELS.keys())}",
        )

    search_topic = topic or LEVEL_DEFAULT_TOPICS.get(level, "fiction")
    cache_key = f"books:browse:v2:{level.lower()}:t:{search_topic.lower()}:p:{page}"
    fb_redis_key = f"books:browse:fb:v2:{level.lower()}:t:{search_topic.lower()}:p:{page}"
    use_redis = getattr(settings, "APP_ENV", "") != "testing"
    cache_service = APICacheService(db)

    def _curated_browse_fallback() -> dict:
        fallback = [
            b for b in CURATED_BOOKS if b.get("cefr_level") == level
        ]
        return {
            "books": [
                _proxy_book_urls({**b, "cefr_info": CEFR_LEVELS.get(b["cefr_level"], {})}, request)
                for b in fallback
            ],
            "level": level,
            "page": 1,
            "topic": search_topic,
            "total": len(fallback),
            "source": "curated_fallback",
        }

    if use_redis and page == 1:
        try:
            import json as _json

            redis = await RedisClient.get_instance()
            if redis is not None:
                fb_cached = await redis.get(fb_redis_key)
                if fb_cached:
                    raw = fb_cached.decode("utf-8") if isinstance(fb_cached, bytes) else fb_cached
                    return _json.loads(raw)
        except Exception:
            pass

    async def _fetch_nonempty_browse() -> dict:
        data = await _fetch_books(q="", page=page, topic=search_topic)
        if not data.get("books"):
            raise RuntimeError("External book providers returned no browse results")
        return data

    try:
        result = await cache_service.get_or_fetch(
            cache_key=cache_key,
            api_name="gutendex",
            fetch_fn=_fetch_nonempty_browse,
            priority=Priority.LOW,
            redis_ttl=86400,
            db_ttl=604800,
        )
        books: list[dict] = result.data.get("books", [])
        if not books and page == 1:
            return _curated_browse_fallback()
        return {
            "books": [_proxy_book_urls(b, request) for b in books],
            "level": level,
            "page": page,
            "topic": search_topic,
            "total": len(books),
            "source": result.source,
        }
    except QuotaExhaustedError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e),
            headers={"Retry-After": e.reset_time},
        )
    except Exception as e:
        logger.warning("Book browse error (falling back to curated): %s", e)
        payload = _curated_browse_fallback()
        if use_redis and page == 1:
            try:
                import json as _json

                redis = await RedisClient.get_instance()
                if redis is not None:
                    await redis.set(fb_redis_key, _json.dumps(payload), ex=300)
            except Exception:
                pass
        return payload


@router.get("/{book_id}/quiz", summary="Get comprehension quiz for a chapter")
async def get_book_quiz(
    book_id: str,
    chapter: int = Query(1, ge=1, description="Chapter number"),
    book_title: Optional[str] = Query(None, max_length=160, description="Optional book title for contextual generation"),
    cefr_level: Optional[str] = Query(None, max_length=2, description="Optional CEFR level hint"),
    chapter_text: Optional[str] = Query(None, max_length=4000, description="Optional chapter excerpt from the reader"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return a comprehension quiz for the given (book, chapter).

    Generates a contextual quiz from chapter excerpt/metadata and keeps the
    response contract stable for a future AI-service generator.

    Results are cached permanently per (book_id, chapter) pair.
    """
    context = _clean_quiz_context(chapter_text)
    if len(context) < 40:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Read the chapter first so the quiz can use a real excerpt.",
        )
    context_parts = [book_title or "", cefr_level or "", context]
    if any(part.strip() for part in context_parts):
        fingerprint = hashlib.sha1("|".join(context_parts).encode("utf-8")).hexdigest()[:12]
        cache_key = f"books:quiz:v2:{book_id}:ch:{chapter}:ctx:{fingerprint}"
    else:
        cache_key = f"books:quiz:v2:{book_id}:ch:{chapter}"
    cache_service = APICacheService(db)

    async def _generate_quiz() -> dict:
        return _generate_contextual_book_quiz(
            book_id=book_id,
            chapter=chapter,
            book_title=book_title,
            cefr_level=cefr_level,
            chapter_text=context,
        )

    try:
        result = await cache_service.get_or_fetch(
            cache_key=cache_key,
            api_name="books_quiz",
            fetch_fn=_generate_quiz,
            priority=Priority.LOW,
            cost=0,
            redis_ttl=86400,    # Stable for a given excerpt fingerprint
            db_ttl=315360000,   # ~10 years (permanent)
        )

        return {
            "book_id": book_id,
            "chapter": chapter,
            **result.data,
        }

    except Exception as e:
        logger.error("Book quiz error for %s ch%d: %s", book_id, chapter, e)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Quiz generation temporarily unavailable.",
        )
