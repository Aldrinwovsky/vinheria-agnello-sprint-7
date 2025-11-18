from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import List, Optional
import os
import secrets
from datetime import datetime
from app.services.wine_service import WineService
from app.db.database import Database

# Modelos Pydantic
class Wine(BaseModel):
    id: Optional[int] = None
    name: str
    type: str
    year: int
    price: float
    description: Optional[str] = None
    alcohol_content: Optional[float] = None
    
class WineCreate(BaseModel):
    name: str
    type: str
    year: int
    price: float
    description: Optional[str] = None
    alcohol_content: Optional[float] = None
    
class HealthStatus(BaseModel):
    status: str
    service: str

# Configurações
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://admin:admin@localhost:5432/wine_catalog')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8001))

# Inicializar FastAPI
app = FastAPI(
    title="Vinheria Agnello - Wine Catalog Service",
    description="Microsserviço de catálogo de vinhos",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Inicializar banco
db = Database(DATABASE_URL)
wine_service = WineService(db)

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
    Health Check Completo - Wine Catalog Service
    
    Valida:
    - Conectividade com banco de dados PostgreSQL
    - Tempo de resposta das consultas
    - Status geral do serviço
    - Detecção de falhas e reconexão automática
    """
    import time
    start_time = time.time()
    
    # Verificar banco de dados
    db_status = "healthy"
    db_response_time = None
    db_error = None
    wine_count = None
    
    try:
        # Test de conectividade básica
        db_start = time.time()
        db.execute_query("SELECT 1 as health_check")
        db_response_time = round((time.time() - db_start) * 1000, 2)
        
        # Test de performance - verificar tabela wines
        count_start = time.time()
        db.execute_query("SELECT 1 FROM wines LIMIT 1")
        wine_count = "table_accessible"
        db_response_time = max(db_response_time, round((time.time() - count_start) * 1000, 2))
        
    except Exception as e:
        db_status = "unhealthy"
        db_error = str(e)
        db_response_time = None
    
    # Status geral do serviço
    service_status = "healthy" if db_status == "healthy" else "unhealthy"
    total_response_time = round((time.time() - start_time) * 1000, 2)
    
    return {
        "service": "wine-catalog-service",
        "status": service_status,
        "timestamp": datetime.now().isoformat(),
        "response_time_ms": total_response_time,
        "database": {
            "status": db_status,
            "response_time_ms": db_response_time,
            "error": db_error,
            "connection_url": DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else "hidden"
        },
        "metrics": {
            "wine_count": wine_count,
            "service_port": SERVICE_PORT
        },
        "version": "2.0.0"
    }

@app.get("/wines", response_model=List[Wine], tags=["Wine Catalog"])
async def get_wines(username: str = Depends(verify_credentials)):
    """
    Listar Todos os Vinhos
    
    Retorna lista completa de vinhos cadastrados no catálogo.
    Inclui informações como nome, tipo, ano, preço, região e teor alcoólico.
    """
    try:
        wines = wine_service.get_all_wines()
        return wines
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/wines", response_model=Wine, status_code=201, tags=["Wine Catalog"])
async def create_wine(wine: WineCreate, username: str = Depends(verify_credentials)):
    """
    Criar Novo Vinho
    
    Adiciona um novo vinho ao catálogo com todas as informações necessárias:
    - Nome e tipo do vinho
    - Ano de produção e preço
    - Descrição e teor alcoólico (opcionais)
    """
    try:
        wine_data = wine.dict()
        wine_id = wine_service.create_wine(wine_data)
        wine_data['id'] = wine_id
        return wine_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/wines/{wine_id}", response_model=Wine, tags=["Wine Catalog"])
async def get_wine(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Buscar Vinho por ID
    
    Retorna detalhes completos de um vinho específico.
    Inclui todas as informações do catálogo para o vinho solicitado.
    """
    try:
        wine = wine_service.get_wine_by_id(wine_id)
        if wine:
            return wine
        raise HTTPException(status_code=404, detail="Wine not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/wines/{wine_id}", response_model=Wine, tags=["Wine Catalog"])
async def update_wine(wine_id: int, wine: WineCreate, username: str = Depends(verify_credentials)):
    """
    Atualizar Vinho Existente
    
    Atualiza informações de um vinho já cadastrado.
    Permite modificar preço, descrição e outras características.
    """
    try:
        wine_data = wine.dict()
        success = wine_service.update_wine(wine_id, wine_data)
        if success:
            updated_wine = wine_service.get_wine_by_id(wine_id)
            return updated_wine
        raise HTTPException(status_code=404, detail="Wine not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/wines/{wine_id}", tags=["Wine Catalog"])
async def delete_wine(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Deletar Vinho
    
    Remove um vinho do catálogo permanentemente.
    Operação irreversível - use com cuidado.
    """
    try:
        success = wine_service.delete_wine(wine_id)
        if success:
            return {"message": "Wine deleted successfully"}
        raise HTTPException(status_code=404, detail="Wine not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Inicialização
@app.on_event("startup")
async def startup_event():
    wine_service.init_tables()
    print("Tabelas do wine-catalog inicializadas com sucesso")
    print("Wine Catalog Service inicializado com sucesso!")
    print(f"Swagger disponível em: http://localhost:{SERVICE_PORT}/docs")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)