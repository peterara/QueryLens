import os
import time
import requests
from collections import OrderedDict
from threading import RLock

print(">>> query.py loaded")

from fastapi import APIRouter, Response
from pydantic import BaseModel
from typing import Dict

router = APIRouter()


class LRUCache:
    """Simple threadsafe LRU cache with TTL for small payloads."""

    def __init__(self, capacity: int = 256, ttl_seconds: int = 900) -> None:
        self.capacity = capacity
        self.ttl_seconds = ttl_seconds
        self._store: "OrderedDict[str, tuple[dict, float]]" = OrderedDict()
        self._lock = RLock()

    def _is_expired(self, created_at: float) -> bool:
        return (time.time() - created_at) > self.ttl_seconds

    def get(self, key: str):
        with self._lock:
            if key in self._store:
                value, created_at = self._store[key]
                if self._is_expired(created_at):
                    del self._store[key]
                    return None
                self._store.move_to_end(key)
                return value
            return None

    def set(self, key: str, value: dict) -> None:
        with self._lock:
            if key in self._store:
                del self._store[key]
            self._store[key] = (value, time.time())
            self._store.move_to_end(key)
            if len(self._store) > self.capacity:
                self._store.popitem(last=False)


# Cache for generated SQL by normalized question
_sql_cache = LRUCache(capacity=256, ttl_seconds=15 * 60)

def clear_sql_cache():
    """Clear the SQL cache - useful for testing"""
    global _sql_cache
    _sql_cache = LRUCache(capacity=256, ttl_seconds=15 * 60)

class QueryRequest(BaseModel):
    question: str

def _generate_sql_logic(request: QueryRequest) -> Dict[str, str]:
    """Core SQL generation logic without FastAPI Response dependency"""
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    if not openrouter_api_key:
        return {"sql": "", "explanation": "OpenRouter API key not set. Please set the OPENROUTER_API_KEY environment variable."}
    
    # Try cache first (only if API key is available)
    normalized_key = request.question.strip().lower()
    cached = _sql_cache.get(normalized_key)
    if cached is not None:
        print(f"[CACHE] HIT for '{normalized_key}'")
        return cached
    api_url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {openrouter_api_key}",
        "Content-Type": "application/json"
    }
    # You can change the model here if you want a different one
    model = "openai/gpt-3.5-turbo"
    prompt = f"Convert the following natural language question to a SQL query. Only return the SQL query.\nQuestion: {request.question}\nSQL:"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that converts natural language to SQL queries."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150,
        "temperature": 0
    }
    try:
        api_response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        api_response.raise_for_status()
        result = api_response.json()
        sql = result["choices"][0]["message"]["content"].strip() if "choices" in result and result["choices"] else ""
        explanation = f"Generated SQL for: '{request.question}'"
    except Exception as e:
        sql = ""
        explanation = f"Error: {str(e)}"
    
    response_payload = {"sql": sql, "explanation": explanation}
    # Cache only successful, non-empty SQL responses
    if sql:
        _sql_cache.set(normalized_key, response_payload)
        print(f"[CACHE] MISS for '{normalized_key}' → cached result")
    else:
        print(f"[CACHE] MISS for '{normalized_key}' → no cache (empty/error)")
    
    return response_payload


@router.post("/generate-sql")
def generate_sql(request: QueryRequest, response: Response) -> Dict[str, str]:
    """FastAPI endpoint wrapper for SQL generation"""
    result = _generate_sql_logic(request)
    
    # Set cache headers based on whether we used cache
    normalized_key = request.question.strip().lower()
    cached = _sql_cache.get(normalized_key)
    if cached is not None:
        response.headers["X-Cache"] = "HIT"
    else:
        response.headers["X-Cache"] = "MISS"
    
    return result


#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