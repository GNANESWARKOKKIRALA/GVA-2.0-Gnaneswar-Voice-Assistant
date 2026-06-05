"""
GVA 2.0 - Command Executor
Executes individual system-level actions.
"""

import os
import sys
import subprocess
import webbrowser
import platform
from typing import Optional
from utils.logger import get_logger
from utils.helpers import current_time_str, current_date_str

logger = get_logger(__name__)

# ── Full website map - spoken name -> real URL ─────────────────────────────
SITE_MAP = {
    "youtube":       "https://www.youtube.com",
    "google":        "https://www.google.com",
    "github":        "https://www.github.com",
    "facebook":      "https://www.facebook.com",
    "instagram":     "https://www.instagram.com",
    "twitter":       "https://www.twitter.com",
    "netflix":       "https://www.netflix.com",
    "spotify":       "https://www.spotify.com",
    "whatsapp":      "https://web.whatsapp.com",
    "gmail":         "https://mail.google.com",
    "linkedin":      "https://www.linkedin.com",
    "stackoverflow": "https://www.stackoverflow.com",
    "reddit":        "https://www.reddit.com",
    "amazon":        "https://www.amazon.com",
    "wikipedia":     "https://www.wikipedia.org",
    "twitch":        "https://www.twitch.tv",
    "discord":       "https://www.discord.com",
    "telegram":      "https://web.telegram.org",
    "pinterest":     "https://www.pinterest.com",
    "snapchat":      "https://www.snapchat.com",
    "tiktok":        "https://www.tiktok.com",
    "zoom":          "https://www.zoom.us",
    "notion":        "https://www.notion.so",
    "figma":         "https://www.figma.com",
    "canva":         "https://www.canva.com",
    "chatgpt":       "https://chat.openai.com",
    "openai":        "https://www.openai.com",
    "medium":        "https://www.medium.com",
    "kaggle":        "https://www.kaggle.com",
    "hashnode":      "https://www.hashnode.com",
    "calendar":      "https://calendar.google.com",
    "drive":         "https://drive.google.com",
    "docs":          "https://docs.google.com",
    "maps":          "https://maps.google.com",
    "translate":     "https://translate.google.com",
}


