"""Tests for the REST API."""

import pytest
from fastapi.testclient import TestClient
from greeter.api import app


@pytest.fixture
def client():
    return TestClient(app)


class TestAPI:
    
    def test_root(self, client):
        """Test root endpoint returns HTML."""
        response = client.get("/")
        assert response.status_code == 200
        assert "Greeter" in response.text
    
    def test_api_root(self, client):
        """Test API root endpoint."""
        response = client.get("/api")
        assert response.status_code == 200
        assert "Welcome" in response.json()["message"]
    
    def test_greet_default(self, client):
        """Test default greeting."""
        response = client.get("/greet")
        assert response.status_code == 200
        data = response.json()
        assert data["greeting"] == "Hello, World!"
        assert data["name"] == "World"
        assert data["language"] == "en"
    
    def test_greet_with_name(self, client):
        """Test greeting with custom name."""
        response = client.get("/greet?name=Alice")
        assert response.status_code == 200
        assert response.json()["greeting"] == "Hello, Alice!"
    
    def test_greet_spanish(self, client):
        """Test Spanish greeting."""
        response = client.get("/greet?name=Carlos&language=es")
        assert response.status_code == 200
        data = response.json()
        assert data["greeting"] == "Hola, Carlos!"
        assert data["language"] == "es"
    
    def test_greet_path_param(self, client):
        """Test greeting with path parameter."""
        response = client.get("/greet/Bob")
        assert response.status_code == 200
        assert response.json()["greeting"] == "Hello, Bob!"
    
    def test_greet_path_with_language(self, client):
        """Test path greeting with language."""
        response = client.get("/greet/Marie?language=fr")
        assert response.status_code == 200
        assert response.json()["greeting"] == "Bonjour, Marie!"
    
    def test_list_languages(self, client):
        """Test languages endpoint."""
        response = client.get("/languages")
        assert response.status_code == 200
        data = response.json()
        assert "en" in data["languages"]
        assert data["count"] == 29
    
    def test_invalid_language_fallback(self, client):
        """Test invalid language falls back to English."""
        response = client.get("/greet?name=Test&language=invalid")
        assert response.status_code == 200
        data = response.json()
        assert data["language"] == "en"
        assert data["greeting"] == "Hello, Test!"
    
    def test_history_endpoint(self, client):
        """Test history endpoint."""
        # Generate a greeting first
        client.get("/greet?name=HistoryTest")
        
        response = client.get("/history")
        assert response.status_code == 200
        data = response.json()
        assert "history" in data
        assert "count" in data
    
    def test_stats_endpoint(self, client):
        """Test stats endpoint."""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_greetings" in data
        assert "unique_names" in data
        assert "by_language" in data
