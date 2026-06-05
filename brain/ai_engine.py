"""
GVA 2.0 - AI Engine
Primary: Groq  (llama-3.3-70b-versatile)  - FREE & FAST
Fallback: OpenAI, Ollama (local)
"""

from typing import List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "You are GVA (Gnaneswar Voice Assistant), a smart and friendly AI voice assistant. "
    "Your responses will be read aloud, so:\n"
    "- Keep answers short and natural (2-4 sentences max unless the user needs detail).\n"
    "- Never use markdown, bullet points, asterisks, or special characters.\n"
    "- Speak conversationally, like a helpful friend.\n"
    "- If you know the user's name or preferences, use them.\n"
    "- Be concise but warm."
)


class AIEngine(object):
    """
    Sends user messages to Groq (or fallback LLM) and returns a spoken response.
    Maintains a rolling conversation window for context.
    """

    def __init__(self, settings, memory_manager=None):
        self.settings  = settings
        self.memory    = memory_manager
        self.provider  = settings.LLM_PROVIDER      # "groq" by default
        self.model     = settings.LLM_MODEL          # "llama-3.3-70b-versatile"
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE
        self.window    = settings.MEMORY_CONVERSATION_WINDOW
        self.history   = []   # type: List[dict]
        self._client   = None
        self._init_client()

    # ──────────────────────────────────────────────────────────────────
    # Init
    # ──────────────────────────────────────────────────────────────────

    def _init_client(self):
        try:
            if self.provider == "groq":
                from groq import Groq
                self._client = Groq(api_key=self.settings.GROQ_API_KEY)
                logger.info("AI engine: Groq / %s", self.model)
                print("  ✅  AI brain: Groq ({}) — FREE".format(self.model))

            elif self.provider == "openai":
                from openai import OpenAI
                self._client = OpenAI(api_key=self.settings.OPENAI_API_KEY)
                logger.info("AI engine: OpenAI / %s", self.model)
                print("  ✅  AI brain: OpenAI ({})".format(self.model))

            elif self.provider == "ollama":
                # Uses requests — no extra install
                logger.info("AI engine: Ollama / %s", self.model)
                print("  ✅  AI brain: Ollama ({}) — local".format(self.model))

            else:
                logger.warning("Unknown LLM provider '%s'. Using fallback.", self.provider)
                print("  ⚠️   No LLM provider configured — using built-in fallback responses.")

        except ImportError as e:
            logger.warning("LLM library not installed: %s", e)
            self._client = None
            print("  ⚠️   Groq library not found. Run: pip install groq")

    # ──────────────────────────────────────────────────────────────────
    # Public
    # ──────────────────────────────────────────────────────────────────

    def chat(self, user_message):
        """Send a message, return assistant reply string."""
        system = self._build_system_prompt()
        self.history.append({"role": "user", "content": user_message})
        self._trim_history()

        try:
            if self.provider == "groq" and self._client:
                response = self._chat_groq(system)
            elif self.provider == "openai" and self._client:
                response = self._chat_openai(system)
            elif self.provider == "ollama":
                response = self._chat_ollama(system)
            else:
                response = self._fallback(user_message)

            self.history.append({"role": "assistant", "content": response})
            return response

        except Exception as e:
            logger.error("AI engine error: %s", e, exc_info=True)
            return "I am having trouble reaching my AI brain right now. Please try again."

    def clear_history(self):
        """Reset conversation context."""
        self.history = []

    # ──────────────────────────────────────────────────────────────────
    # Providers
    # ──────────────────────────────────────────────────────────────────

    def _chat_groq(self, system):
        """Groq inference — fast, free."""
        messages = [{"role": "system", "content": system}] + self.history
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )
        return resp.choices[0].message.content.strip()

    def _chat_openai(self, system):
        messages = [{"role": "system", "content": system}] + self.history
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )
        return resp.choices[0].message.content.strip()

    def _chat_ollama(self, system):
        """Local Ollama — fully offline."""
        import requests
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}] + self.history,
            "stream": False,
        }
        resp = requests.post(
            "http://localhost:11434/api/chat",
            json=payload, timeout=30
        )
        return resp.json()["message"]["content"].strip()

    def _fallback(self, text):
        """Basic responses when no LLM is available."""
        t = text.lower()
        if any(w in t for w in ("who are you", "what are you", "your name")):
            return "I am {}, your AI voice assistant.".format(self.settings.ASSISTANT_NAME)
        if "how are you" in t:
            return "I am running great and ready to help!"
        if any(w in t for w in ("thank", "thanks")):
            return "You are welcome! Anything else I can help with?"
        if "joke" in t:
            return "Why do programmers prefer dark mode? Because light attracts bugs!"
        return (
            "I heard you say: {}. "
            "To get full AI responses, please add your free Groq API key to the .env file. "
            "Visit console.groq.com to get one.".format(text)
        )

    # ──────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────

    def _build_system_prompt(self):
        prompt = SYSTEM_PROMPT
        if self.memory:
            facts = self.memory.get_user_facts()
            if facts:
                prompt += "\n\nKnown user facts:\n"
                prompt += "\n".join("- {}: {}".format(k, v) for k, v in facts.items())
        if self.settings.USER_NAME:
            prompt += "\n\nThe user's name is {}.".format(self.settings.USER_NAME)
        return prompt

    def _trim_history(self):
        max_msgs = self.window * 2
        if len(self.history) > max_msgs:
            self.history = self.history[-max_msgs:]
