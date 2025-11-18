# 🍷 Vinheria Agnello - Relatório de Implementação
## FIAP - Engenharia de Software - Sprint 7

**Equipe:**
- Abner Silva Landim RM97686
- Ana Laura Juarez Zerlim RM98065  
- Aldrin da Silva Rodrigues RM551679
- Daniel Franco Yoshimoto RM550243

---

## 📋 Resumo Executivo

Este projeto implementa uma **arquitetura de microsserviços** para a Vinheria Agnello, demonstrando conceitos de **DevOps**, **containerização** e **comunicação segura entre serviços**. 

### ✅ Objetivos Atendidos:

1. **Infraestrutura dos serviços** - Rede, segurança e autenticação ✓
2. **Deploy e automação** com práticas DevOps ✓  
3. **Comunicação segura** entre microsserviços ✓

---

## 🏗️ Arquitetura Implementada

### Microsserviços Escolhidos:

| Serviço | Porta | Responsabilidade | Banco |
|---------|-------|------------------|-------|
| **API Gateway** | 8000 | Orquestrador principal, interface web | gateway (5434) |
| **Wine Catalog** | 8001 | Gerencia catálogo de vinhos | wine_catalog (5432) |
| **Inventory Service** | 8002 | Controla estoque de vinhos | inventory (5433) |

### Tecnologias Utilizadas:

- **🐍 Python + Flask** - APIs REST
- **🐘 PostgreSQL** - 3 bancos independentes  
- **🐳 Docker + Docker Compose** - Containerização
- **🔐 HTTP Basic Auth** - Autenticação (admin/admin)
- **🌐 Rede Docker personalizada** - DHCP simulado + DNS por hostname

---

## 🚀 Implementação de DevOps

### 1. Containerização

```yaml
# docker-compose.yml - Orquestra 3 serviços + 3 bancos
services:
  api-gateway:
    build: ./services/api-gateway
    ports: ["8000:8000"]
    
  wine-catalog-service:
    build: ./services/wine-catalog-service  
    ports: ["8001:8001"]
    
  inventory-service:
    build: ./services/inventory-service
    ports: ["8002:8002"]
```

### 2. Pipeline Jenkins

```groovy
// Jenkinsfile - 5 stages
pipeline {
  stages {
    stage('Checkout') { /* Git checkout */ }
    stage('Build') { /* docker-compose build */ }
    stage('Test') { /* API health checks */ }  
    stage('Deploy') { /* Deploy to staging */ }
    stage('Health Check') { /* Verify deployment */ }
  }
}
```

### 3. Automação

- **Makefile** - Scripts para build, deploy, test
- **PowerShell scripts** - Testes automatizados
- **Health checks** - Monitoramento de serviços

---

## 🔒 Segurança Implementada

### Autenticação
- **HTTP Basic Auth** em todos os endpoints
- Credenciais: `admin/admin` (configurável)
- Headers: `Authorization: Basic YWRtaW46YWRtaW4=`

### Isolamento
- **Database per Service** - Cada microsserviço tem seu próprio banco
- **Rede isolada** - Containers comunicam via hostname interno
- **Logs de auditoria** - Registro de todas as requisições

### Demonstração de Vulnerabilidade
```bash
# HTTP sem HTTPS (para fins educativos)
# No trabalho real, usaríamos HTTPS + JWT tokens
curl -v -u admin:admin http://localhost:8000/api/wines
# ⚠️ Mostra credenciais em texto plano no Wireshark
```

---

## 🌐 Comunicação Entre Serviços

### 1. REST Síncrona
```python
# API Gateway → Wine Catalog
response = requests.get(
    f"http://wine-catalog-service:8001/wines/{id}",
    auth=HTTPBasicAuth('admin', 'admin')
)
```

### 2. Orquestração (Gateway)
```python
# Combinar dados de múltiplos serviços
def get_wine_with_inventory(wine_id):
    wine = wine_catalog_service.get_wine(wine_id)
    stock = inventory_service.get_stock(wine_id)
    return {**wine, "inventory": stock}
```

### 3. Service Discovery
- **Hostnames Docker**: `wine-catalog-service`, `inventory-service`
- **DNS automático**: Resolução por nome do container
- **Health checks**: Endpoint `/health` em cada serviço

---

## 📊 Endpoints Implementados

### API Gateway (http://localhost:8000)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Interface web com documentação |
| GET | `/health` | Status de todos os serviços |
| GET | `/api/wines` | Listar vinhos (proxy) |
| POST | `/api/wines` | Criar vinho (proxy) |
| GET | `/api/inventory` | Listar estoque (proxy) |
| GET | `/api/dashboard` | Dashboard integrado |
| GET | `/api/wine-with-stock/{id}` | Orquestração completa |

### Exemplo de Teste:
```powershell
# Health check
curl -u admin:admin http://localhost:8000/health

# Dashboard completo  
curl -u admin:admin http://localhost:8000/api/dashboard

# Orquestração (Wine + Stock)
curl -u admin:admin http://localhost:8000/api/wine-with-stock/1
```

