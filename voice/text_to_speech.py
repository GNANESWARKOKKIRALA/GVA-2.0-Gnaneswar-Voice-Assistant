"""
GVA 2.0 - Text To Speech
Backends: pyttsx3 (offline/free default), gTTS (Google, free+online)
"""

from utils.logger import get_logger

logger = get_logger(__name__)


class TextToSpeech(object):
    """Speaks text using the configured TTS engine."""

    def __init__(self, settings):
        self.settings     = settings
        self.engine_name  = settings.TTS_ENGINE
        self.engine       = None
        self._init_engine()

    # ──────────────────────────────────────────────────────────────────
    # Init
    # ──────────────────────────────────────────────────────────────────

    def _init_engine(self):
        try:
            if self.engine_name == "gtts":
                self._init_gtts()
            else:
                self._init_pyttsx3()
        except ImportError as e:
            logger.warning("TTS '%s' unavailable (%s). Falling back to pyttsx3.", self.engine_name, e)
            self.engine_name = "pyttsx3"
            self._init_pyttsx3()

    def _init_pyttsx3(self):
        import pyttsx3
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate",   self.settings.TTS_RATE)
        self.engine.setProperty("volume", self.settings.TTS_VOLUME)
        voices = self.engine.getProperty("voices")
        if voices:
            idx = min(self.settings.TTS_VOICE_INDEX, len(voices) - 1)
            self.engine.setProperty("voice", voices[idx].id)
        logger.info("TTS engine: pyttsx3 (offline)")
        print("  ✅  TTS: pyttsx3 (offline, free)")

    def _init_gtts(self):
        from gtts import gTTS   # noqa
        import pygame
        pygame.mixer.init()
        self._gTTS   = gTTS
        self._pygame = pygame
        logger.info("TTS engine: gTTS (Google, online)")
        print("  ✅  TTS: gTTS (Google, free)")

    # ──────────────────────────────────────────────────────────────────
    # Public
    # ──────────────────────────────────────────────────────────────────

    def speak(self, text):
        """Speak `text` aloud."""
        if not text or not text.strip():
            return
        logger.debug("Speaking: '%s'", text[:80])
        try:
            if self.engine_name == "gtts":
                self._speak_gtts(text)
            else:
                self._speak_pyttsx3(text)
        except Exception as e:
            logger.error("TTS error: %s", e)
            print("[TTS fallback] {}".format(text))

    def set_rate(self, rate):
        if self.engine_name == "pyttsx3" and self.engine:
            self.engine.setProperty("rate", rate)

    # ──────────────────────────────────────────────────────────────────
    # Internal
    # ──────────────────────────────────────────────────────────────────

    def _speak_pyttsx3(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

    def _speak_gtts(self, text):
        import tempfile
        import os
        import time
        tts = self._gTTS(text=text, lang="en", slow=False)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            tts.save(f.name)
            tmp = f.name
        self._pygame.mixer.music.load(tmp)
        self._pygame.mixer.music.play()
        while self._pygame.mixer.music.get_busy():
            time.sleep(0.1)
        os.unlink(tmp)
