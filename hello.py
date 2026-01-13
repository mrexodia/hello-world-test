import argparse
from datetime import datetime


class Greeter:
    """A class to generate personalized greetings."""
    
    GREETINGS = {
        "morning": "Good morning",
        "afternoon": "Good afternoon",
        "evening": "Good evening",
        "default": "Hello",
    }
    
    def __init__(self, name="World"):
        self.name = name
    
    def _get_time_of_day(self):
        """Determine the time of day based on current hour."""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        return "default"
    
    def greet(self, use_time=False):
        """Generate a greeting message."""
        if use_time:
            greeting = self.GREETINGS[self._get_time_of_day()]
        else:
            greeting = self.GREETINGS["default"]
        return f"{greeting}, {self.name}!"


def main():
    parser = argparse.ArgumentParser(description="A friendly greeter program")
    parser.add_argument("name", nargs="?", default="World", help="Name to greet")
    parser.add_argument("-t", "--time", action="store_true", help="Use time-based greeting")
    args = parser.parse_args()
    
    greeter = Greeter(args.name)
    print(greeter.greet(use_time=args.time))


if __name__ == "__main__":
    main()
