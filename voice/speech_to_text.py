"""
GVA 2.0 - Speech To Text
Backends: Google Web Speech (default/free), OpenAI Whisper, Vosk (offline)
"""

from utils.logger import get_logger

logger = get_logger(__name__)


class SpeechToText(object):
    """
    Listens from the microphone and returns transcribed text.
    Falls back gracefully when a backend is not installed.
    """

    def __init__(self, settings):
        self.settings = settings
        self.engine   = settings.STT_ENGINE
        self.recognizer  = None
        self.microphone  = None
        self.sr          = None
        self._init_engine()

    # ──────────────────────────────────────────────────────────────────
    # Init
    # ──────────────────────────────────────────────────────────────────

    def _init_engine(self):
        try:
            if self.engine == "whisper":
                self._init_whisper()
            elif self.engine == "vosk":
                self._init_vosk()
            else:
                self._init_google()
        except ImportError as e:
            logger.warning("STT '%s' unavailable (%s). Falling back to Google.", self.engine, e)
            self.engine = "google"
            self._init_google()

    def _init_google(self):
        import speech_recognition as sr
        self.sr = sr
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception:
            pass
        logger.info("STT engine: Google Web Speech (free)")
        print("  ✅  STT: Google Web Speech (free)")

    def _init_whisper(self):
        import whisper
        import speech_recognition as sr
        self.sr = sr
        self.whisper_model = whisper.load_model("base")
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        logger.info("STT engine: OpenAI Whisper base")
        print("  ✅  STT: Whisper (offline)")

    def _init_vosk(self):
        from vosk import Model, KaldiRecognizer   # noqa
        import speech_recognition as sr
        self.sr = sr
        self.vosk_model = Model(lang="en-us")
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        logger.info("STT engine: Vosk (offline)")
        print("  ✅  STT: Vosk (offline)")

    # ──────────────────────────────────────────────────────────────────
    # Public
    # ──────────────────────────────────────────────────────────────────

    def listen(self, timeout=None):
        """Record one utterance and return text, or None."""
        if not self.sr:
            return None
        timeout = timeout or self.settings.STT_TIMEOUT
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=self.settings.STT_PHRASE_LIMIT
                )
            return self._transcribe(audio)
        except self.sr.WaitTimeoutError:
            return None
        except self.sr.UnknownValueError:
            return None
        except Exception as e:
            logger.error("STT listen error: %s", e)
            return None

    def transcribe_file(self, path):
        """Transcribe an audio file."""
        if not self.sr:
            return None
        try:
            with self.sr.AudioFile(path) as source:
                audio = self.recognizer.record(source)
            return self._transcribe(audio)
        except Exception as e:
            logger.error("File transcription error: %s", e)
            return None

    # ──────────────────────────────────────────────────────────────────
    # Internal
    # ──────────────────────────────────────────────────────────────────

    def _transcribe(self, audio):
        if self.engine == "whisper":
            return self._transcribe_whisper(audio)
        if self.engine == "vosk":
            return self._transcribe_vosk(audio)
        return self._transcribe_google(audio)

    def _transcribe_google(self, audio):
        text = self.recognizer.recognize_google(
            audio, language=self.settings.STT_LANGUAGE
        )
        logger.info("STT result: '%s'", text)
        return text.strip()

    def _transcribe_whisper(self, audio):
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio.get_wav_data())
            tmp = f.name
        result = self.whisper_model.transcribe(tmp)
        os.unlink(tmp)
        text = result["text"].strip()
        logger.info("Whisper result: '%s'", text)
        return text

    def _transcribe_vosk(self, audio):
        import json
        from vosk import KaldiRecognizer
        rec = KaldiRecognizer(self.vosk_model, 16000)
        rec.AcceptWaveform(audio.get_raw_data())
        text = json.loads(rec.FinalResult()).get("text", "").strip()
        logger.info("Vosk result: '%s'", text)
        return text
