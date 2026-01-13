"""Tests for the plugin system."""

import pytest
from greeter.plugins import (
    GreeterPlugin, PluginManager, 
    EmojiPlugin, ShoutPlugin, ReversePlugin
)


class TestPlugins:
    
    def test_emoji_plugin(self):
        """Test emoji plugin adds emoji."""
        plugin = EmojiPlugin()
        result = plugin.on_greeting("Alice", "en", "Hello, Alice!")
        assert result == "👋 Hello, Alice!"
        
        result = plugin.on_greeting("Carlos", "es", "Hola, Carlos!")
        assert result == "🌮 Hola, Carlos!"
    
    def test_shout_plugin(self):
        """Test shout plugin uppercases greeting."""
        plugin = ShoutPlugin()
        result = plugin.on_greeting("Alice", "en", "Hello, Alice!")
        assert result == "HELLO, ALICE!"
    
    def test_reverse_plugin(self):
        """Test reverse plugin reverses greeting."""
        plugin = ReversePlugin()
        result = plugin.on_greeting("Alice", "en", "Hello!")
        assert result == "!olleH"
    
    def test_plugin_manager_register(self):
        """Test registering plugins."""
        manager = PluginManager()
        plugin = EmojiPlugin()
        
        manager.register(plugin)
        
        assert len(manager.plugins) == 1
        assert manager.plugins[0].name == "emoji"
    
    def test_plugin_manager_unregister(self):
        """Test unregistering plugins."""
        manager = PluginManager()
        manager.register(EmojiPlugin())
        
        result = manager.unregister("emoji")
        
        assert result is True
        assert len(manager.plugins) == 0
    
    def test_plugin_manager_process_greeting(self):
        """Test processing greeting through plugins."""
        manager = PluginManager()
        manager.register(EmojiPlugin())
        
        result = manager.process_greeting("Alice", "en", "Hello, Alice!")
        
        assert result == "👋 Hello, Alice!"
    
    def test_multiple_plugins(self):
        """Test chaining multiple plugins."""
        manager = PluginManager()
        manager.register(EmojiPlugin())
        manager.register(ShoutPlugin())
        
        result = manager.process_greeting("Alice", "en", "Hello, Alice!")
        
        # Emoji first, then shout
        assert result == "👋 HELLO, ALICE!"
    
    def test_custom_plugin(self):
        """Test creating a custom plugin."""
        
        class CustomPlugin(GreeterPlugin):
            name = "custom"
            version = "1.0.0"
            description = "Custom test plugin"
            
            def on_greeting(self, name, language, greeting):
                return f"[CUSTOM] {greeting}"
        
        manager = PluginManager()
        manager.register(CustomPlugin())
        
        result = manager.process_greeting("Bob", "en", "Hello, Bob!")
        assert result == "[CUSTOM] Hello, Bob!"
