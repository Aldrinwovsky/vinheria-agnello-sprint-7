import psycopg2
from psycopg2.extras import RealDictCursor
import logging

class Database:
    def __init__(self, connection_string):
        self.connection_string = connection_string
        self.connection = None
    
    def connect(self):
        try:
            self.connection = psycopg2.connect(
                self.connection_string,
                cursor_factory=RealDictCursor
            )
            return self.connection
        except Exception as e:
            logging.error(f"Database connection error: {e}")
            raise e
    
    def disconnect(self):
        if self.connection:
            self.connection.close()
    
    def execute_query(self, query, params=None):
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            
            # Se é um SELECT, retorna os resultados
            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                cursor.close()
                conn.close()
                return [dict(row) for row in result]
            
            # Se é INSERT com RETURNING
            if 'RETURNING' in query.upper():
                result = cursor.fetchone()
                cursor.close()
                conn.close()
                return dict(result) if result else None
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            logging.error(f"Query execution error: {e}")
            if conn:
                conn.rollback()
                conn.close()
            raise e