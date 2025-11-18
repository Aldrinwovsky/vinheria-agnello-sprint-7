from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import requests
import secrets
from app.services.gateway_service import GatewayService
from app.db.database import Database

# Modelos Pydantic para documentação automática
class Wine(BaseModel):
    id: Optional[int] = None
    name: str
    type: str
    year: int
    price: float
    description: Optional[str] = None
    alcohol_content: Optional[float] = None
    region: Optional[str] = None

class WineCreate(BaseModel):
    name: str
    type: str
    year: int
    price: float
    description: Optional[str] = None
    alcohol_content: Optional[float] = None
    region: Optional[str] = None

class InventoryItem(BaseModel):
    id: Optional[int] = None
    wine_id: int
    wine_name: Optional[str] = None
    quantity: int
    reserved: Optional[int] = 0
    available: Optional[int] = None

class InventoryAdd(BaseModel):
    quantity: int

class HealthStatus(BaseModel):
    gateway: str
    services: Dict[str, Any]
    timestamp: str

class Dashboard(BaseModel):
    wines_summary: Dict[str, Any]
    inventory_summary: Dict[str, Any]
    low_stock_alerts: List[Dict[str, Any]]

# Inicializar FastAPI
app = FastAPI(
    title="Vinheria Agnello - API Gateway",
    description="""
    ## API Gateway para Microsserviços da Vinheria Agnello
    
    Este é o gateway principal que orquestra os microsserviços:
    - **Wine Catalog Service**: Gerenciamento do catálogo de vinhos
    - **Inventory Service**: Controle de estoque
    
    ### Autenticação
    Use **Basic Authentication** com:
    - **Usuário**: admin
    - **Senha**: admin
    
    ### Funcionalidades
    - CRUD completo de vinhos
    - Gerenciamento de estoque
    - Dashboard consolidado
    - Orquestração entre serviços
    - Health checks
    
    Desenvolvido para **FIAP - Engenharia de Software**
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurações
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://admin:admin@localhost:5434/gateway')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8000))
WINE_CATALOG_URL = os.getenv('WINE_CATALOG_URL', 'http://localhost:8001')
INVENTORY_URL = os.getenv('INVENTORY_URL', 'http://localhost:8002')

# Inicializar banco
db = Database(DATABASE_URL)
gateway_service = GatewayService(db, WINE_CATALOG_URL, INVENTORY_URL)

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

# Página inicial com interface web simples
@app.get("/", response_class=HTMLResponse, tags=["Interface"])
async def home():
    """
    Página inicial com interface web da Vinheria Agnello
    
    Retorna uma página HTML com:
    - Links para documentação Swagger
    - Informações sobre autenticação
    - Lista de endpoints disponíveis
    """
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vinheria Agnello - API Gateway</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #722f37; text-align: center; }
            .service-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 30px 0; }
            .service-card { background: #f9f9f9; padding: 20px; border-radius: 5px; border-left: 4px solid #722f37; }
            .endpoint { background: #e8e8e8; padding: 10px; margin: 5px 0; border-radius: 3px; font-family: monospace; }
            .swagger-links { text-align: center; margin: 30px 0; }
            .swagger-btn { display: inline-block; margin: 10px; padding: 15px 30px; background: #722f37; color: white; text-decoration: none; border-radius: 5px; font-weight: bold; }
            .swagger-btn:hover { background: #5a1f29; }
            .auth-info { background: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ffc107; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Vinheria Agnello - Microsserviços</h1>
            
            <div class="swagger-links">
                <a href="/docs" class="swagger-btn">Swagger UI - Documentação Interativa</a>
                <a href="/redoc" class="swagger-btn">ReDoc - Documentação Alternativa</a>
            </div>
            
            <div class="auth-info">
                <strong>Autenticação:</strong> Usuário: <code>admin</code> | Senha: <code>admin</code><br>
                Use Basic Authentication para acessar as APIs protegidas
            </div>
            
            <div class="service-grid">
                <div class="service-card">
                    <h3>Wine Catalog Service</h3>
                    <div class="endpoint">GET /api/wines - Listar vinhos</div>
                    <div class="endpoint">POST /api/wines - Criar vinho</div>
                    <div class="endpoint">GET /api/wines/{id} - Buscar vinho</div>
                    <div class="endpoint">PUT /api/wines/{id} - Atualizar vinho</div>
                    <div class="endpoint">DELETE /api/wines/{id} - Deletar vinho</div>
                </div>
                
                <div class="service-card">
                    <h3>Inventory Service</h3>
                    <div class="endpoint">GET /api/inventory - Listar estoque</div>
                    <div class="endpoint">GET /api/inventory/{wine_id} - Estoque do vinho</div>
                    <div class="endpoint">POST /api/inventory/{wine_id} - Adicionar estoque</div>
                    <div class="endpoint">POST /api/inventory/{wine_id}/reserve - Reservar estoque</div>
                    <div class="endpoint">GET /api/inventory/low-stock - Estoque baixo</div>
                </div>
                
                <div class="service-card">
                    <h3>Integrações</h3>
                    <div class="endpoint">GET /api/dashboard - Dashboard completo</div>
                    <div class="endpoint">GET /health - Status dos serviços</div>
                    <div class="endpoint">GET /api/wine-with-stock/{id} - Vinho + Estoque</div>
                </div>
            </div>
            
            <div style="text-align: center; margin-top: 30px; color: #666;">
                <p>Desenvolvido para FIAP - Engenharia de Software</p>
                <p>Sprint 7 - Microsserviços com Docker e FastAPI</p>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_template)

@app.get("/health", response_model=HealthStatus, tags=["System"])
async def health_check():
    """
    Health Check dos Microsserviços
    
    Verifica o status de saúde de todos os serviços:
    - API Gateway
    - Wine Catalog Service  
    - Inventory Service
    
    Retorna tempos de resposta e status de cada serviço.
    """
    services_status = gateway_service.check_services_health()
    return {
        'gateway': 'healthy',
        'services': services_status,
        'timestamp': gateway_service.get_current_timestamp()
    }

# Rotas do Wine Catalog (Proxy)
@app.get("/api/wines", response_model=List[Wine], tags=["Wine Catalog"])
async def get_wines(username: str = Depends(verify_credentials)):
    """
    Listar Todos os Vinhos
    
    Retorna lista completa de vinhos cadastrados no catálogo.
    Inclui informações como nome, tipo, ano, preço, região e teor alcoólico.
    """
    try:
        response = requests.get(f"{WINE_CATALOG_URL}/wines")
        if response.status_code == 200:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao buscar vinhos")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Wine Catalog Service indisponível: {str(e)}")

@app.post("/api/wines", response_model=Wine, tags=["Wine Catalog"])
async def create_wine(wine: WineCreate, username: str = Depends(verify_credentials)):
    """
    ➕ Criar Novo Vinho
    
    Adiciona um novo vinho ao catálogo com todas as informações necessárias:
    - Nome e tipo do vinho
    - Ano de produção
    - Preço de venda
    - Descrição detalhada
    - Teor alcoólico
    - Região de origem
    """
    try:
        response = requests.post(f"{WINE_CATALOG_URL}/wines", json=wine.dict())
        if response.status_code in [200, 201]:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao criar vinho")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Wine Catalog Service indisponível: {str(e)}")

@app.get("/api/wines/{wine_id}", response_model=Wine, tags=["Wine Catalog"])
async def get_wine(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Buscar Vinho por ID
    
    Retorna informações detalhadas de um vinho específico.
    """
    try:
        response = requests.get(f"{WINE_CATALOG_URL}/wines/{wine_id}")
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise HTTPException(status_code=404, detail="Vinho não encontrado")
        raise HTTPException(status_code=response.status_code, detail="Erro ao buscar vinho")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Wine Catalog Service indisponível: {str(e)}")

@app.put("/api/wines/{wine_id}", response_model=Wine, tags=["Wine Catalog"])
async def update_wine(wine_id: int, wine: WineCreate, username: str = Depends(verify_credentials)):
    """
    ✏️ Atualizar Vinho
    
    Atualiza informações de um vinho existente.
    """
    try:
        response = requests.put(f"{WINE_CATALOG_URL}/wines/{wine_id}", json=wine.dict())
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise HTTPException(status_code=404, detail="Vinho não encontrado")
        raise HTTPException(status_code=response.status_code, detail="Erro ao atualizar vinho")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Wine Catalog Service indisponível: {str(e)}")

@app.delete("/api/wines/{wine_id}", tags=["Wine Catalog"])
async def delete_wine(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Deletar Vinho
    
    Remove um vinho do catálogo permanentemente.
    """
    try:
        response = requests.delete(f"{WINE_CATALOG_URL}/wines/{wine_id}")
        if response.status_code in [200, 204]:
            return {"message": "Vinho deletado com sucesso"}
        elif response.status_code == 404:
            raise HTTPException(status_code=404, detail="Vinho não encontrado")
        raise HTTPException(status_code=response.status_code, detail="Erro ao deletar vinho")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Wine Catalog Service indisponível: {str(e)}")

# Rotas do Inventory (Proxy)
@app.get("/api/inventory", response_model=List[InventoryItem], tags=["Inventory"])
async def get_inventory(username: str = Depends(verify_credentials)):
    """
    Listar Estoque Completo
    
    Retorna todos os itens em estoque com informações de:
    - Quantidade total
    - Quantidade reservada  
    - Quantidade disponível
    - Nome do vinho associado
    """
    try:
        response = requests.get(f"{INVENTORY_URL}/inventory")
        if response.status_code == 200:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao buscar estoque")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Inventory Service indisponível: {str(e)}")

@app.get("/api/inventory/{wine_id}", response_model=InventoryItem, tags=["Inventory"])
async def get_wine_inventory(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Consultar Estoque de Vinho Específico
    
    Retorna informações de estoque para um vinho específico.
    """
    try:
        response = requests.get(f"{INVENTORY_URL}/inventory/{wine_id}")
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise HTTPException(status_code=404, detail="Estoque não encontrado para este vinho")
        raise HTTPException(status_code=response.status_code, detail="Erro ao consultar estoque")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Inventory Service indisponível: {str(e)}")

@app.post("/api/inventory/{wine_id}", tags=["Inventory"])
async def add_inventory(wine_id: int, inventory: InventoryAdd, username: str = Depends(verify_credentials)):
    """
    ➕ Adicionar Estoque
    
    Adiciona quantidade ao estoque de um vinho específico.
    """
    try:
        response = requests.post(f"{INVENTORY_URL}/inventory/{wine_id}", json=inventory.dict())
        if response.status_code in [200, 201]:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao adicionar estoque")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Inventory Service indisponível: {str(e)}")

@app.post("/api/inventory/{wine_id}/reserve", tags=["Inventory"])
async def reserve_inventory(wine_id: int, inventory: InventoryAdd, username: str = Depends(verify_credentials)):
    """
    Reservar Estoque
    
    Reserva quantidade específica do estoque de um vinho.
    """
    try:
        response = requests.post(f"{INVENTORY_URL}/inventory/{wine_id}/reserve", json=inventory.dict())
        if response.status_code in [200, 201]:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao reservar estoque")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Inventory Service indisponível: {str(e)}")

