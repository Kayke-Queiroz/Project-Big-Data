from __future__ import annotations

from typing import Any
from datetime import datetime, timezone

from bson import ObjectId


def serialize_product(document: dict[str, Any] | None) -> dict[str, Any] | None:
    if not document:
        return None
    document = document.copy()
    document["id"] = str(document.pop("_id"))
    return document


def validate_payload(payload: dict[str, Any], *, partial: bool = False) -> tuple[bool, list[str]]:
    required_fields = {"nome": str, "preco": (int, float), "categoria": str}
    errors: list[str] = []

    if not partial:
        missing = [field for field in required_fields if field not in payload]
        if missing:
            errors.append(f"Campos obrigatórios faltando: {', '.join(missing)}")

    for field, expected_type in required_fields.items():
        if field in payload and not isinstance(payload[field], expected_type):
            if isinstance(expected_type, tuple):
                type_names = "/".join(t.__name__ for t in expected_type)
            else:
                type_names = expected_type.__name__
            errors.append(f"'{field}' deve ser {type_names}")

    return len(errors) == 0, errors


def merge_payload(target: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
    allowed_fields = {"nome", "preco", "categoria", "descricao", "tags"}
    return {**target, **{k: v for k, v in updates.items() if k in allowed_fields}}


def is_valid_object_id(product_id: str) -> bool:
    return ObjectId.is_valid(product_id)


def serialize_history_entry(document: dict[str, Any]) -> dict[str, Any]:
    document = document.copy()
    document["id"] = str(document.pop("_id"))

    ts = document.get("timestamp")
    if isinstance(ts, datetime):
        document["timestamp"] = ts.astimezone(timezone.utc).isoformat()

    return document

