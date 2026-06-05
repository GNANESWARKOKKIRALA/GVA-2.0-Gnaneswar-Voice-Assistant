"""
GVA 2.0 - Calendar Plugin
Local JSON calendar. Add, list, and delete events by voice.
"""

import json
import re
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Optional, List
from plugins import BasePlugin
from utils.logger import get_logger

logger = get_logger(__name__)

DAYS_OF_WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


class CalendarPlugin(BasePlugin):
    name         = "calendar_plugin"
    intent_types = ["calendar"]

    def __init__(self, settings, memory=None):
        super(CalendarPlugin, self).__init__(settings, memory)
        self._file   = Path(str(settings.DATA_DIR)) / "calendar.json"
        self._events = self._load()

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        text = raw_text.lower()

        if any(w in text for w in ("add", "create", "schedule", "book", "set")):
            return self._add_event(raw_text)
        if any(w in text for w in ("list", "show", "today", "upcoming", "what")):
            return self._list_events(text)
        if any(w in text for w in ("delete", "remove", "cancel")):
            return self._delete_event(raw_text)

        return None

    # ──────────────────────────────────────────────────────────────────
    # Handlers
    # ──────────────────────────────────────────────────────────────────

    def _add_event(self, text):
        title      = self._extract_title(text)
        event_date = self._extract_date(text) or date.today().isoformat()
        self._events.append({
            "title":   title,
            "date":    event_date,
            "created": datetime.now().isoformat(),
        })
        self._save()
        return "Added event: {} on {}.".format(title, event_date)

    def _list_events(self, text):
        today = date.today().isoformat()
        if "today" in text:
            events = [e for e in self._events if e["date"] == today]
            label  = "today"
        else:
            events = sorted(self._events, key=lambda e: e["date"])[:5]
            label  = "upcoming"

        if not events:
            return "No {} events found.".format(label)

        lines = ["{}: {}".format(e["date"], e["title"]) for e in events]
        return "Your {} events: ".format(label) + ". ".join(lines) + "."

    def _delete_event(self, text):
        keyword = self._extract_title(text).lower()
        before  = len(self._events)
        self._events = [e for e in self._events if keyword not in e["title"].lower()]
        removed = before - len(self._events)
        self._save()
        return "Removed {} event{} matching {}.".format(
            removed, "s" if removed != 1 else "", keyword
        )

    # ──────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────

    def _extract_title(self, text):
        patterns = [
            r"(?:add|schedule|create|book)\s+(?:a\s+)?(?:event|meeting|appointment)?\s+(?:called|named|for|about)?\s*[\"']?(.+?)[\"']?\s*(?:on|at|$)",
            r"(?:add|schedule|create)\s+(.+?)\s+(?:on|at|for)",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1).strip().title()
        return "New Event"

    def _extract_date(self, text):
        # type: (str) -> Optional[str]
        today = date.today()
        if "tomorrow" in text:
            return (today + timedelta(days=1)).isoformat()
        if "today" in text:
            return today.isoformat()
        for i, day in enumerate(DAYS_OF_WEEK):
            if day in text.lower():
                days_ahead = (i - today.weekday()) % 7 or 7
                return (today + timedelta(days=days_ahead)).isoformat()
        return None

    def _load(self):
        # type: () -> List[dict]
        if self._file.exists():
            try:
                return json.loads(self._file.read_text())
            except Exception:
                return []
        return []

    def _save(self):
        self._file.write_text(json.dumps(self._events, indent=2))
