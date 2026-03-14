from __future__ import annotations

from collections import Counter
from typing import Any

from ..models import product_repository as repo


def compute_metrics() -> dict[str, Any]:
    products = repo.list_products()
    total = len(products)
    categorias = [prod.get("categoria", "Sem categoria") for prod in products]
    counter = Counter(categorias)
    unique_categories = len(counter)

    precos = [float(prod.get("preco", 0)) for prod in products if prod.get("preco") is not None]
    total_valor = sum(precos)
    media_valor = total_valor / total if total else 0

    top_categories = [
        {"categoria": categoria, "total": quantidade}
        for categoria, quantidade in counter.most_common(5)
    ]

    return {
        "total_produtos": total,
        "categorias_unicas": unique_categories,
        "valor_total": round(total_valor, 2),
        "valor_medio": round(media_valor, 2),
        "preco_maximo": max(precos, default=0),
        "preco_minimo": min(precos, default=0),
        "top_categorias": top_categories,
    }

