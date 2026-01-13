"""Authentication and authorization for Greeter API."""

import secrets
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict
from dataclasses import dataclass, asdict
from functools import wraps

from fastapi import HTTPException, Security, Depends, Request
from fastapi.security import APIKeyHeader, APIKeyQuery


@dataclass
class APIKey:
    """API Key model."""
    key_hash: str
    name: str
    created_at: str
    expires_at: Optional[str] = None
    rate_limit: int = 100  # requests per minute
    scopes: list = None
    
    def __post_init__(self):
        if self.scopes is None:
            self.scopes = ["read", "write"]
    
    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return datetime.now() > datetime.fromisoformat(self.expires_at)
    
    def has_scope(self, scope: str) -> bool:
        return scope in self.scopes


class APIKeyManager:
    """Manages API keys."""
    
    def __init__(self, keys_file: str = "api_keys.json"):
        self.keys_file = Path(keys_file)
        self._keys: Dict[str, APIKey] = {}
        self._load_keys()
    
    def _load_keys(self):
        """Load keys from file."""
        if self.keys_file.exists():
            try:
                content = self.keys_file.read_text().strip()
                if content:
                    data = json.loads(content)
                    for key_hash, key_data in data.items():
                        self._keys[key_hash] = APIKey(**key_data)
            except json.JSONDecodeError:
                pass  # Empty or invalid file, start fresh
    
    def _save_keys(self):
        """Save keys to file."""
        data = {
            key_hash: asdict(key) 
            for key_hash, key in self._keys.items()
        }
        with open(self.keys_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def _hash_key(key: str) -> str:
        """Hash an API key."""
        return hashlib.sha256(key.encode()).hexdigest()
    
    def create_key(
        self, 
        name: str, 
        expires_in_days: Optional[int] = None,
        rate_limit: int = 100,
        scopes: list = None,
    ) -> str:
        """Create a new API key. Returns the raw key (only shown once)."""
        raw_key = f"greet_{secrets.token_urlsafe(32)}"
        key_hash = self._hash_key(raw_key)
        
        expires_at = None
        if expires_in_days:
            expires_at = (datetime.now() + timedelta(days=expires_in_days)).isoformat()
        
        self._keys[key_hash] = APIKey(
            key_hash=key_hash,
            name=name,
            created_at=datetime.now().isoformat(),
            expires_at=expires_at,
            rate_limit=rate_limit,
            scopes=scopes or ["read", "write"],
        )
        self._save_keys()
        
        return raw_key
    
    def validate_key(self, raw_key: str) -> Optional[APIKey]:
        """Validate an API key and return its data."""
        key_hash = self._hash_key(raw_key)
        key = self._keys.get(key_hash)
        
        if key is None:
            return None
        
        if key.is_expired():
            return None
        
        return key
    
    def revoke_key(self, name: str) -> bool:
        """Revoke an API key by name."""
        to_remove = None
        for key_hash, key in self._keys.items():
            if key.name == name:
                to_remove = key_hash
                break
        
        if to_remove:
            del self._keys[to_remove]
            self._save_keys()
            return True
        return False
    
    def list_keys(self) -> list:
        """List all API keys (without hashes)."""
        return [
            {
                "name": key.name,
                "created_at": key.created_at,
                "expires_at": key.expires_at,
                "rate_limit": key.rate_limit,
                "scopes": key.scopes,
                "expired": key.is_expired(),
            }
            for key in self._keys.values()
        ]


# Rate limiting
class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self):
        self._requests: Dict[str, list] = {}
    
    def is_allowed(self, key: str, limit: int, window_seconds: int = 60) -> bool:
        """Check if a request is allowed under the rate limit."""
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        if key not in self._requests:
            self._requests[key] = []
        
        # Clean old requests
        self._requests[key] = [
            ts for ts in self._requests[key] 
            if ts > window_start
        ]
        
        # Check limit
        if len(self._requests[key]) >= limit:
            return False
        
        # Record request
        self._requests[key].append(now)
        return True
    
    def get_remaining(self, key: str, limit: int, window_seconds: int = 60) -> int:
        """Get remaining requests in the current window."""
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        if key not in self._requests:
            return limit
        
        current = len([
            ts for ts in self._requests[key] 
            if ts > window_start
        ])
        
        return max(0, limit - current)


# Global instances
key_manager = APIKeyManager()
rate_limiter = RateLimiter()

# FastAPI security
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
api_key_query = APIKeyQuery(name="api_key", auto_error=False)


async def get_api_key(
    api_key_header: str = Security(api_key_header),
    api_key_query: str = Security(api_key_query),
) -> Optional[APIKey]:
    """Dependency to get and validate API key."""
    raw_key = api_key_header or api_key_query
    
    if raw_key is None:
        return None  # No auth required for public endpoints
    
    key = key_manager.validate_key(raw_key)
    if key is None:
        raise HTTPException(status_code=401, detail="Invalid or expired API key")
    
    return key


def require_auth(scopes: list = None):
    """Decorator to require authentication with specific scopes."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, api_key: APIKey = Depends(get_api_key), **kwargs):
            if api_key is None:
                raise HTTPException(status_code=401, detail="API key required")
            
            if scopes:
                for scope in scopes:
                    if not api_key.has_scope(scope):
                        raise HTTPException(
                            status_code=403, 
                            detail=f"Missing required scope: {scope}"
                        )
            
            # Rate limiting
            if not rate_limiter.is_allowed(api_key.key_hash, api_key.rate_limit):
                raise HTTPException(status_code=429, detail="Rate limit exceeded")
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
