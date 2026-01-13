# Installation

## Requirements

- Python 3.10 or higher
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

## Install with uv (Recommended)

[uv](https://docs.astral.sh/uv/) is a fast Python package installer and resolver.

### Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

### Install Greeter

```bash
# Clone the repository
git clone https://github.com/yourusername/greeter
cd greeter

# Install (creates virtual environment automatically)
uv sync
```

### Install with Extras

```bash
# API dependencies (FastAPI, uvicorn)
uv sync --extra api

# Development dependencies (pytest, ruff, mypy)
uv sync --extra dev

# Documentation dependencies (mkdocs)
uv sync --extra docs

# All extras
uv sync --all-extras
```

## Install with pip

```bash
# Clone the repository
git clone https://github.com/yourusername/greeter
cd greeter

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or: .venv\Scripts\activate  # Windows

# Install
pip install -e .

# With extras
pip install -e ".[api,dev]"
```

## Docker Installation

```bash
# Build the image
docker build -t greeter .

# Run the container
docker run -p 8000:8000 greeter
```

Or use Docker Compose:

```bash
docker-compose up -d
```

## Verify Installation

```bash
# Check CLI
uv run greet --help

# Run a greeting
uv run greet Alice

# Check version
uv run python -c "from greeter import __version__; print(__version__)"
```

## Shell Completion

Enable tab completion for your shell:

=== "Bash"

    ```bash
    # Add to ~/.bashrc
    eval "$(uv run greet --completion bash)"
    ```

=== "Zsh"

    ```bash
    # Add to ~/.zshrc
    eval "$(uv run greet --completion zsh)"
    ```

=== "Fish"

    ```fish
    # Save completion
    uv run greet --completion fish > ~/.config/fish/completions/greet.fish
    ```

## Development Setup

```bash
# Clone and install with all dev dependencies
git clone https://github.com/yourusername/greeter
cd greeter
uv sync --all-extras

# Run tests
uv run pytest

# Start API server
uv run uvicorn greeter.api:app --reload
```