---

## 🏃‍♂️ Como Executar

### 1. Pré-requisitos
- Docker Desktop instalado
- PowerShell (Windows)
- Portas 8000-8002 disponíveis

### 2. Execução Rápida
```bash
# Build e start
docker-compose build
docker-compose up -d

# Verificar status  
docker-compose ps

# Testar APIs
.\test-apis.ps1
```

### 3. Acesso
- **Interface Web**: http://localhost:8000
- **Autenticação**: admin/admin
- **Logs**: `docker-compose logs -f`

---

## 🏗️ Deploy com Jenkins

### Configuração Automatizada:
```powershell
# Instalar Jenkins
.\jenkins\setup-jenkins.ps1

# Acessar Jenkins: http://localhost:8080
# Configurar pipeline apontando para o Jenkinsfile
```

### Pipeline Stages:
1. **Checkout** → Busca código do Git
2. **Build** → `docker-compose build --no-cache`  
3. **Test** → Testa health endpoints e APIs
4. **Deploy** → Deploy para pasta de "produção"
5. **Health Check** → Valida deployment

### Simulação de "Pasta de Publicação":
```bash
# Alternativa ao IIS - Deploy em pasta Jenkins
/var/jenkins_home/deployments/vinheria-agnello-staging/

# Ou usar Nginx/Apache container como "servidor web"
```

---

## 📈 Resultados Obtidos

### ✅ Infraestrutura
- [x] 3 microsserviços independentes
- [x] 3 bancos PostgreSQL com auth admin/admin
- [x] Rede DHCP simulada (Docker network)  
- [x] DNS por hostname (resolução automática)
- [x] Volumes persistentes

### ✅ DevOps  
- [x] Pipeline Jenkins funcional
- [x] Build automatizado com Docker
- [x] Testes automatizados
- [x] Deploy para "pasta de publicação"
- [x] Health checks e monitoramento

### ✅ Segurança
- [x] Autenticação HTTP Basic
- [x] Comunicação entre serviços
- [x] Isolamento de dados (database per service)
- [x] Logs de auditoria

### ✅ Comunicação
- [x] APIs REST funcionais
- [x] Service discovery por hostname
- [x] Orquestração de dados (Gateway)
- [x] Error handling e timeouts

---

## 🎯 Demonstração para Avaliação

### Screenshots Necessárias:

1. **Docker Compose UP**
   ```bash
   docker-compose ps
   # Mostrar 6 containers rodando (3 apps + 3 DBs)
   ```

2. **Interface Web**
   ```
   http://localhost:8000
   # Mostrar dashboard com documentação
   ```

3. **Jenkins Pipeline**
   ```
   http://localhost:8080
   # Mostrar pipeline executando os 5 stages
   ```

4. **APIs Funcionando**
   ```bash
   .\test-apis.ps1
   # Mostrar todas as APIs respondendo
   ```

5. **Logs dos Serviços**
   ```bash
   docker-compose logs
   # Mostrar comunicação entre serviços
   ```

### Teste de Comunicação:
```bash
# Demonstrar orquestração
curl -u admin:admin http://localhost:8000/api/wine-with-stock/1
# Mostra que Gateway busca dados do Wine Catalog + Inventory
```

---

## 🔍 Próximos Passos (Extensões Futuras)

1. **Segurança Avançada**
   - HTTPS/TLS certificates
   - JWT tokens ao invés de Basic Auth
   - OAuth 2.0 / Azure AD

2. **Observabilidade**
   - ELK Stack (Elasticsearch, Logstash, Kibana)
   - Prometheus + Grafana
   - Distributed tracing (Jaeger)

3. **Escalabilidade**
   - Kubernetes deployment
   - Load balancers
   - Auto-scaling

4. **Mensageria Assíncrona**
   - RabbitMQ ou Apache Kafka
   - Event-driven architecture
   - Saga pattern

---

## 📝 Conclusões

### Aprendizados Principais:

1. **Microsserviços** facilitam escalabilidade independente
2. **Docker Compose** simplifica orquestração local
3. **Jenkins** automatiza deploy e reduz erros manuais  
4. **API Gateway** centraliza autenticação e orquestração
5. **Database per Service** garante isolamento de dados

### Desafios Enfrentados:

1. **Comunicação entre containers** - Resolvido com Docker networks
2. **Sincronização de dados** - Implementado REST síncrono  
3. **Configuração Jenkins** - Automatizado com PowerShell
4. **Testes de integração** - Criados scripts automatizados

### Benefícios para Vinheria Agnello:

- **🚀 Deploy rápido** - Pipeline automatizado
- **🔒 Seguro** - Autenticação e isolamento
- **📈 Escalável** - Microsserviços independentes  
- **🛠️ Manutenível** - Código organizado e testável
- **👀 Observável** - Logs e health checks

---

**🍷 Projeto implementado com sucesso!**  
**Vinheria Agnello pronta para produção com práticas DevOps modernas.**