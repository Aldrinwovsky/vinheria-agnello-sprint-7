from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import List, Optional
import os
import secrets
from datetime import datetime
from app.services.inventory_service import InventoryService
from app.db.database import Database

# Modelos Pydantic
class InventoryItem(BaseModel):
    wine_id: int
    quantity: int
    reserved: int = 0
    
class StockUpdate(BaseModel):
    quantity: int
    
class HealthStatus(BaseModel):
    status: str
    service: str

# Configurações
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://admin:admin@localhost:5433/inventory')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8002))
WINE_CATALOG_URL = os.getenv('WINE_CATALOG_URL', 'http://localhost:8001')

# Inicializar FastAPI
app = FastAPI(
    title="Vinheria Agnello - Inventory Service",
    description="Microsserviço de gerenciamento de estoque de vinhos",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Inicializar banco
db = Database(DATABASE_URL)
inventory_service = InventoryService(db, WINE_CATALOG_URL)

# Autenticação
security = HTTPBasic()

def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    is_correct_username = secrets.compare_digest(credentials.username, "admin")
    is_correct_password = secrets.compare_digest(credentials.password, "admin")
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@app.get("/health", tags=["System"])
async def health_check():
    """
    Health Check Completo - Inventory Service
    
    Valida:
    - Conectividade com banco de dados PostgreSQL
    - Tempo de resposta das consultas
    - Conectividade com Wine Catalog Service
    - Status geral do serviço e dependências
    """
    import time
    import requests
    start_time = time.time()
    
    # Verificar banco de dados
    db_status = "healthy"
    db_response_time = None
    db_error = None
    inventory_count = None
    
    try:
        # Test de conectividade básica
        db_start = time.time()
        db.execute_query("SELECT 1 as health_check")
        db_response_time = round((time.time() - db_start) * 1000, 2)
        
        # Test de performance - verificar tabela inventory
        count_start = time.time()
        db.execute_query("SELECT 1 FROM inventory LIMIT 1")
        inventory_count = "table_accessible"
        db_response_time = max(db_response_time, round((time.time() - count_start) * 1000, 2))
        
    except Exception as e:
        db_status = "unhealthy"
        db_error = str(e)
        db_response_time = None
    
    # Verificar conectividade com Wine Catalog Service
    wine_catalog_status = "healthy"
    wine_catalog_response_time = None
    wine_catalog_error = None
    
    try:
        wine_start = time.time()
        response = requests.get(f"{WINE_CATALOG_URL}/health", timeout=5)
        wine_catalog_response_time = round((time.time() - wine_start) * 1000, 2)
        if response.status_code != 200:
            wine_catalog_status = "unhealthy"
    except Exception as e:
        wine_catalog_status = "unhealthy"
        wine_catalog_error = str(e)
        wine_catalog_response_time = None
    
    # Status geral do serviço
    service_status = "healthy"
    if db_status != "healthy":
        service_status = "unhealthy"
    elif wine_catalog_status != "healthy":
        service_status = "degraded"
    
    total_response_time = round((time.time() - start_time) * 1000, 2)
    
    return {
        "service": "inventory-service",
        "status": service_status,
        "timestamp": datetime.now().isoformat(),
        "response_time_ms": total_response_time,
        "database": {
            "status": db_status,
            "response_time_ms": db_response_time,
            "error": db_error,
            "connection_url": DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else "hidden"
        },
        "dependencies": {
            "wine_catalog_service": {
                "status": wine_catalog_status,
                "response_time_ms": wine_catalog_response_time,
                "error": wine_catalog_error,
                "url": WINE_CATALOG_URL
            }
        },
        "metrics": {
            "inventory_items_count": inventory_count,
            "service_port": SERVICE_PORT
        },
        "version": "2.0.0"
    }

@app.get("/inventory", response_model=List[InventoryItem], tags=["Inventory"])
async def get_inventory(username: str = Depends(verify_credentials)):
    """
    Listar Todo o Estoque
    
    Retorna lista completa do estoque de vinhos.
    Inclui quantidades disponíveis e reservadas para cada vinho.
    """
    try:
        inventory = inventory_service.get_all_inventory()
        return inventory
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/inventory/{wine_id}", response_model=InventoryItem, tags=["Inventory"])
async def get_wine_stock(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Consultar Estoque de Vinho Específico
    
    Retorna informações detalhadas do estoque de um vinho.
    Inclui quantidade disponível e quantidade reservada.
    """
    try:
        stock = inventory_service.get_wine_stock(wine_id)
        if stock is not None:
            return {"wine_id": wine_id, "quantity": stock, "reserved": 0}
        raise HTTPException(status_code=404, detail="Wine not found in inventory")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/inventory/{wine_id}", tags=["Inventory"])
async def add_stock(wine_id: int, stock_update: StockUpdate, username: str = Depends(verify_credentials)):
    """
    Adicionar Estoque
    
    Adiciona quantidade ao estoque de um vinho específico.
    Utilizado para reabastecer o estoque após recebimento de mercadorias.
    """
    try:
        success = inventory_service.add_stock(wine_id, stock_update.quantity)
        if success:
            return {"message": f"Added {stock_update.quantity} units to wine {wine_id}"}
        raise HTTPException(status_code=500, detail="Failed to add stock")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/inventory/{wine_id}/reserve", tags=["Inventory"])
async def reserve_stock(wine_id: int, stock_update: StockUpdate, username: str = Depends(verify_credentials)):
    """
    Reservar Estoque
    
    Reserva quantidade específica de um vinho para uma venda.
    Reduz o estoque disponível sem remover fisicamente os itens.
    """
    try:
        success = inventory_service.reserve_stock(wine_id, stock_update.quantity)
        if success:
            return {"message": f"Reserved {stock_update.quantity} units of wine {wine_id}"}
        raise HTTPException(status_code=400, detail="Insufficient stock or wine not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/inventory/low-stock", response_model=List[InventoryItem], tags=["Inventory"])
async def get_low_stock(threshold: int = 10, username: str = Depends(verify_credentials)):
    """
    Alertas de Estoque Baixo
    
    Retorna lista de vinhos com estoque abaixo do limite especificado.
    Útil para alertas de reposição e gerenciamento de compras.
    """
    try:
        low_stock = inventory_service.get_low_stock_wines(threshold)
        return low_stock
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Inicialização
@app.on_event("startup")
async def startup_event():
    inventory_service.init_tables()
    print("Tabelas do inventory inicializadas com sucesso")
    print("Inventory Service inicializado com sucesso!")
    print(f"Swagger disponível em: http://localhost:{SERVICE_PORT}/docs")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)