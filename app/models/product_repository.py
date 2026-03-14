from __future__ import annotations

from typing import Any

from bson import ObjectId
from flask import current_app
from pymongo.collection import Collection
from pymongo import ReturnDocument

from ..extensions import get_mongo_db
from ..utils import serialize_product


def _collection() -> Collection:
    db = get_mongo_db(current_app)
    return db["produtos"]


def list_products() -> list[dict[str, Any]]:
    docs = _collection().find().sort("nome")
    return [serialize_product(doc) for doc in docs]


def get_product(product_id: str) -> dict[str, Any] | None:
    if not ObjectId.is_valid(product_id):
        return None
    doc = _collection().find_one({"_id": ObjectId(product_id)})
    return serialize_product(doc) if doc else None


def create_product(payload: dict[str, Any]) -> dict[str, Any]:
    result = _collection().insert_one(payload)
    payload["_id"] = result.inserted_id
    return serialize_product(payload)


def update_product(product_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    if not ObjectId.is_valid(product_id):
        return None

    updated = _collection().find_one_and_update(
        {"_id": ObjectId(product_id)},
        {"$set": payload},
        return_document=ReturnDocument.AFTER,
    )
    return serialize_product(updated) if updated else None


def delete_product(product_id: str) -> bool:
    if not ObjectId.is_valid(product_id):
        return False
    result = _collection().delete_one({"_id": ObjectId(product_id)})
    return result.deleted_count == 1