class CommandExecutor(object):
    """
    Maps action strings to system operations.
    Every handler returns a human-readable response string.
    """

    def __init__(self, settings):
        self.settings = settings
        self._handlers = {
            "time":         self._cmd_time,
            "date":         self._cmd_date,
            "get_time":     self._cmd_time,
            "get_date":     self._cmd_date,
            "sysinfo":      self._cmd_sysinfo,
            "open_app":     self._cmd_open_app,
            "open_website": self._cmd_open_website,
            "search":       self._cmd_search,
            "create_file":  self._cmd_create_file,
            "play_music":   self._cmd_play_music,
            "get_weather":  self._cmd_weather_stub,
            "read_news":    self._cmd_news_stub,
            "speak":        self._cmd_speak_pass,
        }
        logger.info("Command executor ready.")

    # ──────────────────────────────────────────────────────────────────
    # Public
    # ──────────────────────────────────────────────────────────────────

    def execute(self, intent):
        """Execute based on intent dict. Returns response string."""
        action  = intent.get("action") or intent.get("type", "")
        subject = intent.get("subject")
        params  = intent.get("params", {}) or {}

        handler = self._handlers.get(action)
        if handler:
            try:
                return handler(subject=subject, params=params, intent=intent)
            except Exception as e:
                logger.error("Command '%s' failed: %s", action, e, exc_info=True)
                return "I tried to {} but something went wrong.".format(
                    action.replace("_", " ")
                )
        logger.warning("No handler for action '%s'", action)
        return "I do not know how to handle: {}".format(action)

    def execute_step(self, step):
        """Execute a single workflow step dict."""
        params = step.get("params", {}) or {}
        return self.execute({
            "action":  step.get("action"),
            "subject": params.get("url") or params.get("app"),
            "params":  params,
        })

    # ──────────────────────────────────────────────────────────────────
    # Handlers
    # ──────────────────────────────────────────────────────────────────

    def _cmd_time(self, **_):
        return "The current time is {}.".format(current_time_str())

    def _cmd_date(self, **_):
        return "Today is {}.".format(current_date_str())

    def _cmd_sysinfo(self, **_):
        try:
            import psutil
            cpu  = psutil.cpu_percent(interval=0.5)
            ram  = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            return (
                "System info: CPU is {:.0f} percent. "
                "RAM usage is {:.0f} percent, {} GB used of {} GB. "
                "Disk is {:.0f} percent used.".format(
                    cpu,
                    ram.percent,
                    ram.used  // (1024 ** 3),
                    ram.total // (1024 ** 3),
                    disk.percent,
                )
            )
        except ImportError:
            uname = platform.uname()
            return "Running {} {} on {}.".format(
                uname.system, uname.release, uname.machine
            )

    def _cmd_open_app(self, subject=None, params=None, **_):
        params = params or {}
        app = params.get("app") or subject or ""

        APP_MAP = {
            "code":       ("code",          "VS Code"),
            "vs code":    ("code",          "VS Code"),
            "vscode":     ("code",          "VS Code"),
            "terminal":   ("",              "Terminal"),
            "notepad":    ("notepad",       "Notepad"),
            "calculator": ("calc",          "Calculator"),
            "chrome":     ("google-chrome", "Chrome"),
            "firefox":    ("firefox",       "Firefox"),
            "browser":    ("",              "Browser"),
            "word":       ("winword",       "Microsoft Word"),
            "excel":      ("excel",         "Microsoft Excel"),
            "powerpoint": ("powerpnt",      "PowerPoint"),
            "paint":      ("mspaint",       "Paint"),
            "vlc":        ("vlc",           "VLC"),
        }

        key = app.lower().strip()
        cmd, friendly = APP_MAP.get(key, (key, app.title()))

        try:
            if sys.platform == "win32":
                os.startfile(cmd or app)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-a", cmd or app])
            else:
                subprocess.Popen([cmd or app])
            return "Opening {}.".format(friendly)
        except FileNotFoundError:
            return "I could not find {} on your system.".format(friendly)
        except Exception as e:
            return "Failed to open {}: {}".format(friendly, e)

    def _cmd_open_website(self, subject=None, params=None, **_):
        params = params or {}
        url = params.get("url") or subject or ""
        url_lower = url.lower().strip()

        # Check spoken site name against SITE_MAP
        # e.g. subject = "youtube" -> opens https://www.youtube.com
        for name, full_url in SITE_MAP.items():
            if name in url_lower:
                webbrowser.open(full_url)
                logger.info("Opening site: %s -> %s", name, full_url)
                return "Opening {} for you.".format(name.title())

        # Handle normal URLs typed or spoken with .com etc
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        webbrowser.open(url)
        return "Opening {} in your browser.".format(url)

    def _cmd_search(self, subject=None, **_):
        query = subject or ""
        url = "https://www.google.com/search?q={}".format(
            query.replace(" ", "+")
        )
        webbrowser.open(url)
        return "Searching Google for: {}.".format(query)

    def _cmd_create_file(self, subject=None, params=None, **_):
        params = params or {}
        filename = params.get("name") or subject or "gva_note.txt"
        if not os.path.splitext(filename)[1]:
            filename += ".txt"
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        if not os.path.exists(desktop):
            desktop = os.path.expanduser("~")
        path = os.path.join(desktop, filename)
        try:
            with open(path, "w") as f:
                f.write("Created by GVA 2.0 on {}\n".format(current_date_str()))
            return "Created file {} on your Desktop.".format(filename)
        except Exception as e:
            logger.error("Create file error: %s", e)
            return "I could not create the file: {}".format(e)

    def _cmd_play_music(self, subject=None, **_):
        query = subject or "focus music"
        url = "https://www.youtube.com/results?search_query={}".format(
            query.replace(" ", "+")
        )
        webbrowser.open(url)
        return "Opening YouTube to search for {}.".format(query)

    def _cmd_weather_stub(self, **_):
        return "Let me check the weather for you via the weather plugin."

    def _cmd_news_stub(self, **_):
        return "Let me get the latest news via the news plugin."

    def _cmd_speak_pass(self, params=None, **_):
        """Workflow steps that just need to say something."""
        params = params or {}
        return params.get("text", "")