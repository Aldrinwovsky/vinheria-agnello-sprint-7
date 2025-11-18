# Script para executar todos os testes da FIAP
# Instala dependências e executa testes organizados

Write-Host "🧪 EXECUTANDO TESTES FIAP - VINHERIA AGNELLO" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green

# Instalar dependências
Write-Host "`n📦 Instalando dependências..." -ForegroundColor Yellow
try {
    pip install -r requirements-tests.txt
    Write-Host "✅ Dependências instaladas" -ForegroundColor Green
} catch {
    Write-Host "❌ Erro ao instalar dependências: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Tentando instalar individualmente..." -ForegroundColor Yellow
    pip install pytest requests docker
}

# Verificar se serviços estão rodando
Write-Host "`n🔍 Verificando se serviços estão rodando..." -ForegroundColor Yellow
$containers = docker ps --format "table {{.Names}}"
if ($containers -match "api-gateway") {
    Write-Host "✅ Serviços rodando" -ForegroundColor Green
} else {
    Write-Host "❌ Serviços não estão rodando. Execute: docker-compose up -d" -ForegroundColor Red
    exit 1
}

Write-Host "`n🏃 Executando testes..." -ForegroundColor Yellow
Write-Host "=" * 50 -ForegroundColor Cyan

# Executar cada categoria de teste
$tests = @(
    @{Name="1️⃣ INFRAESTRUTURA (DHCP/DNS)"; File="tests/test_1_infraestrutura.py"},
    @{Name="2️⃣ MICROSSERVIÇOS"; File="tests/test_2_microsservicos.py"},
    @{Name="3️⃣ BANCO DE DADOS"; File="tests/test_3_banco_dados.py"},
    @{Name="4️⃣ COMUNICAÇÃO REST/CRUD"; File="tests/test_4_comunicacao_rest.py"},
    @{Name="5️⃣ SEGURANÇA E DEVOPS"; File="tests/test_5_seguranca_devops.py"}
)

$allPassed = $true

foreach ($test in $tests) {
    Write-Host "`n$($test.Name)" -ForegroundColor Magenta
    Write-Host ("-" * 40) -ForegroundColor Magenta
    
    try {
        $result = pytest $test.File -v --tb=short --color=yes
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ $($test.Name): PASSOU" -ForegroundColor Green
        } else {
            Write-Host "❌ $($test.Name): FALHOU" -ForegroundColor Red
            $allPassed = $false
        }
    } catch {
        Write-Host "❌ Erro ao executar $($test.Name): $($_.Exception.Message)" -ForegroundColor Red
        $allPassed = $false
    }
}

# Relatório final
Write-Host "`n" + "=" * 50 -ForegroundColor Cyan
if ($allPassed) {
    Write-Host "🎉 TODOS OS TESTES PASSARAM!" -ForegroundColor Green
    Write-Host "✅ Requisitos da FIAP atendidos" -ForegroundColor Green
} else {
    Write-Host "⚠️ Alguns testes falharam" -ForegroundColor Yellow
    Write-Host "Verifique os logs acima para detalhes" -ForegroundColor Yellow
}

Write-Host "`n📋 RESUMO PARA ENTREGA FIAP:" -ForegroundColor Cyan
Write-Host "- Infraestrutura: DHCP e DNS funcionais" -ForegroundColor White
Write-Host "- Microsserviços: 2 serviços + Gateway implementados" -ForegroundColor White  
Write-Host "- Banco de dados: PostgreSQL com dados persistentes" -ForegroundColor White
Write-Host "- Comunicação: APIs REST com CRUD completo" -ForegroundColor White
Write-Host "- Segurança: Rede isolada, logs e práticas DevOps" -ForegroundColor White

Write-Host "`n📸 Para prints da entrega:" -ForegroundColor Yellow
Write-Host "1. Execute: docker ps (mostra containers)" -ForegroundColor Cyan
Write-Host "2. Execute: docker network ls (mostra redes)" -ForegroundColor Cyan  
Write-Host "3. Acesse: http://localhost:8000 (interface web)" -ForegroundColor Cyan
Write-Host "4. Acesse: http://localhost:8000/api/wines (API)" -ForegroundColor Cyan
Write-Host "5. Execute: pytest tests/ (este script)" -ForegroundColor Cyan