"""Batch greeting operations."""

import csv
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from .greeter import Greeter
from .database import Database


@dataclass
class BatchResult:
    """Result of a batch greeting operation."""
    total: int
    successful: int
    failed: int
    greetings: List[Dict[str, Any]]
    errors: List[Dict[str, Any]]


def greet_from_csv(
    file_path: str,
    name_column: str = "name",
    language_column: Optional[str] = "language",
    default_language: str = "en",
    save_to_db: bool = True,
) -> BatchResult:
    """
    Generate greetings from a CSV file.
    
    CSV format:
        name,language
        Alice,en
        Carlos,es
        Marie,fr
    
    Args:
        file_path: Path to CSV file
        name_column: Column name for names
        language_column: Column name for language (optional)
        default_language: Default language if not specified
        save_to_db: Whether to save greetings to database
    
    Returns:
        BatchResult with all greetings
    """
    db = Database() if save_to_db else None
    greetings = []
    errors = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row_num, row in enumerate(reader, start=2):
            try:
                name = row.get(name_column, "").strip()
                if not name:
                    errors.append({
                        "row": row_num,
                        "error": f"Missing {name_column}",
                        "data": row,
                    })
                    continue
                
                language = default_language
                if language_column and language_column in row:
                    lang = row[language_column].strip().lower()
                    if lang in Greeter.GREETINGS:
                        language = lang
                
                greeter = Greeter(name, language)
                greeting = greeter.greet()
                
                if db:
                    db.save_greeting(name, language, greeting, False)
                
                greetings.append({
                    "row": row_num,
                    "name": name,
                    "language": language,
                    "greeting": greeting,
                    "flag": greeter.flag,
                })
            
            except Exception as e:
                errors.append({
                    "row": row_num,
                    "error": str(e),
                    "data": row,
                })
    
    return BatchResult(
        total=len(greetings) + len(errors),
        successful=len(greetings),
        failed=len(errors),
        greetings=greetings,
        errors=errors,
    )


def greet_from_json(
    file_path: str,
    default_language: str = "en",
    save_to_db: bool = True,
) -> BatchResult:
    """
    Generate greetings from a JSON file.
    
    JSON format:
        [
            {"name": "Alice", "language": "en"},
            {"name": "Carlos", "language": "es"}
        ]
    
    Or simple list:
        ["Alice", "Bob", "Charlie"]
    """
    db = Database() if save_to_db else None
    greetings = []
    errors = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not isinstance(data, list):
        data = [data]
    
    for idx, item in enumerate(data):
        try:
            if isinstance(item, str):
                name = item
                language = default_language
            elif isinstance(item, dict):
                name = item.get("name", "").strip()
                language = item.get("language", default_language).lower()
                if language not in Greeter.GREETINGS:
                    language = default_language
            else:
                errors.append({
                    "index": idx,
                    "error": "Invalid item format",
                    "data": item,
                })
                continue
            
            if not name:
                errors.append({
                    "index": idx,
                    "error": "Missing name",
                    "data": item,
                })
                continue
            
            greeter = Greeter(name, language)
            greeting = greeter.greet()
            
            if db:
                db.save_greeting(name, language, greeting, False)
            
            greetings.append({
                "index": idx,
                "name": name,
                "language": language,
                "greeting": greeting,
                "flag": greeter.flag,
            })
        
        except Exception as e:
            errors.append({
                "index": idx,
                "error": str(e),
                "data": item,
            })
    
    return BatchResult(
        total=len(greetings) + len(errors),
        successful=len(greetings),
        failed=len(errors),
        greetings=greetings,
        errors=errors,
    )


def greet_from_list(
    names: List[str],
    language: str = "en",
    save_to_db: bool = True,
) -> BatchResult:
    """Generate greetings for a list of names."""
    db = Database() if save_to_db else None
    greetings = []
    
    for name in names:
        greeter = Greeter(name.strip(), language)
        greeting = greeter.greet()
        
        if db:
            db.save_greeting(name, language, greeting, False)
        
        greetings.append({
            "name": name,
            "language": language,
            "greeting": greeting,
            "flag": greeter.flag,
        })
    
    return BatchResult(
        total=len(greetings),
        successful=len(greetings),
        failed=0,
        greetings=greetings,
        errors=[],
    )


def save_batch_results(
    result: BatchResult,
    output_path: str,
    format: str = "json",
):
    """Save batch results to file."""
    path = Path(output_path)
    
    if format == "json":
        data = {
            "summary": {
                "total": result.total,
                "successful": result.successful,
                "failed": result.failed,
            },
            "greetings": result.greetings,
            "errors": result.errors,
        }
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    elif format == "csv":
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["name", "language", "flag", "greeting"])
            for g in result.greetings:
                writer.writerow([g["name"], g["language"], g["flag"], g["greeting"]])
    
    elif format == "txt":
        lines = [f"Batch Greetings ({result.successful}/{result.total} successful)", ""]
        for g in result.greetings:
            lines.append(f"{g['flag']} {g['greeting']}")
        if result.errors:
            lines.extend(["", "Errors:"])
            for e in result.errors:
                lines.append(f"  - {e}")
        path.write_text("\n".join(lines))
