from __future__ import annotations

import json
import logging
from io import BytesIO
from datetime import datetime
from collections import Counter

import pandas as pd
from flask import Blueprint, jsonify, request, send_file, current_app

from .. import cache
from ..models import history_repository as history_repo
from ..models import product_repository as repo
from ..services.dashboard import compute_metrics
from ..services.data_lake import export_to_lake
from ..utils import merge_payload, validate_payload

# Verifica se openpyxl está disponível
try:
    import openpyxl
    from openpyxl.chart import BarChart, PieChart, LineChart, Reference
    from openpyxl.chart.label import DataLabelList
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    logging.warning("openpyxl não está instalado. Exportação Excel não funcionará.")


bp = Blueprint("products", __name__)


@bp.post("/")
def create_product():
    payload = request.get_json(silent=True) or {}
    is_valid, errors = validate_payload(payload)
    if not is_valid:
        return {"erros": errors}, 400

    product = repo.create_product(payload)
    history_repo.record_event(product, "criado")
    cache.invalidate([cache.cache_key_all_products()])
    return product, 201


@bp.get("/")
def list_products():
    key = cache.cache_key_all_products()
    cached = cache.get_cached_json(key)
    if cached is not None:
        return jsonify({"from_cache": True, "dados": cached})

    products = repo.list_products()
    cache.set_cached_json(key, products)
    return {"from_cache": False, "dados": products}


@bp.get("/<product_id>")
def retrieve_product(product_id: str):
    key = cache.cache_key_product(product_id)
    cached = cache.get_cached_json(key)
    if cached is not None:
        return jsonify({"from_cache": True, "dados": cached})

    product = repo.get_product(product_id)
    if not product:
        return {"erro": "Produto não encontrado"}, 404

    cache.set_cached_json(key, product)
    return {"from_cache": False, "dados": product}


@bp.put("/<product_id>")
def update_product(product_id: str):
    current = repo.get_product(product_id)
    if not current:
        return {"erro": "Produto não encontrado"}, 404

    updates = request.get_json(silent=True) or {}
    filtered_updates = merge_payload({}, updates)

    if not filtered_updates:
        return {"erro": "Nada para atualizar"}, 400

    is_valid, errors = validate_payload(filtered_updates, partial=True)
    if not is_valid:
        return {"erros": errors}, 400

    updated = repo.update_product(product_id, filtered_updates)
    if not updated:
        return {"erro": "Problema ao atualizar"}, 500

    history_repo.record_event(updated, "atualizado")
    cache.invalidate(
        [cache.cache_key_all_products(), cache.cache_key_product(product_id)]
    )
    return updated


@bp.delete("/<product_id>")
def delete_product(product_id: str):
    product = repo.get_product(product_id)
    if not product:
        return {"erro": "Produto não encontrado"}, 404

    deleted = repo.delete_product(product_id)
    if not deleted:
        return {"erro": "Problema ao remover produto"}, 500

    history_repo.record_event(product, "removido")
    cache.invalidate(
        [cache.cache_key_all_products(), cache.cache_key_product(product_id)]
    )
    return {"mensagem": "Produto removido com sucesso"}


@bp.get("/historico")
def list_history():
    try:
        limit = int(request.args.get("limit", 20))
    except ValueError:
        limit = 20

    limit = max(1, min(limit, 100))
    entries = history_repo.list_events(limit=limit)
    return {"dados": entries}


@bp.get("/dashboard")
def dashboard():
    return compute_metrics()


@bp.get("/test-export")
def test_export():
    """Rota de teste para verificar se a exportação está funcionando"""
    try:
        # Testa importação
        test_info = {
            "openpyxl_available": OPENPYXL_AVAILABLE,
            "pandas_version": pd.__version__,
        }
        
        if OPENPYXL_AVAILABLE:
            import openpyxl
            test_info["openpyxl_version"] = openpyxl.__version__
            
            # Testa criação de Excel simples
            test_output = BytesIO()
            test_df = pd.DataFrame({"teste": [1, 2, 3]})
            with pd.ExcelWriter(test_output, engine='openpyxl') as writer:
                test_df.to_excel(writer, sheet_name='Teste', index=False)
            test_output.seek(0)
            test_info["excel_creation"] = "OK" if len(test_output.getvalue()) > 0 else "FALHOU"
        else:
            test_info["excel_creation"] = "N/A - openpyxl não disponível"
        
        return test_info
    except Exception as e:
        return {"erro": str(e), "tipo": type(e).__name__}, 500


