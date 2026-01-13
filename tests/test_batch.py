"""Tests for batch greeting operations."""

import pytest
import tempfile
import os
import json
import csv
from greeter.batch import (
    greet_from_csv,
    greet_from_json,
    greet_from_list,
    save_batch_results,
    BatchResult,
)


class TestBatch:
    
    def test_greet_from_list(self):
        """Test greeting from a list of names."""
        names = ["Alice", "Bob", "Charlie"]
        
        result = greet_from_list(names, language="en", save_to_db=False)
        
        assert result.total == 3
        assert result.successful == 3
        assert result.failed == 0
        assert len(result.greetings) == 3
    
    def test_greet_from_csv(self):
        """Test greeting from CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["name", "language"])
            writer.writerow(["Alice", "en"])
            writer.writerow(["Carlos", "es"])
            writer.writerow(["Marie", "fr"])
            csv_path = f.name
        
        try:
            result = greet_from_csv(csv_path, save_to_db=False)
            
            assert result.total == 3
            assert result.successful == 3
            assert "Hello, Alice!" in result.greetings[0]["greeting"]
            assert "Hola, Carlos!" in result.greetings[1]["greeting"]
            assert "Bonjour, Marie!" in result.greetings[2]["greeting"]
        finally:
            os.unlink(csv_path)
    
    def test_greet_from_json_list(self):
        """Test greeting from JSON list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(["Alice", "Bob"], f)
            json_path = f.name
        
        try:
            result = greet_from_json(json_path, save_to_db=False)
            
            assert result.total == 2
            assert result.successful == 2
        finally:
            os.unlink(json_path)
    
    def test_greet_from_json_objects(self):
        """Test greeting from JSON objects."""
        data = [
            {"name": "Alice", "language": "en"},
            {"name": "Hans", "language": "de"},
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(data, f)
            json_path = f.name
        
        try:
            result = greet_from_json(json_path, save_to_db=False)
            
            assert result.total == 2
            assert "Hallo, Hans!" in result.greetings[1]["greeting"]
        finally:
            os.unlink(json_path)
    
    def test_batch_with_errors(self):
        """Test batch handling of invalid entries."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["name", "language"])
            writer.writerow(["Alice", "en"])
            writer.writerow(["", "es"])  # Missing name
            writer.writerow(["Bob", "en"])
            csv_path = f.name
        
        try:
            result = greet_from_csv(csv_path, save_to_db=False)
            
            assert result.successful == 2
            assert result.failed == 1
            assert len(result.errors) == 1
        finally:
            os.unlink(csv_path)
    
    def test_save_batch_results_json(self):
        """Test saving batch results to JSON."""
        result = BatchResult(
            total=2,
            successful=2,
            failed=0,
            greetings=[
                {"name": "Alice", "language": "en", "greeting": "Hello, Alice!", "flag": "🇬🇧"},
            ],
            errors=[],
        )
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            output_path = f.name
        
        try:
            save_batch_results(result, output_path, format="json")
            
            with open(output_path) as f:
                data = json.load(f)
            
            assert data["summary"]["total"] == 2
            assert len(data["greetings"]) == 1
        finally:
            os.unlink(output_path)
    
    def test_save_batch_results_csv(self):
        """Test saving batch results to CSV."""
        result = BatchResult(
            total=1,
            successful=1,
            failed=0,
            greetings=[
                {"name": "Alice", "language": "en", "greeting": "Hello, Alice!", "flag": "🇬🇧"},
            ],
            errors=[],
        )
        
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as f:
            output_path = f.name
        
        try:
            save_batch_results(result, output_path, format="csv")
            
            with open(output_path) as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            assert len(rows) == 2  # Header + 1 row
            assert rows[1][0] == "Alice"
        finally:
            os.unlink(output_path)
