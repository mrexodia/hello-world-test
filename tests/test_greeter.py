import unittest
from greeter import Greeter


class TestGreeter(unittest.TestCase):
    
    def test_default_greeting(self):
        """Test default greeting with no arguments."""
        g = Greeter()
        self.assertEqual(g.greet(), "Hello, World!")
    
    def test_custom_name(self):
        """Test greeting with custom name."""
        g = Greeter("Alice")
        self.assertEqual(g.greet(), "Hello, Alice!")
    
    def test_spanish_greeting(self):
        """Test Spanish greeting."""
        g = Greeter("Carlos", language="es")
        self.assertEqual(g.greet(), "Hola, Carlos!")
    
    def test_french_greeting(self):
        """Test French greeting."""
        g = Greeter("Marie", language="fr")
        self.assertEqual(g.greet(), "Bonjour, Marie!")
    
    def test_german_greeting(self):
        """Test German greeting."""
        g = Greeter("Hans", language="de")
        self.assertEqual(g.greet(), "Hallo, Hans!")
    
    def test_japanese_greeting(self):
        """Test Japanese greeting."""
        g = Greeter("太郎", language="ja")
        self.assertEqual(g.greet(), "こんにちは, 太郎!")
    
    def test_invalid_language_defaults_to_english(self):
        """Test that invalid language falls back to English."""
        g = Greeter("Test", language="invalid")
        self.assertEqual(g.language, "en")
        self.assertEqual(g.greet(), "Hello, Test!")
    
    def test_available_languages(self):
        """Test available languages property."""
        g = Greeter()
        self.assertIn("en", g.available_languages)
        self.assertIn("es", g.available_languages)
        self.assertEqual(len(g.available_languages), 29)
    
    def test_repr(self):
        """Test string representation."""
        g = Greeter("Bob", language="de")
        self.assertEqual(repr(g), "Greeter(name='Bob', language='de')")


if __name__ == "__main__":
    unittest.main()
