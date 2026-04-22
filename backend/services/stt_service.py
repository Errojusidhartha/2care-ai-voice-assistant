import io
import time
import tempfile
import os
import numpy as np
from faster_whisper import WhisperModel
from config.settings import get_settings

settings = get_settings()

_model: WhisperModel | None = None


def get_whisper_model() -> WhisperModel:
    global _model
    if _model is None:
        _model = WhisperModel(settings.whisper_model, device="cpu", compute_type="int8")
    return _model


async def transcribe_audio(audio_bytes: bytes) -> dict:
    t0 = time.perf_counter()
    model = get_whisper_model()

    # Write audio bytes to a temp file so ffmpeg can decode any format
    suffix = ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        # faster-whisper can accept a file path directly — it uses ffmpeg internally
        segments, info = model.transcribe(
            tmp_path,
            beam_size=1,
            vad_filter=False,
            language=None,  # auto-detect
        )
        transcript = " ".join(seg.text for seg in segments).strip()
    except Exception as e:
        transcript = ""
    finally:
        os.unlink(tmp_path)

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "transcript": transcript,
        "language": getattr(info, "language", "en") if transcript else "en",
        "stt_latency_ms": latency_ms,
    }
