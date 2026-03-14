"""
Testes de utilitários
"""
import pytest
from app.utils import validate_payload, merge_payload, is_valid_object_id


def test_validate_payload_complete():
    """Testa validação de payload completo"""
    payload = {
        "nome": "Produto",
        "preco": 99.99,
        "categoria": "Teste"
    }
    is_valid, errors = validate_payload(payload)
    assert is_valid is True
    assert len(errors) == 0


def test_validate_payload_missing_fields():
    """Testa validação com campos faltando"""
    payload = {
        "nome": "Produto"
        # Faltando preco e categoria
    }
    is_valid, errors = validate_payload(payload)
    assert is_valid is False
    assert len(errors) > 0


def test_validate_payload_wrong_types():
    """Testa validação com tipos errados"""
    payload = {
        "nome": 123,  # Deveria ser string
        "preco": "99.99",  # Deveria ser number
        "categoria": "Teste"
    }
    is_valid, errors = validate_payload(payload)
    assert is_valid is False


def test_validate_payload_partial():
    """Testa validação parcial (para updates)"""
    payload = {
        "nome": "Novo Nome"
        # Só atualizando nome, outros campos opcionais
    }
    is_valid, errors = validate_payload(payload, partial=True)
    assert is_valid is True


def test_merge_payload():
    """Testa merge de payloads"""
    target = {
        "nome": "Produto Original",
        "preco": 100.0,
        "categoria": "Original"
    }
    updates = {
        "nome": "Produto Atualizado",
        "preco": 150.0
    }
    result = merge_payload(target, updates)
    assert result["nome"] == "Produto Atualizado"
    assert result["preco"] == 150.0
    assert result["categoria"] == "Original"  # Não foi atualizado


def test_merge_payload_filters_invalid():
    """Testa que merge filtra campos não permitidos"""
    target = {}
    updates = {
        "nome": "Produto",
        "campo_invalido": "valor"  # Não deve ser incluído
    }
    result = merge_payload(target, updates)
    assert "nome" in result
    assert "campo_invalido" not in result


def test_is_valid_object_id():
    """Testa validação de ObjectId"""
    valid_id = "507f1f77bcf86cd799439011"
    invalid_id = "invalid_id"
    
    assert is_valid_object_id(valid_id) is True
    assert is_valid_object_id(invalid_id) is False

