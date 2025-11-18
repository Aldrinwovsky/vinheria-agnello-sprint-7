# Script para configurar Jenkins para Vinheria Agnello
# PowerShell para Windows

Write-Host "🚀 Configurando Jenkins para Vinheria Agnello" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green

# Variáveis
$jenkinsPort = 8080
$jenkinsHome = "C:\jenkins_home"
$dockerNetwork = "jenkins_network"

# 1. Criar rede Docker para Jenkins
Write-Host "`n1. 📡 Criando rede Docker para Jenkins..." -ForegroundColor Yellow
try {
    docker network create $dockerNetwork 2>$null
    Write-Host "✅ Rede Docker criada: $dockerNetwork" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Rede já existe ou erro: $($_.Exception.Message)" -ForegroundColor Yellow
}

# 2. Criar diretório Jenkins Home
Write-Host "`n2. 📁 Configurando diretório Jenkins..." -ForegroundColor Yellow
if (!(Test-Path $jenkinsHome)) {
    New-Item -ItemType Directory -Path $jenkinsHome -Force
    Write-Host "✅ Diretório criado: $jenkinsHome" -ForegroundColor Green
} else {
    Write-Host "✅ Diretório já existe: $jenkinsHome" -ForegroundColor Green
}

# 3. Subir Jenkins
Write-Host "`n3. 🔨 Subindo container Jenkins..." -ForegroundColor Yellow
$jenkinsCmd = @"
docker run -d `
  --name jenkins-vinheria `
  --restart=unless-stopped `
  -p ${jenkinsPort}:8080 `
  -p 50000:50000 `
  -v ${jenkinsHome}:/var/jenkins_home `
  -v /var/run/docker.sock:/var/run/docker.sock `
  --network $dockerNetwork `
  jenkins/jenkins:lts
"@

try {
    # Parar container existente se houver
    docker stop jenkins-vinheria 2>$null
    docker rm jenkins-vinheria 2>$null
    
    # Subir novo container
    Invoke-Expression $jenkinsCmd
    Write-Host "✅ Jenkins iniciado na porta $jenkinsPort" -ForegroundColor Green
} catch {
    Write-Host "❌ Erro ao subir Jenkins: $($_.Exception.Message)" -ForegroundColor Red
}

# 4. Aguardar Jenkins iniciar
Write-Host "`n4. ⏳ Aguardando Jenkins inicializar (pode levar alguns minutos)..." -ForegroundColor Yellow
$attempts = 0
do {
    Start-Sleep -Seconds 10
    $attempts++
    Write-Host "   Tentativa $attempts/12 - Verificando Jenkins..." -ForegroundColor Cyan
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:$jenkinsPort" -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Jenkins está respondendo!" -ForegroundColor Green
            break
        }
    } catch {
        # Continue tentando
    }
} while ($attempts -lt 12)

if ($attempts -ge 12) {
    Write-Host "❌ Timeout aguardando Jenkins" -ForegroundColor Red
    exit 1
}

# 5. Obter senha inicial
Write-Host "`n5. 🔑 Obtendo senha inicial do Jenkins..." -ForegroundColor Yellow
try {
    $initialPassword = docker exec jenkins-vinheria cat /var/jenkins_home/secrets/initialAdminPassword
    Write-Host "✅ Senha inicial: $initialPassword" -ForegroundColor Green
    Write-Host "   📋 Copie esta senha para usar no setup inicial" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Erro ao obter senha inicial" -ForegroundColor Red
}

# 6. Instruções finais
Write-Host "`n🎯 Configuração Concluída!" -ForegroundColor Green
Write-Host "==============================" -ForegroundColor Green
Write-Host "📍 Jenkins URL: http://localhost:$jenkinsPort" -ForegroundColor Cyan
Write-Host "🔑 Senha inicial: $initialPassword" -ForegroundColor Cyan
Write-Host "`n📋 Próximos passos:" -ForegroundColor Yellow
Write-Host "1. Acesse http://localhost:$jenkinsPort" -ForegroundColor White
Write-Host "2. Cole a senha inicial" -ForegroundColor White
Write-Host "3. Instale os plugins sugeridos" -ForegroundColor White
Write-Host "4. Crie um usuário admin" -ForegroundColor White
Write-Host "5. Configure um novo job apontando para o repositório da Vinheria" -ForegroundColor White
Write-Host "`n🔧 Plugins recomendados adicionais:" -ForegroundColor Yellow
Write-Host "- Docker Pipeline" -ForegroundColor White
Write-Host "- Git Plugin" -ForegroundColor White
Write-Host "- Pipeline: Stage View" -ForegroundColor White
Write-Host "- Blue Ocean" -ForegroundColor White

Write-Host "`n🍷 Jenkins configurado para Vinheria Agnello!" -ForegroundColor Green