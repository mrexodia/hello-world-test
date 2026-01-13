"""Slack bot integration for Greeter."""

import os
import re
import json
import asyncio
from typing import Optional, Dict, Any
from dataclasses import dataclass
from .greeter import Greeter
from .database import Database


@dataclass
class SlackMessage:
    """Represents a Slack message."""
    channel: str
    user: str
    text: str
    ts: str
    thread_ts: Optional[str] = None


class SlackBot:
    """Slack bot for sending greetings."""
    
    def __init__(
        self, 
        token: Optional[str] = None,
        signing_secret: Optional[str] = None,
    ):
        self.token = token or os.environ.get("SLACK_BOT_TOKEN")
        self.signing_secret = signing_secret or os.environ.get("SLACK_SIGNING_SECRET")
        self.db = Database()
        
        # Command pattern: greet @user [language]
        self.greet_pattern = re.compile(
            r'^greet\s+(?:<@(\w+)>|(\w+))(?:\s+(\w{2}))?',
            re.IGNORECASE
        )
    
    def parse_command(self, text: str) -> Optional[Dict[str, Any]]:
        """Parse a greet command from message text."""
        match = self.greet_pattern.search(text)
        if not match:
            return None
        
        user_id = match.group(1)
        user_name = match.group(2)
        language = match.group(3) or "en"
        
        return {
            "user_id": user_id,
            "user_name": user_name,
            "language": language.lower(),
        }
    
    def generate_greeting(
        self, 
        name: str, 
        language: str = "en",
        use_time: bool = False,
    ) -> Dict[str, Any]:
        """Generate a greeting and format for Slack."""
        greeter = Greeter(name, language=language)
        greeting = greeter.greet(use_time=use_time)
        
        # Save to database
        self.db.save_greeting(name, language, greeting, use_time)
        
        # Slack block format
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        flag = flags.get(language, "🌍")
        
        return {
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{greeting}* {flag}"
                    }
                }
            ],
            "text": greeting,  # Fallback text
        }
    
    def create_help_message(self) -> Dict[str, Any]:
        """Create a help message for the bot."""
        return {
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "🌍 Greeter Bot Help"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": "*Commands:*\n"
                                "• `greet @user` - Greet a user in English\n"
                                "• `greet @user es` - Greet in Spanish\n"
                                "• `greet @user fr` - Greet in French\n"
                                "• `greet @user de` - Greet in German\n"
                                "• `greet @user ja` - Greet in Japanese\n"
                                "• `greet help` - Show this message"
                    }
                },
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": "Available languages: 🇬🇧 en, 🇪🇸 es, 🇫🇷 fr, 🇩🇪 de, 🇯🇵 ja"
                        }
                    ]
                }
            ],
            "text": "Greeter Bot Help",
        }
    
    async def handle_message(self, message: SlackMessage) -> Optional[Dict[str, Any]]:
        """Handle an incoming Slack message."""
        text = message.text.strip()
        
        # Check for help command
        if text.lower() in ("greet help", "greet --help", "help greet"):
            return self.create_help_message()
        
        # Try to parse as greet command
        command = self.parse_command(text)
        if command:
            name = command["user_name"] or f"<@{command['user_id']}>"
            return self.generate_greeting(name, command["language"])
        
        return None
    
    def verify_signature(self, timestamp: str, signature: str, body: bytes) -> bool:
        """Verify Slack request signature."""
        import hmac
        import hashlib
        
        if not self.signing_secret:
            return False
        
        sig_basestring = f"v0:{timestamp}:{body.decode()}"
        my_signature = "v0=" + hmac.new(
            self.signing_secret.encode(),
            sig_basestring.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(my_signature, signature)


# Slack event handler for FastAPI
def create_slack_router():
    """Create a FastAPI router for Slack events."""
    from fastapi import APIRouter, Request, HTTPException
    
    router = APIRouter(prefix="/slack", tags=["slack"])
    bot = SlackBot()
    
    @router.post("/events")
    async def handle_slack_event(request: Request):
        """Handle Slack events."""
        body = await request.body()
        data = json.loads(body)
        
        # URL verification challenge
        if data.get("type") == "url_verification":
            return {"challenge": data.get("challenge")}
        
        # Handle events
        if data.get("type") == "event_callback":
            event = data.get("event", {})
            
            if event.get("type") == "message" and not event.get("bot_id"):
                message = SlackMessage(
                    channel=event.get("channel", ""),
                    user=event.get("user", ""),
                    text=event.get("text", ""),
                    ts=event.get("ts", ""),
                    thread_ts=event.get("thread_ts"),
                )
                
                response = await bot.handle_message(message)
                if response:
                    # In production, you'd post this back to Slack
                    return {"status": "ok", "response": response}
        
        return {"status": "ok"}
    
    @router.post("/command")
    async def handle_slack_command(request: Request):
        """Handle Slack slash command /greet."""
        form = await request.form()
        text = form.get("text", "World")
        
        # Parse language if provided
        parts = text.split()
        name = parts[0] if parts else "World"
        language = parts[1] if len(parts) > 1 else "en"
        
        return bot.generate_greeting(name, language)
    
    return router
