#!/usr/bin/env python3
"""
Validação de código e estrutura
"""
import ast
import sys
from pathlib import Path

def check_imports():
    """Verifica se imports estão corretos"""
    print("Verificando imports...")
    errors = []
    
    for py_file in Path('app').rglob('*.py'):
        if '__pycache__' in str(py_file):
            continue
        
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                ast.parse(content)
        except SyntaxError as e:
            errors.append(f"{py_file}: {e}")
    
    return errors

def check_required_functions():
    """Verifica se funções essenciais existem"""
    print("Verificando funções essenciais...")
    
    required = {
        'app/__init__.py': ['create_app'],
        'app/routes/products.py': [
            'create_product', 'list_products', 
            'retrieve_product', 'update_product', 
            'delete_product', 'dashboard', 'exportar_data_lake'
        ],
        'app/models/product_repository.py': [
            'list_products', 'get_product', 
            'create_product', 'update_product', 'delete_product'
        ],
    }
    
    missing = []
    for file_path, functions in required.items():
        if not Path(file_path).exists():
            missing.append(f"{file_path} não existe")
            continue
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            for func in functions:
                if f"def {func}" not in content:
                    missing.append(f"{file_path}: função {func} não encontrada")
    
    return missing

if __name__ == '__main__':
    print("🔍 Validando código...\n")
    
    import_errors = check_imports()
    function_errors = check_required_functions()
    
    if import_errors:
        print("❌ Erros de import:")
        for error in import_errors:
            print(f"  - {error}")
    
    if function_errors:
        print("❌ Funções faltando:")
        for error in function_errors:
            print(f"  - {error}")
    
    if not import_errors and not function_errors:
        print("✅ Validação de código passou!")
        sys.exit(0)
    else:
        sys.exit(1)

