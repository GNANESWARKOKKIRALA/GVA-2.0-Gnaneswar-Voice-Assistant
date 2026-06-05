"""
GVA 2.0 - Settings
All config is read from environment variables / .env file.
"""

import os
from pathlib import Path
from typing import List

# load .env file automatically
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass   # python-dotenv not installed — rely on real env vars

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(object):
    """Single source of truth for all GVA configuration."""

    # ── Paths ──────────────────────────────────────────────────────────
    BASE_DIR    = BASE_DIR
    DATA_DIR    = BASE_DIR / "data"
    MEMORY_DB   = BASE_DIR / "data" / "memory.db"
    WORKFLOW_DIR = BASE_DIR / "data" / "workflows"
    LOG_DIR     = BASE_DIR / "logs"

    # ── Groq (primary free LLM) ────────────────────────────────────────
    GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "")
    LLM_PROVIDER   = os.getenv("LLM_PROVIDER", "groq")
    # Best free Groq production model as of 2026
    LLM_MODEL      = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1024"))
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

    # ── Other LLM keys (optional) ──────────────────────────────────────
    OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    # ── Free Plugin API Keys ───────────────────────────────────────────
    # OpenWeatherMap  ->  openweathermap.org  (free tier)
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
    # NewsAPI         ->  newsapi.org          (free tier)
    NEWS_API_KEY    = os.getenv("NEWS_API_KEY", "")

    # ── Speech to Text ─────────────────────────────────────────────────
    STT_ENGINE       = os.getenv("STT_ENGINE", "google")   # google | whisper | vosk
    STT_LANGUAGE     = os.getenv("STT_LANGUAGE", "en-US")
    STT_TIMEOUT      = int(os.getenv("STT_TIMEOUT", "5"))
    STT_PHRASE_LIMIT = int(os.getenv("STT_PHRASE_LIMIT", "10"))

    # ── Text to Speech ─────────────────────────────────────────────────
    TTS_ENGINE      = os.getenv("TTS_ENGINE", "pyttsx3")   # pyttsx3 | gtts
    TTS_RATE        = int(os.getenv("TTS_RATE", "170"))
    TTS_VOLUME      = float(os.getenv("TTS_VOLUME", "1.0"))
    TTS_VOICE_INDEX = int(os.getenv("TTS_VOICE_INDEX", "0"))

    # ── Wake word ──────────────────────────────────────────────────────
    WAKE_WORD             = os.getenv("WAKE_WORD", "hey gva")
    WAKE_WORD_SENSITIVITY = float(os.getenv("WAKE_WORD_SENSITIVITY", "0.5"))

    # ── Memory ─────────────────────────────────────────────────────────
    MEMORY_CONVERSATION_WINDOW = int(os.getenv("MEMORY_CONVERSATION_WINDOW", "10"))

    # ── Identity ───────────────────────────────────────────────────────
    ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "GVA")
    USER_NAME      = os.getenv("USER_NAME", "")

    def __init__(self):
        for d in (self.DATA_DIR, self.WORKFLOW_DIR, self.LOG_DIR):
            d.mkdir(parents=True, exist_ok=True)

    def validate(self):
        # type: () -> List[str]
        warnings = []
        if not self.GROQ_API_KEY:
            warnings.append(
                "GROQ_API_KEY not set! Add it to .env. "
                "Get a FREE key at console.groq.com"
            )
        if not self.WEATHER_API_KEY:
            warnings.append("WEATHER_API_KEY not set. Weather plugin disabled. (Free at openweathermap.org)")
        if not self.NEWS_API_KEY:
            warnings.append("NEWS_API_KEY not set. News plugin disabled. (Free at newsapi.org)")
        return warnings
