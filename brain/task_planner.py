"""
GVA 2.0 - Task Planner
Converts a high-level workflow name into an ordered list of executable steps.
"""

import json
from typing import List, Dict, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

# ── Built-in workflow templates ────────────────────────────────────────────
# Each step: {"action": str, "params": dict, "description": str}
WORKFLOW_TEMPLATES = {
    "coding_session": [
        {"action": "speak",        "params": {"text": "Starting your coding session!"},           "description": "Announce start"},
        {"action": "open_app",     "params": {"app": "code"},                                     "description": "Open VS Code"},
        {"action": "open_website", "params": {"url": "github.com"},                               "description": "Open GitHub"},
        {"action": "open_website", "params": {"url": "stackoverflow.com"},                        "description": "Open Stack Overflow"},
        {"action": "speak",        "params": {"text": "VS Code, GitHub and Stack Overflow are ready. Happy coding!"}, "description": "Done"},
    ],
    "work_session": [
        {"action": "speak",        "params": {"text": "Starting work session!"},                  "description": "Announce"},
        {"action": "open_website", "params": {"url": "gmail.com"},                                "description": "Open Gmail"},
        {"action": "open_website", "params": {"url": "calendar.google.com"},                      "description": "Open Calendar"},
        {"action": "open_app",     "params": {"app": "code"},                                     "description": "Open VS Code"},
        {"action": "speak",        "params": {"text": "Work session ready. Let's get things done!"}, "description": "Done"},
    ],
    "morning_routine": [
        {"action": "get_time",     "params": {},                                                   "description": "Tell time"},
        {"action": "speak",        "params": {"text": "Good morning! Let me get your briefing."},  "description": "Greet"},
        {"action": "get_weather",  "params": {},                                                   "description": "Weather"},
        {"action": "read_news",    "params": {"count": 3},                                         "description": "Top headlines"},
        {"action": "speak",        "params": {"text": "That is your morning briefing. Have a great day!"}, "description": "Sign off"},
    ],
    "night_routine": [
        {"action": "speak",        "params": {"text": "Winding down for the night."},              "description": "Start"},
        {"action": "speak",        "params": {"text": "Make sure to get 7 to 9 hours of sleep for full recovery."}, "description": "Sleep tip"},
        {"action": "speak",        "params": {"text": "Goodnight! Sweet dreams."},                 "description": "Goodnight"},
    ],
    "workout_session": [
        {"action": "speak",        "params": {"text": "Starting workout session! Let us get it!"},  "description": "Motivate"},
        {"action": "open_website", "params": {"url": "youtube.com/results?search_query=workout+pump+music"}, "description": "Workout music"},
        {"action": "speak",        "params": {"text": "Workout music is playing. Crush it!"},       "description": "Go"},
    ],
    "study_session": [
        {"action": "speak",        "params": {"text": "Study session starting. Time to focus!"},   "description": "Focus"},
        {"action": "open_website", "params": {"url": "youtube.com/results?search_query=lofi+study+music"}, "description": "Lo-fi music"},
        {"action": "open_website", "params": {"url": "notion.so"},                                 "description": "Open Notion"},
        {"action": "speak",        "params": {"text": "Lo-fi music and Notion are ready. Study hard!"}, "description": "Done"},
    ],
    "generic_session": [
        {"action": "speak", "params": {"text": "Session started. What would you like to do?"}, "description": "Start"},
    ],
}  # type: Dict[str, List[dict]]


class TaskPlanner(object):
    """
    Returns an ordered list of execution steps for a given workflow.
    Custom JSON workflows in data/workflows/ are auto-loaded.
    """

    def __init__(self, settings):
        self.settings = settings
        self._custom  = {}  # type: Dict[str, List[dict]]
        self._load_custom_workflows()
        logger.info("Task planner ready. %d built-in + %d custom workflows.",
                    len(WORKFLOW_TEMPLATES), len(self._custom))

    def plan(self, intent):
        """Return steps list for the given intent dict."""
        name = intent.get("workflow") or "generic_session"
        steps = (
            self._custom.get(name)
            or WORKFLOW_TEMPLATES.get(name)
            or WORKFLOW_TEMPLATES["generic_session"]
        )
        logger.info("Plan '%s': %d steps", name, len(steps))
        return steps

    def register_workflow(self, name, steps):
        """Register a workflow at runtime."""
        self._custom[name] = steps
        logger.info("Custom workflow registered: '%s'", name)

    def list_workflows(self):
        # type: () -> List[str]
        return sorted(set(list(WORKFLOW_TEMPLATES.keys()) + list(self._custom.keys())))

    def _load_custom_workflows(self):
        wf_dir = self.settings.WORKFLOW_DIR
        if not wf_dir.exists():
            return
        for f in wf_dir.glob("*.json"):
            try:
                with open(str(f)) as fp:
                    data = json.load(fp)
                self._custom[f.stem] = data.get("steps", [])
                logger.debug("Loaded custom workflow: '%s'", f.stem)
            except Exception as e:
                logger.error("Failed to load workflow %s: %s", f, e)
