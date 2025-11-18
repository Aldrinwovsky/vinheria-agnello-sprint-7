# 🍷 Vinheria Agnello - Microsserviços

## Projeto FIAP - Engenharia de Software - Sprint 7

### Arquitetura de Microsserviços com Docker, PostgreSQL e DNS

---

## 📋 Visão Geral

Este projeto implementa uma arquitetura de microsserviços para a **Vinheria Agnello**, demonstrando:

- ✅ **3 Microsserviços independentes** (Wine Catalog, Inventory, API Gateway)
- ✅ **3 Bancos PostgreSQL separados** com autenticação admin/admin
- ✅ **Rede Docker personalizada** com DHCP simulado
- ✅ **Comunicação entre serviços** via hostname
- ✅ **API REST** com autenticação Basic (admin/admin)
- ✅ **Interface web simples** para testes

---

## 🏗️ Arquitetura

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   API Gateway   │    │  Wine Catalog    │    │   Inventory     │
│   (Port 8000)   │◄──►│   (Port 8001)    │◄──►│   (Port 8002)   │
└─────────┬───────┘    └──────────┬───────┘    └─────────┬───────┘
          │                       │                      │
          ▼                       ▼                      ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Gateway DB     │    │  Wine Catalog DB │    │  Inventory DB   │
│  (Port 5434)    │    │   (Port 5432)    │    │   (Port 5433)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Serviços:

1. **🌐 API Gateway** (`api-gateway`)
   - Orquestrador principal
   - Interface web em `/`
   - Proxy para outros serviços
   - Dashboard integrado

2. **🍾 Wine Catalog Service** (`wine-catalog-service`)
   - Gerencia catálogo de vinhos
   - CRUD completo de vinhos
   - Banco: `wine_catalog`

3. **📦 Inventory Service** (`inventory-service`)
   - Controla estoque
   - Comunica com Wine Catalog
   - Alertas de estoque baixo
   - Banco: `inventory`

---

## 🚀 Como Executar

### Pré-requisitos
- Docker Desktop instalado e em execução
- Make (opcional, para usar Makefile)

### 1. Clonar e Acessar
```bash
cd vinheria-microservices
```

### 2. Subir os Serviços

**Opção A - Com Make:**
```bash
make build  # Fazer build das imagens
make up     # Subir serviços
make logs   # Ver logs
```

**Opção B - Com Docker Compose:**
```bash
docker-compose build
docker-compose up -d
docker-compose logs -f
```

### 3. Acessar
- **Interface Web**: http://localhost:8000
- **API Gateway**: http://localhost:8000
- **Wine Catalog**: http://localhost:8001
- **Inventory**: http://localhost:8002

**Autenticação**: `admin` / `admin`

---

## 🔧 Endpoints Principais

### Via API Gateway (Recomendado)

| Método | Endpoint | Descrição |
|--------|----------|-------------|
| GET | `/` | Interface web |
| GET | `/health` | Status dos serviços |
| GET | `/api/wines` | Listar vinhos |
| POST | `/api/wines` | Criar vinho |
| GET | `/api/wines/{id}` | Buscar vinho |
| GET | `/api/inventory` | Listar estoque |
| GET | `/api/dashboard` | Dashboard completo |
| GET | `/api/wine-with-stock/{id}` | Vinho + estoque |

### Exemplo de Teste com cURL
```bash
# Health check
curl -u admin:admin http://localhost:8000/health

# Listar vinhos
curl -u admin:admin http://localhost:8000/api/wines

# Criar vinho
curl -u admin:admin -X POST \
  http://localhost:8000/api/wines \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Cabernet Sauvignon",
    "type": "Tinto",
    "year": 2022,
    "price": 89.90,
    "description": "Vinho encorpado",
    "alcohol_content": 14.5,
    "region": "Vale dos Vinhedos"
  }'

# Dashboard
curl -u admin:admin http://localhost:8000/api/dashboard
```

---

## 🐛 Comandos Úteis

```bash
# Ver status
make status
# ou
docker-compose ps

# Ver logs específicos
make logs-gateway
make logs-wine
make logs-inventory

# Testar APIs
make test

# Parar tudo
make down

# Limpar containers e volumes
make clean

# Reiniciar
make restart
```

---

## 📊 Recursos Demonstrados

### ✅ Infraestrutura
- [x] 3 containers Linux independentes
- [x] 3 bancos PostgreSQL separados
- [x] Rede Docker customizada (DHCP simulado)
- [x] Comunicação por hostname
- [x] Volumes persistentes

### ✅ Segurança
- [x] Autenticação HTTP Basic
- [x] Isolação de bancos
- [x] Logs de auditoria
- [x] Rede isolada

### ✅ DevOps
- [x] Dockerfiles otimizados
- [x] Docker Compose
- [x] Scripts de automação (Makefile)
- [x] Health checks
- [x] Logs centralizados

### ✅ Microsserviços
- [x] APIs REST independentes
- [x] Comunicação entre serviços
- [x] API Gateway (orquestrador)
- [x] Service discovery (via hostname)
- [x] Database per service

---

## 🎯 Para o Trabalho da FIAP

Este projeto atende aos requisitos:

1. **✅ Infraestrutura**: 3 serviços + PostgreSQL + rede
2. **✅ Deploy**: Docker Compose (base para Jenkins)
3. **✅ Segurança**: Autenticação Basic + comunicação segura
4. **✅ Comunicação**: REST APIs + orquestração
5. **✅ DNS/DHCP**: Hostnames Docker + rede customizada

### Próximos Passos (Jenkins)
- Criar repositório Git
- Configurar pipeline Jenkins
- Deploy automatizado
- Testes automatizados

---

## 👥 Equipe FIAP

- Abner Silva Landim RM97686
- Ana Laura Juarez Zerlim RM98065  
- Aldrin da Silva Rodrigues RM551679
- Daniel Franco Yoshimoto RM550243

---

## 📝 Estrutura do Projeto

```
vinheria-microservices/
├── docker-compose.yml          # Orquestração principal
├── Makefile                    # Scripts de automação
├── README.md                   # Este arquivo
├── init-sql/                   # Scripts de inicialização dos BDs
└── services/
    ├── api-gateway/            # Orquestrador
    │   ├── app/
    │   │   ├── db/
    │   │   └── services/
    │   ├── Dockerfile
    │   ├── requirements.txt
    │   └── app.py
    ├── wine-catalog-service/   # Microsserviço de vinhos
    └── inventory-service/      # Microsserviço de estoque
```

🍷 **Happy coding!**