@bp.post("/exportar")
def exportar_data_lake():
    try:
        if not OPENPYXL_AVAILABLE:
            return {"erro": "openpyxl não está instalado. Execute: pip install openpyxl"}, 500
        
        # Gera os dados
        products = repo.list_products()
        history = history_repo.list_all_events()
        
        # Prepara dados para Excel - converte objetos aninhados em strings JSON
        products_clean = []
        for prod in products:
            prod_copy = prod.copy()
            # Converte tags (lista) em string separada por vírgula
            if 'tags' in prod_copy and isinstance(prod_copy['tags'], list):
                prod_copy['tags'] = ', '.join(str(tag) for tag in prod_copy['tags'])
            products_clean.append(prod_copy)
        
        history_clean = []
        for entry in history:
            entry_copy = entry.copy()
            # Converte o campo 'dados' (dict) em string JSON
            if 'dados' in entry_copy and isinstance(entry_copy['dados'], dict):
                entry_copy['dados'] = json.dumps(entry_copy['dados'], ensure_ascii=False, indent=2)
            history_clean.append(entry_copy)
        
        # Cria DataFrames
        df_products = pd.DataFrame(products_clean) if products_clean else pd.DataFrame()
        df_history = pd.DataFrame(history_clean) if history_clean else pd.DataFrame()
        
        # Prepara o arquivo Excel em memória
        output = BytesIO()
        try:
            with pd.ExcelWriter(output, engine='openpyxl', mode='w') as writer:
                # Aba de produtos
                if not df_products.empty:
                    df_products.to_excel(writer, sheet_name='Produtos', index=False)
                else:
                    # Cria DataFrame vazio com colunas esperadas
                    empty_products = pd.DataFrame(columns=['id', 'nome', 'preco', 'categoria', 'descricao', 'tags'])
                    empty_products.to_excel(writer, sheet_name='Produtos', index=False)
                
                # Aba de histórico
                if not df_history.empty:
                    df_history.to_excel(writer, sheet_name='Histórico', index=False)
                else:
                    # Cria DataFrame vazio com colunas esperadas
                    empty_history = pd.DataFrame(columns=['id', 'produto_id', 'acao', 'dados', 'timestamp'])
                    empty_history.to_excel(writer, sheet_name='Histórico', index=False)
                
                # Aba de Dashboard com métricas e gráficos
                metrics = compute_metrics()
                dashboard_data = {
                    'Métrica': [
                        'Total de Produtos',
                        'Categorias Únicas',
                        'Valor Total (R$)',
                        'Valor Médio (R$)',
                        'Preço Máximo (R$)',
                        'Preço Mínimo (R$)'
                    ],
                    'Valor': [
                        metrics['total_produtos'],
                        metrics['categorias_unicas'],
                        metrics['valor_total'],
                        metrics['valor_medio'],
                        metrics['preco_maximo'],
                        metrics['preco_minimo']
                    ]
                }
                df_dashboard = pd.DataFrame(dashboard_data)
                df_dashboard.to_excel(writer, sheet_name='Dashboard', index=False)
                
                # Os dados de categorias serão adicionados depois com openpyxl
        except Exception as excel_error:
            current_app.logger.error(f"Erro ao criar Excel: {str(excel_error)}", exc_info=True)
            raise
        
        # Agora adiciona os gráficos usando openpyxl diretamente
        output.seek(0)
        workbook = openpyxl.load_workbook(output)
        
        # Acessa a planilha Dashboard
        if 'Dashboard' in workbook.sheetnames:
            ws_dashboard = workbook['Dashboard']
            
            # Adiciona dados de categorias para os gráficos (coluna E e F)
            if metrics['top_categorias']:
                # Cabeçalhos
                ws_dashboard['E1'] = 'Categoria'
                ws_dashboard['F1'] = 'Quantidade'
                
                # Dados
                for idx, cat in enumerate(metrics['top_categorias'], start=2):
                    ws_dashboard[f'E{idx}'] = cat['categoria']
                    ws_dashboard[f'F{idx}'] = cat['total']
                
                # Gráfico 1: Pizza - Produtos por Categoria
                pie_chart = PieChart()
                pie_chart.title = "Produtos por Categoria"
                pie_chart.height = 10
                pie_chart.width = 15
                
                # Referência aos dados (categorias começam na coluna E, linha 2)
                categories_ref = Reference(ws_dashboard, min_col=5, min_row=2, max_row=len(metrics['top_categorias']) + 1)
                data_ref = Reference(ws_dashboard, min_col=6, min_row=1, max_row=len(metrics['top_categorias']) + 1)
                
                pie_chart.add_data(data_ref, titles_from_data=True)
                pie_chart.set_categories(categories_ref)
                pie_chart.dataLabels = DataLabelList()
                pie_chart.dataLabels.showPercent = True
                
                # Posiciona o gráfico abaixo dos dados
                ws_dashboard.add_chart(pie_chart, "A10")
                
                # Gráfico 2: Barras - Top Categorias
                bar_chart = BarChart()
                bar_chart.title = "Top Categorias (Quantidade)"
                bar_chart.style = 10
                bar_chart.y_axis.title = 'Quantidade'
                bar_chart.x_axis.title = 'Categoria'
                bar_chart.height = 10
                bar_chart.width = 15
                
                categories_ref = Reference(ws_dashboard, min_col=5, min_row=2, max_row=len(metrics['top_categorias']) + 1)
                data_ref = Reference(ws_dashboard, min_col=6, min_row=1, max_row=len(metrics['top_categorias']) + 1)
                
                bar_chart.add_data(data_ref, titles_from_data=True)
                bar_chart.set_categories(categories_ref)
                
                # Posiciona o gráfico ao lado do gráfico de pizza
                ws_dashboard.add_chart(bar_chart, "P10")
            
            # Gráfico 3: Distribuição de Preços (se houver produtos)
            if not df_products.empty and 'preco' in df_products.columns:
                # Cria uma tabela de faixas de preço
                precos = df_products['preco'].dropna()
                if len(precos) > 0:
                    min_price = float(precos.min())
                    max_price = float(precos.max())
                    range_size = (max_price - min_price) / 5 if max_price > min_price else 1
                    
                    price_ranges = []
                    for i in range(5):
                        start = min_price + (i * range_size)
                        end = min_price + ((i + 1) * range_size)
                        count = len(precos[(precos >= start) & (precos < end if i < 4 else precos <= end)])
                        price_ranges.append({
                            'Faixa': f"R$ {start:.2f} - {end:.2f}",
                            'Quantidade': count
                        })
                    
                    # Adiciona os dados de faixas de preço na planilha
                    start_row = len(metrics['top_categorias']) + 3 if metrics['top_categorias'] else 10
                    # Cabeçalhos
                    ws_dashboard.cell(row=start_row, column=5, value='Faixa de Preço')
                    ws_dashboard.cell(row=start_row, column=6, value='Quantidade')
                    # Dados
                    for idx, price_range in enumerate(price_ranges, start=1):
                        ws_dashboard.cell(row=start_row + idx, column=5, value=price_range['Faixa'])
                        ws_dashboard.cell(row=start_row + idx, column=6, value=price_range['Quantidade'])
                    
                    # Cria gráfico de barras para distribuição de preços
                    price_bar_chart = BarChart()
                    price_bar_chart.title = "Distribuição de Preços"
                    price_bar_chart.style = 11
                    price_bar_chart.y_axis.title = 'Quantidade de Produtos'
                    price_bar_chart.x_axis.title = 'Faixa de Preço'
                    price_bar_chart.height = 10
                    price_bar_chart.width = 15
                    
                    price_cat_ref = Reference(ws_dashboard, min_col=5, min_row=start_row + 1, max_row=start_row + 5)
                    price_data_ref = Reference(ws_dashboard, min_col=6, min_row=start_row, max_row=start_row + 5)
                    
                    price_bar_chart.add_data(price_data_ref, titles_from_data=True)
                    price_bar_chart.set_categories(price_cat_ref)
                    
                    # Posiciona abaixo dos outros gráficos
                    ws_dashboard.add_chart(price_bar_chart, "A30")
        
        # Salva o workbook de volta no buffer
        output = BytesIO()
        workbook.save(output)
        output.seek(0)
        output_size = len(output.getvalue())
        
        if output_size == 0:
            raise ValueError("Arquivo Excel gerado está vazio")
        
        # Nome do arquivo com timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"catalogo_produtos_{timestamp}.xlsx"
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        current_app.logger.error(f"Erro na exportação: {str(e)}", exc_info=True)
        return {"erro": f"Erro ao exportar: {str(e)}"}, 500

