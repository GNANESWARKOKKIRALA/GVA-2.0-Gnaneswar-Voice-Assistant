"""
GVA 2.0 - Helper Utilities
"""

import re
import datetime


def normalize_text(text):
    """Lowercase, strip, collapse spaces."""
    return re.sub(r"\s+", " ", text.strip().lower())


def extract_keywords(text):
    STOPWORDS = {
        "the", "and", "for", "that", "this", "with", "from",
        "have", "will", "what", "your", "about", "can", "just", "into"
    }
    words = re.findall(r"\b[a-z]{3,}\b", normalize_text(text))
    return [w for w in words if w not in STOPWORDS]


def current_time_str():
    return datetime.datetime.now().strftime("%I:%M %p")


def current_date_str():
    return datetime.datetime.now().strftime("%A, %B %d, %Y")


def current_datetime_str():
    return datetime.datetime.now().strftime("%A, %B %d %Y at %I:%M %p")


def truncate(text, max_len=200):
    return text if len(text) <= max_len else text[:max_len] + "..."


def safe_get(d, *keys, **kwargs):
    default = kwargs.get("default", None)
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k, default)
    return d
