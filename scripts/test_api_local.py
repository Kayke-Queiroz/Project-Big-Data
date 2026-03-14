#!/usr/bin/env python3
"""
Testa API localmente (requer serviços rodando)
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"

def test_endpoint(method, url, data=None, expected_status=200):
    """Testa um endpoint"""
    try:
        if method == 'GET':
            response = requests.get(url, timeout=5)
        elif method == 'POST':
            response = requests.post(url, json=data, timeout=5)
        elif method == 'PUT':
            response = requests.put(url, json=data, timeout=5)
        elif method == 'DELETE':
            response = requests.delete(url, timeout=5)
        
        if response.status_code == expected_status:
            print(f"✅ {method} {url} - Status: {response.status_code}")
            return True
        else:
            print(f"❌ {method} {url} - Esperado: {expected_status}, Recebido: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"⚠️  {method} {url} - Servidor não está rodando")
        return None
    except Exception as e:
        print(f"❌ {method} {url} - Erro: {e}")
        return False

def main():
    print("🧪 Testando API Local\n")
    print("Nota: Certifique-se de que os serviços estão rodando (docker compose up)\n")
    
    tests = [
        ('GET', '/health', None, 200),
        ('GET', '/produtos/', None, 200),
        ('GET', '/produtos/dashboard', None, 200),
        ('GET', '/produtos/historico', None, 200),
        ('GET', '/produtos/test-export', None, 200),
    ]
    
    results = []
    for method, url, data, expected in tests:
        result = test_endpoint(method, f"{BASE_URL}{url}", data, expected)
        results.append(result)
    
    # Teste de criação (se API estiver rodando)
    if any(r is True for r in results):
        print("\n📝 Testando criação de produto...")
        test_data = {
            "nome": "Produto Teste Pipeline",
            "preco": 99.99,
            "categoria": "Teste"
        }
        result = test_endpoint('POST', f"{BASE_URL}/produtos/", test_data, 201)
        results.append(result)
    
    # Resumo
    passed = sum(1 for r in results if r is True)
    failed = sum(1 for r in results if r is False)
    skipped = sum(1 for r in results if r is None)
    
    print(f"\n{'='*50}")
    print(f"Resultado: {passed} passaram, {failed} falharam, {skipped} pulados")
    
    if failed == 0:
        print("✅ Todos os testes passaram!")
        return 0
    else:
        print("❌ Alguns testes falharam")
        return 1

if __name__ == '__main__':
    try:
        import requests
    except ImportError:
        print("❌ Biblioteca 'requests' não instalada")
        print("Instale com: pip install requests")
        sys.exit(1)
    
    sys.exit(main())

