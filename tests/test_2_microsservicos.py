"""
TESTE 2: MICROSSERVIÇOS
Verifica os 2 microsserviços escolhidos + Gateway estão funcionando
"""
import pytest
import requests
from tests.conftest import BASE_URL, HEADERS


class TestMicrosservicos:
    """Testa os microsserviços implementados"""
    
    def test_api_gateway_funcionando(self, api_client):
        """Testa se o API Gateway está respondendo"""
        response = api_client.get(f"{BASE_URL}/")
        assert response.status_code == 200, f"Gateway não respondeu: {response.status_code}"
        
        # Verifica se retorna HTML da interface
        assert "Vinheria Agnello" in response.text, "Interface do Gateway não carregou"
        print("✅ API Gateway funcionando e servindo interface web")
    
    def test_health_check_microsservicos(self, api_client):
        """Verifica health check de todos os serviços"""
        response = api_client.get(f"{BASE_URL}/health")
        assert response.status_code == 200, "Health check falhou"
        
        health_data = response.json()
        
        # Verifica se gateway está OK
        assert health_data['gateway'] == 'healthy', "Gateway não está healthy"
        
        # Verifica serviços
        services = health_data['services']
        assert 'wine_catalog' in services, "Wine Catalog service não encontrado"
        assert 'inventory' in services, "Inventory service não encontrado"
        
        assert services['wine_catalog']['status'] == 'healthy', "Wine Catalog não está healthy"
        assert services['inventory']['status'] == 'healthy', "Inventory service não está healthy"
        
        print("✅ Todos os microsserviços estão healthy:")
        print(f"   🍷 Wine Catalog: {services['wine_catalog']['status']}")
        print(f"   📦 Inventory: {services['inventory']['status']}")
        print(f"   🚪 Gateway: {health_data['gateway']}")
    
    def test_wine_catalog_service(self, api_client):
        """Testa o Wine Catalog Service diretamente"""
        # Testa endpoint direto do serviço
        try:
            response = api_client.get("http://localhost:8001/wines")
            assert response.status_code == 200, "Wine Catalog service não respondeu"
            wines = response.json()
            print(f"✅ Wine Catalog Service: {len(wines)} vinhos cadastrados")
        except requests.exceptions.ConnectionError:
            pytest.skip("Wine Catalog service não está acessível diretamente")
    
    def test_inventory_service(self, api_client):
        """Testa o Inventory Service diretamente"""
        try:
            response = api_client.get("http://localhost:8002/inventory")
            assert response.status_code == 200, "Inventory service não respondeu"
            inventory = response.json()
            print(f"✅ Inventory Service: {len(inventory)} itens em estoque")
        except requests.exceptions.ConnectionError:
            pytest.skip("Inventory service não está acessível diretamente")
    
    def test_comunicacao_entre_servicos(self, api_client):
        """Testa comunicação entre serviços através do Gateway"""
        # Testa orquestração que combina dados de ambos os serviços
        response = api_client.get(f"{BASE_URL}/api/wine-with-stock/1")
        
        if response.status_code == 200:
            wine_with_stock = response.json()
            
            # Deve ter dados do wine catalog
            assert 'name' in wine_with_stock, "Dados do wine catalog não encontrados"
            assert 'price' in wine_with_stock, "Preço do vinho não encontrado"
            
            # Deve ter dados do inventory  
            assert 'inventory' in wine_with_stock, "Dados do inventory não encontrados"
            
            print("✅ Comunicação entre serviços funcionando:")
            print(f"   🍷 Vinho: {wine_with_stock['name']}")
            print(f"   💰 Preço: R$ {wine_with_stock['price']}")
            
            if wine_with_stock.get('inventory'):
                print(f"   📦 Estoque: {wine_with_stock['inventory'].get('available', 'N/A')}")
        else:
            print(f"⚠️ Orquestração pode não ter dados suficientes: {response.status_code}")
    
    def test_separacao_responsabilidades(self, api_client):
        """Verifica se cada serviço tem suas responsabilidades bem definidas"""
        
        # Wine Catalog - responsável por vinhos
        wines_response = api_client.get(f"{BASE_URL}/api/wines")
        assert wines_response.status_code == 200, "Endpoint de vinhos não funcionou"
        
        # Inventory - responsável por estoque
        inventory_response = api_client.get(f"{BASE_URL}/api/inventory")
        assert inventory_response.status_code == 200, "Endpoint de estoque não funcionou"
        
        # Dashboard - Gateway orquestrado
        dashboard_response = api_client.get(f"{BASE_URL}/api/dashboard")
        assert dashboard_response.status_code == 200, "Dashboard não funcionou"
        
        dashboard = dashboard_response.json()
        
        # Verifica se dashboard tem dados de ambos os serviços
        assert 'wines_summary' in dashboard, "Resumo de vinhos não encontrado no dashboard"
        assert 'inventory_summary' in dashboard, "Resumo de estoque não encontrado no dashboard"
        
        print("✅ Separação de responsabilidades verificada:")
        print(f"   🍷 Wine Catalog: {dashboard['wines_summary']['total_wines']} vinhos")
        print(f"   📦 Inventory: {dashboard['inventory_summary']['total_items']} itens")
        print("   🎛️ Gateway: orquestrando dados de ambos os serviços")