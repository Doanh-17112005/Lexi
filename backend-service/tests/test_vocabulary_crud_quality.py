from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.cefr_vocabulary_data import (
    CANONICAL_TOPICS,
    CEFR_VOCABULARY,
    build_cefr_seed_tags,
)
from app.crud.vocabulary import vocabulary_crud
from app.services.vocabulary_catalog_policy import normalize_all_tags


class _ScalarResult:
    def __init__(self, items):
        self._items = items

    def all(self):
        return self._items


class _ExecuteResult:
    def __init__(self, items):
        self._items = items

    def all(self):
        return self._items

    def scalars(self):
        return _ScalarResult(self._items)


class _FakeSession:
    def __init__(self, items):
        self._items = items

    async def execute(self, _query):
        return _ExecuteResult(self._items)


@pytest.mark.asyncio
async def test_topic_filter_supports_aliases_and_rejects_placeholders():
    session = _FakeSession(
        [
            SimpleNamespace(
                word="breakfast",
                definition="The first meal of the day.",
                tags=["daily"],
            ),
            SimpleNamespace(
                word="commute",
                definition="Travel regularly between home and work.",
                tags=["daily_life"],
            ),
            SimpleNamespace(
                word="bad-placeholder",
                definition="#N/A yet",
                tags=["daily"],
            ),
            SimpleNamespace(
                word="clinic",
                definition="A place for medical treatment.",
                tags=["health"],
            ),
        ]
    )

    daily_items = await vocabulary_crud.get_vocabulary_items(
        session,
        tag="daily",
        limit=20,
    )
    health_items = await vocabulary_crud.get_vocabulary_items(
        session,
        tag="health",
        limit=20,
    )

    assert [item.word for item in daily_items] == ["breakfast", "commute"]
    assert [item.word for item in health_items] == ["clinic"]


class _BulkSession:
    def __init__(self, vocab_rows, user_vocabulary):
        self.vocab_rows = vocab_rows
        self.user_vocabulary = user_vocabulary
        self.execute_count = 0
        self.commit_count = 0
        self.statements = []

    async def execute(self, _query):
        self.execute_count += 1
        self.statements.append(_query)
        if self.execute_count == 1:
            return _ExecuteResult(self.vocab_rows)
        if self.execute_count == 3:
            return _ExecuteResult(self.user_vocabulary)
        return _ExecuteResult([])

    async def commit(self):
        self.commit_count += 1


@pytest.mark.asyncio
async def test_bulk_add_uses_one_upsert_fetch_and_commit():
    user_id = uuid4()
    vocabulary_id = uuid4()
    other_vocabulary_id = uuid4()
    draft_id = uuid4()
    missing_id = uuid4()
    user_vocabulary = SimpleNamespace(vocabulary_id=vocabulary_id)
    other_user_vocabulary = SimpleNamespace(vocabulary_id=other_vocabulary_id)
    session = _BulkSession(
        [
            SimpleNamespace(id=vocabulary_id, tags=["daily"]),
            SimpleNamespace(id=other_vocabulary_id, tags=["daily"]),
            SimpleNamespace(
                id=draft_id,
                tags={"publication_status": "DRAFT", "qa_status": "NEEDS_REVIEW"},
            ),
        ],
        [user_vocabulary, other_user_vocabulary],
    )

    result = await vocabulary_crud.bulk_add_to_collection(
        session,
        user_id=user_id,
        vocabulary_ids=[vocabulary_id, missing_id, draft_id, vocabulary_id, other_vocabulary_id],
    )

    insert_params = session.statements[1].compile().params.values()
    assert result == [user_vocabulary, user_vocabulary, other_user_vocabulary]
    assert list(insert_params).count(vocabulary_id) == 1
    assert list(insert_params).count(other_vocabulary_id) == 1
    assert missing_id not in insert_params
    assert draft_id not in insert_params
    assert session.execute_count == 3
    assert session.commit_count == 1


@pytest.mark.asyncio
async def test_bulk_add_skips_when_all_items_draft_or_quarantined():
    user_id = uuid4()
    draft_id = uuid4()
    quarantined_id = uuid4()
    session = _BulkSession(
        [
            SimpleNamespace(id=draft_id, tags={"publication_status": "DRAFT"}),
            SimpleNamespace(
                id=quarantined_id,
                tags={"publication_status": "QUARANTINED", "audit_status": "BLOCKED"},
            ),
        ],
        [],
    )

    result = await vocabulary_crud.bulk_add_to_collection(
        session,
        user_id=user_id,
        vocabulary_ids=[draft_id, quarantined_id],
    )

    assert result == []
    assert session.execute_count == 1
    assert session.commit_count == 0


@pytest.mark.asyncio
async def test_cefr_seed_catalog_supports_all_six_system_topics_in_crud():
    session = _FakeSession(
        [
            SimpleNamespace(
                word=item["word"],
                definition=item["definition"],
                tags=build_cefr_seed_tags(item),
            )
            for item in CEFR_VOCABULARY
        ]
    )

    for topic in CANONICAL_TOPICS:
        assert not await vocabulary_crud.get_vocabulary_items(
            session,
            tag=topic,
            limit=200,
        )
        matched = await vocabulary_crud.get_vocabulary_items(
            session,
            tag=topic,
            limit=200,
            published_only=False,
        )
        assert matched, f"Expected seed items for system topic '{topic}'"
        assert all(topic in normalize_all_tags(row.tags) for row in matched)


@pytest.mark.asyncio
async def test_lightweight_catalog_query_filters_and_hydrates_only_page_ids():
    """Verify the two-step lightweight (id, tags, definition) + IN(...) query works cleanly."""
    id_a, id_b, id_c = uuid4(), uuid4(), uuid4()
    full_b = SimpleNamespace(
        id=id_b,
        word="brisk",
        definition="Quick and energetic.",
        tags={"topic": "daily", "qa_status": "VERIFIED", "publication_status": "PUBLISHED"},
    )
    full_c = SimpleNamespace(
        id=id_c,
        word="candid",
        definition="Truthful and straightforward.",
        tags={"topic": "daily", "qa_status": "VERIFIED", "publication_status": "PUBLISHED"},
    )

    class _TwoStepSession:
        def __init__(self):
            self.calls = 0

        async def execute(self, _query):
            self.calls += 1
            if self.calls == 1:
                return _ExecuteResult(
                    [
                        SimpleNamespace(
                            id=id_a,
                            tags={"topic": "daily", "qa_status": "NEEDS_REVIEW", "publication_status": "DRAFT"},
                            definition="Draft word",
                        ),
                        SimpleNamespace(id=id_b, tags=full_b.tags, definition=full_b.definition),
                        SimpleNamespace(id=id_c, tags=full_c.tags, definition=full_c.definition),
                    ]
                )
            return _ExecuteResult([full_c, full_b])

    sess = _TwoStepSession()
    items = await vocabulary_crud.get_vocabulary_items(sess, tag="daily", limit=1, offset=1)
    assert sess.calls == 2
    assert [i.word for i in items] == ["candid"]
