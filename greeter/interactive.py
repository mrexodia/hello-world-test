"""Interactive CLI mode for Greeter."""

import sys
import readline
from typing import Optional
from .greeter import Greeter
from .database import Database
from .plugins import plugin_manager, EmojiPlugin, ShoutPlugin


class InteractiveGreeter:
    """Interactive command-line interface for Greeter."""
    
    COMMANDS = {
        "help": "Show this help message",
        "greet": "Greet someone (greet <name> [language])",
        "lang": "Set default language (lang <code>)",
        "time": "Toggle time-based greetings",
        "emoji": "Toggle emoji plugin",
        "shout": "Toggle shout plugin",
        "history": "Show greeting history",
        "stats": "Show statistics",
        "clear": "Clear screen",
        "exit": "Exit interactive mode",
    }
    
    def __init__(self):
        self.db = Database()
        self.language = "en"
        self.use_time = False
        self.emoji_enabled = False
        self.shout_enabled = False
        self.running = True
    
    def print_banner(self):
        """Print welcome banner."""
        print("""
╔═══════════════════════════════════════════╗
║     🌍 Welcome to Greeter Interactive     ║
║       Type 'help' for commands            ║
╚═══════════════════════════════════════════╝
        """)
    
    def print_help(self):
        """Print help message."""
        print("\n📚 Available Commands:\n")
        for cmd, desc in self.COMMANDS.items():
            print(f"  {cmd:10} - {desc}")
        print()
    
    def print_status(self):
        """Print current settings."""
        emoji = "✅" if self.emoji_enabled else "❌"
        shout = "✅" if self.shout_enabled else "❌"
        time_status = "✅" if self.use_time else "❌"
        
        print(f"\n⚙️  Language: {self.language} | Time: {time_status} | Emoji: {emoji} | Shout: {shout}\n")
    
    def do_greet(self, args: list):
        """Handle greet command."""
        name = args[0] if args else "World"
        lang = args[1] if len(args) > 1 else self.language
        
        greeter = Greeter(name, language=lang)
        greeting = greeter.greet(use_time=self.use_time)
        
        # Apply plugins
        if self.emoji_enabled or self.shout_enabled:
            greeting = plugin_manager.process_greeting(name, lang, greeting)
        
        # Save to database
        self.db.save_greeting(name, lang, greeting, self.use_time)
        
        print(f"\n  {greeting}\n")
    
    def do_lang(self, args: list):
        """Handle lang command."""
        if not args:
            print(f"\n  Current language: {self.language}")
            print("  Available: en, es, fr, de, ja\n")
            return
        
        lang = args[0].lower()
        if lang in ["en", "es", "fr", "de", "ja"]:
            self.language = lang
            print(f"\n  ✅ Language set to: {lang}\n")
        else:
            print(f"\n  ❌ Unknown language: {lang}\n")
    
    def do_time(self, args: list):
        """Toggle time-based greetings."""
        self.use_time = not self.use_time
        status = "enabled" if self.use_time else "disabled"
        print(f"\n  ⏰ Time-based greetings {status}\n")
    
    def do_emoji(self, args: list):
        """Toggle emoji plugin."""
        self.emoji_enabled = not self.emoji_enabled
        
        if self.emoji_enabled:
            plugin_manager.register(EmojiPlugin())
            print("\n  👋 Emoji plugin enabled\n")
        else:
            plugin_manager.unregister("emoji")
            print("\n  Emoji plugin disabled\n")
    
    def do_shout(self, args: list):
        """Toggle shout plugin."""
        self.shout_enabled = not self.shout_enabled
        
        if self.shout_enabled:
            plugin_manager.register(ShoutPlugin())
            print("\n  📢 Shout plugin enabled\n")
        else:
            plugin_manager.unregister("shout")
            print("\n  Shout plugin disabled\n")
    
    def do_history(self, args: list):
        """Show greeting history."""
        limit = int(args[0]) if args else 5
        records = self.db.get_history(limit=limit)
        
        if not records:
            print("\n  No greeting history yet.\n")
            return
        
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        
        print("\n  📜 Recent Greetings:")
        print("  " + "─" * 40)
        for r in records:
            flag = flags.get(r.language, "🌍")
            time_str = r.created_at.strftime("%H:%M:%S")
            print(f"  {flag} [{time_str}] {r.greeting}")
        print("  " + "─" * 40 + "\n")
    
    def do_stats(self, args: list):
        """Show statistics."""
        stats = self.db.get_stats()
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        
        print("\n  📊 Statistics:")
        print("  " + "─" * 30)
        print(f"  Total greetings: {stats['total_greetings']}")
        print(f"  Unique names:    {stats['unique_names']}")
        print()
        print("  By language:")
        for lang, count in stats.get('by_language', {}).items():
            flag = flags.get(lang, "🌍")
            print(f"    {flag} {lang}: {count}")
        print("  " + "─" * 30 + "\n")
    
    def do_clear(self, args: list):
        """Clear screen."""
        print("\033[2J\033[H", end="")
        self.print_banner()
    
    def do_exit(self, args: list):
        """Exit interactive mode."""
        print("\n  👋 Goodbye!\n")
        self.running = False
    
    def process_command(self, line: str):
        """Process a command line."""
        parts = line.strip().split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        if cmd == "help":
            self.print_help()
        elif cmd == "greet":
            self.do_greet(args)
        elif cmd == "lang":
            self.do_lang(args)
        elif cmd == "time":
            self.do_time(args)
        elif cmd == "emoji":
            self.do_emoji(args)
        elif cmd == "shout":
            self.do_shout(args)
        elif cmd == "history":
            self.do_history(args)
        elif cmd == "stats":
            self.do_stats(args)
        elif cmd == "clear":
            self.do_clear(args)
        elif cmd in ("exit", "quit", "q"):
            self.do_exit(args)
        else:
            # Treat as greeting
            self.do_greet(parts)
    
    def run(self):
        """Run the interactive loop."""
        self.print_banner()
        self.print_status()
        
        # Setup readline
        readline.parse_and_bind("tab: complete")
        
        while self.running:
            try:
                line = input("greeter> ")
                self.process_command(line)
            except KeyboardInterrupt:
                print("\n")
                continue
            except EOFError:
                self.do_exit([])


def run_interactive():
    """Run interactive mode."""
    interactive = InteractiveGreeter()
    interactive.run()
