"""
GVA 2.0 - Gnaneswar Voice Assistant
Main entry point.

Run modes:
  python main.py                  -> voice mode (needs microphone)
  python main.py --mode text      -> keyboard input (no mic needed)
  python main.py --mode demo      -> automated demo
  python main.py --no-wake-word   -> skip "Hey GVA" and listen directly
"""

import sys
import argparse
from utils.logger import get_logger
from assistant import GVAAssistant

logger = get_logger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="GVA 2.0 - Gnaneswar Voice Assistant")
    parser.add_argument(
        "--mode",
        choices=["voice", "text", "demo"],
        default="voice",
        help="Run mode: voice (default), text (keyboard), demo (auto)"
    )
    parser.add_argument(
        "--no-wake-word",
        action="store_true",
        help="Skip wake word and listen continuously"
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging verbosity"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print("""
╔══════════════════════════════════════════════════════════════╗
║          GVA 2.0  -  Gnaneswar Voice Assistant              ║
║            Powered by Groq  (llama-3.3-70b)                 ║
║                  Autonomous AI Agent                        ║
╚══════════════════════════════════════════════════════════════╝
    """)

    try:
        assistant = GVAAssistant(
            mode=args.mode,
            use_wake_word=not args.no_wake_word,
            log_level=args.log_level
        )
        assistant.start()

    except KeyboardInterrupt:
        print("\n\n👋  GVA 2.0 shutting down. Goodbye!")
        sys.exit(0)
    except Exception as e:
        logger.critical("Fatal error: %s", e, exc_info=True)
        print("\n❌  Fatal error: {}".format(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
