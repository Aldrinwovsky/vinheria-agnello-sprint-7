from app.db.database import Database
import requests
from requests.auth import HTTPBasicAuth
import logging
from datetime import datetime
import json

class GatewayService:
    def __init__(self, database: Database, wine_catalog_url: str, inventory_url: str):
        self.db = database
        self.wine_catalog_url = wine_catalog_url
        self.inventory_url = inventory_url
        self.auth = HTTPBasicAuth('admin', 'admin')
        self.timeout = 10
    
    def init_tables(self):
        """Criar tabelas se não existirem"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS api_logs (
            id SERIAL PRIMARY KEY,
            method VARCHAR(10),
            url VARCHAR(500),
            status_code INTEGER,
            response_time FLOAT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_agent TEXT,
            ip_address INET
        );
        """
        
        try:
            self.db.execute_query(create_table_query)
            print("Tabelas do gateway inicializadas com sucesso")
        except Exception as e:
            print(f"Erro ao inicializar tabelas do gateway: {e}")
    
    def log_request(self, method, url, status_code, response_time, user_agent=None, ip_address=None):
        """Registrar requisição nos logs"""
        try:
            query = """
            INSERT INTO api_logs (method, url, status_code, response_time, user_agent, ip_address)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            self.db.execute_query(query, (method, url, status_code, response_time, user_agent, ip_address))
        except Exception as e:
            logging.error(f"Erro ao registrar log: {e}")
    
    def check_service_health(self, service_url):
        """Verificar saúde detalhada de um serviço"""
        import time
        start_time = time.time()
        
        try:
            response = requests.get(
                f"{service_url}/health", 
                auth=self.auth,
                timeout=10
            )
            response_time_ms = round((time.time() - start_time) * 1000, 2)
            
            # Tentar parsear a resposta JSON para mais detalhes
            health_data = None
            try:
                health_data = response.json()
            except:
                pass
            
            status = 'healthy' if response.status_code == 200 else 'unhealthy'
            
            return {
                'status': status,
                'response_time_ms': response_time_ms,
                'status_code': response.status_code,
                'url': f"{service_url}/health",
                'details': health_data,
                'last_check': self.get_current_timestamp()
            }
        except requests.exceptions.Timeout:
            return {
                'status': 'unhealthy',
                'error': 'Service timeout (>10s)',
                'response_time_ms': None,
                'status_code': None,
                'url': f"{service_url}/health",
                'last_check': self.get_current_timestamp()
            }
        except requests.exceptions.ConnectionError:
            return {
                'status': 'unhealthy',
                'error': 'Connection refused - service may be down',
                'response_time_ms': None,
                'status_code': None,
                'url': f"{service_url}/health",
                'last_check': self.get_current_timestamp()
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'response_time_ms': None,
                'status_code': None,
                'url': f"{service_url}/health",
                'last_check': self.get_current_timestamp()
            }
    
    def check_services_health(self):
        """Verificar saúde de todos os serviços"""
        return {
            'wine_catalog': self.check_service_health(self.wine_catalog_url),
            'inventory': self.check_service_health(self.inventory_url)
        }
    
    def make_request(self, service_type, endpoint, method='GET', data=None, params=None):
        """Fazer requisição para os microsserviços"""
        start_time = datetime.now()
        
        # Determinar URL do serviço
        if service_type == 'wine_catalog':
            service_url = self.wine_catalog_url
        elif service_type == 'inventory':
            service_url = self.inventory_url
        else:
            raise ValueError('Unknown service type')
        
        try:
            # Preparar a requisição
            url = f"{service_url}{endpoint}"
            headers = {'Content-Type': 'application/json'}
            
            # Fazer a requisição
            if method == 'GET':
                response = requests.get(
                    url, 
                    auth=self.auth, 
                    params=params,
                    timeout=self.timeout
                )
            elif method == 'POST':
                response = requests.post(
                    url, 
                    auth=self.auth, 
                    json=data,
                    headers=headers,
                    timeout=self.timeout
                )
            elif method == 'PUT':
                response = requests.put(
                    url, 
                    auth=self.auth, 
                    json=data,
                    headers=headers,
                    timeout=self.timeout
                )
            elif method == 'DELETE':
                response = requests.delete(
                    url, 
                    auth=self.auth,
                    timeout=self.timeout
                )
            else:
                raise ValueError('Method not supported')
            
            # Calcular tempo de resposta
            response_time = (datetime.now() - start_time).total_seconds()
            
            # Registrar log
            self.log_request(method, url, response.status_code, response_time)
            
            # Retornar resposta
            if response.status_code in [200, 201]:
                return response.json()
            else:
                return None
            
        except requests.exceptions.Timeout:
            raise Exception(f'{service_type} service timeout')
        except requests.exceptions.ConnectionError:
            raise Exception(f'{service_type} service unavailable')
        except Exception as e:
            logging.error(f"Request error: {e}")
            raise e
    
    def get_wine_with_inventory(self, wine_id):
        """Buscar vinho com informações de estoque (orquestração)"""
        try:
            # Buscar informações do vinho
            wine_response = requests.get(
                f"{self.wine_catalog_url}/wines/{wine_id}",
                auth=self.auth,
                timeout=5
            )
            
            if wine_response.status_code != 200:
                return None
            
            wine_data = wine_response.json()
            
            # Buscar informações de estoque
            inventory_response = requests.get(
                f"{self.inventory_url}/inventory/{wine_id}",
                auth=self.auth,
                timeout=5
            )
            
            if inventory_response.status_code == 200:
                inventory_data = inventory_response.json()
                wine_data['inventory'] = inventory_data
            else:
                wine_data['inventory'] = {'message': 'No inventory data available'}
            
            return wine_data
            
        except Exception as e:
            logging.error(f"Erro na orquestração: {e}")
            raise e
    
    def get_dashboard_data(self):
        """Obter dados do dashboard (orquestração completa)"""
        try:
            dashboard = {
                'services_health': self.check_services_health(),
                'wines_summary': None,
                'inventory_summary': None,
                'low_stock_alerts': None,
                'timestamp': self.get_current_timestamp()
            }
            
            # Buscar resumo de vinhos
            try:
                wines_response = requests.get(
                    f"{self.wine_catalog_url}/wines",
                    auth=self.auth,
                    timeout=5
                )
                if wines_response.status_code == 200:
                    wines = wines_response.json()
                    dashboard['wines_summary'] = {
                        'total_wines': len(wines),
                        'by_type': self._group_wines_by_type(wines)
                    }
            except Exception as e:
                dashboard['wines_summary'] = {'error': str(e)}
            
            # Buscar resumo de estoque
            try:
                inventory_response = requests.get(
                    f"{self.inventory_url}/inventory",
                    auth=self.auth,
                    timeout=5
                )
                if inventory_response.status_code == 200:
                    inventory = inventory_response.json()
                    dashboard['inventory_summary'] = {
                        'total_items': len(inventory),
                        'total_quantity': sum(item['quantity'] for item in inventory),
                        'total_reserved': sum(item['reserved'] for item in inventory)
                    }
            except Exception as e:
                dashboard['inventory_summary'] = {'error': str(e)}
            
            # Buscar alertas de estoque baixo
            try:
                low_stock_response = requests.get(
                    f"{self.inventory_url}/inventory/low-stock?threshold=10",
                    auth=self.auth,
                    timeout=5
                )
                if low_stock_response.status_code == 200:
                    dashboard['low_stock_alerts'] = low_stock_response.json()
            except Exception as e:
                dashboard['low_stock_alerts'] = {'error': str(e)}
            
            return dashboard
            
        except Exception as e:
            logging.error(f"Erro no dashboard: {e}")
            raise e
    
    def _group_wines_by_type(self, wines):
        """Agrupar vinhos por tipo"""
        grouped = {}
        for wine in wines:
            wine_type = wine.get('type', 'Unknown')
            if wine_type not in grouped:
                grouped[wine_type] = 0
            grouped[wine_type] += 1
        return grouped
    
    def get_current_timestamp(self):
        """Obter timestamp atual"""
        return datetime.now().isoformat()