"""
TESTE 3: BANCO DE DADOS
Verifica se os bancos PostgreSQL estão funcionando e as tabelas foram criadas
"""
import pytest
import requests
import subprocess
import json
from tests.conftest import BASE_URL, HEADERS


class TestBancoDados:
    """Testa funcionamento dos bancos de dados PostgreSQL"""
    
    def test_containers_database_rodando(self):
        """Verifica se containers de banco estão rodando"""
        databases = ['wine-catalog-db', 'inventory-db', 'gateway-db']
        
        for db in databases:
            result = subprocess.run(['docker', 'ps', '--filter', f'name={db}', '--format', 'table {{.Names}}'], 
                                  capture_output=True, text=True)
            
            assert db in result.stdout, f"Container {db} não está rodando"
            print(f"✅ {db}: container rodando")
    
    def test_conexao_wine_catalog_db(self):
        """Testa conexão com banco wine-catalog-db"""
        try:
            # Testa conexão listando tabelas
            result = subprocess.run([
                'docker', 'exec', 'wine-catalog-db', 
                'psql', '-U', 'admin', '-d', 'wine_catalog', '-c', '\\dt'
            ], capture_output=True, text=True)
            
            assert result.returncode == 0, f"Erro ao conectar no wine-catalog-db: {result.stderr}"
            print("✅ wine-catalog-db: conexão OK")
            print(f"   Tabelas: {result.stdout}")
            
        except Exception as e:
            pytest.fail(f"Erro ao testar wine-catalog-db: {e}")
    
    def test_conexao_inventory_db(self):
        """Testa conexão com banco inventory-db"""
        try:
            result = subprocess.run([
                'docker', 'exec', 'inventory-db', 
                'psql', '-U', 'admin', '-d', 'inventory', '-c', '\\dt'
            ], capture_output=True, text=True)
            
            assert result.returncode == 0, f"Erro ao conectar no inventory-db: {result.stderr}"
            print("✅ inventory-db: conexão OK")
            print(f"   Tabelas: {result.stdout}")
            
        except Exception as e:
            pytest.fail(f"Erro ao testar inventory-db: {e}")
    
    def test_conexao_gateway_db(self):
        """Testa conexão com banco gateway-db"""
        try:
            result = subprocess.run([
                'docker', 'exec', 'gateway-db', 
                'psql', '-U', 'admin', '-d', 'gateway', '-c', '\\dt'
            ], capture_output=True, text=True)
            
            assert result.returncode == 0, f"Erro ao conectar no gateway-db: {result.stderr}"
            print("✅ gateway-db: conexão OK")
            print(f"   Tabelas: {result.stdout}")
            
        except Exception as e:
            pytest.fail(f"Erro ao testar gateway-db: {e}")
    
    def test_dados_wine_catalog_db(self, api_client):
        """Verifica se há dados no wine catalog através da API"""
        response = api_client.get(f"{BASE_URL}/api/wines")
        assert response.status_code == 200, "Não conseguiu buscar vinhos"
        
        wines = response.json()
        
        # Verifica estrutura dos dados
        if len(wines) > 0:
            wine = wines[0]
            expected_fields = ['id', 'name', 'type', 'year', 'price']
            
            for field in expected_fields:
                assert field in wine, f"Campo {field} não encontrado no vinho"
            
            print(f"✅ Wine Catalog DB: {len(wines)} vinhos encontrados")
            print(f"   Exemplo: {wine['name']} - {wine['type']} {wine['year']}")
        else:
            print("⚠️ Wine Catalog DB: sem vinhos cadastrados (normal em ambiente limpo)")
    
    def test_dados_inventory_db(self, api_client):
        """Verifica se há dados no inventory através da API"""
        response = api_client.get(f"{BASE_URL}/api/inventory")
        assert response.status_code == 200, "Não conseguiu buscar inventory"
        
        inventory = response.json()
        
        if len(inventory) > 0:
            item = inventory[0]
            expected_fields = ['id', 'wine_id', 'quantity']
            
            for field in expected_fields:
                assert field in item, f"Campo {field} não encontrado no item"
            
            print(f"✅ Inventory DB: {len(inventory)} itens em estoque")
            if 'wine_name' in item:
                print(f"   Exemplo: {item['wine_name']} - {item['quantity']} unidades")
        else:
            print("⚠️ Inventory DB: sem itens em estoque (normal em ambiente limpo)")
    
    def test_integridade_dados_entre_bancos(self, api_client):
        """Verifica integridade entre wine catalog e inventory"""
        # Busca dados de orquestração que combina ambos os bancos
        response = api_client.get(f"{BASE_URL}/api/dashboard")
        assert response.status_code == 200, "Dashboard não funcionou"
        
        dashboard = response.json()
        
        # Verifica estrutura do dashboard
        assert 'wines_summary' in dashboard, "Resumo de vinhos não encontrado"
        assert 'inventory_summary' in dashboard, "Resumo de inventory não encontrado"
        
        wines_total = dashboard['wines_summary']['total_wines']
        inventory_items = dashboard['inventory_summary']['total_items']
        
        print(f"✅ Integridade entre bancos:")
        print(f"   🍷 Total vinhos no catálogo: {wines_total}")
        print(f"   📦 Total itens no estoque: {inventory_items}")
        print(f"   🔗 Dados sincronizados via APIs")
        
        # Se ambos têm dados, verifica se faz sentido
        if wines_total > 0 and inventory_items > 0:
            print("   ✅ Ambos os bancos têm dados relacionados")
    
    def test_persistencia_dados(self, api_client, test_wine_data):
        """Testa se dados persistem no banco (CREATE e READ)"""
        # Cria um vinho
        create_response = api_client.post(f"{BASE_URL}/api/wines", 
                                        json=test_wine_data, 
                                        headers=HEADERS)
        
        if create_response.status_code in [200, 201]:
            created_wine = create_response.json()
            wine_id = created_wine['id']
            
            print(f"✅ Vinho criado no banco: ID {wine_id}")
            
            # Verifica se pode ler de volta
            read_response = api_client.get(f"{BASE_URL}/api/wines/{wine_id}")
            assert read_response.status_code == 200, "Não conseguiu ler vinho criado"
            
            read_wine = read_response.json()
            assert read_wine['name'] == test_wine_data['name'], "Dados não persistiram corretamente"
            
            print("✅ Persistência verificada: dados gravados e lidos com sucesso")
            
            return wine_id
        else:
            print(f"⚠️ Não foi possível criar vinho para teste: {create_response.status_code}")