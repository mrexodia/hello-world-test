# CLI Usage

The Greeter CLI provides a full-featured command-line interface for generating greetings.

## Basic Commands

### Greet Someone

```bash
greet [name] [options]
```

**Arguments:**

| Argument | Description | Default |
|----------|-------------|---------|
| `name` | Name to greet | World |

**Options:**

| Option | Short | Description |
|--------|-------|-------------|
| `--language` | `-l` | Language code (en, es, fr, de, ja) |
| `--time` | `-t` | Use time-based greeting |
| `--plugin` | | Enable a plugin (emoji, shout) |
| `--no-save` | | Don't save to history |
| `--interactive` | `-i` | Start interactive mode |

### Examples

```bash
# Basic greeting
greet Alice

# Spanish greeting
greet Carlos -l es

# Time-based with emoji
greet Bob --time --plugin emoji
```

## History & Statistics

### View History

```bash
greet --history [-n LIMIT]
```

Shows recent greetings with timestamps and language flags.

### View Statistics

```bash
greet --stats
```

Shows total greetings, unique names, and breakdown by language.

## Export

Export greeting history to various formats:

```bash
# CSV
greet --export csv -o greetings.csv

# JSON
greet --export json -o data.json

# Markdown report
greet --export md -o report.md

# HTML report
greet --export html -o report.html
```

### Export Options

| Option | Description |
|--------|-------------|
| `--export FORMAT` | Export format (csv, json, md, html) |
| `-o, --output FILE` | Output file path |
| `-n, --limit N` | Number of records to export |

## Interactive Mode

Start an interactive REPL:

```bash
greet -i
```

### Interactive Commands

| Command | Description |
|---------|-------------|
| `greet <name>` | Greet someone |
| `lang <code>` | Set default language |
| `time` | Toggle time-based greetings |
| `emoji` | Toggle emoji plugin |
| `shout` | Toggle shout plugin |
| `history [n]` | Show history |
| `stats` | Show statistics |
| `clear` | Clear screen |
| `exit` | Exit |

## Plugins

Enable plugins to modify greetings:

```bash
# Single plugin
greet Alice --plugin emoji

# Multiple plugins
greet Alice --plugin emoji --plugin shout
```

### Available Plugins

| Plugin | Effect | Example |
|--------|--------|---------|
| `emoji` | Adds language emoji | 👋 Hello, Alice! |
| `shout` | Uppercases text | HELLO, ALICE! |

## Shell Completion

Enable tab completion for your shell:

```bash
# Bash
greet --completion bash >> ~/.bashrc

# Zsh
greet --completion zsh >> ~/.zshrc

# Fish
greet --completion fish > ~/.config/fish/completions/greet.fish
```
