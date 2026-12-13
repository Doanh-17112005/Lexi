"""End-to-end 5-round gameplay & persistence tests on real PostgreSQL (lexilingo_test)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gamification import UserWallet
from app.models.games import GameSession, GameWord, UserVocabularyEncounter
from app.models.progress import Streak
from app.models.user import User
from app.routes.games import FILL_BLANK_BANK, GRAMMAR_QUIZ_BANK

GAMES_BASE = "/api/v1/games"

_FULL_A1_WORDS = [
    ("alpha", "definition of alpha", "nghia alpha", "ahplaa"),
    ("bravo", "definition of bravo", "nghia bravo", "obvar"),
    ("cabin", "a small wooden house", "can nha go nho", "nabic"),
    ("daisy", "a bright spring flower", "hoa cuc trang", "yasid"),
    ("eagle", "a large bird with keen sight", "chim dai bang", "elgae"),
    ("flame", "bright burning fire light", "ngon lua sang", "emalf"),
    ("grape", "sweet small purple fruit", "qua nho ngot", "eparg"),
    ("haven", "a calm peaceful shelter", "noi tru an yen binh", "nevah"),
    ("ivory", "smooth creamy white tone", "mau trang nga", "yrovi"),
    ("joker", "playful card in deck", "la bai vui nhon", "rekoj"),
    ("kiosk", "small street stall selling papers", "quay hang nho", "ksoik"),
    ("lemon", "sour yellow citrus fruit", "qua chanh vang", "nomel"),
    ("mango", "sweet tropical golden fruit", "qua xoai chin", "ognam"),
    ("noble", "honorable and generous in spirit", "cao thuong", "elbon"),
    ("olive", "small green Mediterranean fruit", "qua o liu", "evilo"),
    ("pearl", "smooth white gem inside shell", "ngoc trai sang", "lraep"),
    ("quilt", "warm stitched bed cover", "chan bong am ap", "tliuq"),
    ("robin", "songbird with red chest", "chim co do", "nibor"),
    ("solar", "coming from the sun", "thuoc mat troi", "ralos"),
    ("tiger", "striped wild forest cat", "con ho rung", "regit"),
    ("urban", "belonging to cities and towns", "thuoc do thi", "nabru"),
    ("vivid", "bright clear and lively", "song dong ruc ro", "diviv"),
    ("waltz", "graceful three-beat partner dance", "dieu nhay van", "ztlaw"),
    ("xenon", "clear noble gas in lamps", "khi hiem xenon", "nonex"),
    ("yacht", "sleek boat with tall sails", "du thuyen buom", "thcay"),
    ("zebra", "striped black and white animal", "ngua van chau phi", "arbez"),
]

_SPARSE_C2_WORDS = [
    ("abrogate", "formally cancel an outdated rule", "bai bo quy dinh cu"),
    ("acumen", "sharp practical business judgment", "su nhay ben sac sao"),
    ("candor", "direct open honesty without evasion", "su thang than chan thanh"),
]


async def _seed_test_pools(db_session: AsyncSession) -> dict[str, str]:
    """Seed >= 25 A1 words and <= 4 C2 words directly in lexilingo_test."""
    rows: list[GameWord] = []
    for idx, (word, defn, vi, _) in enumerate(_FULL_A1_WORDS):
        rows.append(
            GameWord(
                id=str(uuid.uuid4()),
                word=word,
                definition=defn,
                vietnamese_translation=vi,
                example_sentence=f"Learners practice {word} in context number {idx + 1}.",
                hint=f"Starts with {word[0].upper()} and has {len(word)} letters.",
                ipa_pronunciation=f"/{word}/",
                synonyms=[f"syn{idx}"],
                cefr_level="A1",
                category="daily",
                xp_value=10,
                letter_count=len(word),
            )
        )
    for idx, (word, defn, vi) in enumerate(_SPARSE_C2_WORDS):
        rows.append(
            GameWord(
                id=str(uuid.uuid4()),
                word=word,
                definition=defn,
                vietnamese_translation=vi,
                example_sentence=f"Scholars review {word} in context {idx + 1}.",
                hint=f"C2 word starting with {word[0].upper()}.",
                ipa_pronunciation=f"/{word}/",
                synonyms=[f"c2syn{idx}"],
                cefr_level="C2",
                category="general",
                xp_value=30,
                letter_count=len(word),
            )
        )
    db_session.add_all(rows)
    await db_session.commit()
    return {r.word: str(r.id) for r in rows}


async def _age_session(
    db_session: AsyncSession,
    session_id: str,
    seconds: int = 12,
) -> None:
    """Backdate started_at slightly so anti-cheat minimum duration (>= 5s) passes in fast tests."""
    await db_session.execute(
        update(GameSession)
        .where(GameSession.id == uuid.UUID(session_id))
        .values(started_at=datetime.now(timezone.utc) - timedelta(seconds=seconds))
    )
    await db_session.commit()


def _quiz_answer_lookup() -> tuple[dict[str, str], dict[str, str]]:
    fb_lookup = {
        item["sentence"]: item["correct_answer"]
        for items in FILL_BLANK_BANK.values()
        for item in items
    }
    gq_lookup = {
        item["question"]: item["correct_answer"]
        for items in GRAMMAR_QUIZ_BANK.values()
        for item in items
    }
    return fb_lookup, gq_lookup


@pytest.mark.asyncio
async def test_all_six_games_five_continuous_rounds_no_duplicates_no_leak(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    """Run 5 continuous POST->answer->complete rounds across all 6 mini-games on lexilingo_test."""
    await _seed_test_pools(db_session)
    fb_lookup, gq_lookup = _quiz_answer_lookup()

    # 1. Word Scramble (5 rounds x 4 words = 20 distinct unseen words across A1 pool of 26)
    seen_ws_across_rounds: list[set[str]] = []
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/word-scramble?level=A1&count=4&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        assert sid and data["read_only"] is False
        words = data["words"]
        assert len(words) == 4
        ids = [w["word_id"] for w in words]
        assert len(set(ids)) == 4
        seen_ws_across_rounds.append(set(ids))
        if rnd > 1:
            assert not seen_ws_across_rounds[-1].intersection(seen_ws_across_rounds[-2])

        answers = [{"id": w["word_id"], "answer": w["word"]} for w in words]
        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={
                "answers": answers,
                "round_completion_key": f"e2e-ws-r{rnd}",
            },
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 4
        assert comp.json()["xp_awarded"] > 0

    # 2. Matching (5 rounds x 4 pairs)
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/matching?level=A1&count=4&variant=definition&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        pairs = data["pairs"]
        assert len(pairs) == 4
        assert len({p["word_id"] for p in pairs}) == 4
        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={
                "answers": [{"id": p["word_id"], "answer": p["match_text"]} for p in pairs],
                "round_completion_key": f"e2e-match-r{rnd}",
            },
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 4

    # 3. Spelling Bee (5 rounds x 4 words)
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/spelling-bee?level=A1&count=4&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        words = data["words"]
        assert len(words) == 4
        assert len({w["word_id"] for w in words}) == 4
        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={
                "answers": [{"id": w["word_id"], "answer": w["word"]} for w in words],
                "round_completion_key": f"e2e-sb-r{rnd}",
            },
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 4

    # 4. Hangman (5 consecutive single-word rounds without immediate repeat)
    last_hangman_id = None
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/hangman?level=A1&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        assert data["word_id"] != last_hangman_id
        last_hangman_id = data["word_id"]
        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={
                "answers": [{"id": data["word_id"], "answer": data["word"]}],
                "round_completion_key": f"e2e-hm-r{rnd}",
            },
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 1

    # 5. Fill-Blank (5 rounds x 4 questions, verify 0 pre-submit leakage + per-item persistence)
    seen_fb_prompts: list[set[str]] = []
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/fill-blank?level=A1&count=4&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        questions = data["questions"]
        assert len(questions) == 4
        prompts = {q["sentence"] for q in questions}
        assert len(prompts) == 4
        for q in questions:
            for leaked_key in ("correct_answer", "answer", "explanation", "explanation_detail", "grammar_tip"):
                assert leaked_key not in q
        seen_fb_prompts.append(prompts)
        if rnd > 1:
            assert not seen_fb_prompts[-1].intersection(seen_fb_prompts[-2])

        answers = []
        for q in questions:
            ans = fb_lookup[q["sentence"]]
            sub = await async_client.post(
                f"{GAMES_BASE}/sessions/{sid}/answers/{q['id']}",
                json={"answer": ans},
                headers=auth_headers,
            )
            assert sub.status_code == 200
            assert sub.json()["is_correct"] is True
            assert sub.json()["explanation"]["vietnamese_translation"]
            answers.append({"id": str(q["id"]), "answer": ans})

        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={"answers": answers, "round_completion_key": f"e2e-fb-r{rnd}"},
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 4

    # 6. Grammar Quiz (5 rounds x 4 questions, verify 0 pre-submit leakage)
    seen_gq_prompts: list[set[str]] = []
    for rnd in range(1, 6):
        resp = await async_client.post(
            f"{GAMES_BASE}/grammar-quiz?level=A1&count=4&mode=new",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        sid = data["session_id"]
        questions = data["questions"]
        assert len(questions) == 4
        prompts = {q["question"] for q in questions}
        assert len(prompts) == 4
        for q in questions:
            for leaked_key in ("correct_answer", "answer", "explanation", "explanation_detail"):
                assert leaked_key not in q
        seen_gq_prompts.append(prompts)
        if rnd > 1:
            assert not seen_gq_prompts[-1].intersection(seen_gq_prompts[-2])

        answers = []
        for q in questions:
            ans = gq_lookup[q["question"]]
            sub = await async_client.post(
                f"{GAMES_BASE}/sessions/{sid}/answers/{q['id']}",
                json={"answer": ans},
                headers=auth_headers,
            )
            assert sub.status_code == 200
            assert sub.json()["is_correct"] is True
            answers.append({"id": str(q["id"]), "answer": ans})

        await _age_session(db_session, sid)
        comp = await async_client.post(
            f"{GAMES_BASE}/sessions/{sid}/complete",
            json={"answers": answers, "round_completion_key": f"e2e-gq-r{rnd}"},
            headers=auth_headers,
        )
        assert comp.status_code == 200
        assert comp.json()["correct_count"] == 4


@pytest.mark.asyncio
async def test_adaptive_60_30_10_mix_and_sparse_pool_backfill(
    async_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Verify adaptive 60/30/10 mix with >=25 words and graceful sparse backfill with <=4 words."""
    word_map = await _seed_test_pools(db_session)
    now = datetime.now(timezone.utc)
    past_due = now - timedelta(hours=2)

    # Mark 5 A1 words as due/review, 4 as mastered, leave remaining >= 17 unseen
    a1_names = [row[0] for row in _FULL_A1_WORDS]
    encounters: list[UserVocabularyEncounter] = []
    for word_text in a1_names[:5]:
        encounters.append(
            UserVocabularyEncounter(
                id=uuid.uuid4(),
                user_id=test_user.id,
                item_id=word_map[word_text],
                game_word_id=word_map[word_text],
                word=word_text,
                cefr_level="A1",
                topic="daily",
                knowledge_state="learning",
                last_result="incorrect",
                total_encounters=2,
                correct_attempts=1,
                incorrect_attempts=1,
                last_game_type="word_scramble",
                first_encountered_at=past_due,
                last_encountered_at=past_due,
                needs_review=True,
            )
        )
    for word_text in a1_names[5:9]:
        encounters.append(
            UserVocabularyEncounter(
                id=uuid.uuid4(),
                user_id=test_user.id,
                item_id=word_map[word_text],
                game_word_id=word_map[word_text],
                word=word_text,
                cefr_level="A1",
                topic="daily",
                knowledge_state="known",
                last_result="correct",
                total_encounters=3,
                correct_attempts=3,
                incorrect_attempts=0,
                last_game_type="word_scramble",
                first_encountered_at=past_due,
                last_encountered_at=past_due,
                needs_review=False,
            )
        )
    db_session.add_all(encounters)
    await db_session.commit()

    full_resp = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=10&mode=new",
        headers=auth_headers,
    )
    assert full_resp.status_code == 200
    full_data = full_resp.json()
    assert len(full_data["words"]) == 10
    mix = full_data["mix_breakdown"]
    assert mix.get("new", 0) >= 5
    assert mix.get("review", 0) >= 1
    assert mix.get("mastered", 0) >= 1

    # Sparse pool (C2 has only 3 seeded words <= 4; requesting count=6 gracefully caps without duplicates)
    sparse_resp = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=C2&count=6&mode=new",
        headers=auth_headers,
    )
    assert sparse_resp.status_code == 200
    sparse_data = sparse_resp.json()
    sparse_ids = [w["word_id"] for w in sparse_data["words"]]
    assert 1 <= len(sparse_ids) <= 4
    assert len(set(sparse_ids)) == len(sparse_ids)


