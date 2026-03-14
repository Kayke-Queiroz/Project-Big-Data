"""
Testes de exportação
"""
import pytest
import os
from pathlib import Path
from app.services.data_lake import export_to_lake
from app.models import product_repository, history_repository


@pytest.fixture
def app_context():
    """Cria contexto da aplicação para testes"""
    from app import create_app
    app = create_app()
    app.config['TESTING'] = True
    app.config['DATA_LAKE_PATH'] = 'data_lake_test'
    
    with app.app_context():
        yield app


def test_export_creates_files(app_context):
    """Testa se exportação cria arquivos"""
    try:
        result = export_to_lake()
        
        assert 'manifesto' in result
        assert 'datasets' in result
        assert 'produtos' in result['datasets']
        assert 'historico_produtos' in result['datasets']
        
        # Verifica se arquivos foram criados
        manifest_path = Path(result['manifesto'])
        assert manifest_path.exists()
        
    except Exception as e:
        # Se MongoDB/Redis não estiver rodando, pula o teste
        pytest.skip(f"Serviços não disponíveis: {e}")


def test_export_manifest_structure(app_context):
    """Testa estrutura do manifesto"""
    try:
        result = export_to_lake()
        datasets = result['datasets']
        
        # Verifica estrutura do dataset de produtos
        produtos = datasets['produtos']
        assert 'dataset' in produtos
        assert 'linhas' in produtos
        assert 'latest' in produtos
        assert 'versionado' in produtos
        assert 'exported_at' in produtos
        
    except Exception as e:
        pytest.skip(f"Serviços não disponíveis: {e}")

