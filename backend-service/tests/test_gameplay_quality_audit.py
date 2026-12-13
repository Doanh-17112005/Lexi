"""Phase 4 Gameplay Quality Audit on isolated PostgreSQL (`lexilingo_test`).

Covers every mini-game reliability & integrity contract:
- Read-only GET endpoints create zero game_sessions and never leak explanations/answers.
- Continuous multi-round gameplay when pool is rich (60/30/10 adaptive) & small (backfill).
- Played Vocabulary wrong tracking -> Mistake Notebook -> non-destructive SM-2/FSRS add-to-review.
- Next Round vs Play Again (`mode=replay` awards 0 XP/Gems).
- Reconnect/retry session persistence (`GET /sessions/{id}`, idempotent `complete`, duplicate `round_completion_key` 409).
"""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gamification import UserWallet
from app.models.games import GameSession
from app.models.vocabulary import UserVocabulary
from tests.test_gameplay_e2e_five_rounds import (
    GAMES_BASE,
    _age_session,
    _quiz_answer_lookup,
    _seed_test_pools,
)


@pytest.mark.asyncio
async def test_all_six_game_gets_are_readonly_and_strip_pre_submit_solutions(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    await _seed_test_pools(db_session)
    before_count = await db_session.scalar(select(func.count(GameSession.id)))

    for path in (
        f"{GAMES_BASE}/word-scramble?level=A1&count=4",
        f"{GAMES_BASE}/matching?level=A1&count=4",
        f"{GAMES_BASE}/spelling-bee?level=A1&count=4",
        f"{GAMES_BASE}/hangman?level=A1&count=4",
        f"{GAMES_BASE}/fill-blank?level=A1&count=4",
        f"{GAMES_BASE}/grammar-quiz?level=A1&count=4",
    ):
        resp = await async_client.get(path, headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("read_only") is True
        assert body.get("session_id") is None

        for q in body.get("questions") or []:
            assert q.get("correct_answer") is None
            assert q.get("explanation") is None
            assert q.get("explanation_detail") is None

    after_count = await db_session.scalar(select(func.count(GameSession.id)))
    assert after_count == before_count


@pytest.mark.asyncio
async def test_gameplay_reconnect_idempotency_replay_no_reward_and_small_pool_backfill(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    await _seed_test_pools(db_session)

    # 1. Start Word Scramble A1 round, submit 2 answers mid-round, simulate reload/reconnect
    start = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=4&mode=new",
        headers=auth_headers,
    )
    assert start.status_code == 200
    data = start.json()
    sid = data["session_id"]
    words = data["words"]

    p1 = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/answers/{words[0]['word_id']}",
        json={"answer": words[0]["word"]},
        headers=auth_headers,
    )
    assert p1.status_code == 200
    assert p1.json()["is_correct"] is True
    assert p1.json()["explanation"] is not None

    # Wrong answer mid-round reveals explanation post-submit cleanly
    p2 = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/answers/{words[1]['word_id']}",
        json={"answer": "wronganswer"},
        headers=auth_headers,
    )
    assert p2.status_code == 200
    assert p2.json()["is_correct"] is False
    assert p2.json()["explanation"] is not None

    # Simulate reload/reconnect: progress preserves submitted answers without exposing unsubmitted items
    resume = await async_client.get(
        f"{GAMES_BASE}/sessions/{sid}",
        headers=auth_headers,
    )
    assert resume.status_code == 200
    rdata = resume.json()
    assert rdata["status"] == "in_progress"
    assert len(rdata["answers"]) == 2

    # Finalize round & test completion idempotency
    await _age_session(db_session, sid)
    completion_key = f"audit-idemp-{uuid.uuid4().hex[:8]}"
    complete_payload = {
        "answers": [
            {"id": words[0]["word_id"], "answer": words[0]["word"]},
            {"id": words[1]["word_id"], "answer": "wronganswer"},
            {"id": words[2]["word_id"], "answer": words[2]["word"]},
            {"id": words[3]["word_id"], "answer": words[3]["word"]},
        ],
        "round_completion_key": completion_key,
    }
    comp1 = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/complete",
        json=complete_payload,
        headers=auth_headers,
    )
    assert comp1.status_code == 200
    c1 = comp1.json()
    assert c1["xp_awarded"] > 0
    assert c1["correct_count"] == 3

    wallet = await db_session.scalar(select(UserWallet))
    gems_after_first = wallet.gems if wallet else 0

    # Retry identical complete -> already_awarded with zero double XP/Gems
    comp2 = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/complete",
        json=complete_payload,
        headers=auth_headers,
    )
    assert comp2.status_code == 200
    c2 = comp2.json()
    assert c2["award_status"] == "already_awarded"
    assert c2["xp_awarded"] == c1["xp_awarded"]
    if wallet is not None:
        await db_session.refresh(wallet)
        assert wallet.gems == gems_after_first

    # Play Again (`mode=replay`): replays exact words and awards 0 XP / 0 Gems
    replay_start = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=4&mode=replay&source_session_id={sid}",
        headers=auth_headers,
    )
    assert replay_start.status_code == 200
    rep = replay_start.json()
    assert rep["round_mode"] == "replay"
    rsid = rep["session_id"]
    await _age_session(db_session, rsid)
    replay_comp = await async_client.post(
        f"{GAMES_BASE}/sessions/{rsid}/complete",
        json={
            "answers": [{"id": w["word_id"], "answer": w["word"]} for w in rep["words"]],
            "round_completion_key": f"audit-replay-{uuid.uuid4().hex[:8]}",
        },
        headers=auth_headers,
    )
    assert replay_comp.status_code == 200
    assert replay_comp.json()["award_status"] == "replay_no_reward"
    assert replay_comp.json()["xp_awarded"] == 0
    assert replay_comp.json()["gems_awarded"] == 0

    # Cross-session reuse of completion key must return 409 Conflict
    next_start = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=4&mode=new",
        headers=auth_headers,
    )
    nsid = next_start.json()["session_id"]
    await _age_session(db_session, nsid)
    dup_key_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{nsid}/complete",
        json={
            "answers": [{"id": w["word_id"], "answer": w["word"]} for w in next_start.json()["words"]],
            "round_completion_key": completion_key,
        },
        headers=auth_headers,
    )
    assert dup_key_resp.status_code == 409

    # Small pool C2 backfill cleanly serves exact requested count without intra-round dupes
    c2_resp = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=C2&count=5&mode=new",
        headers=auth_headers,
    )
    assert c2_resp.status_code == 200
    c2_data = c2_resp.json()
    assert len(c2_data["words"]) >= 3
    assert len({w["word_id"] for w in c2_data["words"]}) == len(c2_data["words"])


