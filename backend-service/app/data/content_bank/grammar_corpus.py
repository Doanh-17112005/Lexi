"""Aggregated Curated CEFR Grammar Exercise Bank (>= 1,000 items across A1-C2)."""

from __future__ import annotations

from typing import Any

from app.data.content_bank.grammar_corpus_a1_p1 import build_grammar_a1_p1_items
from app.data.content_bank.grammar_corpus_a1_p2 import build_grammar_a1_p2_items
from app.data.content_bank.grammar_corpus_a2_p1 import build_grammar_a2_p1_items
from app.data.content_bank.grammar_corpus_a2_p2 import build_grammar_a2_p2_items
from app.data.content_bank.grammar_corpus_b1_p1 import build_grammar_b1_p1_items
from app.data.content_bank.grammar_corpus_b1_p2 import build_grammar_b1_p2_items
from app.data.content_bank.grammar_corpus_b2 import build_grammar_b2_items
from app.data.content_bank.grammar_corpus_c1_c2 import build_grammar_c1_c2_items


def build_grammar_items() -> list[dict[str, Any]]:
    """Return 1,020 curated CEFR grammar items covering A1-C2 and all 4 exercise formats."""
    return [
        *build_grammar_a1_p1_items(),
        *build_grammar_a1_p2_items(),
        *build_grammar_a2_p1_items(),
        *build_grammar_a2_p2_items(),
        *build_grammar_b1_p1_items(),
        *build_grammar_b1_p2_items(),
        *build_grammar_b2_items(),
        *build_grammar_c1_c2_items(),
    ]
