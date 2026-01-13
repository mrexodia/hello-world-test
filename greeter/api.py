"""REST API for the Greeter service."""

from pathlib import Path
from fastapi import FastAPI, Query, Request, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional
import tempfile
from .greeter import Greeter
from .database import Database
from .logging_config import logger
from .websocket import manager, greeting_handler
from .export import Exporter
from .plugins import plugin_manager
from .metrics import metrics

# Paths
BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Greeter API",
    description="A friendly multilingual greeting service",
    version="1.0.0",
)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Templates
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Database
db = Database()


class GreetingResponse(BaseModel):
    greeting: str
    name: str
    language: str
    time_based: bool


class LanguagesResponse(BaseModel):
    languages: list[str]
    count: int


class HistoryItem(BaseModel):
    greeting: str
    name: str
    language: str
    time_based: bool
    created_at: str


class HistoryResponse(BaseModel):
    history: list[HistoryItem]
    count: int


class StatsResponse(BaseModel):
    total_greetings: int
    unique_names: int
    by_language: dict[str, int]


@app.get("/", response_class=HTMLResponse, tags=["ui"])
async def home(request: Request):
    """Serve the web UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api", tags=["root"])
def api_root():
    """API welcome endpoint."""
    return {"message": "Welcome to the Greeter API!", "docs": "/docs", "ui": "/"}


@app.get("/greet", response_model=GreetingResponse, tags=["greetings"])
def greet(
    name: str = Query(default="World", description="Name to greet"),
    language: str = Query(default="en", description="Language code (en, es, fr, de, ja)"),
    time_based: bool = Query(default=False, description="Use time-based greeting"),
):
    """Generate a personalized greeting."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet(use_time=time_based)
    
    # Save to database
    db.save_greeting(name, greeter.language, greeting, time_based)
    logger.info(f"Greeting generated: {greeting}")
    
    return GreetingResponse(
        greeting=greeting,
        name=name,
        language=greeter.language,
        time_based=time_based,
    )


@app.get("/greet/{name}", response_model=GreetingResponse, tags=["greetings"])
def greet_path(
    name: str,
    language: str = Query(default="en", description="Language code"),
    time_based: bool = Query(default=False, alias="time", description="Use time-based greeting"),
):
    """Generate a greeting using path parameter."""
    greeter = Greeter(name, language=language)
    greeting = greeter.greet(use_time=time_based)
    
    # Save to database
    db.save_greeting(name, greeter.language, greeting, time_based)
    
    return GreetingResponse(
        greeting=greeting,
        name=name,
        language=greeter.language,
        time_based=time_based,
    )


@app.get("/languages", response_model=LanguagesResponse, tags=["languages"])
def list_languages():
    """List all available languages."""
    greeter = Greeter()
    langs = greeter.available_languages
    return LanguagesResponse(languages=langs, count=len(langs))


@app.get("/history", response_model=HistoryResponse, tags=["history"])
def get_history(
    limit: int = Query(default=10, ge=1, le=100, description="Number of records"),
    name: Optional[str] = Query(default=None, description="Filter by name"),
):
    """Get greeting history."""
    records = db.get_history(limit=limit, name=name)
    history = [
        HistoryItem(
            greeting=r.greeting,
            name=r.name,
            language=r.language,
            time_based=r.time_based,
            created_at=r.created_at.isoformat(),
        )
        for r in records
    ]
    return HistoryResponse(history=history, count=len(history))


@app.get("/stats", response_model=StatsResponse, tags=["statistics"])
def get_stats():
    """Get greeting statistics."""
    stats = db.get_stats()
    return StatsResponse(
        total_greetings=stats["total_greetings"],
        unique_names=stats["unique_names"],
        by_language=stats["by_language"],
    )


@app.get("/export/{format}", tags=["export"])
async def export_history(
    format: str,
    limit: int = Query(default=100, ge=1, le=10000),
):
    """Export greeting history to file (csv, json, markdown, html)."""
    exporter = Exporter(db)
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{format}") as f:
        output_path = f.name
    
    if format == "csv":
        exporter.to_csv(output_path, limit=limit)
        media_type = "text/csv"
    elif format == "json":
        exporter.to_json(output_path, limit=limit)
        media_type = "application/json"
    elif format in ("md", "markdown"):
        exporter.to_markdown(output_path, limit=limit)
        media_type = "text/markdown"
    elif format == "html":
        exporter.to_html(output_path, limit=limit)
        media_type = "text/html"
    else:
        return {"error": f"Unsupported format: {format}"}
    
    return FileResponse(
        output_path,
        media_type=media_type,
        filename=f"greetings.{format}",
    )


@app.get("/plugins", tags=["plugins"])
def list_plugins():
    """List loaded plugins."""
    return {
        "plugins": [
            {
                "name": p.name,
                "version": p.version,
                "description": p.description,
            }
            for p in plugin_manager.plugins
        ],
        "count": len(plugin_manager.plugins),
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time greetings."""
    def greeter_func(name: str, language: str, time_based: bool) -> str:
        greeter = Greeter(name, language=language)
        greeting = greeter.greet(use_time=time_based)
        db.save_greeting(name, greeter.language, greeting, time_based)
        return greeting
    
    await greeting_handler(websocket, greeter_func)


@app.get("/ws/stats", tags=["websocket"])
def websocket_stats():
    """Get WebSocket connection statistics."""
    return manager.get_stats()


@app.get("/metrics", tags=["monitoring"])
def prometheus_metrics():
    """Prometheus metrics endpoint."""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(metrics.collect(), media_type="text/plain")


def run_server(host: str = "127.0.0.1", port: int = 8000):
    """Run the API server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
