# 🚀 Deploy com Jenkins - Vinheria Agnello

## Guia Completo para Configurar CI/CD

---

## 📋 Pré-requisitos

- Docker Desktop instalado e funcionando
- PowerShell (Windows) ou Bash (Linux/Mac)
- Projeto da Vinheria Agnello clonado
- Porta 8080 disponível para Jenkins

---

## 🔧 1. Instalação do Jenkins

### Opção A: Script Automatizado (Recomendado)

```powershell
# No diretório do projeto
.\jenkins\setup-jenkins.ps1
```

### Opção B: Manual

```bash
# Criar rede Docker
docker network create jenkins_network

# Criar diretório para dados
mkdir C:\jenkins_home  # Windows
# ou
mkdir ~/jenkins_home   # Linux/Mac

# Subir Jenkins
docker run -d \
  --name jenkins-vinheria \
  --restart=unless-stopped \
  -p 8080:8080 \
  -p 50000:50000 \
  -v C:\jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  --network jenkins_network \
  jenkins/jenkins:lts
```

---

## 🎯 2. Configuração Inicial

### 2.1 Primeiro Acesso

1. **Acesse**: http://localhost:8080
2. **Obtenha a senha**:
   ```bash
   docker exec jenkins-vinheria cat /var/jenkins_home/secrets/initialAdminPassword
   ```
3. **Cole a senha** na tela de unlock
4. **Instale plugins sugeridos**
5. **Crie usuário admin**

### 2.2 Plugins Essenciais

Instale os plugins adicionais:

- ✅ **Docker Pipeline** - Para pipelines com Docker
- ✅ **Git Plugin** - Integração com Git
- ✅ **Pipeline: Stage View** - Visualização melhor
- ✅ **Blue Ocean** - Interface moderna
- ✅ **Email Extension** - Notificações por email

---

## 📦 3. Configurar Projeto

### 3.1 Criar Novo Job

1. **Dashboard → New Item**
2. **Nome**: `vinheria-agnello-pipeline`
3. **Tipo**: `Pipeline`
4. **OK**

### 3.2 Configurar Pipeline

**Pipeline → Definition**:
- **Pipeline script from SCM**
- **SCM**: Git
- **Repository URL**: `https://github.com/seu-usuario/vinheria-agnello.git`
- **Script Path**: `Jenkinsfile`

Ou use **Pipeline script** diretamente e cole o conteúdo do `Jenkinsfile`.

### 3.3 Configurar Triggers (Opcional)

- ✅ **Poll SCM**: `H/5 * * * *` (verifica a cada 5 minutos)
- ✅ **GitHub hook trigger** (se usando webhook)

---

## 🔄 4. Pipeline Stages

Nosso pipeline tem 5 stages:

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Checkout   │───▶│    Build    │───▶│    Test     │
└─────────────┘    └─────────────┘    └─────────────┘
                                              │
