"""Discord bot integration for Greeter."""

import os
import re
import asyncio
from typing import Optional, Dict, Any
from dataclasses import dataclass
from .greeter import Greeter
from .database import Database


@dataclass
class DiscordConfig:
    """Discord bot configuration."""
    token: str
    prefix: str = "!"
    allowed_channels: list = None
    
    @classmethod
    def from_env(cls) -> "DiscordConfig":
        return cls(
            token=os.environ.get("DISCORD_BOT_TOKEN", ""),
            prefix=os.environ.get("DISCORD_PREFIX", "!"),
        )


class DiscordBot:
    """Discord bot for sending greetings."""
    
    FLAGS = {
        "en": "🇬🇧",
        "es": "🇪🇸",
        "fr": "🇫🇷",
        "de": "🇩🇪",
        "ja": "🇯🇵",
    }
    
    def __init__(self, config: Optional[DiscordConfig] = None):
        self.config = config or DiscordConfig.from_env()
        self.db = Database()
        self._client = None
    
    def create_embed(
        self, 
        greeting: str, 
        name: str, 
        language: str,
        author: str = None,
    ) -> Dict[str, Any]:
        """Create a Discord embed for a greeting."""
        flag = self.FLAGS.get(language, "🌍")
        
        return {
            "title": f"{flag} Greeting",
            "description": greeting,
            "color": 0x6366f1,  # Indigo
            "fields": [
                {"name": "Name", "value": name, "inline": True},
                {"name": "Language", "value": language.upper(), "inline": True},
            ],
            "footer": {
                "text": f"Requested by {author}" if author else "Greeter Bot"
            }
        }
    
    def parse_command(self, content: str) -> Optional[Dict[str, Any]]:
        """Parse a greet command from message content."""
        prefix = self.config.prefix
        
        # Match: !greet [name] [language]
        pattern = rf'^{re.escape(prefix)}greet(?:\s+(\S+))?(?:\s+(\w{{2}}))?'
        match = re.match(pattern, content, re.IGNORECASE)
        
        if not match:
            return None
        
        return {
            "name": match.group(1) or "World",
            "language": (match.group(2) or "en").lower(),
        }
    
    def generate_response(
        self, 
        name: str, 
        language: str = "en",
        use_time: bool = False,
        author: str = None,
    ) -> Dict[str, Any]:
        """Generate a greeting response."""
        greeter = Greeter(name, language=language)
        greeting = greeter.greet(use_time=use_time)
        
        # Save to database
        self.db.save_greeting(name, language, greeting, use_time)
        
        return {
            "content": greeting,
            "embed": self.create_embed(greeting, name, language, author),
        }
    
    def get_help_embed(self) -> Dict[str, Any]:
        """Create help embed."""
        prefix = self.config.prefix
        
        return {
            "title": "🌍 Greeter Bot Help",
            "description": "A friendly multilingual greeting bot!",
            "color": 0x6366f1,
            "fields": [
                {
                    "name": "Commands",
                    "value": (
                        f"`{prefix}greet` - Greet the world\n"
                        f"`{prefix}greet <name>` - Greet someone\n"
                        f"`{prefix}greet <name> <lang>` - Greet in a language\n"
                        f"`{prefix}greet help` - Show this message"
                    ),
                },
                {
                    "name": "Languages",
                    "value": (
                        "🇬🇧 `en` - English\n"
                        "🇪🇸 `es` - Spanish\n"
                        "🇫🇷 `fr` - French\n"
                        "🇩🇪 `de` - German\n"
                        "🇯🇵 `ja` - Japanese"
                    ),
                },
                {
                    "name": "Examples",
                    "value": (
                        f"`{prefix}greet Alice`\n"
                        f"`{prefix}greet María es`\n"
                        f"`{prefix}greet 太郎 ja`"
                    ),
                },
            ],
        }
    
    async def handle_message(self, content: str, author: str) -> Optional[Dict[str, Any]]:
        """Handle an incoming message."""
        prefix = self.config.prefix
        
        # Check for help
        if content.lower() in (f"{prefix}greet help", f"{prefix}help greet"):
            return {"embed": self.get_help_embed()}
        
        # Parse command
        command = self.parse_command(content)
        if command:
            return self.generate_response(
                name=command["name"],
                language=command["language"],
                author=author,
            )
        
        return None


# Example bot runner using discord.py
BOT_SCRIPT = '''
"""Run the Discord bot (requires discord.py)."""

import discord
from discord.ext import commands
from greeter.discord_bot import DiscordBot, DiscordConfig

# Initialize
config = DiscordConfig.from_env()
bot = commands.Bot(command_prefix=config.prefix, intents=discord.Intents.default())
greeter = DiscordBot(config)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command(name="greet")
async def greet(ctx, name: str = "World", language: str = "en"):
    """Greet someone in various languages."""
    response = greeter.generate_response(
        name=name,
        language=language,
        author=ctx.author.name,
    )
    
    embed = discord.Embed.from_dict(response["embed"])
    await ctx.send(embed=embed)

@bot.command(name="languages")
async def languages(ctx):
    """List available languages."""
    embed = discord.Embed(
        title="🌍 Available Languages",
        color=0x6366f1,
    )
    for code, flag in greeter.FLAGS.items():
        embed.add_field(name=f"{flag} {code.upper()}", value=code, inline=True)
    await ctx.send(embed=embed)

if __name__ == "__main__":
    bot.run(config.token)
'''
