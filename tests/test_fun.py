"""Tests for fun features."""

import pytest
from greeter.fun import (
    text_to_ascii,
    greeting_to_ascii,
    greeting_to_box,
    cowsay_greeting,
    fortune_greeting,
    rainbow_greeting,
    sparkle_greeting,
    big_greeting,
)


class TestFunFeatures:
    
    def test_text_to_ascii(self):
        """Test ASCII art text conversion."""
        result = text_to_ascii("HI")
        assert "█" in result
        lines = result.split('\n')
        assert len(lines) == 3
    
    def test_greeting_to_ascii(self):
        """Test ASCII art greeting."""
        result = greeting_to_ascii("World")
        assert "╔" in result
        assert "╚" in result
        assert "║" in result
    
    def test_greeting_to_box(self):
        """Test boxed greeting."""
        result = greeting_to_box("Alice", "en")
        assert "╭" in result
        assert "╰" in result
        assert "Hello, Alice!" in result
        assert "🇬🇧" in result
    
    def test_greeting_to_box_spanish(self):
        """Test boxed greeting in Spanish."""
        result = greeting_to_box("Carlos", "es")
        assert "Hola, Carlos!" in result
        assert "🇪🇸" in result
    
    def test_cowsay_greeting(self):
        """Test cowsay-style greeting."""
        result = cowsay_greeting("Bob")
        assert "Hello, Bob!" in result
        assert "^__^" in result
        assert "(oo)" in result
    
    def test_fortune_greeting(self):
        """Test fortune cookie greeting."""
        result = fortune_greeting("Alice")
        assert "Hello, Alice!" in result
        assert "🥠" in result
        # Should have a fortune message (quotes)
        assert '"' in result
    
    def test_rainbow_greeting(self):
        """Test rainbow colored greeting."""
        result = rainbow_greeting("World")
        # Should contain ANSI color codes
        assert '\033[9' in result
        assert '\033[0m' in result  # Reset code
    
    def test_sparkle_greeting(self):
        """Test sparkle greeting."""
        result = sparkle_greeting("Alice", "en")
        assert "✨" in result
        assert "Hello, Alice!" in result
    
    def test_big_greeting(self):
        """Test big block letter greeting."""
        result = big_greeting("Hi")
        assert "█" in result
        lines = result.split('\n')
        assert len(lines) >= 3
