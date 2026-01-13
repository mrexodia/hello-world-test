"""Configuration management for Greeter."""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class Config:
    """Application configuration."""
    
    # General settings
    default_language: str = "en"
    default_name: str = "World"
    use_time_greeting: bool = False
    
    # Database settings
    database_path: str = "greetings.db"
    save_history: bool = True
    
    # API settings
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_reload: bool = False
    
    # UI settings
    use_emojis: bool = True
    color_output: bool = True
    
    # Custom greetings (language -> greeting)
    custom_greetings: dict = field(default_factory=dict)
    
    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "Config":
        """Load configuration from file or environment."""
        config = cls()
        
        # Try to find config file
        if config_path is None:
            for path in [
                Path("greeter.json"),
                Path.home() / ".greeter.json",
                Path.home() / ".config" / "greeter" / "config.json",
            ]:
                if path.exists():
                    config_path = str(path)
                    break
        
        # Load from file if exists
        if config_path and Path(config_path).exists():
            with open(config_path) as f:
                data = json.load(f)
                for key, value in data.items():
                    if hasattr(config, key):
                        setattr(config, key, value)
        
        # Override with environment variables
        env_mapping = {
            "GREETER_LANGUAGE": "default_language",
            "GREETER_NAME": "default_name",
            "GREETER_DB_PATH": "database_path",
            "GREETER_API_HOST": "api_host",
            "GREETER_API_PORT": "api_port",
            "GREETER_USE_EMOJIS": "use_emojis",
        }
        
        for env_var, attr in env_mapping.items():
            value = os.environ.get(env_var)
            if value is not None:
                # Handle type conversion
                current = getattr(config, attr)
                if isinstance(current, bool):
                    value = value.lower() in ("true", "1", "yes")
                elif isinstance(current, int):
                    value = int(value)
                setattr(config, attr, value)
        
        return config
    
    def save(self, config_path: str = "greeter.json"):
        """Save configuration to file."""
        data = {
            "default_language": self.default_language,
            "default_name": self.default_name,
            "use_time_greeting": self.use_time_greeting,
            "database_path": self.database_path,
            "save_history": self.save_history,
            "api_host": self.api_host,
            "api_port": self.api_port,
            "use_emojis": self.use_emojis,
            "color_output": self.color_output,
            "custom_greetings": self.custom_greetings,
        }
        with open(config_path, "w") as f:
            json.dump(data, f, indent=2)


# Global config instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = Config.load()
    return _config
