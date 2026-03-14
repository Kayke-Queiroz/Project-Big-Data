from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from flask import current_app

from ..models import history_repository, product_repository


def _base_path() -> Path:
    base = Path(current_app.config["DATA_LAKE_PATH"]).resolve()
    base.mkdir(parents=True, exist_ok=True)
    return base


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _write_dataset(name: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    base = _base_path()
    dataset_dir = base / name
    dataset_dir.mkdir(exist_ok=True)

    df = pd.DataFrame(rows)
    if df.empty:
        # garante colunas previsíveis para BI mesmo sem dados
        df = pd.DataFrame([{}])

    export_time = datetime.now(timezone.utc).isoformat()
    df["_exported_at"] = export_time

    version = _timestamp()
    latest_path = base / f"{name}_latest.parquet"
    versioned_path = dataset_dir / f"{version}.parquet"

    df.to_parquet(latest_path, index=False)
    df.to_parquet(versioned_path, index=False)

    return {
        "dataset": name,
        "linhas": len(rows),
        "latest": str(latest_path),
        "versionado": str(versioned_path),
        "exported_at": export_time,
    }


def export_to_lake() -> dict[str, Any]:
    products = product_repository.list_products()
    history = history_repository.list_all_events()

    manifest = {
        "produtos": _write_dataset("produtos", products),
        "historico_produtos": _write_dataset("historico_produtos", history),
    }

    manifest_path = _base_path() / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "manifesto": str(manifest_path),
        "datasets": manifest,
    }

