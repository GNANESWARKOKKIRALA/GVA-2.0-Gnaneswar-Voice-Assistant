"""
GVA 2.0 - Memory Manager
Natural-language interface for storing and querying user facts.
"""

import re
from typing import Optional, Dict, List
from utils.logger import get_logger
from utils.helpers import normalize_text
from memory.database import Database

logger = get_logger(__name__)

# Patterns that match "store a fact" utterances
STORE_PATTERNS = [
    # "my name is Gnaneswar"
    (
        r"my (name|age|city|location|country|job|favorite \w+|hobby|workout|language|email) is (.+)",
        lambda m: (m.group(1).strip(), m.group(2).strip())
    ),
    # "remember that my pet is a dog"
    (
        r"remember (?:that )?(?:my )?(.+?) is (.+)",
        lambda m: (m.group(1).strip(), m.group(2).strip())
    ),
    # "save my goal as lose 10 kg"
    (
        r"save (?:my )?(.+?) as (.+)",
        lambda m: (m.group(1).strip(), m.group(2).strip())
    ),
    # "I like Python"
    (
        r"i (?:really )?(?:like|love|enjoy|prefer) (.+)",
        lambda m: ("preference", m.group(1).strip())
    ),
]

# Patterns that match "query a fact" utterances
QUERY_PATTERNS = [
    r"what (?:is|are|was) my (.+?)[\?\.]*$",
    r"(?:do you remember|recall|what did i (?:tell|say) (?:you )?about) my (.+?)[\?\.]*$",
]


class MemoryManager(object):
    """
    Stores and retrieves facts using natural language.
    Backed by SQLite via Database.
    """

    def __init__(self, settings):
        self.settings = settings
        self.db = Database(settings.MEMORY_DB)
        logger.info("Memory manager ready.")

    # ──────────────────────────────────────────────────────────────────
    # Natural language interface
    # ──────────────────────────────────────────────────────────────────

    def store_from_utterance(self, text):
        """Extract and persist a fact from a natural sentence."""
        norm = normalize_text(text)
        for pattern, extractor in STORE_PATTERNS:
            m = re.search(pattern, norm, re.IGNORECASE)
            if m:
                try:
                    key, value = extractor(m)
                    self.set(key, value)
                    return "Got it! I will remember that your {} is {}.".format(key, value)
                except Exception:
                    continue
        return (
            "I want to remember that, but I am not sure what to save. "
            "Try saying: My name is ... or Remember that my city is ..."
        )

    def query_from_utterance(self, text):
        """Answer a memory question from natural language."""
        norm = normalize_text(text)
        for pattern in QUERY_PATTERNS:
            m = re.search(pattern, norm, re.IGNORECASE)
            if m:
                key = m.group(1).strip()
                value = self.get(key)
                if value:
                    return "Your {} is {}.".format(key, value)
                return "I do not have anything stored for {}.".format(key)
        # Fuzzy search through all facts
        facts = self.db.get_all_facts()
        for k, v in facts.items():
            if k in norm or norm in k:
                return "Your {} is {}.".format(k, v)
        return "I do not recall anything matching that. Try asking more specifically."

    # ──────────────────────────────────────────────────────────────────
    # Direct key-value store
    # ──────────────────────────────────────────────────────────────────

    def set(self, key, value):
        self.db.set_fact(key.lower().strip(), str(value).strip())
        logger.debug("Memory: SET %s = %s", key, value)

    def get(self, key):
        # type: (str) -> Optional[str]
        return self.db.get_fact(key.lower().strip())

    def delete(self, key):
        self.db.delete_fact(key)

    def get_user_facts(self):
        # type: () -> Dict[str, str]
        return self.db.get_all_facts()

    # ──────────────────────────────────────────────────────────────────
    # Preferences
    # ──────────────────────────────────────────────────────────────────

    def set_preference(self, key, value):
        self.db.set_preference(key, value)

    def get_preference(self, key, default=None):
        return self.db.get_preference(key, default)

    # ──────────────────────────────────────────────────────────────────
    # Conversation log
    # ──────────────────────────────────────────────────────────────────

    def log_message(self, role, content):
        self.db.add_message(role, content)

    def get_recent_history(self, n=10):
        # type: (int) -> List[dict]
        return self.db.get_recent_messages(n)
