"""Simple cache for responses."""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
import json


class ResponseCache:
    def __init__(self, ttl_seconds: int = 300):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = timedelta(seconds=ttl_seconds)
    
    def _generate_key(self, query: str, session_id: Optional[str] = None) -> str:
        key_data = {"query": query, "session_id": session_id or ""}
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, query: str, session_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        key = self._generate_key(query, session_id)
        if key in self.cache:
            entry = self.cache[key]
            if datetime.now() < entry["expires_at"]:
                return entry["data"]
            else:
                del self.cache[key]
        return None
    
    def set(self, query: str, response: Dict[str, Any], session_id: Optional[str] = None) -> None:
        key = self._generate_key(query, session_id)
        self.cache[key] = {
            "data": response,
            "expires_at": datetime.now() + self.ttl
        }
    
    def clear(self) -> None:
        self.cache.clear()
    
    def cleanup_expired(self) -> None:
        now = datetime.now()
        expired = [k for k, v in self.cache.items() if now >= v["expires_at"]]
        for k in expired:
            del self.cache[k]


response_cache = ResponseCache(ttl_seconds=300)

