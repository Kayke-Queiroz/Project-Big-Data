from __future__ import annotations

from typing import Any

import redis
from flask import Flask
from pymongo import MongoClient


mongo_client: MongoClient | None = None
redis_client: redis.Redis | None = None


def init_extensions(app: Flask) -> None:
    global mongo_client, redis_client

    mongo_client = MongoClient(app.config["MONGO_URI"])
    app.mongo_db = mongo_client[app.config["MONGO_DB"]]  # type: ignore[attr-defined]

    redis_client = redis.Redis(
        host=app.config["REDIS_HOST"],
        port=app.config["REDIS_PORT"],
        db=app.config["REDIS_DB"],
        decode_responses=True,
    )
    app.redis_client = redis_client  # type: ignore[attr-defined]


def get_mongo_db(app: Flask) -> Any:
    return getattr(app, "mongo_db")


def get_redis(app: Flask) -> redis.Redis:
    return getattr(app, "redis_client")

