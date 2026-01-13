"""Tests for the authentication module."""

import pytest
import tempfile
import os
from datetime import datetime, timedelta
from greeter.auth import APIKey, APIKeyManager, RateLimiter


@pytest.fixture
def key_manager():
    """Create a temporary key manager."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        keys_file = f.name
    
    manager = APIKeyManager(keys_file)
    yield manager
    
    os.unlink(keys_file)


class TestAPIKey:
    
    def test_api_key_not_expired(self):
        """Test API key that is not expired."""
        key = APIKey(
            key_hash="abc123",
            name="test",
            created_at=datetime.now().isoformat(),
            expires_at=(datetime.now() + timedelta(days=30)).isoformat(),
        )
        assert key.is_expired() is False
    
    def test_api_key_expired(self):
        """Test API key that is expired."""
        key = APIKey(
            key_hash="abc123",
            name="test",
            created_at=datetime.now().isoformat(),
            expires_at=(datetime.now() - timedelta(days=1)).isoformat(),
        )
        assert key.is_expired() is True
    
    def test_api_key_no_expiry(self):
        """Test API key with no expiry."""
        key = APIKey(
            key_hash="abc123",
            name="test",
            created_at=datetime.now().isoformat(),
        )
        assert key.is_expired() is False
    
    def test_api_key_has_scope(self):
        """Test scope checking."""
        key = APIKey(
            key_hash="abc123",
            name="test",
            created_at=datetime.now().isoformat(),
            scopes=["read", "write"],
        )
        assert key.has_scope("read") is True
        assert key.has_scope("admin") is False


class TestAPIKeyManager:
    
    def test_create_key(self, key_manager):
        """Test creating an API key."""
        raw_key = key_manager.create_key("test-key")
        
        assert raw_key.startswith("greet_")
        assert len(raw_key) > 20
    
    def test_validate_key(self, key_manager):
        """Test validating an API key."""
        raw_key = key_manager.create_key("test-key")
        
        key = key_manager.validate_key(raw_key)
        
        assert key is not None
        assert key.name == "test-key"
    
    def test_validate_invalid_key(self, key_manager):
        """Test validating an invalid API key."""
        key = key_manager.validate_key("invalid_key")
        assert key is None
    
    def test_revoke_key(self, key_manager):
        """Test revoking an API key."""
        raw_key = key_manager.create_key("test-key")
        
        result = key_manager.revoke_key("test-key")
        
        assert result is True
        assert key_manager.validate_key(raw_key) is None
    
    def test_list_keys(self, key_manager):
        """Test listing API keys."""
        key_manager.create_key("key1")
        key_manager.create_key("key2")
        
        keys = key_manager.list_keys()
        
        assert len(keys) == 2
        assert any(k["name"] == "key1" for k in keys)
        assert any(k["name"] == "key2" for k in keys)
    
    def test_key_with_expiry(self, key_manager):
        """Test creating a key with expiry."""
        raw_key = key_manager.create_key("expiring-key", expires_in_days=30)
        
        key = key_manager.validate_key(raw_key)
        
        assert key is not None
        assert key.expires_at is not None
    
    def test_key_with_custom_rate_limit(self, key_manager):
        """Test creating a key with custom rate limit."""
        raw_key = key_manager.create_key("limited-key", rate_limit=50)
        
        key = key_manager.validate_key(raw_key)
        
        assert key.rate_limit == 50


class TestRateLimiter:
    
    def test_allows_within_limit(self):
        """Test that requests within limit are allowed."""
        limiter = RateLimiter()
        
        for _ in range(5):
            assert limiter.is_allowed("client1", limit=10) is True
    
    def test_blocks_over_limit(self):
        """Test that requests over limit are blocked."""
        limiter = RateLimiter()
        
        for _ in range(10):
            limiter.is_allowed("client1", limit=10)
        
        assert limiter.is_allowed("client1", limit=10) is False
    
    def test_separate_clients(self):
        """Test that different clients have separate limits."""
        limiter = RateLimiter()
        
        for _ in range(10):
            limiter.is_allowed("client1", limit=10)
        
        # Client 2 should still be allowed
        assert limiter.is_allowed("client2", limit=10) is True
    
    def test_get_remaining(self):
        """Test getting remaining requests."""
        limiter = RateLimiter()
        
        for _ in range(3):
            limiter.is_allowed("client1", limit=10)
        
        remaining = limiter.get_remaining("client1", limit=10)
        assert remaining == 7
