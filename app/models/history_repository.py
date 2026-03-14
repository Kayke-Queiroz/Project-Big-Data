from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from flask import current_app
from pymongo.collection import Collection

from ..extensions import get_mongo_db
from ..utils import serialize_history_entry


def _collection() -> Collection:
    db = get_mongo_db(current_app)
    return db["historico_produtos"]


def record_event(product: dict[str, Any], action: str) -> None:
    if not product:
        return

    entry = {
        "produto_id": product.get("id"),
        "acao": action,
        "dados": product,
        "timestamp": datetime.now(timezone.utc),
    }
    _collection().insert_one(entry)


def list_events(limit: int = 20) -> list[dict[str, Any]]:
    cursor = (
        _collection()
        .find()
        .sort("timestamp", -1)
        .limit(limit)
    )
    return [serialize_history_entry(doc) for doc in cursor]


def list_all_events() -> list[dict[str, Any]]:
    cursor = _collection().find().sort("timestamp", -1)
    return [serialize_history_entry(doc) for doc in cursor]

