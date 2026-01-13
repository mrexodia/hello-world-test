"""Tests for the database module."""

import pytest
import tempfile
import os
from greeter.database import Database, GreetingRecord


@pytest.fixture
def db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    database = Database(db_path)
    yield database
    
    # Cleanup
    os.unlink(db_path)


class TestDatabase:
    
    def test_save_greeting(self, db):
        """Test saving a greeting."""
        record_id = db.save_greeting("Alice", "en", "Hello, Alice!", False)
        assert record_id == 1
    
    def test_get_history(self, db):
        """Test retrieving greeting history."""
        db.save_greeting("Alice", "en", "Hello, Alice!", False)
        db.save_greeting("Bob", "es", "Hola, Bob!", True)
        
        history = db.get_history()
        assert len(history) == 2
        assert history[0].name == "Bob"  # Most recent first
        assert history[1].name == "Alice"
    
    def test_get_history_by_name(self, db):
        """Test filtering history by name."""
        db.save_greeting("Alice", "en", "Hello, Alice!", False)
        db.save_greeting("Bob", "es", "Hola, Bob!", False)
        db.save_greeting("Alice", "fr", "Bonjour, Alice!", False)
        
        history = db.get_history(name="Alice")
        assert len(history) == 2
        assert all(r.name == "Alice" for r in history)
    
    def test_get_history_limit(self, db):
        """Test history limit."""
        for i in range(10):
            db.save_greeting(f"User{i}", "en", f"Hello, User{i}!", False)
        
        history = db.get_history(limit=5)
        assert len(history) == 5
    
    def test_get_stats(self, db):
        """Test getting statistics."""
        db.save_greeting("Alice", "en", "Hello, Alice!", False)
        db.save_greeting("Bob", "en", "Hello, Bob!", False)
        db.save_greeting("Carlos", "es", "Hola, Carlos!", False)
        
        stats = db.get_stats()
        assert stats["total_greetings"] == 3
        assert stats["unique_names"] == 3
        assert stats["by_language"]["en"] == 2
        assert stats["by_language"]["es"] == 1
    
    def test_clear(self, db):
        """Test clearing the database."""
        db.save_greeting("Alice", "en", "Hello, Alice!", False)
        db.save_greeting("Bob", "es", "Hola, Bob!", False)
        
        db.clear()
        
        history = db.get_history()
        assert len(history) == 0
    
    def test_greeting_record_dataclass(self, db):
        """Test GreetingRecord dataclass."""
        db.save_greeting("Alice", "en", "Hello, Alice!", True)
        
        history = db.get_history()
        record = history[0]
        
        assert isinstance(record, GreetingRecord)
        assert record.name == "Alice"
        assert record.language == "en"
        assert record.greeting == "Hello, Alice!"
        assert record.time_based is True
        assert record.created_at is not None
