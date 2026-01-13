"""Enhanced CLI with history support."""

import argparse
import random
from .greeter import Greeter
from .database import Database
from .export import Exporter
from .plugins import plugin_manager, EmojiPlugin, ShoutPlugin
from .interactive import run_interactive
from .fun import cowsay_greeting, greeting_to_box, sparkle_greeting, fortune_greeting


def format_history(records, use_color=True):
    """Format greeting history for display."""
    if not records:
        return "No greeting history found."
    
    lines = ["", "📜 Greeting History", "─" * 50]
    for r in records:
        time_str = r.created_at.strftime("%Y-%m-%d %H:%M:%S")
        flag = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}.get(r.language, "🌍")
        lines.append(f"{flag} [{time_str}] {r.greeting}")
    lines.append("─" * 50)
    return "\n".join(lines)


def format_stats(stats):
    """Format statistics for display."""
    lines = [
        "",
        "📊 Greeting Statistics",
        "─" * 30,
        f"Total greetings: {stats['total_greetings']}",
        f"Unique names: {stats['unique_names']}",
        "",
        "By language:",
    ]
    for lang, count in stats.get("by_language", {}).items():
        flag = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}.get(lang, "🌍")
        lines.append(f"  {flag} {lang}: {count}")
    lines.append("─" * 30)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="🌍 A friendly multilingual greeter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  greet Alice                 # Hello, Alice!
  greet María -l es           # Hola, María!
  greet Bob --time            # Time-based greeting
  greet --history             # Show greeting history
  greet --stats               # Show statistics
        """,
    )
    parser.add_argument("name", nargs="?", default="World", help="Name to greet")
    parser.add_argument("-l", "--language", default="en",
                        help="Language code for greeting (default: en). Use --list-languages to see all.")
    parser.add_argument("-t", "--time", action="store_true", 
                        help="Use time-based greeting")
    parser.add_argument("--list-languages", action="store_true", 
                        help="List available languages")
    parser.add_argument("--history", action="store_true",
                        help="Show greeting history")
    parser.add_argument("--stats", action="store_true",
                        help="Show greeting statistics")
    parser.add_argument("--no-save", action="store_true",
                        help="Don't save greeting to history")
    parser.add_argument("-n", "--limit", type=int, default=10,
                        help="Number of history entries to show")
    parser.add_argument("--export", choices=["csv", "json", "md", "html"],
                        help="Export history to file")
    parser.add_argument("-o", "--output", default=None,
                        help="Output file for export")
    parser.add_argument("--plugin", action="append", choices=["emoji", "shout"],
                        help="Enable a plugin (can use multiple times)")
    parser.add_argument("-i", "--interactive", action="store_true",
                        help="Start interactive mode")
    parser.add_argument("--fun", choices=["cowsay", "box", "sparkle", "fortune"],
                        help="Fun greeting style")
    parser.add_argument("--tui", action="store_true",
                        help="Start Text User Interface")
    parser.add_argument("--random", action="store_true",
                        help="Random greeting in random language")
    parser.add_argument("--batch", metavar="FILE",
                        help="Batch greet from CSV or JSON file")
    parser.add_argument("--template", metavar="NAME",
                        help="Use a greeting template (simple, formal, card, social, etc.)")
    parser.add_argument("--list-templates", action="store_true",
                        help="List available templates")
    parser.add_argument("--analytics", action="store_true",
                        help="Show greeting analytics")
    parser.add_argument("--card", metavar="FILE",
                        help="Generate HTML greeting card")
    args = parser.parse_args()
    
    # Interactive mode
    if args.interactive:
        run_interactive()
        return
    
    # TUI mode
    if args.tui:
        from .tui import run_tui
        run_tui()
        return
    
    # Random mode
    if args.random:
        languages = list(Greeter.GREETINGS.keys())
        lang = random.choice(languages)
        names = ["World", "Friend", "Stranger", "Traveler", "Explorer", "Dreamer", "Adventurer"]
        name = args.name if args.name != "World" else random.choice(names)
        
        greeter = Greeter(name, lang)
        greeting = greeter.greet()
        print(f"{greeter.flag} {greeting}")
        return
    
    # Batch mode
    if args.batch:
        from .batch import greet_from_csv, greet_from_json
        
        file_path = args.batch
        if file_path.endswith('.csv'):
            result = greet_from_csv(file_path, default_language=args.language)
        elif file_path.endswith('.json'):
            result = greet_from_json(file_path, default_language=args.language)
        else:
            print(f"❌ Unsupported file format: {file_path}")
            return
        
        print(f"\n📋 Batch Results: {result.successful}/{result.total} successful\n")
        for g in result.greetings:
            print(f"  {g['flag']} {g['greeting']}")
        
        if result.errors:
            print(f"\n❌ Errors: {result.failed}")
            for e in result.errors:
                print(f"  - {e['error']}")
        print()
        return
    
    db = Database()
    
    if args.list_languages:
        print("\n🌍 Available languages:\n")
        for info in Greeter.get_language_info():
            print(f"  {info['flag']} {info['code']:4} {info['name']:12} - {info['greeting']}")
        print(f"\n  Total: {len(Greeter.GREETINGS)} languages\n")
        return
    
    if args.history:
        records = db.get_history(limit=args.limit)
        print(format_history(records))
        return
    
    if args.stats:
        stats = db.get_stats()
        print(format_stats(stats))
        return
    
    if args.list_templates:
        from .templates_engine import list_templates
        print("\n📝 Available templates:\n")
        for t in list_templates():
            print(f"  • {t['name']:15} - {t['description']}")
        print()
        return
    
    if args.analytics:
        from .analytics import GreetingAnalytics
        analytics = GreetingAnalytics(db)
        print(analytics.format_report())
        return
    
    if args.card:
        from .card_generator import save_html_card
        output = args.card
        save_html_card(args.name, output, args.language)
        print(f"✅ Card saved to {output}")
        return
    
    if args.export:
        exporter = Exporter(db)
        output = args.output or f"greetings.{args.export}"
        
        if args.export == "csv":
            count = exporter.to_csv(output, limit=args.limit)
        elif args.export == "json":
            count = exporter.to_json(output, limit=args.limit)
        elif args.export == "md":
            count = exporter.to_markdown(output, limit=args.limit)
        elif args.export == "html":
            count = exporter.to_html(output, limit=args.limit)
        
        print(f"✅ Exported {count} greetings to {output}")
        return
    
    # Load plugins if specified
    if args.plugin:
        for p in args.plugin:
            if p == "emoji":
                plugin_manager.register(EmojiPlugin())
            elif p == "shout":
                plugin_manager.register(ShoutPlugin())
    
    # Fun mode
    if args.fun:
        if args.fun == "cowsay":
            print(cowsay_greeting(args.name, args.language))
        elif args.fun == "box":
            print(greeting_to_box(args.name, args.language))
        elif args.fun == "sparkle":
            print(sparkle_greeting(args.name, args.language))
        elif args.fun == "fortune":
            print(fortune_greeting(args.name))
        return
    
    # Template mode
    if args.template:
        from .templates_engine import render_template
        output = render_template(args.template, args.name, args.language, args.time)
        print(output)
        return
    
    greeter = Greeter(args.name, language=args.language)
    greeting = greeter.greet(use_time=args.time)
    
    # Apply plugins
    greeting = plugin_manager.process_greeting(args.name, args.language, greeting)
    
    if not args.no_save:
        db.save_greeting(args.name, greeter.language, greeting, args.time)
    
    print(greeting)


if __name__ == "__main__":
    main()
