# 🚀 JENKINS NO WINDOWS - GUIA PRÁTICO FIAP

## ✅ SETUP RÁPIDO (5 minutos)

### 1. BAIXAR E CONFIGURAR

```batch
REM 1. Copie o jenkins.war para C:\jenkins-vinheria\
REM 2. Abra PowerShell como ADMINISTRADOR
REM 3. Execute os comandos abaixo:

cd C:\jenkins-vinheria
java -jar jenkins.war --httpPort=8080
```

### 2. PRIMEIRO ACESSO
1. **Abra navegador**: http://localhost:8080
2. **Senha inicial**: Aparece no console ou em:
   ```
   C:\Users\[SEU_USUARIO]\.jenkins\secrets\initialAdminPassword
   ```
3. **Instalar plugins sugeridos** (clique em "Install suggested plugins")
4. **Criar usuário admin**: 
   - Usuário: `admin`
   - Senha: `admin123` (ou sua preferência)

---

## 📋 CONFIGURAR PROJETO VINHERIA

### 1. CRIAR PIPELINE

1. **Dashboard → New Item**
2. **Nome**: `vinheria-agnello-pipeline`
3. **Tipo**: `Pipeline` 
4. **OK**

### 2. CONFIGURAR PIPELINE

**Na tela de configuração**:

1. **Description**: `Pipeline CI/CD da Vinheria Agnello - FIAP Sprint 7`

2. **Pipeline Section**:
   - **Definition**: `Pipeline script from SCM`
   - **SCM**: `Git`
   - **Repository URL**: `file:///C:/Users/Aldri/OneDrive/Documentos/FIAP/vinheriaAgnello/vinheria-microservices`
   - **Branch**: `*/main` (ou `*/master`)
   - **Script Path**: `Jenkinsfile`

3. **Build Triggers** (opcional):
   - ☑️ **Poll SCM**: `H/5 * * * *` (verifica a cada 5 minutos)

4. **Save**

### 3. EXECUTAR PIPELINE

1. **Clique em "Build Now"**
2. **Veja o progresso** na tela
3. **Clique no build** para ver logs detalhados

---

## 🖥️ INTERFACE JENKINS - PRINCIPAIS TELAS

### Dashboard Principal
```
┌─────────────────────────────────────────┐
│  🏠 Jenkins Dashboard                    │
├─────────────────────────────────────────┤
│  📊 vinheria-agnello-pipeline           │
│  ├─ 🟢 #1 Success (2 min ago)          │
│  ├─ 🔵 #2 Running                      │
│  └─ 🔴 #3 Failed                       │
│                                         │
│  [Build Now] [Configure] [Delete]       │
└─────────────────────────────────────────┘
```

### Pipeline View (Blue Ocean - Instalar Plugin)
```
┌─────────────────────────────────────────┐
│  Pipeline Stages                        │
├─────────────────────────────────────────┤
│  Checkout → Build → Test → Deploy → ✅  │
│    ✅        ✅      ✅      ✅          │
│   30s       2m      1m     45s         │
└─────────────────────────────────────────┘
```

---

## 🎯 PARA DEMONSTRAÇÃO FIAP

### Screenshots Essenciais:

1. **📷 Jenkins Dashboard** - Mostrando pipeline configurado
2. **📷 Pipeline Execution** - Stages executando (Blue Ocean)
3. **📷 Console Output** - Logs detalhados
4. **📷 Build History** - Histórico de execuções
5. **📷 Application Running** - http://localhost:8000 funcionando

### Fluxo de Demonstração:

```
1. Abrir Jenkins → Dashboard
2. Clicar "Build Now"
3. Mostrar pipeline executando
4. Acessar logs em tempo real
5. Aguardar conclusão
6. Abrir aplicação: http://localhost:8000
7. Mostrar health check funcionando
```

---

## 🔧 COMANDOS ÚTEIS WINDOWS

### Verificar Portas
```batch
netstat -ano | findstr :8080
netstat -ano | findstr :8000
```

### Parar/Iniciar Serviços
```batch
REM Parar Jenkins (Ctrl+C no console)
REM Parar Docker
docker-compose down

REM Iniciar Docker
docker-compose up -d
```

### Logs Úteis
```batch
REM Ver logs Jenkins
type C:\Users\%USERNAME%\.jenkins\logs\jenkins.log

REM Ver logs containers
docker logs api-gateway
docker logs wine-catalog-service
docker logs inventory-service
```

---

## 🚨 TROUBLESHOOTING WINDOWS

### Problema: "Porta 8080 em uso"
```batch
REM Encontrar processo usando porta 8080
netstat -ano | findstr :8080

REM Matar processo (substitua PID)
taskkill /PID [NUMERO_PID] /F

REM Ou usar porta diferente
java -jar jenkins.war --httpPort=8081
```

### Problema: "Docker não encontrado"
```batch
REM Verificar se Docker está no PATH
docker --version

REM Adicionar Docker ao PATH se necessário
set PATH=%PATH%;C:\Program Files\Docker\Docker\resources\bin
```

### Problema: "Permissão negada"
```batch
REM Executar PowerShell como Administrador
REM Ou dar permissões para pasta jenkins
icacls C:\jenkins-vinheria /grant %USERNAME%:F /T
```

---

## 📊 EVIDÊNCIAS PARA RELATÓRIO

### Capturas de Tela Necessárias:

1. ✅ **Jenkins instalado e rodando**
2. ✅ **Pipeline configurado** 
3. ✅ **Execução bem-sucedida**
4. ✅ **Stages do pipeline** (Checkout, Build, Test, Deploy, Health)
5. ✅ **Console output** com logs
6. ✅ **Aplicação rodando** após deploy
7. ✅ **Health check** funcionando

### Texto para Relatório:
```
Implementamos um pipeline CI/CD completo utilizando Jenkins para 
automatizar o deploy da arquitetura de microsserviços da Vinheria Agnello.

O pipeline executa as seguintes etapas:
1. Checkout do código fonte
2. Build das imagens Docker
3. Execução de testes automatizados
4. Deploy para ambiente de staging
5. Verificação de saúde da aplicação

Tecnologias utilizadas:
- Jenkins (Orchestração CI/CD)
- Docker Compose (Containerização)
- FastAPI (Microsserviços)
- PostgreSQL (Banco de dados)
- Basic Authentication (Segurança)
```

---

## 🎓 DICAS PARA APRESENTAÇÃO

1. **Prepare o ambiente** antes da apresentação
2. **Tenha screenshots** de backup
3. **Documente os comandos** utilizados
4. **Explique cada stage** do pipeline
5. **Mostre a aplicação funcionando** no final

---

🍷 **Boa sorte na apresentação FIAP!**