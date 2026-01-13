"""Greeting templates and themes."""

from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime
from .greeter import Greeter


@dataclass
class GreetingTemplate:
    """A greeting template with customizable format."""
    name: str
    format: str  # Uses {greeting}, {name}, {flag}, {date}, {time}
    description: str = ""
    
    def render(self, name: str, language: str = "en", use_time: bool = False) -> str:
        """Render the template with a greeting."""
        greeter = Greeter(name, language)
        greeting = greeter.greet(use_time=use_time)
        
        now = datetime.now()
        
        return self.format.format(
            greeting=greeting,
            name=name,
            flag=greeter.flag,
            language=greeter.language_name,
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M"),
            day=now.strftime("%A"),
            month=now.strftime("%B"),
        )


# Built-in templates
TEMPLATES: Dict[str, GreetingTemplate] = {
    "simple": GreetingTemplate(
        name="simple",
        format="{greeting}",
        description="Just the greeting",
    ),
    "with_flag": GreetingTemplate(
        name="with_flag",
        format="{flag} {greeting}",
        description="Greeting with language flag",
    ),
    "formal": GreetingTemplate(
        name="formal",
        format="Dear {name},\n\n{greeting}\n\nBest regards",
        description="Formal letter style",
    ),
    "email": GreetingTemplate(
        name="email",
        format="Subject: {greeting}\n\nDear {name},\n\nI hope this message finds you well.\n\nBest,\nGreeter",
        description="Email format",
    ),
    "card": GreetingTemplate(
        name="card",
        format="╭─────────────────────────╮\n│  {flag}  {greeting:^17}  │\n│                         │\n│     {date}            │\n╰─────────────────────────╯",
        description="Greeting card",
    ),
    "social": GreetingTemplate(
        name="social",
        format="👋 {greeting} {flag}\n\n#Greeter #Hello #{language}",
        description="Social media post",
    ),
    "timestamp": GreetingTemplate(
        name="timestamp",
        format="[{date} {time}] {flag} {greeting}",
        description="With timestamp",
    ),
    "motivational": GreetingTemplate(
        name="motivational",
        format="🌟 {greeting} 🌟\n\nToday is {day}, and it's going to be amazing!",
        description="Motivational greeting",
    ),
    "minimal": GreetingTemplate(
        name="minimal",
        format="{greeting}",
        description="Clean and minimal",
    ),
    "birthday": GreetingTemplate(
        name="birthday",
        format="🎂🎉 Happy Birthday, {name}! 🎉🎂\n\n{greeting}\n\nWishing you all the best!",
        description="Birthday greeting",
    ),
    "holiday": GreetingTemplate(
        name="holiday",
        format="🎄✨ Season's Greetings, {name}! ✨🎄\n\n{greeting}\n\nHappy Holidays!",
        description="Holiday greeting",
    ),
    "professional": GreetingTemplate(
        name="professional",
        format="To: {name}\nDate: {date}\n\n{greeting}\n\nThank you for your time.",
        description="Professional format",
    ),
}


def get_template(name: str) -> Optional[GreetingTemplate]:
    """Get a template by name."""
    return TEMPLATES.get(name)


def list_templates() -> list:
    """List all available templates."""
    return [
        {"name": t.name, "description": t.description}
        for t in TEMPLATES.values()
    ]


def render_template(
    template_name: str,
    name: str,
    language: str = "en",
    use_time: bool = False,
) -> str:
    """Render a template by name."""
    template = get_template(template_name)
    if template is None:
        template = TEMPLATES["simple"]
    return template.render(name, language, use_time)


def create_custom_template(
    name: str,
    format: str,
    description: str = "",
) -> GreetingTemplate:
    """Create and register a custom template."""
    template = GreetingTemplate(name=name, format=format, description=description)
    TEMPLATES[name] = template
    return template


# Theme colors for terminal output
THEMES = {
    "default": {
        "primary": "\033[1;36m",    # Cyan
        "secondary": "\033[0;33m",  # Yellow
        "success": "\033[0;32m",    # Green
        "error": "\033[0;31m",      # Red
        "reset": "\033[0m",
    },
    "ocean": {
        "primary": "\033[1;34m",    # Blue
        "secondary": "\033[0;36m",  # Cyan
        "success": "\033[0;32m",    # Green
        "error": "\033[0;31m",      # Red
        "reset": "\033[0m",
    },
    "forest": {
        "primary": "\033[1;32m",    # Green
        "secondary": "\033[0;33m",  # Yellow
        "success": "\033[0;32m",    # Green
        "error": "\033[0;31m",      # Red
        "reset": "\033[0m",
    },
    "sunset": {
        "primary": "\033[1;31m",    # Red
        "secondary": "\033[0;33m",  # Yellow
        "success": "\033[0;35m",    # Magenta
        "error": "\033[0;31m",      # Red
        "reset": "\033[0m",
    },
    "mono": {
        "primary": "\033[1;37m",    # White
        "secondary": "\033[0;37m",  # Gray
        "success": "\033[0;37m",    # Gray
        "error": "\033[0;37m",      # Gray
        "reset": "\033[0m",
    },
}


def apply_theme(text: str, theme_name: str = "default", style: str = "primary") -> str:
    """Apply a theme color to text."""
    theme = THEMES.get(theme_name, THEMES["default"])
    color = theme.get(style, theme["primary"])
    reset = theme["reset"]
    return f"{color}{text}{reset}"
