# 🌍 Greeter

**A friendly multilingual greeting service**

Greeter is a full-featured greeting application that started as a simple "Hello, World!" and evolved into a production-ready service with:

- 🌐 **5 Languages** - English, Spanish, French, German, Japanese
- ⏰ **Time-aware greetings** - Good morning, afternoon, evening
- 🔌 **Plugin system** - Extend functionality with custom plugins
- 📤 **Export** - CSV, JSON, Markdown, HTML
- 🔄 **WebSocket** - Real-time greetings
- 🔐 **Authentication** - API keys with rate limiting
- 🎮 **Interactive mode** - REPL-style interface
- ☸️ **Kubernetes ready** - Full k8s manifests included

## Quick Example

```bash
# Install
pip install -e .

# Use CLI
greet Alice              # Hello, Alice!
greet María -l es        # Hola, María!
greet --time             # Good morning, World!

# Interactive mode
greet -i

# Start API server
make run-api
```

## Features at a Glance

| Feature | Description |
|---------|-------------|
| CLI | Full-featured command-line interface |
| REST API | FastAPI with automatic OpenAPI docs |
| Web UI | Beautiful dark-themed interface |
| WebSocket | Real-time greeting broadcasts |
| Database | SQLite for greeting history |
| Plugins | Emoji, Shout, and custom plugins |
| Export | Multiple format support |
| Auth | API key authentication |
| Metrics | Prometheus-compatible metrics |
| Slack | Bot integration |

## Installation

```bash
# From source
git clone https://github.com/yourusername/greeter
cd greeter
pip install -e ".[dev]"

# With Docker
docker-compose up -d
```

## Next Steps

- [Quick Start Guide](getting-started/quickstart.md)
- [CLI Usage](guide/cli.md)
- [API Reference](guide/api.md)
- [Plugin Development](advanced/plugins.md)
