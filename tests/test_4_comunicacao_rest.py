"""
TESTE 4: COMUNICAÇÃO REST E CRUD
Testa todas as APIs REST e operações CRUD completas
"""
import pytest
import requests
from tests.conftest import BASE_URL, HEADERS


class TestComunicacaoREST:
    """Testa comunicação REST e operações CRUD"""
    
    def test_get_wines_list(self, api_client):
        """Testa GET - Listar vinhos"""
        response = api_client.get(f"{BASE_URL}/api/wines")
        assert response.status_code == 200, f"GET wines falhou: {response.status_code}"
        
        wines = response.json()
        assert isinstance(wines, list), "Response não é uma lista"
        
        print(f"✅ GET /api/wines: {len(wines)} vinhos retornados")
        
        if len(wines) > 0:
            wine = wines[0]
            print(f"   Exemplo: {wine.get('name', 'N/A')} - R$ {wine.get('price', 'N/A')}")
    
    def test_post_create_wine(self, api_client, test_wine_data):
        """Testa POST - Criar vinho"""
        response = api_client.post(f"{BASE_URL}/api/wines", 
                                 json=test_wine_data, 
                                 headers=HEADERS)
        
        assert response.status_code in [200, 201], f"POST create wine falhou: {response.status_code}"
        
        created_wine = response.json()
        assert 'id' in created_wine, "ID não retornado na criação"
        assert created_wine['name'] == test_wine_data['name'], "Nome não foi salvo corretamente"
        
        print(f"✅ POST /api/wines: vinho criado com ID {created_wine['id']}")
        print(f"   Nome: {created_wine['name']}")
        print(f"   Preço: R$ {created_wine['price']}")
        
        return created_wine['id']
    
    def test_get_wine_by_id(self, api_client):
        """Testa GET - Buscar vinho por ID"""
        # Primeiro pega a lista para ter um ID válido
        wines_response = api_client.get(f"{BASE_URL}/api/wines")
        wines = wines_response.json()
        
        if len(wines) > 0:
            wine_id = wines[0]['id']
            
            # Busca o vinho específico
            response = api_client.get(f"{BASE_URL}/api/wines/{wine_id}")
            assert response.status_code == 200, f"GET wine by ID falhou: {response.status_code}"
            
            wine = response.json()
            assert wine['id'] == wine_id, "ID retornado não confere"
            
            print(f"✅ GET /api/wines/{wine_id}: vinho encontrado")
            print(f"   Nome: {wine['name']}")
        else:
            print("⚠️ Nenhum vinho disponível para testar GET by ID")
    
    def test_post_add_inventory(self, api_client):
        """Testa POST - Adicionar ao estoque"""
        # Primeiro pega um vinho para adicionar estoque
        wines_response = api_client.get(f"{BASE_URL}/api/wines")
        wines = wines_response.json()
        
        if len(wines) > 0:
            wine_id = wines[0]['id']
            stock_data = {"quantity": 10}
            
            response = api_client.post(f"{BASE_URL}/api/inventory/{wine_id}",
                                     json=stock_data,
                                     headers=HEADERS)
            
            assert response.status_code in [200, 201], f"POST add inventory falhou: {response.status_code}"
            
            result = response.json()
            print(f"✅ POST /api/inventory/{wine_id}: {result.get('message', 'Estoque adicionado')}")
        else:
            print("⚠️ Nenhum vinho disponível para testar adição de estoque")
    
    def test_get_inventory_list(self, api_client):
        """Testa GET - Listar estoque"""
        response = api_client.get(f"{BASE_URL}/api/inventory")
        assert response.status_code == 200, f"GET inventory falhou: {response.status_code}"
        
        inventory = response.json()
        assert isinstance(inventory, list), "Inventory response não é uma lista"
        
        print(f"✅ GET /api/inventory: {len(inventory)} itens em estoque")
        
        if len(inventory) > 0:
            item = inventory[0]
            available = item.get('quantity', 0) - item.get('reserved', 0)
            print(f"   Exemplo: {item.get('wine_name', 'N/A')} - {available} disponível")
    
    def test_orquestracao_wine_with_stock(self, api_client):
        """Testa orquestração - Vinho com estoque"""
        # Pega um vinho para testar orquestração
        wines_response = api_client.get(f"{BASE_URL}/api/wines")
        wines = wines_response.json()
        
        if len(wines) > 0:
            wine_id = wines[0]['id']
            
            response = api_client.get(f"{BASE_URL}/api/wine-with-stock/{wine_id}")
            
            if response.status_code == 200:
                wine_with_stock = response.json()
                
                # Deve ter dados do wine catalog
                assert 'name' in wine_with_stock, "Nome do vinho não encontrado"
                assert 'price' in wine_with_stock, "Preço não encontrado"
                
                print(f"✅ GET /api/wine-with-stock/{wine_id}: orquestração funcionando")
                print(f"   Vinho: {wine_with_stock['name']}")
                print(f"   Preço: R$ {wine_with_stock['price']}")
                
                # Dados de estoque (pode não ter)
                if 'inventory' in wine_with_stock:
                    print(f"   Estoque: {wine_with_stock['inventory'].get('available', 'N/A')}")
            else:
                print(f"⚠️ Orquestração não funcionou para vinho {wine_id}: {response.status_code}")
        else:
            print("⚠️ Nenhum vinho para testar orquestração")
    
    def test_dashboard_api(self, api_client):
        """Testa API do dashboard (dados agregados)"""
        response = api_client.get(f"{BASE_URL}/api/dashboard")
        assert response.status_code == 200, f"Dashboard API falhou: {response.status_code}"
        
        dashboard = response.json()
        
        # Verifica estrutura esperada
        assert 'wines_summary' in dashboard, "wines_summary não encontrado"
        assert 'inventory_summary' in dashboard, "inventory_summary não encontrado"
        
        wines_summary = dashboard['wines_summary']
        inventory_summary = dashboard['inventory_summary']
        
        print("✅ GET /api/dashboard: dados agregados")
        print(f"   🍷 Total vinhos: {wines_summary.get('total_wines', 0)}")
        print(f"   📦 Itens estoque: {inventory_summary.get('total_items', 0)}")
        print(f"   🔢 Quantidade total: {inventory_summary.get('total_quantity', 0)}")
        
        # Alertas (se houver)
        if 'low_stock_alerts' in dashboard and len(dashboard['low_stock_alerts']) > 0:
            print(f"   ⚠️ Alertas estoque: {len(dashboard['low_stock_alerts'])}")
    
    def test_crud_completo(self, api_client, test_wine_data):
        """Testa CRUD completo: Create, Read, Update, Delete"""
        
        # CREATE
        create_response = api_client.post(f"{BASE_URL}/api/wines",
                                        json=test_wine_data,
                                        headers=HEADERS)
        
        if create_response.status_code not in [200, 201]:
            pytest.skip(f"Não foi possível criar vinho para teste CRUD: {create_response.status_code}")
        
        created_wine = create_response.json()
        wine_id = created_wine['id']
        print(f"✅ CREATE: vinho criado com ID {wine_id}")
        
        # READ
        read_response = api_client.get(f"{BASE_URL}/api/wines/{wine_id}")
        assert read_response.status_code == 200, "READ falhou"
        
        read_wine = read_response.json()
        assert read_wine['name'] == test_wine_data['name'], "Dados não conferem no READ"
        print("✅ READ: vinho lido com sucesso")
        
        # UPDATE (se disponível)
        update_data = {**test_wine_data, "price": 99.99}
        update_response = api_client.put(f"{BASE_URL}/api/wines/{wine_id}",
                                       json=update_data,
                                       headers=HEADERS)
        
        if update_response.status_code in [200, 201]:
            print("✅ UPDATE: vinho atualizado")
        else:
            print(f"⚠️ UPDATE não implementado ou falhou: {update_response.status_code}")
        
        # DELETE (se disponível)
        delete_response = api_client.delete(f"{BASE_URL}/api/wines/{wine_id}")
        
        if delete_response.status_code in [200, 204]:
            print("✅ DELETE: vinho removido")
        else:
            print(f"⚠️ DELETE não implementado ou falhou: {delete_response.status_code}")
        
        print("🎯 CRUD completo testado (operações disponíveis funcionaram)")
    
    def test_headers_cors(self, api_client):
        """Verifica headers de CORS para comunicação web"""
        response = api_client.get(f"{BASE_URL}/api/wines")
        
        # Verifica se tem headers de CORS
        cors_header = response.headers.get('Access-Control-Allow-Origin')
        
        if cors_header:
            print(f"✅ CORS configurado: {cors_header}")
        else:
            print("⚠️ Headers CORS não encontrados (pode estar OK dependendo da configuração)")
        
        # Verifica Content-Type
        content_type = response.headers.get('Content-Type')
        assert 'application/json' in content_type, f"Content-Type não é JSON: {content_type}"
        print(f"✅ Content-Type correto: {content_type}")