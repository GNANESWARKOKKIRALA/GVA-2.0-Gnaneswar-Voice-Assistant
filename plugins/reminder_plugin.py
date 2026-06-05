"""
GVA 2.0 - Reminder Plugin
Set, list and auto-trigger time-based reminders.
Background thread checks every 15 seconds.
"""

import re
import threading
import time
from datetime import datetime, timedelta
from typing import Optional, List
from plugins import BasePlugin
from utils.logger import get_logger

logger = get_logger(__name__)


class ReminderPlugin(BasePlugin):
    name         = "reminder_plugin"
    intent_types = ["reminder"]

    def __init__(self, settings, memory=None):
        super(ReminderPlugin, self).__init__(settings, memory)
        self._reminders = []  # type: List[dict]
        self._lock      = threading.Lock()
        self._start_checker()

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        text = raw_text.lower()

        if any(w in text for w in ("list", "show", "what reminders", "my reminders")):
            return self._list_reminders()

        if any(w in text for w in ("clear all", "delete all", "remove all")):
            return self._clear_all()

        return self._parse_and_set(raw_text)

    # ──────────────────────────────────────────────────────────────────
    # Parsing
    # ──────────────────────────────────────────────────────────────────

    def _parse_and_set(self, text):
        now        = datetime.now()
        remind_at  = None
        message    = None

        # "in X minutes/hours"
        m = re.search(r"in (\d+)\s*(minute|minutes|hour|hours|second|seconds)", text, re.IGNORECASE)
        if m:
            amount = int(m.group(1))
            unit   = m.group(2).lower()
            if "hour" in unit:
                remind_at = now + timedelta(hours=amount)
            elif "minute" in unit:
                remind_at = now + timedelta(minutes=amount)
            else:
                remind_at = now + timedelta(seconds=amount)

        # "at HH:MM [am/pm]"
        if not remind_at:
            tm = re.search(r"at\s+(\d{1,2}):(\d{2})(?:\s*(am|pm))?", text, re.IGNORECASE)
            if tm:
                hour   = int(tm.group(1))
                minute = int(tm.group(2))
                ampm   = (tm.group(3) or "").lower()
                if ampm == "pm" and hour < 12:
                    hour += 12
                elif ampm == "am" and hour == 12:
                    hour = 0
                remind_at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                if remind_at <= now:
                    remind_at += timedelta(days=1)

        # Extract message: "to/about ..."
        msg_m = re.search(r"\b(?:to|about)\s+(.+?)(?:\s+in\s+|\s+at\s+|$)", text, re.IGNORECASE)
        message = msg_m.group(1).strip() if msg_m else "reminder"

        if not remind_at:
            return (
                "I could not figure out when to remind you. "
                "Try: Remind me in 5 minutes to call John, "
                "or Remind me at 3:00 PM to take medicine."
            )

        with self._lock:
            self._reminders.append({
                "message":   message,
                "remind_at": remind_at,
                "triggered": False,
            })

        delta = remind_at - now
        mins  = max(1, int(delta.total_seconds() // 60))
        return "Got it! I will remind you to {} in {} minute{}.".format(
            message, mins, "s" if mins != 1 else ""
        )

    # ──────────────────────────────────────────────────────────────────
    # Management
    # ──────────────────────────────────────────────────────────────────

    def _list_reminders(self):
        with self._lock:
            pending = [r for r in self._reminders if not r["triggered"]]
        if not pending:
            return "You have no pending reminders."
        items = [
            "{} at {}".format(r["message"], r["remind_at"].strftime("%I:%M %p"))
            for r in pending
        ]
        return "Pending reminders: " + "; ".join(items) + "."

    def _clear_all(self):
        with self._lock:
            count = sum(1 for r in self._reminders if not r["triggered"])
            self._reminders = []
        return "Cleared {} reminder{}.".format(count, "s" if count != 1 else "")

    # ──────────────────────────────────────────────────────────────────
    # Background checker
    # ──────────────────────────────────────────────────────────────────

    def _start_checker(self):
        t = threading.Thread(target=self._checker_loop, daemon=True)
        t.start()

    def _checker_loop(self):
        while True:
            now = datetime.now()
            with self._lock:
                for r in self._reminders:
                    if not r["triggered"] and r["remind_at"] <= now:
                        r["triggered"] = True
                        print("\n\n⏰  REMINDER: {}\n".format(r["message"]))
                        logger.info("Reminder triggered: %s", r["message"])
            time.sleep(15)
