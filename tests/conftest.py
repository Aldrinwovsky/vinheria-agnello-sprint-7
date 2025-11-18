import pytest
import requests
import time
import docker

# Configurações globais
BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

@pytest.fixture(scope="session")
def docker_client():
    """Cliente Docker para testes de infraestrutura"""
    return docker.from_env()

@pytest.fixture(scope="session")
def api_client():
    """Cliente HTTP para testes de API"""
    # Aguarda serviços estarem prontos
    for i in range(30):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                break
        except requests.exceptions.RequestException:
            time.sleep(1)
    return requests.Session()

@pytest.fixture
def test_wine_data():
    """Dados de vinho para testes"""
    return {
        "name": "Pytest Test Wine",
        "type": "Tinto",
        "year": 2023,
        "price": 75.00,
        "description": "Vinho criado durante teste automatizado",
        "alcohol_content": 13.5,
        "region": "Vale dos Vinhedos"
    }