┌─────────────┐    ┌─────────────┐          │
│Health Check │◀───│   Deploy    │◀─────────┘
└─────────────┘    └─────────────┘
```

### Stage 1: Checkout
- Faz checkout do código do repositório
- Log: "Deploy da Vinheria Agnello - Sprint 7"

### Stage 2: Build  
- Build das imagens Docker
- `docker-compose build --no-cache`
- Validação de erros

### Stage 3: Test
- Sobe serviços temporariamente
- Testa health endpoints
- Testa APIs básicas
- Para serviços após teste

### Stage 4: Deploy
- Deploy para pasta de "produção" simulada
- Copia arquivos para `/var/jenkins_home/deployments/`
- Sobe aplicação em ambiente de staging

### Stage 5: Health Check
- Verifica se aplicação está funcionando
- Testa endpoints críticos
- Valida resposta dos serviços

---

## 📊 5. Monitoramento

### 5.1 Logs em Tempo Real

- **Console Output** do job
- **Blue Ocean** para visualização moderna
- **Stage View** para ver progresso

### 5.2 Notificações

**Email** (configurar SMTP):
- ✅ Sucesso do deploy
- ❌ Falhas no pipeline  
- ⚠️ Testes que falharam

### 5.3 Métricas

- **Build History** - Histórico de execuções
- **Test Results** - Resultados dos testes
- **Pipeline Stage View** - Tempo por stage

---

## 🛠️ 6. Simulação de "Pasta de Publicação"

### Alternativas ao IIS:

1. **Jenkins Deploy Directory** (Atual)
   ```
   /var/jenkins_home/deployments/vinheria-agnello-staging/
   ```

2. **Docker Volume Mount**
   ```bash
   # Mapear pasta local como "produção"
   -v C:\inetpub\wwwroot:/deployment
   ```

3. **Nginx Container**
   ```yaml
   nginx-server:
     image: nginx:alpine
     volumes:
       - ./deployment:/usr/share/nginx/html
     ports:
       - "80:80"
   ```

4. **Apache Container**
   ```yaml
   apache-server:
     image: httpd:alpine
     volumes:
       - ./deployment:/usr/local/apache2/htdocs/
     ports:
       - "80:80"
   ```

---

## 🧪 7. Testes Automatizados

### 7.1 Testes Incluídos

- ✅ **Health Check** - `/health`
- ✅ **API Wines** - `/api/wines`  
- ✅ **API Inventory** - `/api/inventory`
- ✅ **Database Connectivity** - Conexões PostgreSQL
- ✅ **Service Communication** - Entre microsserviços

### 7.2 Adicionar Mais Testes

```bash
# No Jenkinsfile, stage('Test'):
sh 'curl -f -u admin:admin http://localhost:8000/api/dashboard'
sh 'curl -f -u admin:admin http://localhost:8000/api/wine-with-stock/1'
```

---

## 🎯 8. Deploy de Produção

### 8.1 Estratégias

1. **Blue-Green Deployment**
   - Duas instâncias (blue/green)
   - Switch instantâneo
   - Rollback rápido

2. **Rolling Deployment**
   - Atualização gradual
   - Sem downtime
   - Docker Swarm ou Kubernetes

3. **Canary Deployment**
   - Deploy para % pequeno de usuários
   - Monitoramento de métricas
   - Rollout gradual

### 8.2 Ambientes

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│Development  │───▶│   Staging   │───▶│ Production  │
│ (localhost) │    │  (Jenkins)  │    │ (Servidor)  │
└─────────────┘    └─────────────┘    └─────────────┘
```

---

## 🔧 9. Troubleshooting

### Problema: Jenkins não sobe
```bash
# Verificar logs
docker logs jenkins-vinheria

# Verificar porta em uso
netstat -ano | findstr :8080

# Reiniciar
docker restart jenkins-vinheria
```

### Problema: Pipeline falha no Docker
```bash
# Verificar se Jenkins tem acesso ao Docker
docker exec jenkins-vinheria docker ps

# Se falhar, verificar mount do socket
# Recriar container com volume correto
```

### Problema: Testes falham
```bash
# Verificar se serviços subiram
docker-compose ps

# Verificar logs dos serviços  
docker-compose logs

# Aumentar tempo de espera no Jenkinsfile
sleep(60) // ao invés de 30
```

---

## 📋 10. Checklist Final

### ✅ Pré-Deploy
- [ ] Jenkins funcionando
- [ ] Pipeline configurado
- [ ] Testes passando localmente
- [ ] Docker funcionando
- [ ] Repositório Git configurado

### ✅ Deploy
- [ ] Pipeline executou sem erros
- [ ] Todos os stages passaram
- [ ] Health checks OK
- [ ] Aplicação respondendo
- [ ] Logs sem erros críticos

### ✅ Pós-Deploy
- [ ] Monitorar logs por algumas horas
- [ ] Testar funcionalidades críticas
- [ ] Verificar métricas
- [ ] Documentar deployment

---

## 🎓 Para o Trabalho da FIAP

### Evidências Necessárias:

1. **📷 Screenshots**:
   - Jenkins rodando
   - Pipeline configurado
   - Execução do pipeline
   - Logs de sucesso
   - Aplicação funcionando

2. **📊 Relatórios**:
   - Pipeline history
   - Test results  
   - Deploy logs
   - Health check results

3. **🎥 Demo** (Opcional):
   - Trigger manual do pipeline
   - Mostrar stages executando
   - Acessar aplicação deployada

---

## 🔗 Links Úteis

- **Jenkins**: http://localhost:8080
- **Vinheria Agnello**: http://localhost:8000
- **Jenkins Docs**: https://www.jenkins.io/doc/
- **Docker Compose**: https://docs.docker.com/compose/

---

🍷 **Boa sorte com o deploy!**