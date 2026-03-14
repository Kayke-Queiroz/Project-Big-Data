from __future__ import annotations

import json
from typing import Any

from flask import Blueprint, jsonify, render_template, current_app

from ..extensions import get_mongo_db, get_redis

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/")
def admin_dashboard():
    """Página principal de administração"""
    return render_template("admin.html")


@bp.get("/mongo/products")
def get_mongo_products():
    """Retorna todos os produtos do MongoDB (raw)"""
    try:
        db = get_mongo_db(current_app)
        collection = db["produtos"]
        products = list(collection.find())
        
        # Serializar ObjectId para string
        for product in products:
            if "_id" in product:
                product["_id"] = str(product["_id"])
        
        return jsonify({
            "total": len(products),
            "dados": products
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.get("/mongo/history")
def get_mongo_history():
    """Retorna todo o histórico do MongoDB (raw)"""
    try:
        db = get_mongo_db(current_app)
        collection = db["historico_produtos"]
        history = list(collection.find().sort("timestamp", -1).limit(100))
        
        # Serializar ObjectId e datetime
        for entry in history:
            if "_id" in entry:
                entry["_id"] = str(entry["_id"])
            if "timestamp" in entry:
                entry["timestamp"] = entry["timestamp"].isoformat()
        
        return jsonify({
            "total": len(history),
            "dados": history
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.get("/mongo/stats")
def get_mongo_stats():
    """Estatísticas do MongoDB"""
    try:
        db = get_mongo_db(current_app)
        
        produtos_collection = db["produtos"]
        historico_collection = db["historico_produtos"]
        
        stats = {
            "produtos": {
                "total": produtos_collection.count_documents({}),
                "collection": "produtos"
            },
            "historico": {
                "total": historico_collection.count_documents({}),
                "collection": "historico_produtos"
            },
            "database": current_app.config["MONGO_DB"],
            "uri": current_app.config["MONGO_URI"]
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.get("/redis/keys")
def get_redis_keys():
    """Lista todas as chaves do Redis"""
    try:
        redis_client = get_redis(current_app)
        keys = redis_client.keys("*")
        
        return jsonify({
            "total": len(keys),
            "chaves": sorted(keys)
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.get("/redis/data")
def get_redis_data():
    """Retorna dados de todas as chaves do Redis"""
    try:
        redis_client = get_redis(current_app)
        keys = redis_client.keys("*")
        
        data = {}
        for key in sorted(keys):
            value = redis_client.get(key)
            ttl = redis_client.ttl(key)
            
            # Tentar parsear JSON
            try:
                parsed_value = json.loads(value) if value else None
                data[key] = {
                    "valor": parsed_value,
                    "tipo": "json",
                    "ttl": ttl if ttl > 0 else None,
                    "raw": value
                }
            except (json.JSONDecodeError, TypeError):
                data[key] = {
                    "valor": value,
                    "tipo": "string",
                    "ttl": ttl if ttl > 0 else None,
                    "raw": value
                }
        
        return jsonify({
            "total": len(data),
            "dados": data
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.get("/redis/stats")
def get_redis_stats():
    """Estatísticas do Redis"""
    try:
        redis_client = get_redis(current_app)
        info = redis_client.info()
        
        stats = {
            "host": current_app.config["REDIS_HOST"],
            "port": current_app.config["REDIS_PORT"],
            "db": current_app.config["REDIS_DB"],
            "total_chaves": redis_client.dbsize(),
            "memoria_usada": info.get("used_memory_human", "N/A"),
            "conexoes": info.get("connected_clients", 0),
            "uptime": info.get("uptime_in_seconds", 0),
            "cache_ttl": current_app.config["CACHE_TTL_SECONDS"]
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@bp.delete("/redis/clear")
def clear_redis_cache():
    """Limpa todo o cache do Redis"""
    try:
        redis_client = get_redis(current_app)
        redis_client.flushdb()
        return jsonify({"mensagem": "Cache limpo com sucesso"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

