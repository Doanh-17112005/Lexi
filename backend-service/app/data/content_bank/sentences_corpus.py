"""Aggregated Curated CEFR Communicative Sentence Bank (>= 2,000 items across A1-C2)."""

from __future__ import annotations

from typing import Any

from app.data.content_bank.sentences_corpus_a1_p1 import build_sentence_a1_p1_items
from app.data.content_bank.sentences_corpus_a1_p2 import build_sentence_a1_p2_items
from app.data.content_bank.sentences_corpus_a2_p1 import build_sentence_a2_p1_items
from app.data.content_bank.sentences_corpus_a2_p2 import build_sentence_a2_p2_items
from app.data.content_bank.sentences_corpus_b1 import build_sentence_b1_items
from app.data.content_bank.sentences_corpus_b2 import build_sentence_b2_items
from app.data.content_bank.sentences_corpus_c1_c2 import build_sentence_c1_c2_items


def build_sentence_items() -> list[dict[str, Any]]:
    """Return 2,040 curated communicative bilingual sentences covering A1-C2."""
    return [
        *build_sentence_a1_p1_items(),
        *build_sentence_a1_p2_items(),
        *build_sentence_a2_p1_items(),
        *build_sentence_a2_p2_items(),
        *build_sentence_b1_items(),
        *build_sentence_b2_items(),
        *build_sentence_c1_c2_items(),
    ]
