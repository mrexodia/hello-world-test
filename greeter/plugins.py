"""Plugin system for extending Greeter functionality."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Type
from pathlib import Path
import importlib.util


class GreeterPlugin(ABC):
    """Base class for Greeter plugins."""
    
    name: str = "base_plugin"
    version: str = "1.0.0"
    description: str = "A Greeter plugin"
    
    @abstractmethod
    def on_greeting(self, name: str, language: str, greeting: str) -> Optional[str]:
        """
        Called after a greeting is generated.
        
        Args:
            name: The name being greeted
            language: The language code
            greeting: The generated greeting
            
        Returns:
            Modified greeting or None to keep original
        """
        pass
    
    def on_load(self) -> None:
        """Called when the plugin is loaded."""
        pass
    
    def on_unload(self) -> None:
        """Called when the plugin is unloaded."""
        pass


class PluginManager:
    """Manages loading and executing plugins."""
    
    def __init__(self):
        self._plugins: Dict[str, GreeterPlugin] = {}
    
    @property
    def plugins(self) -> List[GreeterPlugin]:
        """Get all loaded plugins."""
        return list(self._plugins.values())
    
    def register(self, plugin: GreeterPlugin) -> None:
        """Register a plugin instance."""
        self._plugins[plugin.name] = plugin
        plugin.on_load()
    
    def unregister(self, name: str) -> bool:
        """Unregister a plugin by name."""
        if name in self._plugins:
            self._plugins[name].on_unload()
            del self._plugins[name]
            return True
        return False
    
    def load_from_file(self, path: str) -> Optional[GreeterPlugin]:
        """Load a plugin from a Python file."""
        path = Path(path)
        if not path.exists():
            return None
        
        spec = importlib.util.spec_from_file_location(path.stem, path)
        if spec is None or spec.loader is None:
            return None
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Find plugin class in module
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, GreeterPlugin) and 
                attr is not GreeterPlugin):
                plugin = attr()
                self.register(plugin)
                return plugin
        
        return None
    
    def load_from_directory(self, directory: str) -> List[GreeterPlugin]:
        """Load all plugins from a directory."""
        loaded = []
        path = Path(directory)
        if not path.exists():
            return loaded
        
        for file in path.glob("*.py"):
            if file.name.startswith("_"):
                continue
            plugin = self.load_from_file(str(file))
            if plugin:
                loaded.append(plugin)
        
        return loaded
    
    def process_greeting(self, name: str, language: str, greeting: str) -> str:
        """Process a greeting through all plugins."""
        result = greeting
        for plugin in self._plugins.values():
            modified = plugin.on_greeting(name, language, result)
            if modified is not None:
                result = modified
        return result


# Built-in plugins

class EmojiPlugin(GreeterPlugin):
    """Adds emojis to greetings."""
    
    name = "emoji"
    version = "1.0.0"
    description = "Adds emojis to greetings"
    
    EMOJIS = {
        "en": "👋",
        "es": "🌮",
        "fr": "🥐",
        "de": "🍺",
        "ja": "🌸",
    }
    
    def on_greeting(self, name: str, language: str, greeting: str) -> Optional[str]:
        emoji = self.EMOJIS.get(language, "👋")
        return f"{emoji} {greeting}"


class ShoutPlugin(GreeterPlugin):
    """Makes greetings LOUD."""
    
    name = "shout"
    version = "1.0.0"
    description = "Converts greetings to uppercase"
    
    def on_greeting(self, name: str, language: str, greeting: str) -> Optional[str]:
        return greeting.upper()


class ReversePlugin(GreeterPlugin):
    """Reverses greetings (for fun)."""
    
    name = "reverse"
    version = "1.0.0"
    description = "Reverses the greeting text"
    
    def on_greeting(self, name: str, language: str, greeting: str) -> Optional[str]:
        return greeting[::-1]


# Global plugin manager instance
plugin_manager = PluginManager()
