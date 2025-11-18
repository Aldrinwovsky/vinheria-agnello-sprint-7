#!/usr/bin/env python3
"""
QUICK TEST RUNNER - Execução rápida dos testes
"""
import subprocess
import sys
import os

def main():
    print("🍷 VINHERIA AGNELLO - TESTES RÁPIDOS")
    
    # Mudar para diretório dos testes
    test_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(test_dir)
    
    # Executar o runner principal
    result = subprocess.run([sys.executable, "run_tests.py"])
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())