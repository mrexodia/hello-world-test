"""Tests for the export functionality."""

import pytest
import tempfile
import os
import json
import csv
from greeter.database import Database
from greeter.export import Exporter


@pytest.fixture
def db_with_data():
    """Create a database with test data."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    db = Database(db_path)
    db.save_greeting("Alice", "en", "Hello, Alice!", False)
    db.save_greeting("Carlos", "es", "Hola, Carlos!", True)
    db.save_greeting("Marie", "fr", "Bonjour, Marie!", False)
    
    yield db
    
    os.unlink(db_path)


class TestExport:
    
    def test_export_to_csv(self, db_with_data):
        """Test exporting to CSV."""
        exporter = Exporter(db_with_data)
        
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            output_path = f.name
        
        try:
            count = exporter.to_csv(output_path)
            assert count == 3
            
            with open(output_path, 'r') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            assert len(rows) == 4  # Header + 3 records
            assert rows[0] == ['ID', 'Name', 'Language', 'Greeting', 'Time-based', 'Created At']
        finally:
            os.unlink(output_path)
    
    def test_export_to_json(self, db_with_data):
        """Test exporting to JSON."""
        exporter = Exporter(db_with_data)
        
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = f.name
        
        try:
            count = exporter.to_json(output_path)
            assert count == 3
            
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert data["count"] == 3
            assert len(data["greetings"]) == 3
            assert "exported_at" in data
        finally:
            os.unlink(output_path)
    
    def test_export_to_markdown(self, db_with_data):
        """Test exporting to Markdown."""
        exporter = Exporter(db_with_data)
        
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        
        try:
            count = exporter.to_markdown(output_path)
            assert count == 3
            
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert "# Greeting History Report" in content
            assert "## Statistics" in content
            assert "Alice" in content
        finally:
            os.unlink(output_path)
    
    def test_export_to_html(self, db_with_data):
        """Test exporting to HTML."""
        exporter = Exporter(db_with_data)
        
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name
        
        try:
            count = exporter.to_html(output_path)
            assert count == 3
            
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert "<!DOCTYPE html>" in content
            assert "Greeting History Report" in content
            assert "Alice" in content
        finally:
            os.unlink(output_path)
    
    def test_export_with_limit(self, db_with_data):
        """Test export respects limit."""
        exporter = Exporter(db_with_data)
        
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = f.name
        
        try:
            count = exporter.to_json(output_path, limit=2)
            assert count == 2
            
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert len(data["greetings"]) == 2
        finally:
            os.unlink(output_path)