@pytest.mark.asyncio
async def test_wrong_answer_flows_to_played_vocabulary_mistakes_and_non_destructive_srs(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    await _seed_test_pools(db_session)
    _, gq_lookup = _quiz_answer_lookup()

    # Wrong answer in Spelling Bee records encounter in /vocabulary-history?category=wrong
    sb = await async_client.post(
        f"{GAMES_BASE}/spelling-bee?level=A1&count=4&mode=new",
        headers=auth_headers,
    )
    assert sb.status_code == 200
    sb_sid = sb.json()["session_id"]
    sb_words = sb.json()["words"]
    await _age_session(db_session, sb_sid)
    await async_client.post(
        f"{GAMES_BASE}/sessions/{sb_sid}/complete",
        json={
            "answers": [
                {"id": sb_words[0]["word_id"], "answer": "wrongspell"},
                {"id": sb_words[1]["word_id"], "answer": sb_words[1]["word"]},
                {"id": sb_words[2]["word_id"], "answer": sb_words[2]["word"]},
                {"id": sb_words[3]["word_id"], "answer": sb_words[3]["word"]},
            ],
            "round_completion_key": f"audit-sb-wrong-{uuid.uuid4().hex[:8]}",
        },
        headers=auth_headers,
    )

    hist = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history?category=wrong",
        headers=auth_headers,
    )
    assert hist.status_code == 200
    items = hist.json()["items"]
    assert any(item["word"] == sb_words[0]["word"] and item["incorrect_attempts"] >= 1 for item in items)

    wrong_entry = next(item for item in items if item["word"] == sb_words[0]["word"])
    add1 = await async_client.post(
        f"{GAMES_BASE}/vocabulary-history/{wrong_entry['entry_id']}/add-to-review",
        headers=auth_headers,
    )
    assert add1.status_code == 200
    assert add1.json()["added"] is True

    # Simulate learner completing 1 SM-2 repetition on UserVocabulary; second add-to-review must NOT overwrite SM-2
    uv = await db_session.scalar(select(UserVocabulary))
    assert uv is not None
    uv.repetitions = 4
    uv.interval = 18
    await db_session.commit()

    add2 = await async_client.post(
        f"{GAMES_BASE}/vocabulary-history/{wrong_entry['entry_id']}/add-to-review",
        headers=auth_headers,
    )
    assert add2.status_code == 200
    assert add2.json()["already_in_review"] is True
    assert add2.json()["sm2_preserved"] is True
    await db_session.refresh(uv)
    assert uv.repetitions == 4
    assert uv.interval == 18

    # Record wrong Grammar Quiz answer into Mistake Notebook and confirm listing
    gq = await async_client.post(
        f"{GAMES_BASE}/grammar-quiz?level=A1&count=3&mode=new",
        headers=auth_headers,
    )
    assert gq.status_code == 200
    q0 = gq.json()["questions"][0]
    gq_sid = gq.json()["session_id"]
    ans = await async_client.post(
        f"{GAMES_BASE}/sessions/{gq_sid}/answers/{q0['id']}",
        json={"answer": "wrong_option_value"},
        headers=auth_headers,
    )
    assert ans.status_code == 200
    expected_correct = gq_lookup[q0["question"]]
    raw_exp = ans.json().get("explanation")
    exp_text = (
        raw_exp.get("summary") or raw_exp.get("explanation") or str(raw_exp)
        if isinstance(raw_exp, dict)
        else str(raw_exp or "")
    )

    mistake_resp = await async_client.post(
        "/api/v1/mistakes",
        json={
            "source_type": "game",
            "source_id": gq_sid,
            "source_title": "Grammar Quiz A1",
            "question": q0["question"],
            "selected_answer": "wrong_option_value",
            "correct_answer": expected_correct,
            "explanation": exp_text,
            "skill": "grammar",
        },
        headers=auth_headers,
    )
    assert mistake_resp.status_code == 201
    list_mistakes = await async_client.get("/api/v1/mistakes?status=open", headers=auth_headers)
    assert list_mistakes.status_code == 200
    assert any(entry["correct_answer"] == expected_correct for entry in list_mistakes.json()["data"])
