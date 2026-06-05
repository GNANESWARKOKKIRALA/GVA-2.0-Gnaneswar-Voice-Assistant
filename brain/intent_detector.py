"""
GVA 2.0 - Intent Detector
Fast regex-based classifier. No LLM needed for simple commands.
"""

import re
from typing import Optional, Tuple, List
from utils.logger import get_logger
from utils.helpers import normalize_text

logger = get_logger(__name__)

# ── Intent pattern table ───────────────────────────────────────────────────
# (intent_type, priority, [regex_patterns])
# Lower priority number = matched first
INTENT_PATTERNS = [
    # Greetings / farewell
    ("greeting",       10, [r"\b(hello|hi|hey|howdy|greetings|good morning|good evening)\b"]),
    ("farewell",       10, [r"\b(bye|goodbye|see you|exit|quit|stop|shut down|cya)\b"]),

    # Time / Date
    ("get_time",       20, [r"\b(what.?s the time|current time|tell me the time|what time is it)\b"]),
    ("get_date",       20, [r"\b(what.?s the date|today.?s date|what day is|current date|what is today)\b"]),

    # Memory
    ("memory_store",   30, [
        r"\b(remember|save|note|store|keep in mind)\b",
        r"my (name|age|city|location|favorite|hobby|workout|language|job) is",
    ]),
    ("memory_query",   30, [
        r"\b(what (is|are|was) my|do you remember|recall|what did i tell you|what did i say)\b",
    ]),

    # System commands
    ("open_app",       40, [
        r"\b(open|launch|start|run)\b.+\b(vs ?code|code|app|browser|terminal|notepad|calculator|chrome|firefox)\b"
    ]),

    # Websites - includes all popular site names spoken naturally
    ("open_website",   40, [
        r"\b(open|go to|visit|browse|navigate to)\b.+(\.com|\.org|\.net|\.io|website|site|youtube|google|facebook|instagram|twitter|github|netflix|spotify|whatsapp|gmail|linkedin|stackoverflow|reddit|amazon|wikipedia|twitch|discord|telegram|pinterest|tiktok|zoom|notion|figma|canva)\b",
    ]),

    ("search_web",     40, [r"\b(search|google|look up|find|search for)\b"]),
    ("system_info",    40, [r"\b(system info|cpu|ram|memory usage|disk usage|battery|specs)\b"]),
    ("create_file",    40, [r"\b(create|make|write)\b.+\b(file|document|note|txt)\b"]),
    ("play_music",     40, [r"\b(play|start).+(music|song|playlist|youtube|spotify)\b"]),

    # Automation workflows
    ("automation",     50, [
        r"\b(start|begin|kick off)\b.+\b(session|workflow|routine|mode)\b",
        r"\b(coding session|work session|morning routine|night routine|workout session|study session)\b",
    ]),

    # Plugins
    ("weather",        60, [r"\b(weather|temperature|forecast|rain|sunny|snow|humidity|wind)\b"]),
    ("news",           60, [r"\b(news|headlines|latest news|top stories|what.?s happening)\b"]),
    ("fitness",        60, [r"\b(workout|exercise|fitness|gym|calories|push.?up|squat|chest day|leg day)\b"]),
    ("reminder",       60, [r"\b(remind|reminder|alarm|alert|notify me)\b"]),
    ("calendar",       60, [r"\b(calendar|schedule|appointment|event|meeting)\b"]),

    # Conversational fallback
    ("conversation",   99, [r".*"]),
]

# Workflow keyword -> workflow name
WORKFLOW_MAP = {
    "coding session":  "coding_session",
    "work session":    "work_session",
    "morning routine": "morning_routine",
    "night routine":   "night_routine",
    "workout session": "workout_session",
    "study session":   "study_session",
}

