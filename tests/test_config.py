"""Tests for the configuration module."""

import pytest
import tempfile
import os
import json
from greeter.config import Config


class TestConfig:
    
    def test_default_config(self):
        """Test default configuration values."""
        config = Config()
        assert config.default_language == "en"
        assert config.default_name == "World"
        assert config.api_port == 8000
        assert config.use_emojis is True
    
    def test_load_from_file(self):
        """Test loading configuration from file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                "default_language": "es",
                "default_name": "Amigo",
                "api_port": 9000,
            }, f)
            config_path = f.name
        
        try:
            config = Config.load(config_path)
            assert config.default_language == "es"
            assert config.default_name == "Amigo"
            assert config.api_port == 9000
        finally:
            os.unlink(config_path)
    
    def test_load_from_env(self):
        """Test loading configuration from environment variables."""
        os.environ["GREETER_LANGUAGE"] = "fr"
        os.environ["GREETER_API_PORT"] = "3000"
        
        try:
            config = Config.load()
            assert config.default_language == "fr"
            assert config.api_port == 3000
        finally:
            del os.environ["GREETER_LANGUAGE"]
            del os.environ["GREETER_API_PORT"]
    
    def test_save_config(self):
        """Test saving configuration to file."""
        config = Config()
        config.default_language = "de"
        config.api_port = 5000
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_path = f.name
        
        try:
            config.save(config_path)
            
            with open(config_path) as f:
                data = json.load(f)
            
            assert data["default_language"] == "de"
            assert data["api_port"] == 5000
        finally:
            os.unlink(config_path)
    
    def test_custom_greetings(self):
        """Test custom greetings configuration."""
        config = Config()
        config.custom_greetings = {"pirate": "Ahoy"}
        assert config.custom_greetings["pirate"] == "Ahoy"
