from app.db.database import Database
from datetime import datetime

class WineService:
    def __init__(self, database: Database):
        self.db = database
    
    def init_tables(self):
        """Criar tabelas se não existirem"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS wines (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            type VARCHAR(100),
            year INTEGER,
            price DECIMAL(10,2),
            description TEXT,
            alcohol_content DECIMAL(4,2),
            region VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        INSERT INTO wines (name, type, year, price, description, alcohol_content, region) 
        VALUES 
            ('Vinho Tinto Reserva', 'Tinto', 2020, 45.99, 'Vinho encorpado com notas de frutas vermelhas', 13.5, 'Vale dos Vinhedos'),
            ('Vinho Branco Seco', 'Branco', 2021, 32.50, 'Vinho fresco e mineral', 12.0, 'Serra Gaúcha'),
            ('Espumante Brut', 'Espumante', 2019, 28.90, 'Espumante elegante e refrescante', 11.5, 'Bento Gonçalves')
        ON CONFLICT DO NOTHING;
        """
        
        try:
            self.db.execute_query(create_table_query)
            print("Tabelas inicializadas com sucesso")
        except Exception as e:
            print(f"Erro ao inicializar tabelas: {e}")
    
    def get_all_wines(self):
        """Buscar todos os vinhos"""
        query = "SELECT * FROM wines ORDER BY name"
        return self.db.execute_query(query)
    
    def get_wine_by_id(self, wine_id):
        """Buscar vinho por ID"""
        query = "SELECT * FROM wines WHERE id = %s"
        result = self.db.execute_query(query, (wine_id,))
        return result[0] if result else None
    
    def create_wine(self, wine_data):
        """Criar novo vinho"""
        query = """
        INSERT INTO wines (name, type, year, price, description, alcohol_content, region)
        VALUES (%(name)s, %(type)s, %(year)s, %(price)s, %(description)s, %(alcohol_content)s, %(region)s)
        RETURNING id
        """
        result = self.db.execute_query(query, wine_data)
        return result['id'] if result else None
    
    def update_wine(self, wine_id, wine_data):
        """Atualizar vinho"""
        # Verificar se o vinho existe
        if not self.get_wine_by_id(wine_id):
            return False
        
        query = """
        UPDATE wines 
        SET name = %(name)s, type = %(type)s, year = %(year)s, 
            price = %(price)s, description = %(description)s, 
            alcohol_content = %(alcohol_content)s, region = %(region)s,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %(id)s
        """
        wine_data['id'] = wine_id
        self.db.execute_query(query, wine_data)
        return True
    
    def delete_wine(self, wine_id):
        """Deletar vinho"""
        # Verificar se o vinho existe
        if not self.get_wine_by_id(wine_id):
            return False
        
        query = "DELETE FROM wines WHERE id = %s"
        self.db.execute_query(query, (wine_id,))
        return True