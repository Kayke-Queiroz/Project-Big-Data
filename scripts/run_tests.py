#!/usr/bin/env python3
"""
Script principal para rodar todos os testes e validações
"""
import sys
import subprocess
import os
from pathlib import Path

# Cores para output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    """Imprime cabeçalho formatado"""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{text:^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    """Imprime mensagem de sucesso"""
    print(f"{GREEN}✅ {text}{RESET}")

def print_error(text):
    """Imprime mensagem de erro"""
    print(f"{RED}❌ {text}{RESET}")

def print_warning(text):
    """Imprime mensagem de aviso"""
    print(f"{YELLOW}⚠️  {text}{RESET}")

def print_info(text):
    """Imprime mensagem informativa"""
    print(f"{BLUE}ℹ️  {text}{RESET}")

def check_dependencies():
    """Verifica se dependências estão instaladas"""
    print_header("Verificando Dependências")
    
    required_packages = [
        'flask', 'pymongo', 'redis', 'pandas', 
        'pyarrow', 'openpyxl', 'pytest'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print_success(f"{package} instalado")
        except ImportError:
            print_error(f"{package} NÃO instalado")
            missing.append(package)
    
    if missing:
        print_warning(f"\nInstale as dependências faltantes:")
        print(f"pip install {' '.join(missing)}")
        return False
    
    return True

def check_file_structure():
    """Verifica estrutura de arquivos"""
    print_header("Verificando Estrutura de Arquivos")
    
    required_files = [
        'app/__init__.py',
        'app/main.py',
        'app/config.py',
        'app/routes/products.py',
        'app/models/product_repository.py',
        'app/models/history_repository.py',
        'requirements.txt',
        'Dockerfile',
        'docker-compose.yml'
    ]
    
    all_ok = True
    for file_path in required_files:
        if Path(file_path).exists():
            print_success(f"{file_path} existe")
        else:
            print_error(f"{file_path} NÃO encontrado")
            all_ok = False
    
    return all_ok

def check_syntax():
    """Verifica sintaxe Python"""
    print_header("Verificando Sintaxe Python")
    
    python_files = []
    for root, dirs, files in os.walk('app'):
        # Ignora __pycache__
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    errors = []
    for file_path in python_files:
        result = subprocess.run(
            [sys.executable, '-m', 'py_compile', file_path],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print_success(f"{file_path} - sintaxe OK")
        else:
            print_error(f"{file_path} - erro de sintaxe")
            errors.append(file_path)
            print(f"  {result.stderr}")
    
    return len(errors) == 0

def run_pytest():
    """Executa testes com pytest"""
    print_header("Executando Testes Automatizados")
    
    print_warning("Nota: Alguns testes podem falhar se MongoDB/Redis não estiverem rodando")
    print_warning("Isso é normal se você não tiver os serviços iniciados\n")
    
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=short'],
        capture_output=False
    )
    
    return result.returncode == 0

def is_running_in_docker():
    """Verifica se está rodando dentro de um container Docker"""
    # Verifica se existe o arquivo /.dockerenv (presente em containers Docker)
    return Path('/.dockerenv').exists() or os.getenv('container') == 'docker'

def check_docker():
    """Verifica se Docker está disponível"""
    print_header("Verificando Docker")
    
    # Se estiver rodando dentro do Docker, pula a verificação
    if is_running_in_docker():
        print_success("Rodando dentro do container Docker (verificação não necessária)")
        return True  # Considera OK, pois já está no Docker
    
    try:
        result = subprocess.run(
            ['docker', '--version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print_success(f"Docker disponível: {result.stdout.strip()}")
            return True
        else:
            print_error("Docker não encontrado")
            return False
    except FileNotFoundError:
        print_error("Docker não está instalado ou não está no PATH")
        return False

def check_docker_compose():
    """Verifica se docker-compose está disponível"""
    # Se estiver rodando dentro do Docker, pula a verificação
    if is_running_in_docker():
        print_success("Rodando dentro do container Docker (verificação não necessária)")
        return True  # Considera OK, pois já está no Docker
    
    try:
        result = subprocess.run(
            ['docker', 'compose', 'version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print_success(f"Docker Compose disponível: {result.stdout.strip()}")
            return True
        else:
            print_warning("Docker Compose não encontrado")
            return False
    except FileNotFoundError:
        print_warning("Docker Compose não está disponível")
        return False

def main():
    """Função principal"""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{'PIPELINE DE TESTES E VALIDAÇÃO':^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    results = {
        'dependencies': check_dependencies(),
        'file_structure': check_file_structure(),
        'syntax': check_syntax(),
        'docker': check_docker(),
        'docker_compose': check_docker_compose(),
    }
    
    # Testes pytest (pode falhar se serviços não estiverem rodando)
    print("\n")
    try:
        results['pytest'] = run_pytest()
    except Exception as e:
        print_warning(f"Erro ao executar pytest: {e}")
        results['pytest'] = None
    
    # Resumo
    print_header("Resumo da Validação")
    
    total = 0
    passed = 0
    
    for check, result in results.items():
        if result is True:
            print_success(f"{check}: OK")
            passed += 1
        elif result is False:
            print_error(f"{check}: FALHOU")
        else:
            print_warning(f"{check}: PULADO")
        total += 1
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"Resultado: {passed}/{total} verificações passaram")
    
    if passed == total:
        print_success("\n🎉 Todas as validações passaram!")
        return 0
    else:
        print_warning("\n⚠️  Algumas validações falharam. Verifique os erros acima.")
        return 1

if __name__ == '__main__':
    sys.exit(main())

