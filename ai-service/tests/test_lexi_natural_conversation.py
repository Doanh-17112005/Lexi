"""Targeted tests for Workstream A — Lexi AI Natural Conversation."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock

import pytest
from starlette.requests import Request

from api.core.auth import AuthenticatedUser
from api.routes import lexi_chat as lexi_route
from api.services import lexi_chat_service as svc
from api.services.lexi_intent_router import (
    DEFAULT_LEXI_MODE,
    LEXI_MODES,
    route_lexi_turn,
)
from api.services.trace_cag import cache_utils, generate, nodes_v2


def _user(user_id: str = "u-nat-1") -> AuthenticatedUser:
    u = MagicMock(spec=AuthenticatedUser)
    u.user_id = user_id
    u.roles = []
    return u


def _quota() -> MagicMock:
    q = MagicMock()
    q.rpm_used = 1
    q.rpm_limit = 60
    q.rpd_used = 1
    q.rpd_limit = 1000
    q.tpm_used = 10
    q.tpm_limit = 100_000
    q.tpd_used = 10
    q.tpd_limit = 1_000_000
    return q


def _make_db(session_doc=None):
    db = MagicMock()
    lexi_sessions = MagicMock()
    lexi_sessions.find_one = AsyncMock(return_value=session_doc)
    lexi_sessions.update_one = AsyncMock()
    lexi_messages = MagicMock()
    lexi_messages.insert_many = AsyncMock()
    lexi_messages.find_one = AsyncMock(return_value=None)

    def _get(name):
        if name == "lexi_sessions":
            return lexi_sessions
        if name == "lexi_messages":
            return lexi_messages
        return MagicMock()

    db.__getitem__.side_effect = _get
    return db


# ── 1. Router contract & intent routing ──────────────────────────────────────

def test_all_9_modes_registered_and_explicit_modes_honored():
    assert LEXI_MODES == (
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
    for mode in LEXI_MODES:
        if mode == DEFAULT_LEXI_MODE:
            continue
        decision = route_lexi_turn("Hôm nay tui mệt quá", mode=mode)
        assert decision.mode == mode
        assert decision.resolved_mode == mode


@pytest.mark.parametrize(
    "phrase",
    [
        "Thôi giờ nói chuyện bình thường đi",
        "Nói chuyện bình thường thôi",
        "Đừng dạy nữa",
        "Just chat",
        "Switch to free chat please",
        "noi chuyen binh thuong di",
    ],
)
def test_switch_back_phrases_immediately_override_sticky_tutor_mode(phrase: str):
    decision = route_lexi_turn(
        phrase,
        mode="smart_auto",
        previous_mode="tutor",
        conversation_history=[
            {"role": "user", "content": "Giải thích thì hiện tại hoàn thành"},
            {"role": "assistant", "content": "Thì hiện tại hoàn thành dùng have/has + V3."},
        ],
    )
    assert decision.mode == "smart_auto"
    assert decision.resolved_mode == "free_chat"
    assert decision.detected_intent == "switch_to_free_chat"


@pytest.mark.parametrize(
    ("message", "expected_mode"),
    [
        ("Hôm nay tui mệt quá", "free_chat"),
        ("Kể chuyện cười đi", "free_chat"),
        ("Tui đang làm đồ án", "free_chat"),
        ("Tui làm ở công ty dịch vụ phần mềm", "free_chat"),
        ("Chào Lexi, cuối tuần bạn hay làm gì?", "free_chat"),
        ("Dịch giúp mình câu này sang tiếng Anh: Hôm nay trời đẹp quá", "translator"),
        ("Câu này nói bằng tiếng anh sao vậy?", "translator"),
        ("Từ 'resilient' nghĩa tiếng anh là gì?", "translator"),
        ("Translate this into English please", "translator"),
        ("Sửa ngữ pháp câu này giúp mình: She don't like coffee", "grammar_coach"),
        ("Câu này sai chỗ nào vậy?", "grammar_coach"),
        ("Check grammar: I goes to school", "grammar_coach"),
        ("Fix my sentence: He go home", "grammar_coach"),
        ("Viết giúp email xin nghỉ phép bằng tiếng Anh", "writing_assistant"),
        ("Sửa đoạn văn này giúp mình cho tự nhiên hơn", "writing_assistant"),
        ("Write an essay about technology", "writing_assistant"),
        ("Give me writing feedback on this paragraph", "writing_assistant"),
        ("Luyện nói tiếng Anh chủ đề du lịch đi", "speaking_partner"),
        ("Nói tiếng anh cùng mình nhé", "speaking_partner"),
        ("Let's practice speaking about food", "speaking_partner"),
        ("Nhập vai nhân viên quán cà phê nhé", "roleplay"),
        ("Đóng vai bác sĩ khám bệnh đi", "roleplay"),
        ("Let's do a hotel check-in roleplay", "roleplay"),
        ("Phỏng vấn vị trí backend developer giúp mình", "interview"),
        ("Mock interview for a product manager role", "interview"),
        ("Giải thích thì hiện tại hoàn thành giúp mình", "tutor"),
        ("Khác nhau giữa since và for là gì?", "tutor"),
        ("Teach me English conditionals", "tutor"),
        ("Mình muốn học tiếng anh từ đầu", "tutor"),
        ("Yesterday I go to school", "grammar_coach"),
        ("I goes to school", "grammar_coach"),
    ],
)
def test_smart_auto_routes_casual_and_help_intents_accurately(
    message: str, expected_mode: str
):
    decision = route_lexi_turn(message, mode="smart_auto", previous_mode="tutor")
    assert decision.resolved_mode == expected_mode


def test_smart_auto_continues_active_session_and_followups_from_history():
    roleplay_turn = route_lexi_turn(
        "One iced latte, please.",
        mode="smart_auto",
        conversation_history=[
            {"role": "user", "content": "Nhập vai nhân viên quán cà phê nhé"},
            {"role": "assistant", "content": "Welcome! What can I get for you today?"},
        ],
    )
    assert roleplay_turn.resolved_mode == "roleplay"

    tutor_followup = route_lexi_turn(
        "Cho thêm ví dụ đi",
        mode="smart_auto",
        previous_mode="tutor",
        conversation_history=[
            {"role": "user", "content": "Khác nhau giữa since và for là gì?"},
            {"role": "assistant", "content": "'Since' đi với mốc thời gian, 'for' đi với khoảng thời gian."},
        ],
    )
    assert tutor_followup.resolved_mode == "tutor"

    # Casual venting immediately breaks out of sticky tutor history
    casual_break = route_lexi_turn(
        "Hôm nay tui mệt quá",
        mode="smart_auto",
        previous_mode="tutor",
        conversation_history=[
            {"role": "user", "content": "Khác nhau giữa since và for là gì?"},
            {"role": "assistant", "content": "'Since' đi với mốc thời gian..."},
        ],
    )
    assert casual_break.resolved_mode == "free_chat"


# ── 2. Persona & prompt builder (no parrot / no unsolicited lectures) ─────────

def test_no_squawk_or_parrot_persona_anywhere_in_lexi_prompts_or_fallbacks():
    assert "squawk" not in generate.SAFE_TUTOR_FALLBACK.lower()
    assert "parrot" not in generate.SAFE_TUTOR_FALLBACK.lower()
    assert "squawk" not in svc.SAFE_FIXED_RESPONSE.lower()
    assert "parrot" not in svc.SAFE_FIXED_RESPONSE.lower()
    assert "squawk" not in svc._sanitize_lexi_response("").lower()

    for mode in LEXI_MODES:
        prompt, _ = generate.build_generation_prompt(
            {
                "user_input": "Xin chào",
                "learner_profile": {
                    "level": "B1",
                    "native_language": "Vietnamese",
                    "mode": mode,
                    "resolved_mode": "free_chat" if mode == "smart_auto" else mode,
                },
                "conversation_history": [],
                "diagnosis_errors": [],
                "diagnosis_intent": "correct",
            }
        )
        assert "squawk" not in prompt.lower()
        assert "parrot" not in prompt.lower()
        assert "🦜" not in prompt


def test_free_chat_prompt_excludes_tutor_lectures_kg_and_error_praise():
    system_prompt, messages = generate.build_generation_prompt(
        {
            "user_input": "Hôm nay tui mệt quá, làm đồ án mãi chưa xong",
            "learner_profile": {
                "level": "A2",
                "native_language": "Vietnamese",
                "mode": "smart_auto",
                "resolved_mode": "free_chat",
                "common_errors": ["tense_error", "tense_error"],
            },
            "conversation_history": [
                {"role": "user", "content": "Tui đang làm đồ án"},
                {"role": "assistant", "content": "Đồ án về chủ đề gì thế? Kể mình nghe đi!"},
            ],
            "retrieved_context": "Concept (concept:grammar.past_simple): Past simple tense",
            "diagnosis_errors": [],
            "diagnosis_intent": "correct",
            "native_hint": "Câu của bạn rất tốt!",
            "native_explanation_requested": True,
        }
    )

    assert "otter" in system_prompt.lower()
    assert "No errors found — praise the learner's effort!" not in system_prompt
    assert "Knowledge Graph Context" not in system_prompt
    assert "Native-Language Hint" not in system_prompt
    assert "Vietnamese explanation alongside natural English examples" not in system_prompt
    assert "repeatedly struggled" not in system_prompt
    assert len(messages) == 4  # system + 2 history turns + current turn


# ── 3. Cache isolation & node skipping ────────────────────────────────────────

@pytest.mark.asyncio
async def test_cache_gate_isolates_free_chat_and_tutor_modes(monkeypatch):
    from api.core import redis_client

    monkeypatch.setattr(redis_client.RedisClient, "_benchmark_redis_disabled", lambda: True)
    cache_utils._MEM_RESPONSE_CACHE.clear()
    cache_utils._MEM_GRAPH_BUCKETS.clear()

    tutor_state = {
        "user_input": "Hello there friend",
        "learner_profile": {
            "level": "B1",
            "native_language": "Vietnamese",
            "mode": "tutor",
            "resolved_mode": "tutor",
        },
        "conversation_history": [],
        "diagnosis_intent": "correct",
        "kg_seed_concepts": ["concept:conversation.small_talk"],
        "diagnosis_confidence": 0.95,
        "cache_policy": "on",
    }
    await cache_utils._write_cache_entry(
        tutor_state,
        response="Tutor reply: Hello! Let's practice English greetings!",
        strategy="praise",
        errors=[],
        overall_score=0.9,
    )

    free_chat_gate = await cache_utils.cache_gate_node(
        {
            "user_input": "Hello there friend",
            "session_id": "s-iso",
            "learner_profile": {
                "level": "B1",
                "native_language": "Vietnamese",
                "mode": "free_chat",
                "resolved_mode": "free_chat",
            },
            "conversation_history": [],
            "cache_policy": "on",
        }
    )
    assert free_chat_gate["cache_hit"] is False
    assert free_chat_gate["cache_decision"] == "full"


@pytest.mark.asyncio
async def test_free_chat_skips_heavy_kg_and_diagnosis_nodes():
    free_state = {
        "user_input": "Hôm nay tui mệt quá",
        "learner_profile": {
            "level": "A2",
            "native_language": "Vietnamese",
            "resolved_mode": "free_chat",
        },
    }
    kg_res = await nodes_v2.kg_expand_node(free_state)
    diag_res = await nodes_v2.diagnose_node(free_state)
    jit_res = await nodes_v2._jit_graph_extract_node(free_state)

    assert kg_res["kg_seed_concepts"] == []
    assert kg_res["models_used"] == ["free_chat_skip_kg"]
    assert diag_res["diagnosis_errors"] == []
    assert diag_res["models_used"] == ["free_chat_skip_diagnosis"]
    assert jit_res["jit_soft_graph"] is None


# ── 4. REST & SSE routes return mode/resolved_mode/detected_intent & persist ──

@pytest.mark.asyncio
async def test_lexi_chat_free_chat_suppresses_corrections_and_persists_active_mode(monkeypatch):
    store = MagicMock()
    store.get_session = AsyncMock(return_value={"session_id": "s-1", "user_id": "u-nat-1", "active_mode": "tutor"})
    store.get_messages = AsyncMock(return_value=[{"role": "user", "content": "Explain past simple"}])
    store.set_session = AsyncMock()
    store.append_message = AsyncMock()
    store.append_messages = AsyncMock()
    monkeypatch.setattr(svc, "lexi_store", store)
    monkeypatch.setattr(lexi_route, "enforce_user_scope", lambda cu, uid: uid)
    monkeypatch.setattr(lexi_route, "enforce_user_quota", AsyncMock(return_value=_quota()))
    monkeypatch.setattr(lexi_route, "emit_ai_audit_event", AsyncMock())
    monkeypatch.setattr(svc, "_resolve_learner_card", AsyncMock(return_value=("", [])))
    monkeypatch.setattr("api.services.learner_observation_spool.persist_trace_observations", AsyncMock(return_value={}))

    orchestrator = MagicMock()
    orchestrator.process = AsyncMock(
        return_value={
            "tutor_response": "Ôi nghe thương thế, hôm nay bạn làm đồ án vất vả rồi!",
            "corrections": [{"error": "mệt", "correction": "tired", "type": "vocab", "explanation": "..."}],
            "linked_concepts": ["concept:vocab.emotions"],
            "weak_concepts": ["concept:vocab.emotions"],
            "native_hint": "Should be suppressed",
            "scores": {"fluency": 1.0, "grammar": 1.0, "overall": 1.0, "vocabulary_level": "B1"},
            "metadata": {"models_used": ["groq/qwen"]},
        }
    )
    monkeypatch.setattr("api.services.orchestrator.get_orchestrator", AsyncMock(return_value=orchestrator))

    db = _make_db()
    ctx = MagicMock()
    ctx.headers = {}

    res = await lexi_route.lexi_chat(
        request_context=ctx,
        request=svc.LexiChatRequest(
            user_id="u-nat-1",
            session_id="s-1",
            message="Thôi giờ nói chuyện bình thường đi, hôm nay tui mệt quá",
            enable_tts=False,
        ),
        x_idempotency_key=None,
        db=db,
        current_user=_user(),
    )

    assert res.mode == "smart_auto"
    assert res.resolved_mode == "free_chat"
    assert res.detected_intent == "switch_to_free_chat"
    assert res.corrections == []
    assert res.linked_concepts == []
    assert res.suggested_practice is None
    assert res.native_hint is None
    assert store.set_session.await_args.args[1]["active_mode"] == "free_chat"
    update_doc = db["lexi_sessions"].update_one.await_args.args[1]["$set"]
    assert update_doc["active_mode"] == "free_chat"


@pytest.mark.asyncio
async def test_lexi_stream_done_event_includes_mode_fields(monkeypatch):
    store = MagicMock()
    store.get_session = AsyncMock(return_value=None)
    store.set_session = AsyncMock()
    store.init_messages = AsyncMock()
    store.append_message = AsyncMock()
    store.append_messages = AsyncMock()
    monkeypatch.setattr(svc, "lexi_store", store)
    monkeypatch.setattr("api.core.audit_emitter.emit_ai_audit_event", AsyncMock())
    monkeypatch.setattr("api.core.redis_client.record_learner_errors", AsyncMock())
    monkeypatch.setattr(svc, "_resolve_learner_card", AsyncMock(return_value=("", [])))
    monkeypatch.setattr(svc, "_build_session_recap", AsyncMock(return_value=None))
    monkeypatch.setattr("api.services.learner_observation_spool.persist_trace_observations", AsyncMock(return_value={}))

    orchestrator = MagicMock()
    orchestrator.pipeline.analyze_for_streaming = AsyncMock(
        return_value={
            "tutor_response": "",
            "diagnosis_errors": [],
            "user_input": "Kể chuyện cười đi",
            "learner_profile": {"level": "B1", "resolved_mode": "free_chat"},
            "cache_hit": False,
            "cache_policy": "off",
        }
    )
    monkeypatch.setattr("api.services.orchestrator.get_orchestrator", AsyncMock(return_value=orchestrator))

    captured_prompts = []

    def _capture_prompt(state):
        captured_prompts.append(state.get("resolved_mode"))
        return "sys", [{"role": "user", "content": "Kể chuyện cười đi"}]

    monkeypatch.setattr("api.services.trace_cag.nodes_v2.build_generation_prompt", _capture_prompt)

    async def _tokens(**_kwargs):
        yield "Đây là một chuyện cười ngắn nha!"

    monkeypatch.setattr("api.services.trace_cag.nodes_v2.stream_llm_tokens", _tokens)

    db = _make_db()
    events = [
        ev
        async for ev in svc.stream_lexi_chat(
            request=svc.LexiChatRequest(
                user_id="u-nat-1",
                session_id="s-stream",
                message="Kể chuyện cười đi",
                enable_tts=False,
            ),
            session_id="s-stream",
            prechecked_history=[],
            quota=_quota(),
            start_time=0.0,
            request_id="req-stream-1",
            current_user=_user(),
            db=db,
        )
    ]

    done_line = [e for e in events if e.startswith("event: done")][-1]
    payload = json.loads(done_line.split("data: ", 1)[1])
    assert captured_prompts == ["free_chat"]
    assert payload["mode"] == "smart_auto"
    assert payload["resolved_mode"] == "free_chat"
    assert payload["detected_intent"] == "casual_chat"
    assert payload["metadata"]["resolved_mode"] == "free_chat"