@pytest.mark.asyncio
async def test_vocabulary_history_idempotency_and_replay_zero_reward(
    async_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    """Verify played/wrong history tracking, completion idempotency, and replay zero-reward."""
    await _seed_test_pools(db_session)

    start = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=3&mode=new",
        headers=auth_headers,
    )
    assert start.status_code == 200
    round_data = start.json()
    sid = round_data["session_id"]
    words = round_data["words"]

    # Intentionally get word[0] right and word[1], word[2] wrong
    answers = [
        {"id": words[0]["word_id"], "answer": words[0]["word"]},
        {"id": words[1]["word_id"], "answer": "wrongone"},
        {"id": words[2]["word_id"], "answer": "wrongtwo"},
    ]
    await _age_session(db_session, sid)
    comp1 = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/complete",
        json={"answers": answers, "round_completion_key": "idem-key-e2e-1"},
        headers=auth_headers,
    )
    assert comp1.status_code == 200
    c1 = comp1.json()
    assert c1["award_status"] == "awarded"
    xp_after_first = c1["xp_awarded"]
    assert xp_after_first > 0

    await db_session.refresh(test_user)
    wallet = await db_session.scalar(select(UserWallet).where(UserWallet.user_id == test_user.id))
    streak = await db_session.scalar(select(Streak).where(Streak.user_id == test_user.id))
    xp_snapshot = test_user.total_xp
    gems_snapshot = wallet.gems if wallet else 0
    streak_snapshot = streak.current_streak if streak else 0

    # Duplicate completion on same session -> already_awarded, 0 extra mutation
    comp_dup = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid}/complete",
        json={"answers": answers, "round_completion_key": "idem-key-e2e-1"},
        headers=auth_headers,
    )
    assert comp_dup.status_code == 200
    assert comp_dup.json()["award_status"] == "already_awarded"

    await db_session.refresh(test_user)
    assert test_user.total_xp == xp_snapshot
    if wallet:
        await db_session.refresh(wallet)
        assert wallet.gems == gems_snapshot
    if streak:
        await db_session.refresh(streak)
        assert streak.current_streak == streak_snapshot

    # Vocabulary history reflects played & wrong words accurately
    hist_all = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history?category=all",
        headers=auth_headers,
    )
    assert hist_all.status_code == 200
    all_words = {it["word"] for it in hist_all.json()["items"]}
    assert {words[0]["word"], words[1]["word"], words[2]["word"]}.issubset(all_words)

    hist_wrong = await async_client.get(
        f"{GAMES_BASE}/vocabulary-history?category=wrong",
        headers=auth_headers,
    )
    assert hist_wrong.status_code == 200
    wrong_words = {it["word"] for it in hist_wrong.json()["items"]}
    assert words[1]["word"] in wrong_words and words[2]["word"] in wrong_words
    assert words[0]["word"] not in wrong_words

    # Reusing the same round_completion_key on a brand-new session must reject with 409
    round2 = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=3&mode=new",
        headers=auth_headers,
    )
    assert round2.status_code == 200
    r2_words = round2.json()["words"]
    r2_sid = round2.json()["session_id"]
    await _age_session(db_session, r2_sid)
    reuse_resp = await async_client.post(
        f"{GAMES_BASE}/sessions/{r2_sid}/complete",
        json={
            "answers": [{"id": w["word_id"], "answer": w["word"]} for w in r2_words],
            "round_completion_key": "idem-key-e2e-1",
        },
        headers=auth_headers,
    )
    assert reuse_resp.status_code == 409

    # Replay mode awards strictly 0 XP and 0 Gems
    replay_start = await async_client.post(
        f"{GAMES_BASE}/word-scramble?level=A1&count=3&mode=replay&source_session_id={sid}",
        headers=auth_headers,
    )
    assert replay_start.status_code == 200
    rs = replay_start.json()
    assert rs["round_mode"] == "replay"
    await _age_session(db_session, rs["session_id"])
    replay_comp = await async_client.post(
        f"{GAMES_BASE}/sessions/{rs['session_id']}/complete",
        json={
            "answers": [{"id": w["word_id"], "answer": w["word"]} for w in rs["words"]],
            "round_completion_key": "replay-key-e2e-1",
        },
        headers=auth_headers,
    )
    assert replay_comp.status_code == 200
    rc = replay_comp.json()
    assert rc["award_status"] == "replay_no_reward"
    assert rc["xp_awarded"] == 0
    assert rc["gems_awarded"] == 0

    await db_session.refresh(test_user)
    assert test_user.total_xp == xp_snapshot


