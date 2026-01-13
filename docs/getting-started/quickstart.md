# Quick Start

Get up and running with Greeter in 5 minutes!

## Basic Usage

```bash
# Simple greeting
greet World
# Output: Hello, World!

# Greet someone by name
greet Alice
# Output: Hello, Alice!
```

## Different Languages

```bash
greet María -l es      # Spanish: Hola, María!
greet Pierre -l fr     # French: Bonjour, Pierre!
greet Hans -l de       # German: Hallo, Hans!
greet 太郎 -l ja        # Japanese: こんにちは, 太郎!
```

## Time-Based Greetings

```bash
greet Alice --time
# Morning: Good morning, Alice!
# Afternoon: Good afternoon, Alice!
# Evening: Good evening, Alice!
```

## Using Plugins

```bash
# Add emoji
greet Alice --plugin emoji
# Output: 👋 Hello, Alice!

# Make it loud!
greet Alice --plugin shout
# Output: HELLO, ALICE!

# Combine plugins
greet Alice --plugin emoji --plugin shout
# Output: 👋 HELLO, ALICE!
```

## View History

```bash
# Show recent greetings
greet --history

# Show statistics
greet --stats
```

## Interactive Mode

```bash
greet -i
```

```
╔═══════════════════════════════════════════╗
║     🌍 Welcome to Greeter Interactive     ║
╚═══════════════════════════════════════════╝

greeter> greet Alice
  Hello, Alice!

greeter> lang es
  ✅ Language set to: es

greeter> greet Carlos
  Hola, Carlos!

greeter> exit
  👋 Goodbye!
```

## Start the Web UI

```bash
# Start the server
make run-api

# Open in browser
open http://localhost:8000
```

## Export Data

```bash
# Export to CSV
greet --export csv -o greetings.csv

# Export to JSON
greet --export json -o greetings.json

# Export to Markdown
greet --export md -o report.md
```

## Next Steps

- Learn more about the [CLI](../guide/cli.md)
- Explore the [Web UI](../guide/web-ui.md)
- Check out the [API Reference](../guide/api.md)
