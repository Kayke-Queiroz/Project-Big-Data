import os


class Config:
    """Centraliza configurações (overridable via variáveis de ambiente)."""

    MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")
    MONGO_DB = os.getenv("MONGO_DB", "catalogo_produtos")

    REDIS_HOST = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))

    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "60"))

    DATA_LAKE_PATH = os.getenv("DATA_LAKE_PATH", "data_lake")

    JSON_SORT_KEYS = False

