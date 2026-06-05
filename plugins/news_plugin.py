"""
GVA 2.0 - News Plugin
Uses NewsAPI free tier.
Get a free key at: newsapi.org
"""

from typing import Optional
from plugins import BasePlugin
from utils.logger import get_logger

logger = get_logger(__name__)

BASE_URL = "https://newsapi.org/v2/top-headlines"


class NewsPlugin(BasePlugin):
    name         = "news_plugin"
    intent_types = ["news"]

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        if not self.settings.NEWS_API_KEY:
            return (
                "News plugin needs a free API key. "
                "Sign up at newsapi.org, then add NEWS_API_KEY to your .env file."
            )
        try:
            import requests
            resp = requests.get(
                BASE_URL,
                params={
                    "apiKey":   self.settings.NEWS_API_KEY,
                    "language": "en",
                    "pageSize": 5,
                },
                timeout=5
            )
            resp.raise_for_status()
            articles = resp.json().get("articles", [])[:5]

            if not articles:
                return "No news articles found right now."

            headlines = []
            for i, a in enumerate(articles, 1):
                headlines.append("{}. {}".format(i, a["title"]))

            return "Here are the top headlines: " + ". ".join(headlines)

        except ImportError:
            return "Please install requests: pip install requests"
        except Exception as e:
            logger.error("News error: %s", e)
            return "I could not fetch the news right now. Please try again."
