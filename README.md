# Greeter 👋

A friendly multilingual greeter with time-aware salutations.

## Installation

### Using uv (recommended)

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and install
git clone https://github.com/yourusername/greeter
cd greeter
uv sync
```

### With API dependencies

```bash
uv sync --extra api
```

### With all dependencies (dev, api, docs)

```bash
uv sync --all-extras
```

## Usage

### Command Line

```bash
# Basic greeting
uv run greet                     # Hello, World!
uv run greet Alice               # Hello, Alice!

# Different languages
uv run greet María --language es # Hola, María!
uv run greet Pierre -l fr        # Bonjour, Pierre!
uv run greet Hans -l de          # Hallo, Hans!
uv run greet 太郎 -l ja           # こんにちは, 太郎!

# Time-based greeting
uv run greet Alice --time        # Good morning/afternoon/evening, Alice!

# Interactive mode
uv run greet -i

# List available languages
uv run greet --list-languages

# View history
uv run greet --history

# Export history
uv run greet --export json -o greetings.json
```

### Python API

```python
from greeter import Greeter

# Basic usage
g = Greeter("Alice")
print(g.greet())  # Hello, Alice!

# With language
g = Greeter("Carlos", language="es")
print(g.greet())  # Hola, Carlos!

# Time-based greeting
g = Greeter("Bob")
print(g.greet(use_time=True))  # Good morning/afternoon/evening, Bob!

# Available languages
print(g.available_languages)  # ['en', 'es', 'fr', 'de', 'ja']
```

## Supported Languages

| Code | Language | Default Greeting |
|------|----------|------------------|
| en   | English  | Hello            |
| es   | Spanish  | Hola             |
| fr   | French   | Bonjour          |
| de   | German   | Hallo            |
| ja   | Japanese | こんにちは        |

## REST API

Start the API server:

```bash
# Run the server
uv run uvicorn greeter.api:app --reload

# Or use make
make run-api
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web UI |
| GET | `/greet` | Greet with query params |
| GET | `/greet/{name}` | Greet with path param |
| GET | `/languages` | List available languages |
| GET | `/history` | Get greeting history |
| GET | `/stats` | Get statistics |
| GET | `/docs` | Swagger UI documentation |

### Examples

```bash
curl "http://localhost:8000/greet?name=Alice"
# {"greeting":"Hello, Alice!","name":"Alice","language":"en","time_based":false}

curl "http://localhost:8000/greet/María?language=es"
# {"greeting":"Hola, María!","name":"María","language":"es","time_based":false}

curl "http://localhost:8000/languages"
# {"languages":["en","es","fr","de","ja"],"count":5}
```

## Docker

```bash
# Build and run
docker-compose up -d

# Or manually
docker build -t greeter .
docker run -p 8000:8000 greeter
```

## Development

```bash
# Install all dependencies
uv sync --all-extras

# Run tests
make test

# Run tests with coverage
make test-cov

# Format code
make format

# Lint
make lint

# Type check
make type-check
```

## Project Structure

```
greeter/
├── greeter/
│   ├── __init__.py
│   ├── greeter.py      # Core Greeter class
│   ├── cli.py          # Command-line interface
│   ├── api.py          # FastAPI REST API
│   ├── database.py     # SQLite persistence
│   ├── config.py       # Configuration management
│   ├── plugins.py      # Plugin system
│   ├── export.py       # Export functionality
│   └── ...
├── tests/              # Test suite
├── docs/               # Documentation
├── k8s/                # Kubernetes manifests
├── pyproject.toml      # Project configuration
├── uv.lock             # Locked dependencies
└── Makefile            # Development commands
```

## CI/CD

GitHub Actions workflow runs:
- Tests on Python 3.10-3.13
- Code formatting check (ruff)
- Linting (ruff)
- Type checking (mypy)
- Coverage reporting

## License

MIT License - see LICENSE file for details.