@pytest.mark.asyncio
async def test_mid_round_recovery_and_readonly_get_zero_sessions(
    async_client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    """Verify mid-round progress recovery without leaking unanswered items, and GET creates 0 DB rows."""
    await _seed_test_pools(db_session)
    _, gq_lookup = _quiz_answer_lookup()

    start_r1 = await async_client.post(
        f"{GAMES_BASE}/grammar-quiz?level=A1&count=3&mode=new",
        headers=auth_headers,
    )
    assert start_r1.status_code == 200
    r1 = start_r1.json()
    sid1 = r1["session_id"]
    first_q = r1["questions"][0]

    sub = await async_client.post(
        f"{GAMES_BASE}/sessions/{sid1}/answers/{first_q['id']}",
        json={"answer": gq_lookup[first_q["question"]]},
        headers=auth_headers,
    )
    assert sub.status_code == 200

    # Resume check: status stays in_progress, answered q[0] returned, unanswered q[1..2] remain sanitized
    progress = await async_client.get(f"{GAMES_BASE}/sessions/{sid1}", headers=auth_headers)
    assert progress.status_code == 200
    prog_data = progress.json()
    assert prog_data["status"] == "in_progress"
    assert len(prog_data["answers"]) == 1
    for pq in prog_data["content"]["questions"]:
        assert "correct_answer" not in pq
        assert "explanation" not in pq

    # Abandon mid-round cleanly & start round 2 without error
    start_r2 = await async_client.post(
        f"{GAMES_BASE}/grammar-quiz?level=A1&count=3&mode=new",
        headers=auth_headers,
    )
    assert start_r2.status_code == 200
    assert start_r2.json()["session_id"] != sid1

    # Verify read-only GET across all 6 games inserts 0 new GameSession rows
    sessions_before = await db_session.scalar(select(func.count(GameSession.id)))
    for endpoint in (
        "word-scramble?level=A1&count=4",
        "matching?level=A1&count=4",
        "spelling-bee?level=A1&count=4",
        "hangman?level=A1",
        "fill-blank?level=A1&count=4",
        "grammar-quiz?level=A1&count=4",
    ):
        get_resp = await async_client.get(f"{GAMES_BASE}/{endpoint}", headers=auth_headers)
        assert get_resp.status_code == 200
        body = get_resp.json()
        assert body["session_id"] is None
        assert body["read_only"] is True
    sessions_after = await db_session.scalar(select(func.count(GameSession.id)))
    assert sessions_after == sessions_before
