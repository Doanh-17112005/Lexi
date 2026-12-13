"""Pronunciation assessment routes backed by HuBERT."""

from __future__ import annotations

import logging
import os
import re
import tempfile
import time
import uuid
from difflib import SequenceMatcher
from typing import Tuple

import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from starlette.concurrency import run_in_threadpool

from api.core.auth import AuthenticatedUser, get_current_user
from api.core.audit_emitter import emit_ai_audit_event
from api.core.quota_guard import default_token_cost_for_endpoint, enforce_user_quota
from api.routes.stt import _validate_audio_magic
from api.services.hubert_service import (
    PronunciationError,
    PronunciationResult,
    get_hubert_service,
)
from api.services.stt_service import get_stt_service

router = APIRouter()
logger = logging.getLogger(__name__)

_UPLOAD_MAX_BYTES = int(
    os.getenv(
        "PRONUNCIATION_UPLOAD_MAX_BYTES",
        os.getenv("STT_LEGACY_UPLOAD_MAX_BYTES", str(10 * 1024 * 1024)),
    )
)


def _decode_audio_file(path: str) -> Tuple[np.ndarray, int]:
    """Decode uploaded audio into mono float32 waveform."""
    try:
        from faster_whisper.audio import decode_audio

        return decode_audio(path, sampling_rate=16000), 16000
    except Exception:
        logger.debug("Falling back to stdlib wave / scipy WAV decoder", exc_info=True)

    try:
        import wave

        with wave.open(path, "rb") as wf:
            channels = wf.getnchannels()
            sample_width = wf.getsampwidth()
            sample_rate = wf.getframerate()
            frames = wf.readframes(wf.getnframes())
        if sample_width == 2:
            raw = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
        elif sample_width == 4:
            raw = np.frombuffer(frames, dtype=np.int32).astype(np.float32) / 2147483648.0
        elif sample_width == 1:
            raw = (np.frombuffer(frames, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
        else:
            raise ValueError(f"Unsupported WAV sample width: {sample_width}")
        if channels > 1:
            raw = raw.reshape(-1, channels).mean(axis=1)
        return raw, int(sample_rate)
    except Exception:
        logger.debug("Falling back to scipy WAV decoder", exc_info=True)

    try:
        from scipy.io import wavfile

        sample_rate, audio = wavfile.read(path)
    except Exception as exc:
        raise ValueError("Unsupported or unreadable audio file") from exc

    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    audio = audio.astype(np.float32)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 1.0:
        audio = audio / peak

    return audio, int(sample_rate)


def _normalize_pronunciation_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def _score_transcript_pronunciation(
    *,
    target_text: str,
    transcription: str,
    stt_confidence: float,
    duration_ms: float,
) -> PronunciationResult:
    """Score pronunciation from Faster-Whisper transcription and confidence.

    Keeps phoneme_scores honest by exposing only overall measured confidence
    instead of fabricating vowel/consonant subscores.
    """
    conf = max(0.0, min(1.0, float(stt_confidence or 0.0)))
    target_tokens = _normalize_pronunciation_tokens(target_text)
    spoken_tokens = _normalize_pronunciation_tokens(transcription)
    cleaned_transcript = transcription.strip()

    if not spoken_tokens:
        return PronunciationResult(
            overall_score=0.0,
            phoneme_scores={"overall_confidence": 0.0},
            errors=[
                PronunciationError(
                    phoneme=target_text,
                    expected=target_text,
                    actual="",
                    position=0,
                    confidence=0.0,
                    suggestion=(
                        f"No clear speech detected for '{target_text}'. "
                        "Speak clearly closer to the microphone and try again."
                    ),
                )
            ],
            duration_ms=round(duration_ms, 1),
            transcription="",
        )

    target_norm = " ".join(target_tokens)
    spoken_norm = " ".join(spoken_tokens)
    char_sim = SequenceMatcher(None, target_norm, spoken_norm).ratio()
    matched = sum(1 for tok in target_tokens if tok in spoken_tokens)
    word_overlap = matched / max(1, len(target_tokens))
    is_exact = (target_norm == spoken_norm) or (
        len(target_tokens) == 1 and target_tokens[0] in spoken_tokens
    )

    if is_exact:
        overall_score = round(
            min(100.0, max(78.0, (0.72 + 0.28 * max(conf, 0.70)) * 100.0)),
            1,
        )
        errors: list[PronunciationError] = []
    else:
        text_match = 0.65 * char_sim + 0.35 * word_overlap
        overall_score = round(
            min(95.0, max(0.0, (0.78 * text_match + 0.22 * conf) * 100.0)),
            1,
        )
        errors = (
            []
            if text_match >= 0.9
            else [
                PronunciationError(
                    phoneme=target_text,
                    expected=target_text,
                    actual=cleaned_transcript,
                    position=0,
                    confidence=round(conf, 3),
                    suggestion=(
                        f"Heard '{cleaned_transcript}' instead of '{target_text}'. "
                        "Listen to the sample audio and try again."
                    ),
                )
            ]
        )

    return PronunciationResult(
        overall_score=overall_score,
        phoneme_scores={"overall_confidence": round(conf, 4)},
        errors=errors,
        duration_ms=round(duration_ms, 1),
        transcription=cleaned_transcript,
    )


@router.post(
    "/assess-pronunciation",
    summary="Assess pronunciation with HuBERT",
    description="Upload audio and a target word or phrase to receive pronunciation feedback.",
)
async def assess_pronunciation(
    request_context: Request,
    audio: UploadFile = File(...),
    target_text: str = Form(..., min_length=1, max_length=500),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    start_time = time.time()
    request_id = request_context.headers.get("X-Request-Id") or str(uuid.uuid4())
    tmp_path = ""

    try:
        quota = await enforce_user_quota(
            current_user.user_id,
            "stt.assess_pronunciation",
            token_cost=default_token_cost_for_endpoint("stt.transcribe"),
            fail_closed=True,
        )

        requested_suffix = os.path.splitext(audio.filename or "")[1].lower()
        suffix = (
            requested_suffix
            if requested_suffix in {".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac"}
            else ".wav"
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            first_chunk = True
            total = 0
            while chunk := await audio.read(64 * 1024):
                total += len(chunk)
                if total > _UPLOAD_MAX_BYTES:
                    raise HTTPException(
                        status_code=413, detail="Audio clip exceeds upload limit"
                    )
                if first_chunk:
                    if not _validate_audio_magic(chunk[:8]):
                        raise HTTPException(
                            status_code=415, detail="Unsupported audio format"
                        )
                    first_chunk = False
                tmp.write(chunk)
            if total == 0:
                raise HTTPException(status_code=400, detail="Audio file is empty")

        waveform, sample_rate = await run_in_threadpool(_decode_audio_file, tmp_path)
        assessment_engine = "hubert"
        try:
            hubert = await get_hubert_service()
            result = await hubert.analyze_pronunciation(
                waveform,
                sample_rate=sample_rate,
                reference_text=target_text,
            )
        except (ModuleNotFoundError, ImportError, RuntimeError) as hubert_exc:
            logger.warning(
                "HuBERT unavailable (%s); falling back to Faster-Whisper STT pronunciation scoring",
                hubert_exc,
            )
            stt_result = await get_stt_service().transcribe_file(tmp_path, "en")
            elapsed_ms = (time.time() - start_time) * 1000.0
            result = _score_transcript_pronunciation(
                target_text=target_text,
                transcription=str(stt_result.get("text") or ""),
                stt_confidence=float(stt_result.get("confidence") or 0.0),
                duration_ms=elapsed_ms,
            )
            assessment_engine = "faster-whisper-fallback"

        await emit_ai_audit_event(
            {
                "request_id": request_id,
                "user_id": current_user.user_id,
                "endpoint": "stt.assess_pronunciation",
                "status": "success",
                "assessment_engine": assessment_engine,
                "latency_ms": int((time.time() - start_time) * 1000),
                "quota": {
                    "rpm_used": quota.rpm_used,
                    "rpm_limit": quota.rpm_limit,
                    "rpd_used": quota.rpd_used,
                    "rpd_limit": quota.rpd_limit,
                    "tpm_used": quota.tpm_used,
                    "tpm_limit": quota.tpm_limit,
                    "tpd_used": quota.tpd_used,
                    "tpd_limit": quota.tpd_limit,
                },
            }
        )

        return {
            "success": True,
            "target_text": target_text,
            "assessment_engine": assessment_engine,
            **result.to_dict(),
        }
    except HTTPException:
        raise
    except (ModuleNotFoundError, ImportError, RuntimeError) as exc:
        detail = str(exc) or "Pronunciation engine unavailable"
        logger.warning("Pronunciation engine unavailable: %s", detail)
        await emit_ai_audit_event(
            {
                "request_id": request_id,
                "user_id": current_user.user_id,
                "endpoint": "stt.assess_pronunciation",
                "status": "error",
                "error": detail,
                "latency_ms": int((time.time() - start_time) * 1000),
            }
        )
        raise HTTPException(
            status_code=503,
            detail=f"Pronunciation assessment unavailable: {detail}",
        ) from exc
    except Exception as exc:
        logger.error("Pronunciation assessment error: %s", exc, exc_info=True)
        await emit_ai_audit_event(
            {
                "request_id": request_id,
                "user_id": current_user.user_id,
                "endpoint": "stt.assess_pronunciation",
                "status": "error",
                "error": str(exc),
                "latency_ms": int((time.time() - start_time) * 1000),
            }
        )
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
