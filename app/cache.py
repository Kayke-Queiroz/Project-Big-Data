from __future__ import annotations

import json
from typing import Any

from flask import current_app
from redis import Redis

from .extensions import get_redis


def _client() -> Redis:
    return get_redis(current_app)


def _ttl() -> int:
    return current_app.config["CACHE_TTL_SECONDS"]


def cache_key_all_products() -> str:
    return "products:all"


def cache_key_product(product_id: str) -> str:
    return f"products:{product_id}"


def get_cached_json(key: str) -> Any | None:
    raw = _client().get(key)
    if not raw:
        return None
    return json.loads(raw)


def set_cached_json(key: str, payload: Any) -> None:
    _client().setex(key, _ttl(), json.dumps(payload))


def invalidate(keys: list[str]) -> None:
    if not keys:
        return
    _client().delete(*keys)

