"""
GVA 2.0 - Greeting Plugin
Handles hello / goodbye and basic identity questions.
"""

import random
from typing import Optional
from plugins import BasePlugin
from utils.helpers import current_time_str

logger_name = "plugins.greeting"

GREETINGS = [
    "Hello! How can I help you today?",
    "Hey there! What can I do for you?",
    "Hi! I am ready to assist. What is on your mind?",
    "Good to hear from you! How can I help?",
]

FAREWELLS = [
    "Goodbye! Have a wonderful day!",
    "See you later! Take care!",
    "Bye! I will be here whenever you need me.",
    "Farewell! It was great chatting with you.",
]


class GreetingPlugin(BasePlugin):
    name         = "greeting_plugin"
    intent_types = ["greeting", "farewell"]

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        itype = intent.get("type")

        if itype == "greeting":
            name = self.memory.get("name") if self.memory else None
            msg  = random.choice(GREETINGS)
            if name:
                msg = "Hello {}! {}".format(name.title(), msg)
            return msg

        if itype == "farewell":
            return random.choice(FAREWELLS)

        return None
