# Plugin System

Greeter includes a flexible plugin system for extending functionality.

## Built-in Plugins

### EmojiPlugin

Adds language-specific emojis to greetings.

```bash
greet Alice --plugin emoji
# 👋 Hello, Alice!

greet Carlos -l es --plugin emoji
# 🌮 Hola, Carlos!
```

| Language | Emoji |
|----------|-------|
| English | 👋 |
| Spanish | 🌮 |
| French | 🥐 |
| German | 🍺 |
| Japanese | 🌸 |

### ShoutPlugin

Converts greetings to uppercase.

```bash
greet Alice --plugin shout
# HELLO, ALICE!
```

### ReversePlugin

Reverses the greeting text (for fun).

```python
from greeter.plugins import plugin_manager, ReversePlugin

plugin_manager.register(ReversePlugin())
```

## Creating Custom Plugins

### Basic Plugin

```python
from greeter.plugins import GreeterPlugin

class MyPlugin(GreeterPlugin):
    name = "my_plugin"
    version = "1.0.0"
    description = "My custom plugin"
    
    def on_greeting(self, name: str, language: str, greeting: str) -> str:
        # Modify and return the greeting
        return f"✨ {greeting} ✨"
    
    def on_load(self):
        # Called when plugin is loaded
        print("Plugin loaded!")
    
    def on_unload(self):
        # Called when plugin is unloaded
        print("Plugin unloaded!")
```

### Registering Plugins

```python
from greeter.plugins import plugin_manager

# Register instance
plugin_manager.register(MyPlugin())

# Load from file
plugin_manager.load_from_file("path/to/plugin.py")

# Load from directory
plugin_manager.load_from_directory("plugins/")
```

### Using Plugins Programmatically

```python
from greeter import Greeter
from greeter.plugins import plugin_manager, EmojiPlugin

# Register plugins
plugin_manager.register(EmojiPlugin())

# Generate greeting
greeter = Greeter("Alice", language="es")
greeting = greeter.greet()

# Process through plugins
final = plugin_manager.process_greeting("Alice", "es", greeting)
print(final)  # 🌮 Hola, Alice!
```

## Plugin API

### GreeterPlugin Base Class

```python
class GreeterPlugin(ABC):
    name: str           # Unique plugin name
    version: str        # Semantic version
    description: str    # Short description
    
    @abstractmethod
    def on_greeting(self, name: str, language: str, greeting: str) -> Optional[str]:
        """
        Called after greeting is generated.
        Return modified greeting or None to keep original.
        """
        pass
    
    def on_load(self) -> None:
        """Called when plugin is loaded."""
        pass
    
    def on_unload(self) -> None:
        """Called when plugin is unloaded."""
        pass
```

### PluginManager

```python
class PluginManager:
    def register(self, plugin: GreeterPlugin) -> None
    def unregister(self, name: str) -> bool
    def load_from_file(self, path: str) -> Optional[GreeterPlugin]
    def load_from_directory(self, directory: str) -> List[GreeterPlugin]
    def process_greeting(self, name: str, language: str, greeting: str) -> str
    
    @property
    def plugins(self) -> List[GreeterPlugin]
```

## Plugin Execution Order

Plugins are executed in registration order. Each plugin receives the output of the previous plugin:

```
Original: "Hello, Alice!"
    ↓ EmojiPlugin
"👋 Hello, Alice!"
    ↓ ShoutPlugin
"👋 HELLO, ALICE!"
```
