"""Generate greeting cards as images or HTML."""

from datetime import datetime
from typing import Optional
from pathlib import Path
from .greeter import Greeter


def generate_html_card(
    name: str,
    language: str = "en",
    theme: str = "gradient",
    use_time: bool = False,
) -> str:
    """Generate an HTML greeting card."""
    greeter = Greeter(name, language)
    greeting = greeter.greet(use_time=use_time)
    flag = greeter.flag
    lang_name = greeter.language_name
    
    themes = {
        "gradient": {
            "bg": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
            "text": "#ffffff",
            "accent": "#ffd700",
        },
        "ocean": {
            "bg": "linear-gradient(135deg, #00c6fb 0%, #005bea 100%)",
            "text": "#ffffff",
            "accent": "#00ff88",
        },
        "sunset": {
            "bg": "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
            "text": "#ffffff",
            "accent": "#ffe66d",
        },
        "forest": {
            "bg": "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)",
            "text": "#ffffff",
            "accent": "#fff",
        },
        "dark": {
            "bg": "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)",
            "text": "#ffffff",
            "accent": "#e94560",
        },
        "minimal": {
            "bg": "#ffffff",
            "text": "#333333",
            "accent": "#6366f1",
        },
    }
    
    colors = themes.get(theme, themes["gradient"])
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Greeting Card</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f0f0f0;
            padding: 20px;
        }}
        .card {{
            width: 100%;
            max-width: 500px;
            background: {colors['bg']};
            border-radius: 24px;
            padding: 60px 40px;
            text-align: center;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            position: relative;
            overflow: hidden;
        }}
        .card::before {{
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
            animation: shimmer 3s infinite;
        }}
        @keyframes shimmer {{
            0%, 100% {{ transform: rotate(0deg); }}
            50% {{ transform: rotate(180deg); }}
        }}
        .flag {{
            font-size: 64px;
            margin-bottom: 20px;
            animation: bounce 2s infinite;
        }}
        @keyframes bounce {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-10px); }}
        }}
        .greeting {{
            font-size: 32px;
            font-weight: 700;
            color: {colors['text']};
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
            position: relative;
            z-index: 1;
        }}
        .language {{
            font-size: 14px;
            color: {colors['accent']};
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-bottom: 30px;
        }}
        .date {{
            font-size: 12px;
            color: {colors['text']};
            opacity: 0.7;
        }}
        .footer {{
            margin-top: 40px;
            font-size: 11px;
            color: {colors['text']};
            opacity: 0.5;
        }}
    </style>
</head>
<body>
    <div class="card">
        <div class="flag">{flag}</div>
        <div class="greeting">{greeting}</div>
        <div class="language">{lang_name}</div>
        <div class="date">{datetime.now().strftime("%B %d, %Y")}</div>
        <div class="footer">Made with ❤️ by Greeter</div>
    </div>
</body>
</html>
"""
    return html


def save_html_card(
    name: str,
    output_path: str,
    language: str = "en",
    theme: str = "gradient",
    use_time: bool = False,
) -> str:
    """Generate and save an HTML greeting card."""
    html = generate_html_card(name, language, theme, use_time)
    Path(output_path).write_text(html)
    return output_path


def generate_svg_card(
    name: str,
    language: str = "en",
    width: int = 400,
    height: int = 200,
) -> str:
    """Generate an SVG greeting card."""
    greeter = Greeter(name, language)
    greeting = greeter.greet()
    flag = greeter.flag
    
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#667eea"/>
      <stop offset="100%" style="stop-color:#764ba2"/>
    </linearGradient>
    <filter id="shadow">
      <feDropShadow dx="2" dy="2" stdDeviation="3" flood-opacity="0.3"/>
    </filter>
  </defs>
  
  <rect width="100%" height="100%" rx="20" fill="url(#bg)"/>
  
  <text x="50%" y="40%" 
        text-anchor="middle" 
        font-size="48" 
        filter="url(#shadow)">
    {flag}
  </text>
  
  <text x="50%" y="65%" 
        text-anchor="middle" 
        font-family="-apple-system, sans-serif" 
        font-size="24" 
        font-weight="bold" 
        fill="white"
        filter="url(#shadow)">
    {greeting}
  </text>
  
  <text x="50%" y="85%" 
        text-anchor="middle" 
        font-family="-apple-system, sans-serif" 
        font-size="10" 
        fill="white" 
        opacity="0.7">
    Made with ❤️ by Greeter
  </text>
</svg>
"""
    return svg


def generate_ascii_card(
    name: str,
    language: str = "en",
    style: str = "fancy",
) -> str:
    """Generate an ASCII art greeting card."""
    greeter = Greeter(name, language)
    greeting = greeter.greet()
    flag = greeter.flag
    date = datetime.now().strftime("%Y-%m-%d")
    
    if style == "fancy":
        width = max(len(greeting) + 8, 40)
        return f"""
╔{'═' * width}╗
║{' ' * width}║
║  {flag}  {greeting.center(width - 6)}║
║{' ' * width}║
║{date.center(width)}║
║{' ' * width}║
╚{'═' * width}╝
"""
    
    elif style == "simple":
        return f"""
+{'-' * 40}+
|  {flag} {greeting:^34}  |
|{date:^42}|
+{'-' * 40}+
"""
    
    elif style == "rounded":
        width = max(len(greeting) + 8, 40)
        return f"""
╭{'─' * width}╮
│{' ' * width}│
│  {flag}  {greeting.center(width - 6)}│
│{' ' * width}│
│{('Made with ❤️').center(width)}│
╰{'─' * width}╯
"""
    
    else:
        return f"{flag} {greeting}"


def list_themes() -> list:
    """List available card themes."""
    return ["gradient", "ocean", "sunset", "forest", "dark", "minimal"]
