"""Database module for storing greeting history."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class GreetingRecord:
    id: int
    name: str
    language: str
    greeting: str
    time_based: bool
    created_at: datetime


class Database:
    """SQLite database for greeting history."""
    
    def __init__(self, db_path: str = "greetings.db"):
        self.db_path = Path(db_path)
        self._init_db()
    
    def _init_db(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS greetings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    language TEXT NOT NULL,
                    greeting TEXT NOT NULL,
                    time_based BOOLEAN NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_greetings_name ON greetings(name)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_greetings_created ON greetings(created_at)
            """)
            conn.commit()
    
    def save_greeting(self, name: str, language: str, greeting: str, time_based: bool) -> int:
        """Save a greeting to the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO greetings (name, language, greeting, time_based) VALUES (?, ?, ?, ?)",
                (name, language, greeting, time_based)
            )
            conn.commit()
            return cursor.lastrowid
    
    def get_history(self, limit: int = 10, name: Optional[str] = None) -> list[GreetingRecord]:
        """Get greeting history."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            if name:
                rows = conn.execute(
                    "SELECT * FROM greetings WHERE name = ? ORDER BY created_at DESC LIMIT ?",
                    (name, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM greetings ORDER BY created_at DESC LIMIT ?",
                    (limit,)
                ).fetchall()
            
            return [
                GreetingRecord(
                    id=row["id"],
                    name=row["name"],
                    language=row["language"],
                    greeting=row["greeting"],
                    time_based=bool(row["time_based"]),
                    created_at=datetime.fromisoformat(row["created_at"])
                )
                for row in rows
            ]
    
    def get_stats(self) -> dict:
        """Get greeting statistics."""
        with sqlite3.connect(self.db_path) as conn:
            total = conn.execute("SELECT COUNT(*) FROM greetings").fetchone()[0]
            by_language = dict(conn.execute(
                "SELECT language, COUNT(*) FROM greetings GROUP BY language"
            ).fetchall())
            unique_names = conn.execute("SELECT COUNT(DISTINCT name) FROM greetings").fetchone()[0]
            
            return {
                "total_greetings": total,
                "unique_names": unique_names,
                "by_language": by_language,
            }
    
    def clear(self):
        """Clear all greeting history."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM greetings")
            conn.commit()