@app.get("/api/inventory/low-stock", response_model=List[InventoryItem], tags=["Inventory"])
async def get_low_stock(username: str = Depends(verify_credentials)):
    """
    Alertas de Estoque Baixo
    
    Retorna itens com estoque abaixo do limite mínimo.
    """
    try:
        response = requests.get(f"{INVENTORY_URL}/inventory/low-stock")
        if response.status_code == 200:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="Erro ao buscar estoque baixo")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Inventory Service indisponível: {str(e)}")

# Rotas integradas (orquestração)
@app.get("/api/wine-with-stock/{wine_id}", tags=["Orquestração"])
async def get_wine_with_stock(wine_id: int, username: str = Depends(verify_credentials)):
    """
    Vinho + Estoque (Orquestração)
    
    Combina informações do catálogo de vinhos com dados de estoque.
    Demonstra a orquestração entre microsserviços através do Gateway.
    """
    try:
        result = gateway_service.get_wine_with_inventory(wine_id)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Vinho não encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dashboard", response_model=Dashboard, tags=["Orquestração"])
async def get_dashboard(username: str = Depends(verify_credentials)):
    """
    Dashboard Consolidado
    
    Retorna dashboard com dados agregados de todos os serviços:
    - Resumo do catálogo de vinhos
    - Resumo do estoque
    - Alertas de estoque baixo
    - Métricas consolidadas
    
    Demonstra a capacidade de orquestração do Gateway.
    """
    try:
        dashboard_data = gateway_service.get_dashboard_data()
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Inicialização da aplicação
@app.on_event("startup")
async def startup_event():
    """Inicializa tabelas do banco na inicialização da aplicação"""
    try:
        gateway_service.init_tables()
        print("Gateway inicializado com sucesso!")
        print(f"Swagger disponível em: http://localhost:{SERVICE_PORT}/docs")
    except Exception as e:
        print(f"Erro na inicialização: {e}")

# Exportar a aplicação para o uvicorn
application = app

# Para executar com uvicorn
if __name__ == '__main__':
    import uvicorn
    uvicorn.run("app:app", host='0.0.0.0', port=SERVICE_PORT, reload=True)