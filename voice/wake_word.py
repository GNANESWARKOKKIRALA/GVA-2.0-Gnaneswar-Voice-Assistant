"""
GVA 2.0 - Wake Word Detector
Listens for "Hey GVA" using Google Speech Recognition.
"""

from utils.logger import get_logger

logger = get_logger(__name__)

# Common mis-recognitions of "Hey GVA"
ALIASES = {"hey gva", "hey java", "hey eva", "a gva", "hey gba", "hey gba", "egva", "hey gv a"}


class WakeWordDetector(object):
    """
    Continuously listens for the configured wake phrase.
    Returns True the moment it is detected.
    """

    def __init__(self, settings):
        self.settings    = settings
        self.wake_phrase = settings.WAKE_WORD.lower()
        self.recognizer  = None
        self.microphone  = None
        self.sr          = None
        self._init()

    def _init(self):
        try:
            import speech_recognition as sr
            self.sr = sr
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold       = 300
            self.recognizer.dynamic_energy_threshold = True
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            logger.info("Wake word detector ready for: '%s'", self.wake_phrase)
            print("  ✅  Wake word: \"{}\"".format(self.wake_phrase))
        except ImportError:
            logger.warning("speech_recognition not found — wake word disabled.")

    def listen_for_wake_word(self, timeout=3):
        """Block until wake word detected. Returns True/False."""
        if not self.sr:
            return True   # pass-through if not installed
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=4
                )
            text = self.recognizer.recognize_google(audio).lower()
            logger.debug("Wake candidate: '%s'", text)
            if self._matches(text):
                logger.info("Wake word detected: '%s'", text)
                return True
            return False
        except self.sr.WaitTimeoutError:
            return False
        except self.sr.UnknownValueError:
            return False
        except Exception as e:
            logger.debug("Wake word error: %s", e)
            return False

    def _matches(self, text):
        if self.wake_phrase in text:
            return True
        return any(alias in text for alias in ALIASES)
