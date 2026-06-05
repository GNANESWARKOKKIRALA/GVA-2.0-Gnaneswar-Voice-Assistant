"""
GVA 2.0 - Core Assistant Orchestrator
Ties together every subsystem into one clean pipeline:
  listen -> understand -> plan -> execute -> respond -> speak
"""

import time
from utils.logger import get_logger
from config.settings import Settings
from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech
from voice.wake_word import WakeWordDetector
from brain.ai_engine import AIEngine
from brain.intent_detector import IntentDetector
from brain.task_planner import TaskPlanner
from execution.command_executor import CommandExecutor
from execution.automation_engine import AutomationEngine
from memory.memory_manager import MemoryManager
from agent.agent_controller import AgentController
from plugins import PluginRegistry

logger = get_logger(__name__)


class GVAAssistant(object):
    """
    Central brain of GVA 2.0.
    Initialises all modules and runs the main conversation loop.
    """

    def __init__(self, mode="voice", use_wake_word=True, log_level="INFO"):
        self.mode = mode
        self.use_wake_word = use_wake_word
        self.running = False

        print("\n⚙️   Initialising GVA 2.0 ...\n")

        # ── Config ────────────────────────────────────────────────────
        self.settings = Settings()
        warnings = self.settings.validate()
        for w in warnings:
            print("  ⚠️   {}".format(w))

        # ── Voice layer ───────────────────────────────────────────────
        print("  🎤  Loading voice engine ...")
        self.stt = SpeechToText(self.settings)
        self.tts = TextToSpeech(self.settings)
        self.wake_word = WakeWordDetector(self.settings) if use_wake_word else None

        # ── Memory ────────────────────────────────────────────────────
        print("  🧠  Loading memory ...")
        self.memory = MemoryManager(self.settings)

        # ── Brain ─────────────────────────────────────────────────────
        print("  🤖  Loading AI brain (Groq) ...")
        self.intent_detector = IntentDetector(self.settings)
        self.task_planner    = TaskPlanner(self.settings)
        self.ai_engine       = AIEngine(self.settings, self.memory)

        # ── Execution ─────────────────────────────────────────────────
        print("  ⚙️   Loading execution engine ...")
        self.executor   = CommandExecutor(self.settings)
        self.automation = AutomationEngine(self.settings, self.executor)

        # ── Agent ─────────────────────────────────────────────────────
        self.agent = AgentController(
            self.task_planner, self.executor, self.automation, self.memory
        )

        # ── Plugins ───────────────────────────────────────────────────
        print("  🔌  Loading plugins ...")
        self.plugins = PluginRegistry(self.settings, self.memory)
        self.plugins.load_all()

        print("\n✅  GVA 2.0 ready!\n")

    # ──────────────────────────────────────────────────────────────────
    # Start
    # ──────────────────────────────────────────────────────────────────

    def start(self):
        """Route to the correct run mode."""
        self.running = True
        self.tts.speak("GVA 2.0 online. How can I help you?")

        if self.mode == "demo":
            self._run_demo()
        elif self.mode == "text":
            self._run_text_mode()
        else:
            self._run_voice_mode()

    # ──────────────────────────────────────────────────────────────────
    # Run modes
    # ──────────────────────────────────────────────────────────────────

    def _run_voice_mode(self):
        logger.info("Voice mode started.")
        if self.use_wake_word:
            print('🎙️   Say "Hey GVA" to activate.\n')
        else:
            print("🎙️   Listening continuously ...\n")

        while self.running:
            try:
                if self.use_wake_word and self.wake_word:
                    if not self.wake_word.listen_for_wake_word():
                        continue
                    self.tts.speak("Yes, I am listening.")

                user_input = self.stt.listen()
                if user_input:
                    self._process(user_input)

            except KeyboardInterrupt:
                raise
            except Exception as e:
                logger.error("Voice loop error: %s", e, exc_info=True)
                self.tts.speak("Something went wrong. Please try again.")
                time.sleep(1)

    def _run_text_mode(self):
        logger.info("Text mode started.")
        print('⌨️   Type your commands. Type "exit" to quit.\n')

        while self.running:
            try:
                user_input = input("You: ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ("exit", "quit", "bye", "goodbye"):
                    self.tts.speak("Goodbye!")
                    self.running = False
                    break
                self._process(user_input)

            except KeyboardInterrupt:
                raise
            except EOFError:
                break

    def _run_demo(self):
        print("🎬  Running automated demo ...\n")
        demo_commands = [
            "Hello GVA",
            "What time is it?",
            "What is today's date?",
            "My name is Gnaneswar",
            "What is my name?",
            "Show system information",
            "Start my coding session",
            "What is machine learning?",
            "Goodbye",
        ]
        for cmd in demo_commands:
            print("\n📢  Demo: {}".format(cmd))
            time.sleep(0.5)
            self._process(cmd)
            time.sleep(1.5)
        print("\n✅  Demo complete.")

    # ──────────────────────────────────────────────────────────────────
    # Core pipeline
    # ──────────────────────────────────────────────────────────────────

    def _process(self, user_input):
        """Full pipeline: text in -> response out + spoken."""
        logger.info("Processing: '%s'", user_input)
        print("\n👤  You : {}".format(user_input))

        try:
            # 1. Detect intent
            intent = self.intent_detector.detect(user_input)

            # 2. Try plugins first (fast path)
            response = self.plugins.handle(intent, user_input)
            if response:
                self._respond(response)
                return

            # 3. Route by intent type
            itype = intent.get("type", "")

            if intent.get("requires_planning"):
                response = self.agent.execute(intent, user_input)

            elif itype == "memory_store":
                response = self.memory.store_from_utterance(user_input)

            elif itype == "memory_query":
                response = self.memory.query_from_utterance(user_input)

            elif itype in ("open_app", "open_website", "search_web",
                           "system_info", "create_file", "play_music"):
                response = self.executor.execute(intent)

            else:
                # Conversational AI via Groq
                response = self.ai_engine.chat(user_input)

            self._respond(response)

        except Exception as e:
            logger.error("Pipeline error: %s", e, exc_info=True)
            self._respond("I ran into a problem. Please try again.")

    def _respond(self, text):
        """Print + speak the response."""
        if not text:
            text = "I am not sure how to respond to that."
        print("🤖  GVA: {}\n".format(text))
        self.memory.log_message("assistant", text)
        self.tts.speak(text)
