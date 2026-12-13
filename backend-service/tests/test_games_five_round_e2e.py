"""Isolated 5-round E2E backend verification across ALL 6 LexiLingo mini-games.

Runs strictly against an isolated in-memory SQLite (`sqlite+aiosqlite:///:memory:`)
database + standalone FastAPI router instance — NEVER touches PostgreSQL.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import AsyncGenerator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

# Ensure all ORM tables are registered on Base.metadata before create_all
import app.models  # noqa: F401
from app.models import content_bank as _cb_models  # noqa: F401
from app.core.database import Base, get_db
from app.core.dependencies import get_current_user
from app.models.content_bank import ContentBankItem
from app.models.gamification import UserWallet
from app.models.games import GameSession, GameWord, XPTransaction
from app.models.user import User
from app.routes import games as games_route
from app.routes.games import router as games_router

GAMES_PREFIX = "/api/v1/games"
ALL_SIX_GAMES = (
    "word_scramble",
    "matching",
    "spelling_bee",
    "hangman",
    "fill_blank",
    "grammar_quiz",
)


def _make_isolated_app(
    session_factory: async_sessionmaker[AsyncSession],
    test_user_id: uuid.UUID,
) -> FastAPI:
    app = FastAPI()
    app.include_router(games_router, prefix="/api/v1")

    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    async def _override_get_current_user() -> User:
        async with session_factory() as session:
            res = await session.execute(select(User).where(User.id == test_user_id))
            user = res.scalar_one()
            return user

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_current_user] = _override_get_current_user
    return app


async def _seed_user_and_rich_vocab(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    include_content_bank: bool = True,
) -> uuid.UUID:
    user_id = uuid.uuid4()
    async with session_factory() as db:
        user = User(
            id=user_id,
            email=f"e2e_{user_id.hex[:8]}@lexilingo.local",
            username=f"e2e_{user_id.hex[:8]}",
            hashed_password="not-used-in-override",
            display_name="E2E Learner",
            is_active=True,
            is_verified=True,
            native_language="vi",
            target_language="en",
            level="B1",
        )
        db.add(user)
        db.add(UserWallet(user_id=user_id, gems=25))

        # Seed rich A1 daily/travel words (30 distinct words so 5 rounds of 5 never exhaust!)
        sample_words = [
            ("airport", "A place where planes take off and land", "sân bay", "travel", "We arrived at the airport early.", ["terminal"]),
            ("luggage", "Bags and suitcases packed for a trip", "hành lý", "travel", "Please keep your luggage close to you.", ["baggage"]),
            ("passport", "Official travel document with photo", "hộ chiếu", "travel", "Show your passport at the counter.", ["travel document"]),
            ("ticket", "Paper or digital pass for travel", "vé tàu xe", "travel", "She bought a train ticket online.", ["pass"]),
            ("hotel", "Building providing rooms for travelers", "khách sạn", "travel", "Our hotel sits near the river.", ["inn"]),
            ("journey", "An act of traveling from one place to another", "hành trình", "travel", "The coastal train journey took two hours.", ["trip"]),
            ("station", "Regular stopping place for trains or buses", "nhà ga", "travel", "Meet me outside the main station.", ["depot"]),
            ("compass", "Instrument showing magnetic north direction", "la bàn", "travel", "Hikers packed a map and compass.", ["navigator"]),
            ("breakfast", "First meal eaten in the morning", "bữa sáng", "daily", "He cooks warm breakfast at seven.", ["morning meal"]),
            ("kitchen", "Room where food is prepared and cooked", "nhà bếp", "daily", "Fresh herbs grow beside the kitchen.", ["galley"]),
            ("notebook", "Bound paper pad for writing study notes", "sổ tay", "daily", "Write new verbs in your notebook.", ["journal"]),
            ("umbrella", "Folding canopy held to keep rain off", "cái ô", "daily", "Take an umbrella because clouds are dark.", ["parasol"]),
            ("calendar", "Chart showing days, weeks, and months", "lịch", "daily", "Mark the exam date on your calendar.", ["schedule"]),
            ("routine", "Usual sequence of actions done regularly", "thói quen hằng ngày", "daily", "A steady study routine builds confidence.", ["habit"]),
            ("blanket", "Soft warm cover used on a bed", "cái chăn", "daily", "Put an extra blanket on the bed tonight.", ["quilt"]),
            ("pillow", "Soft cushion supporting your head in sleep", "cái gối", "daily", "This feather pillow feels very comfortable.", ["cushion"]),
            ("window", "Glass opening in a wall for light and air", "cửa sổ", "daily", "Open the window to let fresh air inside.", ["casement"]),
            ("library", "Building containing books for reading or loan", "thư viện", "daily", "Students study quietly in the library.", ["archive"]),
            ("evening", "Period between late afternoon and night", "buổi tối", "daily", "We practice speaking every evening.", ["dusk"]),
            ("morning", "Early part of the day before noon", "buổi sáng", "daily", "She reviews flashcards each morning.", ["dawn"]),
            ("coffee", "Hot dark drink made from roasted beans", "cà phê", "daily", "I drink black coffee without sugar.", ["espresso"]),
            ("garden", "Piece of ground for growing flowers or food", "khu vườn", "daily", "Yellow roses bloom across the garden.", ["yard"]),
            ("mirror", "Reflective glass showing your image", "cái gương", "daily", "Hang the round mirror above the sink.", ["looking glass"]),
            ("wallet", "Small folding case holding cash and cards", "cái ví", "daily", "He slipped the receipt inside his wallet.", ["billfold"]),
            ("backpack", "Bag carried on the back with shoulder straps", "ba lô", "daily", "Her blue backpack holds three textbooks.", ["rucksack"]),
            ("bicycle", "Two-wheeled vehicle powered by pedals", "xe đạp", "daily", "Riding a bicycle saves morning commute time.", ["cycle"]),
            ("restaurant", "Place where meals are cooked and served", "nhà hàng", "daily", "That corner restaurant serves spicy noodles.", ["bistro"]),
            ("photograph", "Picture captured using a camera lens", "bức ảnh", "daily", "Frame that mountain photograph for your desk.", ["snapshot"]),
            ("appointment", "Arranged meeting at a specific time", "cuộc hẹn", "daily", "Confirm your dentist appointment tomorrow morning.", ["booking"]),
            ("neighborhood", "District or community where people live", "khu phố", "daily", "Our quiet neighborhood has a sunny park.", ["quarter"]),
        ]
        for word, defn, vi, topic, ex, syns in sample_words:
            db.add(
                GameWord(
                    word=word,
                    definition=defn,
                    hint=f"Starts with {word[0].upper()} ({len(word)} letters)",
                    example_sentence=ex,
                    ipa_pronunciation=f"/{word}/",
                    cefr_level="A1",
                    category=topic,
                    synonyms=syns,
                    vietnamese_translation=vi,
                    letter_count=len(word),
                    xp_value=10,
                )
            )

        if include_content_bank:
            # Verified + Published ContentBankItem records MUST be integrated
            db.add(
                ContentBankItem(
                    slug="cb-voc-a1-boarding",
                    content_type="vocabulary",
                    skill="vocabulary",
                    sub_mode="flashcard",
                    cefr_level="A1",
                    topic="travel",
                    difficulty=1,
                    title="boarding",
                    prompt_en="The process of getting onto an airplane or train",
                    prompt_vi="việc lên máy bay hoặc tàu",
                    ipa="/ˈbɔːrdɪŋ/",
                    payload={
                        "word": "boarding",
                        "part_of_speech": "noun",
                        "definition": "The process of getting onto an airplane or train",
                        "vietnamese_meaning": "lên máy bay / tàu",
                        "difficulty_tier": "easy",
                        "synonyms": ["embarkation"],
                        "examples": [
                            {"en": "Boarding starts at gate four.", "vi": "Cổng số 4 bắt đầu cho khách lên tàu bay."}
                        ],
                    },
                    qa_status="VERIFIED",
                    publication_status="PUBLISHED",
                    near_dup_hash="hash-boarding-1",
                )
            )
            db.add(
                ContentBankItem(
                    slug="cb-gram-b1-published",
                    content_type="grammar",
                    skill="grammar",
                    sub_mode="mcq",
                    cefr_level="B1",
                    topic="technology",
                    difficulty=3,
                    title="Verified Published Tech Grammar",
                    prompt_en="By the time the patch finishes, engineers ___ every regression test.",
                    prompt_vi="Khi bản vá chạy xong, các kỹ sư sẽ đã chạy mọi bài kiểm thử hồi quy.",
                    ipa="/rʌn/",
                    payload={
                        "options": ["will have run", "run", "ran", "running"],
                        "correct_answer": "will have run",
                        "grammar_tip": "Future Perfect with 'By the time + Present Simple'.",
                        "difficulty_tier": "medium",
                    },
                    qa_status="VERIFIED",
                    publication_status="PUBLISHED",
                    near_dup_hash="hash-gram-pub-1",
                )
            )
            db.add(
                ContentBankItem(
                    slug="cb-fill-a1-published",
                    content_type="game_question",
                    skill="game",
                    sub_mode="fill_blank",
                    cefr_level="A1",
                    topic="travel",
                    difficulty=1,
                    title="Verified Published Fill Blank",
                    prompt_en="Tourists usually ___ their suitcases before heading to the airport.",
                    prompt_vi="Du khách thường đóng gói vali trước khi ra sân bay.",
                    payload={
                        "options": ["pack", "packs", "packing", "packed"],
                        "correct_answer": "pack",
                        "grammar_tip": "Present Simple plural subject 'Tourists' takes base verb.",
                        "difficulty_tier": "easy",
                    },
                    qa_status="VERIFIED",
                    publication_status="PUBLISHED",
                    near_dup_hash="hash-fill-pub-1",
                )
            )
            # DRAFT / NEEDS_REVIEW items MUST NEVER be served!
            db.add(
                ContentBankItem(
                    slug="cb-voc-a1-draft-leak",
                    content_type="vocabulary",
                    skill="vocabulary",
                    sub_mode="flashcard",
                    cefr_level="A1",
                    topic="travel",
                    difficulty=1,
                    title="secretunverifiedword",
                    prompt_en="Should never leak to learner games",
                    prompt_vi="không được phép lộ",
                    payload={
                        "word": "secretunverifiedword",
                        "definition": "Should never leak to learner games",
                        "vietnamese_meaning": "không được phép lộ",
                    },
                    qa_status="NEEDS_REVIEW",
                    publication_status="DRAFT",
                    near_dup_hash="hash-draft-vocab-1",
                )
            )
            db.add(
                ContentBankItem(
                    slug="cb-gram-b1-draft-leak",
                    content_type="grammar",
                    skill="grammar",
                    sub_mode="mcq",
                    cefr_level="B1",
                    topic="technology",
                    difficulty=3,
                    title="Draft Hidden Grammar",
                    prompt_en="DRAFT_LEAK_TOKEN ___ never appear in gameplay.",
                    prompt_vi="Không được lộ bản nháp.",
                    payload={
                        "options": ["must", "can", "may", "did"],
                        "correct_answer": "must",
                        "difficulty_tier": "medium",
                    },
                    qa_status="NEEDS_REVIEW",
                    publication_status="DRAFT",
                    near_dup_hash="hash-draft-gram-1",
                )
            )
        await db.commit()
    return user_id


async def _backdate_session_started_at(
    session_factory: async_sessionmaker[AsyncSession],
    session_id_str: str,
    seconds_ago: int = 15,
) -> None:
    sid = uuid.UUID(session_id_str)
    async with session_factory() as db:
        await db.execute(
            update(GameSession)
            .where(GameSession.id == sid)
            .values(started_at=datetime.now(timezone.utc) - timedelta(seconds=seconds_ago))
        )
        await db.commit()


async def _load_expected_items(
    session_factory: async_sessionmaker[AsyncSession],
    session_id_str: str,
) -> list[dict]:
    sid = uuid.UUID(session_id_str)
    async with session_factory() as db:
        res = await db.execute(select(GameSession).where(GameSession.id == sid))
        sess = res.scalar_one()
        return list((sess.session_data or {}).get("expected_items") or [])


def _assert_no_pre_submit_leak(payload: dict) -> None:
    for forbidden in ("correct_answer", "answer", "explanation", "explanation_detail", "grammar_tip"):
        assert forbidden not in payload, f"Top-level leaked key '{forbidden}' found"
    for list_key in ("questions", "words", "pairs"):
        entries = payload.get(list_key)
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict):
                    for forbidden in ("correct_answer", "answer", "explanation", "explanation_detail", "grammar_tip"):
                        assert forbidden not in entry, f"Pre-submit item leaked '{forbidden}' in {list_key}"


@pytest.mark.asyncio
async def test_five_consecutive_rounds_for_all_six_games_isolated_sqlite(monkeypatch) -> None:
    """Plays 5 consecutive rounds x 6 games = 30 rounds end-to-end on isolated SQLite."""
    monkeypatch.setattr(games_route, "_seed_done", True)
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    user_id = await _seed_user_and_rich_vocab(session_factory, include_content_bank=True)
    app = _make_isolated_app(session_factory, user_id)

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            start_endpoints = {
                "word_scramble": f"{GAMES_PREFIX}/word-scramble?level=A1&count=5",
                "matching": f"{GAMES_PREFIX}/matching?level=A1&count=4&variant=definition",
                "spelling_bee": f"{GAMES_PREFIX}/spelling-bee?level=A1&count=5",
                "hangman": f"{GAMES_PREFIX}/hangman?level=A1",
                "fill_blank": f"{GAMES_PREFIX}/fill-blank?level=B1&count=4",
                "grammar_quiz": f"{GAMES_PREFIX}/grammar-quiz?level=B1&count=4",
            }

            total_rounds_played = 0
            for game_type in ALL_SIX_GAMES:
                seen_item_prompts: list[str] = []
                seen_session_ids: set[str] = set()
                first_session_id: str | None = None
                first_round_keys: list[str] = []
                last_round_exclude: list[str] = []

                for round_idx in range(5):
                    url = start_endpoints[game_type]
                    if last_round_exclude:
                        url += f"&exclude_ids={','.join(last_round_exclude)}"

                    resp = await client.post(url)
                    assert resp.status_code == 200, f"{game_type} R{round_idx+1} failed: {resp.text}"
                    data = resp.json()
                    _assert_no_pre_submit_leak(data)

                    sid = data["session_id"]
                    assert sid and sid not in seen_session_ids
                    seen_session_ids.add(sid)
                    if first_session_id is None:
                        first_session_id = sid

                    # Verify BOTH GET /sessions/{id} and GET /sessions/{id}/progress sanitize pre-submit!
                    for progress_path in (
                        f"{GAMES_PREFIX}/sessions/{sid}",
                        f"{GAMES_PREFIX}/sessions/{sid}/progress",
                    ):
                        prog_resp = await client.get(progress_path)
                        assert prog_resp.status_code == 200
                        prog_data = prog_resp.json()
                        assert prog_data["status"] == "in_progress"
                        _assert_no_pre_submit_leak(prog_data["content"])

                    expected_items = await _load_expected_items(session_factory, sid)
                    assert len(expected_items) >= 1

                    # Ensure DRAFT content never leaks into gameplay
                    for ex_item in expected_items:
                        blob = f"{ex_item.get('word', '')} {ex_item.get('prompt', '')}"
                        assert "secretunverifiedword" not in blob.lower()
                        assert "DRAFT_LEAK_TOKEN" not in blob

                    round_keys = [
                        str(it.get("word") or it.get("question_key") or it["id"]).casefold()
                        for it in expected_items
                    ]
                    assert len(set(round_keys)) == len(round_keys), (
                        f"{game_type} R{round_idx+1} had intra-round duplicates"
                    )
                    if round_idx == 0:
                        first_round_keys = list(round_keys)
                    else:
                        # No consecutive round repeats all items from the previous round
                        assert set(round_keys) != set(last_round_exclude), (
                            f"{game_type} R{round_idx+1} repeated exact same items as previous round"
                        )
                    seen_item_prompts.extend(round_keys)
                    last_round_exclude = [
                        str(it.get("word") or it.get("prompt") or it["id"])
                        for it in expected_items
                    ]

                    # Submit answers item-by-item (intentional wrong answer on item 0 in round 0 for review test)
                    submitted_list: list[dict[str, str]] = []
                    for idx, item in enumerate(expected_items):
                        is_intentional_wrong = round_idx == 0 and idx == 0
                        sub_ans = "intentionally_wrong_answer" if is_intentional_wrong else str(item["answer"])
                        ans_resp = await client.post(
                            f"{GAMES_PREFIX}/sessions/{sid}/answers/{item['id']}",
                            json={"answer": sub_ans},
                        )
                        assert ans_resp.status_code == 200
                        ans_data = ans_resp.json()
                        assert ans_data["is_correct"] is (not is_intentional_wrong)
                        exp = ans_data["explanation"]
                        assert exp["correct_answer"]
                        assert exp["why_correct"]
                        assert exp["usage_context"]
                        if game_type in {"fill_blank", "grammar_quiz"}:
                            assert exp["grammar_rule"]
                            assert exp["why_others_wrong"]
                        else:
                            assert "grammar_rule" not in exp
                            assert "why_others_wrong" not in exp
                        submitted_list.append({"id": str(item["id"]), "answer": sub_ans})

                    # Reconnect resume mid-session check
                    mid_prog = (await client.get(f"{GAMES_PREFIX}/sessions/{sid}/progress")).json()
                    assert len(mid_prog["answers"]) == len(expected_items)

                    await _backdate_session_started_at(session_factory, sid, seconds_ago=15)
                    completion_key = f"{game_type}-r{round_idx}-{sid}"
                    comp_resp = await client.post(
                        f"{GAMES_PREFIX}/sessions/{sid}/complete",
                        json={
                            "answers": submitted_list,
                            "hints_used": 0,
                            "round_completion_key": completion_key,
                        },
                    )
                    assert comp_resp.status_code == 200
                    comp_data = comp_resp.json()
                    expected_status = (
                        "no_reward"
                        if (game_type == "hangman" and round_idx == 0)
                        else "awarded"
                    )
                    assert comp_data["award_status"] == expected_status

                    # Strict idempotency: calling /complete twice on same session awards 0 extra XP/Gems
                    dup_comp = await client.post(
                        f"{GAMES_PREFIX}/sessions/{sid}/complete",
                        json={
                            "answers": submitted_list,
                            "hints_used": 0,
                            "round_completion_key": completion_key,
                        },
                    )
                    assert dup_comp.status_code == 200
                    assert dup_comp.json()["award_status"] == "already_awarded"

                    total_rounds_played += 1

                # Diversity check across 5 rounds
                if game_type == "hangman":
                    # R0 missed word is expected to resurface once to be fixed, then advance cleanly
                    assert len(set(seen_item_prompts)) >= 4, "Hangman rounds trapped on stale words"
                    # Play 5 all-correct rounds at CEFR A1/travel with cumulative exclude_ids -> 5 distinct words
                    hangman_distinct: list[str] = []
                    for _ in range(5):
                        ex_param = f"&exclude_ids={','.join(hangman_distinct)}" if hangman_distinct else ""
                        h_resp = await client.post(f"{GAMES_PREFIX}/hangman?level=A1&topic=travel{ex_param}")
                        assert h_resp.status_code == 200
                        h_sid = h_resp.json()["session_id"]
                        h_exp = await _load_expected_items(session_factory, h_sid)
                        hangman_distinct.append(str(h_exp[0]["word"]).casefold())
                        await client.post(
                            f"{GAMES_PREFIX}/sessions/{h_sid}/answers/{h_exp[0]['id']}",
                            json={"answer": str(h_exp[0]["answer"])},
                        )
                        await _backdate_session_started_at(session_factory, h_sid, seconds_ago=12)
                        await client.post(
                            f"{GAMES_PREFIX}/sessions/{h_sid}/complete",
                            json={"answers": [{"id": str(h_exp[0]["id"]), "answer": str(h_exp[0]["answer"])}]},
                        )
                    assert len(set(hangman_distinct)) == 5, f"Expected 5 distinct Hangman words, got {hangman_distinct}"
                else:
                    assert len(set(seen_item_prompts)) >= 12, f"{game_type} lacked 5-round diversity"

                # Verify duplicate round_completion_key across DIFFERENT sessions is rejected (409)
                extra_start = await client.post(start_endpoints[game_type])
                assert extra_start.status_code == 200
                extra_sid = extra_start.json()["session_id"]
                extra_expected = await _load_expected_items(session_factory, extra_sid)
                await _backdate_session_started_at(session_factory, extra_sid, seconds_ago=15)
                dup_key_resp = await client.post(
                    f"{GAMES_PREFIX}/sessions/{extra_sid}/complete",
                    json={
                        "answers": [{"id": str(it["id"]), "answer": str(it["answer"])} for it in extra_expected],
                        "round_completion_key": f"{game_type}-r0-{first_session_id}",
                    },
                )
                assert dup_key_resp.status_code == 409

                # Verify Play Again (replay) from first_session_id preserves exact items & awards 0 XP / 0 Gems
                replay_resp = await client.post(
                    f"{GAMES_PREFIX}/{game_type.replace('_', '-')}?mode=replay&source_session_id={first_session_id}"
                )
                assert replay_resp.status_code == 200
                replay_data = replay_resp.json()
                assert replay_data["round_mode"] == "replay"
                _assert_no_pre_submit_leak(replay_data)
                replay_sid = replay_data["session_id"]
                replay_expected = await _load_expected_items(session_factory, replay_sid)
                replay_keys = [
                    str(it.get("word") or it.get("question_key") or it["id"]).casefold()
                    for it in replay_expected
                ]
                assert replay_keys == first_round_keys

                await _backdate_session_started_at(session_factory, replay_sid, seconds_ago=12)
                replay_comp = await client.post(
                    f"{GAMES_PREFIX}/sessions/{replay_sid}/complete",
                    json={"answers": [{"id": str(it["id"]), "answer": str(it["answer"])} for it in replay_expected]},
                )
                assert replay_comp.status_code == 200
                assert replay_comp.json()["award_status"] == "replay_no_reward"
                assert replay_comp.json()["xp_awarded"] == 0
                assert replay_comp.json()["gems_awarded"] == 0

                # Verify Review Mistakes targets previously missed item from round 0
                review_resp = await client.post(
                    f"{GAMES_PREFIX}/{game_type.replace('_', '-')}?mode=review&source_session_id={first_session_id}"
                )
                assert review_resp.status_code == 200
                rev_sid = review_resp.json()["session_id"]
                rev_expected = await _load_expected_items(session_factory, rev_sid)
                rev_keys = [
                    str(it.get("word") or it.get("question_key") or it["id"]).casefold()
                    for it in rev_expected
                ]
                assert first_round_keys[0] in rev_keys

            assert total_rounds_played == 30

            # Verify Played Vocabulary history recorded encountered words across games
            vh_resp = await client.get(f"{GAMES_PREFIX}/vocabulary-history?limit=100")
            assert vh_resp.status_code == 200
            vh_items = vh_resp.json()["items"]
            assert len(vh_items) >= 10
            sample_vid = vh_items[0]["entry_id"]
            targeted_ws = await client.post(
                f"{GAMES_PREFIX}/word-scramble?level=A1&word_ids={sample_vid}"
            )
            assert targeted_ws.status_code == 200
            assert len(targeted_ws.json()["words"]) == 1
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_difficulty_topic_cefr_filtering_and_content_bank_across_all_six_games(monkeypatch) -> None:
    """Verifies difficulty (easy/medium/hard), topic, CEFR filtering, and ContentBankItem integration."""
    monkeypatch.setattr(games_route, "_seed_done", True)
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    user_id = await _seed_user_and_rich_vocab(session_factory, include_content_bank=True)
    app = _make_isolated_app(session_factory, user_id)

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # Verify ContentBankItem "boarding" (A1, travel, easy) surfaces on topic=travel&difficulty=easy
            ws_easy = await client.post(
                f"{GAMES_PREFIX}/word-scramble?level=A1&topic=travel&difficulty=easy&count=8"
            )
            assert ws_easy.status_code == 200
            ws_data = ws_easy.json()
            assert ws_data["difficulty_tier"] == "easy"
            assert ws_data["topic"] == "travel"
            assert all(w["category"] == "travel" for w in ws_data["words"])
            assert any(w["word"] == "boarding" for w in ws_data["words"])

            # Verify matching pairs have unique match_text values & obey topic=all
            match_resp = await client.post(
                f"{GAMES_PREFIX}/matching?level=A1&topic=all&difficulty=medium&count=6&variant=definition"
            )
            assert match_resp.status_code == 200
            match_data = match_resp.json()
            assert match_data["difficulty_tier"] == "medium"
            assert len(set(match_data["definitions_column"])) == len(match_data["definitions_column"])

            # Verify spelling_bee & hangman honor difficulty & fallback notice on unknown topic
            sb_resp = await client.post(
                f"{GAMES_PREFIX}/spelling-bee?level=A1&topic=nonexistent_topic_xyz&difficulty=hard&count=4"
            )
            assert sb_resp.status_code == 200
            assert sb_resp.json()["difficulty_tier"] == "hard"
            assert sb_resp.json()["pool_notice"]

            hm_resp = await client.post(
                f"{GAMES_PREFIX}/hangman?level=A1&topic=travel&difficulty=hard"
            )
            assert hm_resp.status_code == 200
            assert hm_resp.json()["difficulty_tier"] == "hard"
            assert hm_resp.json()["max_lives"] == 5

            # Verify fill_blank supports difficulty & integrates published ContentBankItem
            fb_easy = await client.post(
                f"{GAMES_PREFIX}/fill-blank?level=A1&topic=travel&difficulty=easy&count=4"
            )
            assert fb_easy.status_code == 200
            fb_data = fb_easy.json()
            assert fb_data["difficulty_tier"] == "easy"
            assert fb_data["timer_seconds_per_question"] == 18
            assert any("suitcases" in q["sentence"] for q in fb_data["questions"])

            # Verify grammar_quiz integrates published B1 technology item and enforces difficulty
            gq_med = await client.post(
                f"{GAMES_PREFIX}/grammar-quiz?level=B1&topic=technology&difficulty=medium&count=3"
            )
            assert gq_med.status_code == 200
            gq_data = gq_med.json()
            assert gq_data["difficulty_tier"] == "medium"
            assert any("regression test" in q["question"] for q in gq_data["questions"])
            assert not any("DRAFT_LEAK_TOKEN" in q["question"] for q in gq_data["questions"])
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_unmigrated_db_without_content_bank_tables_still_serves_all_six_games(monkeypatch) -> None:
    """Simulates unmigrated live DB where content_bank_items & encounters tables do not exist."""
    monkeypatch.setattr(games_route, "_seed_done", True)
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    excluded_tables = {
        "content_bank_items",
        "user_content_encounters",
        "content_bank_audit_logs",
        "user_vocabulary_encounters",
        "user_question_attempts",
    }
    migrated_subset = [
        table
        for table in Base.metadata.sorted_tables
        if table.name not in excluded_tables
    ]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=migrated_subset))

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    user_id = await _seed_user_and_rich_vocab(session_factory, include_content_bank=False)
    app = _make_isolated_app(session_factory, user_id)

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            for path in (
                f"{GAMES_PREFIX}/word-scramble?level=A1&count=4&difficulty=easy",
                f"{GAMES_PREFIX}/matching?level=A1&count=4&difficulty=medium",
                f"{GAMES_PREFIX}/spelling-bee?level=A1&count=4&difficulty=hard",
                f"{GAMES_PREFIX}/hangman?level=A1&difficulty=easy",
                f"{GAMES_PREFIX}/fill-blank?level=B1&count=4&difficulty=medium",
                f"{GAMES_PREFIX}/grammar-quiz?level=B1&count=4&difficulty=hard",
            ):
                resp = await client.post(path)
                assert resp.status_code == 200, f"Unmigrated DB failed on {path}: {resp.text}"
                _assert_no_pre_submit_leak(resp.json())
    finally:
        await engine.dispose()
