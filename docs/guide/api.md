# API Reference

Greeter provides a RESTful API built with FastAPI.

## Starting the Server

```bash
# Development mode with auto-reload
uvicorn greeter.api:app --reload

# Or use make
make run-api

# Production
uvicorn greeter.api:app --host 0.0.0.0 --port 8000
```

## Endpoints

### GET /

Returns the Web UI.

### GET /api

API welcome endpoint.

```bash
curl http://localhost:8000/api
```

```json
{
  "message": "Welcome to the Greeter API!",
  "docs": "/docs",
  "ui": "/"
}
```

### GET /greet

Generate a greeting.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `name` | string | World | Name to greet |
| `language` | string | en | Language code |
| `time_based` | bool | false | Use time-based greeting |

**Example:**

```bash
curl "http://localhost:8000/greet?name=Alice&language=es"
```

```json
{
  "greeting": "Hola, Alice!",
  "name": "Alice",
  "language": "es",
  "time_based": false
}
```

### GET /greet/{name}

Generate a greeting using path parameter.

```bash
curl "http://localhost:8000/greet/Bob?language=fr"
```

### GET /languages

List available languages.

```bash
curl http://localhost:8000/languages
```

```json
{
  "languages": ["en", "es", "fr", "de", "ja"],
  "count": 5
}
```

### GET /history

Get greeting history.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `limit` | int | 10 | Max records (1-100) |
| `name` | string | null | Filter by name |

```bash
curl "http://localhost:8000/history?limit=5"
```

### GET /stats

Get greeting statistics.

```bash
curl http://localhost:8000/stats
```

```json
{
  "total_greetings": 42,
  "unique_names": 15,
  "by_language": {
    "en": 25,
    "es": 10,
    "fr": 7
  }
}
```

### GET /export/{format}

Export history to file.

**Formats:** csv, json, md, html

```bash
curl "http://localhost:8000/export/json?limit=100" -o greetings.json
```

### GET /plugins

List loaded plugins.

### WS /ws

WebSocket endpoint for real-time greetings.

## Authentication

Protected endpoints require an API key:

```bash
curl -H "X-API-Key: greet_xxx..." http://localhost:8000/greet
```

Or as query parameter:

```bash
curl "http://localhost:8000/greet?api_key=greet_xxx..."
```

## OpenAPI Docs

Interactive API documentation is available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Python Client

```python
import httpx

client = httpx.Client(base_url="http://localhost:8000")

# Get greeting
response = client.get("/greet", params={"name": "Alice", "language": "es"})
print(response.json()["greeting"])  # Hola, Alice!

# Get stats
stats = client.get("/stats").json()
print(f"Total: {stats['total_greetings']}")
```
