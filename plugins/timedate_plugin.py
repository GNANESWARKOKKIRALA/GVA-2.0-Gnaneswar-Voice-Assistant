"""
GVA 2.0 - Time & Date Plugin
"""

from typing import Optional
from plugins import BasePlugin
from utils.helpers import current_time_str, current_date_str


class TimeDatePlugin(BasePlugin):
    name         = "timedate_plugin"
    intent_types = ["get_time", "get_date"]

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        itype = intent.get("type")
        if itype == "get_time":
            return "The current time is {}.".format(current_time_str())
        if itype == "get_date":
            return "Today is {}.".format(current_date_str())
        return None
