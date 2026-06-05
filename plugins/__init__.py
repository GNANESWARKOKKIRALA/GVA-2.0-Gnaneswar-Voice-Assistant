"""
GVA 2.0 - Plugin System
BasePlugin + auto-discovery PluginRegistry.

To add a new plugin:
  1. Create plugins/myplugin.py
  2. Subclass BasePlugin
  3. Set name and intent_types
  4. Implement handle(intent, raw_text) -> str or None
  That's it — the registry loads it automatically.
"""

import importlib
import pkgutil
from pathlib import Path
from typing import Optional, List
from utils.logger import get_logger

logger = get_logger(__name__)


class BasePlugin(object):
    """
    Base class every plugin must inherit from.
    Subclasses MUST define:
      name         (str)  — unique plugin identifier
      intent_types (list) — intent type strings this plugin handles
    And MUST implement:
      handle(intent, raw_text) -> str or None
    """
    name         = "base_plugin"
    intent_types = []  # type: List[str]

    def __init__(self, settings, memory=None):
        self.settings = settings
        self.memory   = memory

    def can_handle(self, intent):
        return intent.get("type") in self.intent_types

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        raise NotImplementedError


class PluginRegistry(object):
    """
    Auto-discovers and loads every BasePlugin subclass in the plugins/ package.
    Routes incoming intents to the first matching plugin.
    """

    def __init__(self, settings, memory=None):
        self.settings = settings
        self.memory   = memory
        self._plugins = []  # type: List[BasePlugin]

    def load_all(self):
        """Import all modules in plugins/ and register subclasses."""
        import plugins as pkg
        pkg_path = str(Path(__file__).parent)

        for _, module_name, _ in pkgutil.iter_modules([pkg_path]):
            if module_name in ("__init__",):
                continue
            try:
                mod = importlib.import_module("plugins.{}".format(module_name))
                for attr_name in dir(mod):
                    attr = getattr(mod, attr_name)
                    if (
                        isinstance(attr, type)
                        and issubclass(attr, BasePlugin)
                        and attr is not BasePlugin
                    ):
                        instance = attr(self.settings, self.memory)
                        self._plugins.append(instance)
                        logger.info("  Plugin loaded: %s", instance.name)
            except Exception as e:
                logger.warning("Plugin '%s' failed to load: %s", module_name, e)

        print("  ✅  {} plugin(s) loaded: {}".format(
            len(self._plugins),
            ", ".join(p.name for p in self._plugins)
        ))

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        for plugin in self._plugins:
            if plugin.can_handle(intent):
                try:
                    result = plugin.handle(intent, raw_text)
                    if result is not None:
                        return result
                except Exception as e:
                    logger.error("Plugin '%s' error: %s", plugin.name, e, exc_info=True)
        return None

    def register(self, plugin):
        self._plugins.append(plugin)

    def list_plugins(self):
        # type: () -> List[str]
        return [p.name for p in self._plugins]
