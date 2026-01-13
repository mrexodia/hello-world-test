"""Simple Text User Interface for Greeter."""

import sys
import os
from typing import List, Optional
from .greeter import Greeter
from .database import Database
from .fun import cowsay_greeting, greeting_to_box, sparkle_greeting


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print the TUI header."""
    print("\033[1;36m")  # Cyan bold
    print("╔════════════════════════════════════════════════════════╗")
    print("║              🌍  G R E E T E R  T U I                  ║")
    print("║          A Friendly Multilingual Greeter               ║")
    print("╚════════════════════════════════════════════════════════╝")
    print("\033[0m")  # Reset


def print_menu(options: List[str], selected: int = 0):
    """Print a menu with selection."""
    for i, option in enumerate(options):
        if i == selected:
            print(f"  \033[1;32m▶ {option}\033[0m")  # Green selected
        else:
            print(f"    {option}")


def get_input(prompt: str, default: str = "") -> str:
    """Get user input with optional default."""
    if default:
        result = input(f"{prompt} [{default}]: ").strip()
        return result if result else default
    return input(f"{prompt}: ").strip()


def select_language() -> str:
    """Interactive language selection."""
    languages = Greeter.get_language_info()
    
    print("\n\033[1;33m🌍 Select a language:\033[0m\n")
    
    # Group by region
    regions = {
        "Western European": ["en", "es", "fr", "de", "it", "pt", "nl"],
        "Nordic": ["sv", "no", "da", "fi"],
        "Eastern European": ["pl", "ru", "uk", "cs"],
        "Asian": ["ja", "zh", "ko", "hi", "th", "vi"],
        "Middle Eastern": ["ar", "he", "tr"],
        "Other": ["el", "id", "ms", "tl", "sw"],
    }
    
    all_codes = []
    for region, codes in regions.items():
        print(f"\033[1;34m  {region}:\033[0m")
        for code in codes:
            info = next((l for l in languages if l["code"] == code), None)
            if info:
                all_codes.append(code)
                idx = len(all_codes)
                print(f"    {idx:2}. {info['flag']} {info['name']:12} ({code})")
        print()
    
    while True:
        choice = input("Enter number or language code: ").strip().lower()
        
        # Check if it's a number
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(all_codes):
                return all_codes[idx]
        except ValueError:
            pass
        
        # Check if it's a valid code
        if choice in [l["code"] for l in languages]:
            return choice
        
        print("\033[1;31mInvalid choice. Try again.\033[0m")


def select_style() -> Optional[str]:
    """Select greeting style."""
    print("\n\033[1;33m🎨 Select a style:\033[0m\n")
    styles = [
        ("1", "Normal", None),
        ("2", "Sparkle ✨", "sparkle"),
        ("3", "Box 📦", "box"),
        ("4", "Cowsay 🐮", "cowsay"),
    ]
    
    for num, name, _ in styles:
        print(f"    {num}. {name}")
    
    choice = input("\nEnter choice [1]: ").strip() or "1"
    
    for num, _, style in styles:
        if choice == num:
            return style
    
    return None


def generate_greeting(name: str, language: str, style: Optional[str] = None) -> str:
    """Generate a greeting with optional style."""
    if style == "cowsay":
        return cowsay_greeting(name, language)
    elif style == "box":
        return greeting_to_box(name, language)
    elif style == "sparkle":
        return sparkle_greeting(name, language)
    else:
        greeter = Greeter(name, language)
        return greeter.greet()


def show_history():
    """Show greeting history."""
    db = Database()
    records = db.get_history(limit=10)
    
    print("\n\033[1;33m📜 Recent Greetings:\033[0m\n")
    
    if not records:
        print("    No greetings yet!")
        return
    
    for r in records:
        flag = Greeter.FLAGS.get(r.language, "🌍")
        time_str = r.created_at.strftime("%Y-%m-%d %H:%M")
        print(f"    {flag} [{time_str}] {r.greeting}")
    
    print()


def show_stats():
    """Show statistics."""
    db = Database()
    stats = db.get_stats()
    
    print("\n\033[1;33m📊 Statistics:\033[0m\n")
    print(f"    Total greetings: {stats['total_greetings']}")
    print(f"    Unique names:    {stats['unique_names']}")
    print("\n    By language:")
    
    for lang, count in stats.get('by_language', {}).items():
        flag = Greeter.FLAGS.get(lang, "🌍")
        name = Greeter.LANGUAGE_NAMES.get(lang, lang)
        print(f"      {flag} {name}: {count}")
    
    print()


def main_menu():
    """Main TUI menu."""
    db = Database()
    
    while True:
        clear_screen()
        print_header()
        
        print("\033[1;33m  Main Menu:\033[0m\n")
        print("    1. 👋 Quick Greet")
        print("    2. 🌍 Greet with Language Selection")
        print("    3. 🎨 Styled Greeting")
        print("    4. 📜 View History")
        print("    5. 📊 View Statistics")
        print("    6. 🎲 Random Greeting")
        print("    7. 🚪 Exit")
        print()
        
        choice = input("  Enter choice: ").strip()
        
        if choice == "1":
            # Quick greet
            clear_screen()
            print_header()
            name = get_input("\n  Enter name", "World")
            greeting = generate_greeting(name, "en")
            db.save_greeting(name, "en", greeting, False)
            print(f"\n  {greeting}\n")
            input("  Press Enter to continue...")
        
        elif choice == "2":
            # Language selection
            clear_screen()
            print_header()
            name = get_input("\n  Enter name", "World")
            language = select_language()
            greeting = generate_greeting(name, language)
            db.save_greeting(name, language, greeting, False)
            print(f"\n\033[1;32m  {greeting}\033[0m\n")
            input("  Press Enter to continue...")
        
        elif choice == "3":
            # Styled greeting
            clear_screen()
            print_header()
            name = get_input("\n  Enter name", "World")
            language = get_input("  Language code", "en")
            style = select_style()
            greeting = generate_greeting(name, language, style)
            print(f"\n{greeting}\n")
            input("  Press Enter to continue...")
        
        elif choice == "4":
            # View history
            clear_screen()
            print_header()
            show_history()
            input("  Press Enter to continue...")
        
        elif choice == "5":
            # View statistics
            clear_screen()
            print_header()
            show_stats()
            input("  Press Enter to continue...")
        
        elif choice == "6":
            # Random greeting
            import random
            clear_screen()
            print_header()
            
            languages = list(Greeter.GREETINGS.keys())
            language = random.choice(languages)
            names = ["World", "Friend", "Stranger", "Traveler", "Explorer", "Dreamer"]
            name = random.choice(names)
            
            greeter = Greeter(name, language)
            greeting = greeter.greet()
            flag = greeter.flag
            lang_name = greeter.language_name
            
            print(f"\n  {flag} Random greeting in {lang_name}:\n")
            print(f"  \033[1;32m{greeting}\033[0m\n")
            
            db.save_greeting(name, language, greeting, False)
            input("  Press Enter for another, or 'q' to quit: ")
        
        elif choice == "7" or choice.lower() == "q":
            clear_screen()
            print("\n  👋 Goodbye!\n")
            break


def run_tui():
    """Run the TUI."""
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n  👋 Goodbye!\n")
        sys.exit(0)


if __name__ == "__main__":
    run_tui()
