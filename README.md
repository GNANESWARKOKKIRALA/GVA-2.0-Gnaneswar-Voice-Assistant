# GVA 2.0 — Gnaneswar Voice Assistant
### Autonomous AI Voice Agent | Powered by Groq (FREE) | Python 3.8+

---

## Quick Start (3 steps)

```bash
# 1. Install libraries
pip install -r requirements.txt

# 2. Set up your free API key
cp .env.example .env
# Edit .env -> add your GROQ_API_KEY (free at console.groq.com)

# 3. Run
python main.py --mode text      # keyboard mode (no mic needed)
python main.py                  # full voice mode
python main.py --mode demo      # automated demo
python main.py --no-wake-word   # voice without "Hey GVA"
```

---

## Project Structure

```
GVA_2.0/
├── main.py                 Entry point
├── assistant.py            Core orchestrator (pipeline)
├── .env.example            Config template -> copy to .env
├── requirements.txt
│
├── config/
│   └── settings.py         All settings from .env
│
├── voice/
│   ├── speech_to_text.py   STT: Google / Whisper / Vosk
│   ├── text_to_speech.py   TTS: pyttsx3 / gTTS
│   └── wake_word.py        "Hey GVA" detector
│
├── brain/
│   ├── ai_engine.py        Groq LLM integration (llama-3.3-70b)
│   ├── intent_detector.py  Fast regex intent classification
│   └── task_planner.py     Multi-step workflow planning
│
├── execution/
│   ├── command_executor.py System actions (apps, files, search)
│   └── automation_engine.py Runs workflow step lists
│
├── memory/
│   ├── memory_manager.py   Natural language store/recall
│   └── database.py         SQLite persistence
│
├── plugins/
│   ├── __init__.py         BasePlugin + auto-discovery registry
│   ├── greeting_plugin.py  Hello/goodbye
│   ├── timedate_plugin.py  Time and date
│   ├── weather_plugin.py   OpenWeatherMap (free)
│   ├── news_plugin.py      NewsAPI (free)
│   ├── fitness_plugin.py   Workout plans and tips
│   ├── reminder_plugin.py  Timed reminders (background thread)
│   └── calendar_plugin.py  Local JSON calendar
│
├── agent/
│   ├── agent_controller.py Plan -> execute orchestration
│   └── workflow_manager.py Custom workflow CRUD
│
├── utils/
│   ├── logger.py           Rotating file + console log
│   └── helpers.py          Shared utilities
│
└── data/
    └── workflows/          Custom JSON workflow files
```

---

## AI Pipeline

```
You speak / type
      |
  Wake Word ("Hey GVA")
      |
  Speech -> Text  (Google free / Whisper / Vosk)
      |
  Intent Detector  (regex fast-path)
      |
  Router
  |-- Plugin     (greeting, time, weather, news, fitness, reminder, calendar)
  |-- Agent      (multi-step workflows: coding session, morning routine...)
  |-- Executor   (open app, open website, search, system info, create file)
  |-- AI Engine  (Groq llama-3.3-70b for conversational answers)
      |
  Text Response
      |
  Text -> Speech  (pyttsx3 offline / gTTS)
      |
  Speaker
```

---

## Example Commands

### Time & System
```
What time is it?
What is today's date?
Show system information
```

### Memory
```
My name is Gnaneswar
My favorite workout is chest day
My city is Hyderabad
What is my name?
What is my favorite workout?
Do you remember my city?
```

### Open Apps & Websites
```
Open VS Code
Open GitHub
Open youtube.com
Search for Python tutorials
Play focus music
Create a file called notes
```

### Automation Workflows (multi-step)
```
Start my coding session      -> opens VS Code + GitHub + Stack Overflow
Start my work session        -> opens Gmail + Calendar + VS Code
Start my morning routine     -> time + weather + top news
Start my workout session     -> motivate + opens YouTube workout music
Start my study session       -> lo-fi music + Notion
Start my night routine       -> sleep tips + goodnight
```

### Plugins
```
What is the weather in Hyderabad?
Give me the latest news
Show me a chest day workout
Show me a leg day workout
Give me a fitness tip
Remind me in 30 minutes to drink water
Remind me at 6:00 PM to go for a walk
Show my upcoming events
Add meeting on Monday
```

### Conversational AI (Groq / free)
```
What is machine learning?
Explain Python decorators
Help me debug this error
Tell me a joke
What are the benefits of exercise?
How do I become a better programmer?
```

---

## Free API Keys

| Service | Where to get | Used for |
|---|---|---|
| Groq | console.groq.com | AI brain (REQUIRED) |
| OpenWeatherMap | openweathermap.org/api | Weather plugin |
| NewsAPI | newsapi.org | News plugin |

All three have generous free tiers. No credit card needed.

---

## Best Groq Models (free, 2026)

| Model | Best for |
|---|---|
| llama-3.3-70b-versatile | Best overall — recommended |
| llama3-8b-8192 | Fastest, simple questions |
| llama3-70b-8192 | Detailed answers |
| mixtral-8x7b-32768 | Long conversations |

Change `LLM_MODEL` in `.env` to switch.

---

## Add a Custom Plugin

Create `plugins/joke_plugin.py`:

```python
from plugins import BasePlugin

class JokePlugin(BasePlugin):
    name         = "joke_plugin"
    intent_types = ["joke"]   # add "joke" to IntentDetector too

    def handle(self, intent, raw_text):
        return "Why do programmers prefer dark mode? Because light attracts bugs!"
```

Restart GVA — it loads automatically. No registration needed.

---

## Add a Custom Workflow

Create `data/workflows/gym_session.json`:

```json
{
  "name": "gym_session",
  "steps": [
    {"action": "speak",        "params": {"text": "Gym session starting!"}, "description": "Start"},
    {"action": "open_website", "params": {"url": "youtube.com/results?search_query=gym+music"}, "description": "Music"},
    {"action": "speak",        "params": {"text": "Music is on. Let us go!"}, "description": "Go"}
  ]
}
```

Say: **"Start my gym session"** — it works automatically.

---

## Logs

All logs saved to `logs/gva.log` (rotating, max 5 MB).
