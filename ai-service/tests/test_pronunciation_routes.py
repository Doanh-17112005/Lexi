from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import numpy as np
import pytest
from fastapi import HTTPException, UploadFile

from api.core.auth import AuthenticatedUser
from api.routes.pronunciation import assess_pronunciation
from api.services.hubert_service import PronunciationResult


class FakeHuBERT:
    async def analyze_pronunciation(self, audio, sample_rate=16000, reference_text=None):
        return PronunciationResult(
            overall_score=88.0,
            phoneme_scores={"overall_confidence": 0.92},
            errors=[],
            duration_ms=25.0,
            transcription=reference_text,
        )


@pytest.mark.asyncio
async def test_assess_pronunciation_returns_hubert_result(monkeypatch):
    quota = SimpleNamespace(
        rpm_used=1,
        rpm_limit=60,
        rpd_used=1,
        rpd_limit=1000,
        tpm_used=500,
        tpm_limit=100000,
        tpd_used=500,
        tpd_limit=1000000,
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.enforce_user_quota",
        AsyncMock(return_value=quota),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.emit_ai_audit_event",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation._decode_audio_file",
        lambda path: (np.zeros(16000, dtype=np.float32), 16000),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.get_hubert_service",
        AsyncMock(return_value=FakeHuBERT()),
    )

    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"RIFF0000fake-wav"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    result = await assess_pronunciation(
        request,
        audio=audio,
        target_text="hello",
        current_user=user,
    )

    assert result["success"] is True
    assert result["overall_score"] == 88.0
    assert result["transcription"] == "hello"


@pytest.mark.asyncio
async def test_assess_pronunciation_rejects_non_audio_upload(monkeypatch):
    monkeypatch.setattr(
        "api.routes.pronunciation.enforce_user_quota",
        AsyncMock(return_value=SimpleNamespace()),
    )

    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"not-audio"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    with pytest.raises(HTTPException) as exc:
        await assess_pronunciation(
            request,
            audio=audio,
            target_text="hello",
            current_user=user,
        )

    assert exc.value.status_code == 415


class _MissingHuBERT:
    async def analyze_pronunciation(self, audio, sample_rate=16000, reference_text=None):
        raise ModuleNotFoundError("No module named 'transformers'")


class _FakeSTTService:
    def __init__(self, *, text: str, confidence: float, error: Exception | None = None):
        self._text = text
        self._confidence = confidence
        self._error = error

    async def transcribe_file(self, audio_path: str, language: str | None = None):
        if self._error is not None:
            raise self._error
        return {
            "text": self._text,
            "confidence": self._confidence,
            "language": language or "en",
        }


def _patch_common_deps(monkeypatch, *, stt_service):
    quota = SimpleNamespace(
        rpm_used=1,
        rpm_limit=60,
        rpd_used=1,
        rpd_limit=1000,
        tpm_used=500,
        tpm_limit=100000,
        tpd_used=500,
        tpd_limit=1000000,
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.enforce_user_quota",
        AsyncMock(return_value=quota),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.emit_ai_audit_event",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation._decode_audio_file",
        lambda path: (np.zeros(16000, dtype=np.float32), 16000),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.get_hubert_service",
        AsyncMock(return_value=_MissingHuBERT()),
    )
    monkeypatch.setattr(
        "api.routes.pronunciation.get_stt_service",
        lambda: stt_service,
    )


@pytest.mark.asyncio
async def test_assess_pronunciation_falls_back_to_stt_when_hubert_missing_transformers(
    monkeypatch,
):
    _patch_common_deps(
        monkeypatch,
        stt_service=_FakeSTTService(text="Mother.", confidence=0.88),
    )
    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"RIFF0000fake-wav"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    result = await assess_pronunciation(
        request,
        audio=audio,
        target_text="mother",
        current_user=user,
    )

    assert result["success"] is True
    assert result["assessment_engine"] == "faster-whisper-fallback"
    assert result["overall_score"] >= 80.0
    assert result["errors"] == []
    assert result["transcription"] == "Mother."


@pytest.mark.asyncio
async def test_assess_pronunciation_stt_fallback_scores_mismatch_lower(monkeypatch):
    _patch_common_deps(
        monkeypatch,
        stt_service=_FakeSTTService(text="apple", confidence=0.90),
    )
    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"RIFF0000fake-wav"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    result = await assess_pronunciation(
        request,
        audio=audio,
        target_text="mother",
        current_user=user,
    )

    assert result["success"] is True
    assert result["overall_score"] < 50.0
    assert len(result["errors"]) == 1
    assert result["errors"][0]["expected"] == "mother"


@pytest.mark.asyncio
async def test_assess_pronunciation_stt_fallback_handles_empty_speech(monkeypatch):
    _patch_common_deps(
        monkeypatch,
        stt_service=_FakeSTTService(text="", confidence=0.0),
    )
    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"RIFF0000fake-wav"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    result = await assess_pronunciation(
        request,
        audio=audio,
        target_text="mother",
        current_user=user,
    )

    assert result["success"] is True
    assert result["overall_score"] == 0.0
    assert result["transcription"] == ""
    assert len(result["errors"]) == 1


@pytest.mark.asyncio
async def test_assess_pronunciation_returns_503_when_both_hubert_and_stt_unavailable(
    monkeypatch,
):
    _patch_common_deps(
        monkeypatch,
        stt_service=_FakeSTTService(
            text="",
            confidence=0.0,
            error=RuntimeError("STT runtime is not initialized"),
        ),
    )
    request = MagicMock()
    request.headers = {}
    audio = UploadFile(filename="recording.wav", file=BytesIO(b"RIFF0000fake-wav"))
    user = AuthenticatedUser(user_id="user-1", claims={})

    with pytest.raises(HTTPException) as exc:
        await assess_pronunciation(
            request,
            audio=audio,
            target_text="mother",
            current_user=user,
        )

    assert exc.value.status_code == 503
