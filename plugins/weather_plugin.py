"""
GVA 2.0 - Weather Plugin
Uses OpenWeatherMap free tier API.
Get a free key at: openweathermap.org/api
"""

import re
from typing import Optional
from plugins import BasePlugin
from utils.logger import get_logger

logger = get_logger(__name__)

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherPlugin(BasePlugin):
    name         = "weather_plugin"
    intent_types = ["weather"]

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        if not self.settings.WEATHER_API_KEY:
            return (
                "Weather plugin needs a free API key. "
                "Sign up at openweathermap.org, then add WEATHER_API_KEY to your .env file."
            )

        city = self._extract_city(raw_text)
        if not city and self.memory:
            city = self.memory.get("city") or self.memory.get("location")
        if not city:
            city = "Hyderabad"   # default

        try:
            import requests
            resp = requests.get(
                BASE_URL,
                params={
                    "q":     city,
                    "appid": self.settings.WEATHER_API_KEY,
                    "units": "metric",
                },
                timeout=5
            )
            resp.raise_for_status()
            data = resp.json()

            desc     = data["weather"][0]["description"]
            temp     = data["main"]["temp"]
            feels    = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            city_name = data["name"]

            return (
                "Weather in {}: {}. "
                "Temperature is {:.1f} degrees Celsius, feels like {:.1f}. "
                "Humidity is {} percent.".format(
                    city_name, desc, temp, feels, humidity
                )
            )
        except ImportError:
            return "Please install the requests library: pip install requests"
        except Exception as e:
            logger.error("Weather error: %s", e)
            return "I could not fetch the weather right now. Please try again."

    def _extract_city(self, text):
        # type: (str) -> Optional[str]
        m = re.search(r"\b(?:in|for|at)\s+([A-Za-z][A-Za-z\s]{1,30}?)(?:\?|$|\.)", text, re.IGNORECASE)
        return m.group(1).strip() if m else None
