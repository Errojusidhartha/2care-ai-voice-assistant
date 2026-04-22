import io
import time
import base64
from gtts import gTTS

LANG_CODE_MAP = {"EN": "en", "HI": "hi", "TA": "ta"}


async def synthesize_speech(text: str, language: str = "EN") -> dict:
    """Convert text to speech. Returns base64-encoded MP3 + latency."""
    t0 = time.perf_counter()

    lang_code = LANG_CODE_MAP.get(language, "en")

    tts = gTTS(text=text, lang=lang_code, slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    audio_b64 = base64.b64encode(buf.read()).decode("utf-8")

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "audio_base64": audio_b64,
        "format": "mp3",
        "tts_latency_ms": latency_ms,
    }
