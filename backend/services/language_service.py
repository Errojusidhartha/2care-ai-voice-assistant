from langdetect import detect, LangDetectException

SUPPORTED = {"en", "hi", "ta"}
LABEL_MAP = {"en": "EN", "hi": "HI", "ta": "TA"}


def detect_language(text: str) -> str:
    """Return ISO code mapped to EN / HI / TA. Defaults to EN."""
    if not text or len(text.strip()) < 3:
        return "EN"
    try:
        lang = detect(text)
        return LABEL_MAP.get(lang, "EN")
    except LangDetectException:
        return "EN"