# Intent types that map to CommandExecutor actions
SYSTEM_ACTION_MAP = {
    "get_time":     "time",
    "get_date":     "date",
    "system_info":  "sysinfo",
    "open_app":     "open_app",
    "open_website": "open_website",
    "search_web":   "search",
    "create_file":  "create_file",
    "play_music":   "play_music",
}

# Intents that require multi-step agent planning
PLANNING_INTENTS = {"automation"}

# All known website names GVA understands by voice
KNOWN_SITES = [
    "youtube", "google", "github", "facebook", "instagram",
    "twitter", "netflix", "spotify", "whatsapp", "gmail",
    "linkedin", "stackoverflow", "reddit", "amazon", "wikipedia",
    "twitch", "discord", "telegram", "pinterest", "snapchat",
    "tiktok", "zoom", "notion", "figma", "canva", "chatgpt",
    "openai", "medium", "hashnode", "dev", "kaggle",
]


class IntentDetector(object):
    """
    Classifies user text into a structured intent dict.

    Output shape:
    {
        "type"             : str,
        "raw"              : str,
        "confidence"       : float,
        "requires_planning": bool,
        "workflow"         : str | None,
        "action"           : str | None,
        "subject"          : str | None,
    }
    """

    def __init__(self, settings):
        self.settings  = settings
        self._compiled = self._compile()
        logger.info("Intent detector ready (%d intent types).", len(INTENT_PATTERNS))

    def detect(self, text):
        norm = normalize_text(text)
        intent_type, confidence = self._match(norm)

        result = {
            "type":              intent_type,
            "raw":               text,
            "confidence":        confidence,
            "requires_planning": intent_type in PLANNING_INTENTS,
            "workflow":          self._extract_workflow(norm) if intent_type == "automation" else None,
            "action":            SYSTEM_ACTION_MAP.get(intent_type),
            "subject":           self._extract_subject(intent_type, norm),
        }
        logger.debug("Intent: %s", result)
        return result

    # ──────────────────────────────────────────────────────────────────
    # Internal
    # ──────────────────────────────────────────────────────────────────

    def _compile(self):
        compiled = []
        for itype, priority, patterns in INTENT_PATTERNS:
            compiled.append(
                (itype, priority, [re.compile(p, re.IGNORECASE) for p in patterns])
            )
        return compiled

    def _match(self, text):
        # type: (str) -> Tuple[str, float]
        matches = []
        for itype, priority, patterns in self._compiled:
            for pat in patterns:
                if pat.search(text):
                    matches.append((priority, itype))
                    break
        if not matches:
            return "conversation", 0.5
        matches.sort(key=lambda x: x[0])
        best_priority, best_type = matches[0]
        confidence = max(0.5, 1.0 - best_priority / 200.0)
        return best_type, round(confidence, 2)

    def _extract_workflow(self, text):
        # type: (str) -> str
        for phrase, name in WORKFLOW_MAP.items():
            if phrase in text:
                return name
        return "generic_session"

    def _extract_subject(self, intent_type, text):
        # type: (str, str) -> Optional[str]

        if intent_type == "open_website":
            # Check spoken site names first e.g. "open youtube", "open gmail"
            for site in KNOWN_SITES:
                if site in text:
                    return site
            # Check typed URLs e.g. "open youtube.com"
            m = re.search(r"([\w\-]+\.(com|org|net|io|dev|ai)[\S]*)", text)
            return m.group(1) if m else None

        if intent_type == "open_app":
            m = re.search(r"\b(open|launch|start|run)\s+(\w[\w\s]+)", text)
            return m.group(2).strip() if m else None

        if intent_type == "search_web":
            m = re.search(r"\b(search|google|look up|find|search for)\s+(.+)", text)
            return m.group(2).strip() if m else None

        if intent_type == "create_file":
            m = re.search(r"\b(create|make|write)\s+(?:a\s+)?(?:file\s+)?(?:called\s+|named\s+)?(.+)", text)
            return m.group(2).strip() if m else "new_file.txt"

        return None