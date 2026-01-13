.PHONY: help install dev sync test lint format type-check clean run-api docker-build docker-run

# Default Python for uv
PYTHON := python3

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install the package with uv
	uv sync

dev: ## Install with all dev dependencies
	uv sync --all-extras

sync: ## Sync dependencies
	uv sync

lock: ## Update lock file
	uv lock

add: ## Add a dependency (usage: make add pkg=<package>)
	uv add $(pkg)

add-dev: ## Add a dev dependency (usage: make add-dev pkg=<package>)
	uv add --dev $(pkg)

test: ## Run tests
	uv run pytest tests/ -v

test-cov: ## Run tests with coverage
	uv run pytest tests/ -v --cov=greeter --cov-report=html --cov-report=term

lint: ## Run linters
	uv run ruff check greeter tests
	uv run mypy greeter

format: ## Format code
	uv run ruff format greeter tests
	uv run ruff check --fix greeter tests

type-check: ## Run type checking
	uv run mypy greeter

clean: ## Clean up build artifacts
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .mypy_cache/ htmlcov/ .coverage .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -f greetings.db

run-api: ## Run the API server
	uv run uvicorn greeter.api:app --reload --host 0.0.0.0 --port 8000

run: ## Run a greeting (usage: make run name=Alice)
	uv run greet $(name)

interactive: ## Run interactive mode
	uv run greet -i

docker-build: ## Build Docker image
	docker build -t greeter .

docker-run: ## Run Docker container
	docker run -p 8000:8000 greeter

docker-up: ## Start with docker-compose
	docker-compose up -d

docker-down: ## Stop docker-compose
	docker-compose down

docs-serve: ## Serve documentation locally
	uv run mkdocs serve

docs-build: ## Build documentation
	uv run mkdocs build

k8s-deploy: ## Deploy to Kubernetes
	kubectl apply -k k8s/

k8s-delete: ## Delete from Kubernetes
	kubectl delete -k k8s/

k8s-status: ## Check Kubernetes status
	kubectl get all -n greeter

demo: ## Run a demo of all features
	@echo "🎉 Greeter Demo"
	@echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo ""
	@echo "1️⃣  Basic greeting:"
	@uv run greet
	@echo ""
	@echo "2️⃣  Named greeting:"
	@uv run greet Alice
	@echo ""
	@echo "3️⃣  Spanish greeting:"
	@uv run greet Carlos -l es
	@echo ""
	@echo "4️⃣  Japanese greeting:"
	@uv run greet 太郎 -l ja
	@echo ""
	@echo "5️⃣  Time-based greeting:"
	@uv run greet Bob --time
	@echo ""
	@echo "6️⃣  Available languages:"
	@uv run greet --list-languages
