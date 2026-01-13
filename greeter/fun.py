"""Fun features: ASCII art, banners, and more."""

from .greeter import Greeter


# ASCII Art letters (simplified 3x5 font)
ASCII_FONT = {
    'A': ['█▀█', '█▀█', '▀ ▀'],
    'B': ['█▀▄', '█▀▄', '▀▀ '],
    'C': ['█▀▀', '█  ', '▀▀▀'],
    'D': ['█▀▄', '█ █', '▀▀ '],
    'E': ['█▀▀', '█▀▀', '▀▀▀'],
    'F': ['█▀▀', '█▀▀', '▀  '],
    'G': ['█▀▀', '█ █', '▀▀▀'],
    'H': ['█ █', '█▀█', '▀ ▀'],
    'I': ['▀█▀', ' █ ', '▀▀▀'],
    'J': ['  █', '  █', '▀▀ '],
    'K': ['█ █', '█▀▄', '▀ ▀'],
    'L': ['█  ', '█  ', '▀▀▀'],
    'M': ['█▄█', '█ █', '▀ ▀'],
    'N': ['█▀█', '█ █', '▀ ▀'],
    'O': ['█▀█', '█ █', '▀▀▀'],
    'P': ['█▀█', '█▀▀', '▀  '],
    'Q': ['█▀█', '█ █', '▀▀█'],
    'R': ['█▀█', '█▀▄', '▀ ▀'],
    'S': ['█▀▀', '▀▀█', '▀▀▀'],
    'T': ['▀█▀', ' █ ', ' ▀ '],
    'U': ['█ █', '█ █', '▀▀▀'],
    'V': ['█ █', '█ █', ' ▀ '],
    'W': ['█ █', '█ █', '▀▄▀'],
    'X': ['█ █', ' ▀ ', '█ █'],
    'Y': ['█ █', ' █ ', ' ▀ '],
    'Z': ['▀▀█', ' █ ', '█▀▀'],
    ' ': ['   ', '   ', '   '],
    '!': [' █ ', ' █ ', ' ▀ '],
    ',': ['   ', '   ', ' ▀ '],
    '.': ['   ', '   ', ' █ '],
    '?': ['▀█ ', ' █ ', ' ▀ '],
    "'": [' █ ', '   ', '   '],
    '-': ['   ', '▀▀▀', '   '],
}


def text_to_ascii(text: str) -> str:
    """Convert text to ASCII art."""
    text = text.upper()
    lines = ['', '', '']
    
    for char in text:
        if char in ASCII_FONT:
            art = ASCII_FONT[char]
            for i in range(3):
                lines[i] += art[i] + ' '
        else:
            # Unknown character, use space
            for i in range(3):
                lines[i] += '   '
    
    return '\n'.join(lines)


def greeting_to_ascii(name: str = "World", language: str = "en") -> str:
    """Generate an ASCII art greeting."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    # Create banner
    width = max(len(line) for line in text_to_ascii(greeting).split('\n')) + 4
    
    banner = [
        '╔' + '═' * width + '╗',
        '║' + ' ' * width + '║',
    ]
    
    for line in text_to_ascii(greeting).split('\n'):
        padded = line.center(width)
        banner.append(f'║{padded}║')
    
    banner.extend([
        '║' + ' ' * width + '║',
        '╚' + '═' * width + '╝',
    ])
    
    return '\n'.join(banner)


def greeting_to_box(name: str = "World", language: str = "en") -> str:
    """Generate a greeting in a decorative box."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
    flag = flags.get(language, "🌍")
    
    width = max(len(greeting) + 6, 30)
    
    return f"""
╭{'─' * width}╮
│{' ' * width}│
│  {flag}  {greeting.center(width - 6)}│
│{' ' * width}│
╰{'─' * width}╯
    """.strip()


def cowsay_greeting(name: str = "World", language: str = "en") -> str:
    """Generate a cowsay-style greeting."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    width = len(greeting) + 2
    
    return f"""
 {'_' * width}
< {greeting} >
 {'─' * width}
        \\   ^__^
         \\  (oo)\\_______
            (__)\\       )\\/\\
                ||----w |
                ||     ||
    """


def fortune_greeting(name: str = "World") -> str:
    """Generate a greeting with a fortune cookie message."""
    import random
    
    fortunes = [
        "Today is a great day for making new friends!",
        "Happiness is just around the corner.",
        "Your smile brightens everyone's day.",
        "Good things come to those who greet.",
        "A friendly hello opens many doors.",
        "Kindness is the language everyone understands.",
        "Every greeting is a gift.",
        "The world needs more friendly faces like yours.",
    ]
    
    greeter = Greeter(name)
    greeting = greeter.greet()
    fortune = random.choice(fortunes)
    
    return f"""
🥠 {greeting}

   "{fortune}"
    """


def rainbow_greeting(name: str = "World", language: str = "en") -> str:
    """Generate a greeting with rainbow colors (ANSI)."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    colors = [
        '\033[91m',  # Red
        '\033[93m',  # Yellow
        '\033[92m',  # Green
        '\033[96m',  # Cyan
        '\033[94m',  # Blue
        '\033[95m',  # Magenta
    ]
    reset = '\033[0m'
    
    result = ''
    for i, char in enumerate(greeting):
        color = colors[i % len(colors)]
        result += f'{color}{char}'
    result += reset
    
    return result


def sparkle_greeting(name: str = "World", language: str = "en") -> str:
    """Generate a greeting with sparkles."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    return f"✨ {greeting} ✨"


def big_greeting(name: str = "World", language: str = "en") -> str:
    """Generate a large block letter greeting."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet()
    
    # Simple block letters using full blocks
    lines = text_to_ascii(greeting).split('\n')
    
    border = "█" * (len(lines[0]) + 4)
    
    result = [border]
    for line in lines:
        result.append(f"█ {line} █")
    result.append(border)
    
    return '\n'.join(result)
