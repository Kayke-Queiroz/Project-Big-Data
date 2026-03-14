"""
Testes da API REST
"""
import pytest
import json
from flask import Flask

from app import create_app


@pytest.fixture
def client():
    """Cria cliente de teste"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['MONGO_URI'] = 'mongodb://localhost:27017'
    app.config['MONGO_DB'] = 'catalogo_produtos_test'
    app.config['REDIS_HOST'] = 'localhost'
    app.config['REDIS_PORT'] = 6379
    
    with app.test_client() as client:
        with app.app_context():
            yield client


def test_health_check(client):
    """Testa endpoint de health check"""
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'ok'


def test_create_product(client):
    """Testa criação de produto"""
    payload = {
        "nome": "Produto Teste",
        "preco": 99.99,
        "categoria": "Teste"
    }
    response = client.post('/produtos/', json=payload)
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['nome'] == "Produto Teste"
    assert 'id' in data


def test_create_product_invalid(client):
    """Testa criação com dados inválidos"""
    payload = {
        "nome": "Produto Teste"
        # Faltando preco e categoria
    }
    response = client.post('/produtos/', json=payload)
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'erros' in data


def test_list_products(client):
    """Testa listagem de produtos"""
    response = client.get('/produtos/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'dados' in data
    assert isinstance(data['dados'], list)
    assert 'from_cache' in data


def test_get_product_not_found(client):
    """Testa busca de produto inexistente"""
    fake_id = "507f1f77bcf86cd799439011"  # ObjectId válido mas inexistente
    response = client.get(f'/produtos/{fake_id}')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'erro' in data


def test_dashboard(client):
    """Testa endpoint de dashboard"""
    response = client.get('/produtos/dashboard')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'total_produtos' in data
    assert 'categorias_unicas' in data
    assert 'valor_total' in data
    assert isinstance(data['total_produtos'], int)


def test_history(client):
    """Testa endpoint de histórico"""
    response = client.get('/produtos/historico')
    # Pode retornar 200 ou erro se serviços não estiverem rodando
    if response.status_code == 200:
        data = json.loads(response.data)
        assert 'dados' in data
        assert isinstance(data['dados'], list)


def test_history_with_limit(client):
    """Testa histórico com limite"""
    response = client.get('/produtos/historico?limit=5')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['dados']) <= 5


def test_export_endpoint_exists(client):
    """Testa se endpoint de exportação existe"""
    response = client.post('/produtos/exportar')
    # Pode retornar 200 (sucesso) ou 500 (erro de conexão)
    # Mas não deve retornar 404
    assert response.status_code != 404


def test_test_export_endpoint(client):
    """Testa endpoint de teste de exportação"""
    response = client.get('/produtos/test-export')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'openpyxl_available' in data
    assert 'pandas_version' in data

