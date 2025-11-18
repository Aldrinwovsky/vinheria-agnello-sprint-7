from app.db.database import Database
import requests
from requests.auth import HTTPBasicAuth
import logging

class InventoryService:
    def __init__(self, database: Database, wine_catalog_url: str):
        self.db = database
        self.wine_catalog_url = wine_catalog_url
        self.auth = HTTPBasicAuth('admin', 'admin')
    
    def init_tables(self):
        """Criar tabelas se não existirem"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS inventory (
            id SERIAL PRIMARY KEY,
            wine_id INTEGER NOT NULL UNIQUE,
            quantity INTEGER NOT NULL DEFAULT 0,
            reserved INTEGER NOT NULL DEFAULT 0,
            min_stock INTEGER NOT NULL DEFAULT 5,
            max_stock INTEGER NOT NULL DEFAULT 100,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        INSERT INTO inventory (wine_id, quantity, reserved, min_stock, max_stock) 
        VALUES 
            (1, 50, 0, 5, 100),
            (2, 30, 0, 5, 100),
            (3, 25, 0, 5, 100)
        ON CONFLICT (wine_id) DO NOTHING;
        """
        
        try:
            self.db.execute_query(create_table_query)
            print("Tabelas de inventário inicializadas com sucesso")
        except Exception as e:
            print(f"Erro ao inicializar tabelas: {e}")
    
    def get_wine_info(self, wine_id):
        """Buscar informações do vinho no serviço de catálogo"""
        try:
            response = requests.get(
                f"{self.wine_catalog_url}/wines/{wine_id}",
                auth=self.auth,
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logging.error(f"Erro ao buscar informações do vinho: {e}")
            return None
    
    def get_all_inventory(self):
        """Buscar todo o inventário com informações dos vinhos"""
        query = "SELECT * FROM inventory ORDER BY wine_id"
        inventory_data = self.db.execute_query(query)
        
        # Enriquecer com informações dos vinhos
        for item in inventory_data:
            wine_info = self.get_wine_info(item['wine_id'])
            if wine_info:
                item['wine_name'] = wine_info.get('name', 'Unknown')
                item['wine_type'] = wine_info.get('type', 'Unknown')
            else:
                item['wine_name'] = 'Unknown'
                item['wine_type'] = 'Unknown'
        
        return inventory_data
    
    def get_wine_stock(self, wine_id):
        """Buscar estoque de um vinho específico"""
        query = "SELECT quantity, reserved FROM inventory WHERE wine_id = %s"
        result = self.db.execute_query(query, (wine_id,))
        if result:
            return {
                'available': result[0]['quantity'] - result[0]['reserved'],
                'total': result[0]['quantity'],
                'reserved': result[0]['reserved']
            }
        return None
    
    def add_stock(self, wine_id, quantity):
        """Adicionar estoque para um vinho"""
        try:
            # Verificar se o vinho existe no catálogo
            wine_info = self.get_wine_info(wine_id)
            if not wine_info:
                return False
            
            # Verificar se já existe no inventário
            existing = self.db.execute_query(
                "SELECT id FROM inventory WHERE wine_id = %s", 
                (wine_id,)
            )
            
            if existing:
                # Atualizar estoque existente
                query = """
                UPDATE inventory 
                SET quantity = quantity + %s, updated_at = CURRENT_TIMESTAMP 
                WHERE wine_id = %s
                """
                self.db.execute_query(query, (quantity, wine_id))
            else:
                # Criar novo registro de estoque
                query = """
                INSERT INTO inventory (wine_id, quantity) 
                VALUES (%s, %s)
                """
                self.db.execute_query(query, (wine_id, quantity))
            
            return True
        except Exception as e:
            logging.error(f"Erro ao adicionar estoque: {e}")
            return False
    
    def reserve_stock(self, wine_id, quantity):
        """Reservar estoque para um pedido"""
        try:
            # Verificar estoque disponível
            stock_info = self.get_wine_stock(wine_id)
            if not stock_info or stock_info['available'] < quantity:
                return False
            
            # Reservar o estoque
            query = """
            UPDATE inventory 
            SET reserved = reserved + %s, updated_at = CURRENT_TIMESTAMP 
            WHERE wine_id = %s
            """
            self.db.execute_query(query, (quantity, wine_id))
            return True
            
        except Exception as e:
            logging.error(f"Erro ao reservar estoque: {e}")
            return False
    
    def get_low_stock_wines(self, threshold=10):
        """Buscar vinhos com estoque baixo"""
        query = """
        SELECT wine_id, quantity, reserved, min_stock, 
               (quantity - reserved) as available
        FROM inventory 
        WHERE (quantity - reserved) <= %s
        ORDER BY available ASC
        """
        
        low_stock = self.db.execute_query(query, (threshold,))
        
        # Enriquecer com informações dos vinhos
        for item in low_stock:
            wine_info = self.get_wine_info(item['wine_id'])
            if wine_info:
                item['wine_name'] = wine_info.get('name', 'Unknown')
                item['wine_type'] = wine_info.get('type', 'Unknown')
        
        return low_stock