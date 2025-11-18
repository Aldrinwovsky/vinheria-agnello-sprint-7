# Script para testar as APIs da Vinheria Agnello
# PowerShell script para Windows

Write-Host "🍷 Testando APIs da Vinheria Agnello" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green

# Configurações
$baseUrl = "http://localhost:8000"
$auth = "admin:admin"
$encodedAuth = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($auth))
$headers = @{
    "Authorization" = "Basic $encodedAuth"
    "Content-Type" = "application/json"
}

Write-Host "`n1. 🏥 Health Check" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Headers $headers -Method GET
    Write-Host "✅ Status: $($response.gateway)" -ForegroundColor Green
    Write-Host "   Services: Wine Catalog: $($response.services.wine_catalog.status), Inventory: $($response.services.inventory.status)"
} catch {
    Write-Host "❌ Health check falhou: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n2. 🍾 Listar Vinhos" -ForegroundColor Yellow
try {
    $wines = Invoke-RestMethod -Uri "$baseUrl/api/wines" -Headers $headers -Method GET
    Write-Host "✅ Encontrados $($wines.Count) vinhos:" -ForegroundColor Green
    foreach ($wine in $wines) {
        Write-Host "   - $($wine.name) ($($wine.type), $($wine.year))" -ForegroundColor Cyan
    }
} catch {
    Write-Host "❌ Erro ao listar vinhos: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n3. 📦 Listar Estoque" -ForegroundColor Yellow
try {
    $inventory = Invoke-RestMethod -Uri "$baseUrl/api/inventory" -Headers $headers -Method GET
    Write-Host "✅ Itens no estoque: $($inventory.Count)" -ForegroundColor Green
    foreach ($item in $inventory) {
        $available = $item.quantity - $item.reserved
        Write-Host "   - $($item.wine_name): $available disponível ($($item.quantity) total, $($item.reserved) reservado)" -ForegroundColor Cyan
    }
} catch {
    Write-Host "❌ Erro ao listar estoque: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n4. 🆕 Criar Novo Vinho" -ForegroundColor Yellow
$newWine = @{
    name = "Pinot Noir Teste"
    type = "Tinto" 
    year = 2023
    price = 65.50
    description = "Vinho criado via teste automatizado"
    alcohol_content = 13.0
    region = "Serra Gaúcha"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/wines" -Headers $headers -Method POST -Body $newWine
    Write-Host "✅ Vinho criado com ID: $($response.id)" -ForegroundColor Green
    $newWineId = $response.id
} catch {
    Write-Host "❌ Erro ao criar vinho: $($_.Exception.Message)" -ForegroundColor Red
    $newWineId = $null
}

if ($newWineId) {
    Write-Host "`n5. 🔍 Buscar Vinho Criado" -ForegroundColor Yellow
    try {
        $wine = Invoke-RestMethod -Uri "$baseUrl/api/wines/$newWineId" -Headers $headers -Method GET
        Write-Host "✅ Vinho encontrado: $($wine.name)" -ForegroundColor Green
    } catch {
        Write-Host "❌ Erro ao buscar vinho: $($_.Exception.Message)" -ForegroundColor Red
    }

    Write-Host "`n6. 📦 Adicionar Estoque" -ForegroundColor Yellow
    $stockData = @{ quantity = 25 } | ConvertTo-Json
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl/api/inventory/$newWineId" -Headers $headers -Method POST -Body $stockData
        Write-Host "✅ $($response.message)" -ForegroundColor Green
    } catch {
        Write-Host "❌ Erro ao adicionar estoque: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "`n7. 📊 Dashboard" -ForegroundColor Yellow
try {
    $dashboard = Invoke-RestMethod -Uri "$baseUrl/api/dashboard" -Headers $headers -Method GET
    Write-Host "✅ Dashboard carregado:" -ForegroundColor Green
    Write-Host "   - Total de vinhos: $($dashboard.wines_summary.total_wines)" -ForegroundColor Cyan
    Write-Host "   - Itens em estoque: $($dashboard.inventory_summary.total_items)" -ForegroundColor Cyan
    Write-Host "   - Quantidade total: $($dashboard.inventory_summary.total_quantity)" -ForegroundColor Cyan
    
    if ($dashboard.low_stock_alerts.Count -gt 0) {
        Write-Host "   - ⚠️ Alertas de estoque baixo: $($dashboard.low_stock_alerts.Count)" -ForegroundColor Yellow
    } else {
        Write-Host "   - ✅ Sem alertas de estoque baixo" -ForegroundColor Green
    }
} catch {
    Write-Host "❌ Erro ao carregar dashboard: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n8. 🔗 Vinho com Estoque (Orquestração)" -ForegroundColor Yellow
try {
    $wineWithStock = Invoke-RestMethod -Uri "$baseUrl/api/wine-with-stock/1" -Headers $headers -Method GET
    Write-Host "✅ Vinho: $($wineWithStock.name)" -ForegroundColor Green
    Write-Host "   Preço: R$ $($wineWithStock.price)" -ForegroundColor Cyan
    if ($wineWithStock.inventory.available) {
        Write-Host "   Estoque disponível: $($wineWithStock.inventory.available)" -ForegroundColor Cyan
    }
} catch {
    Write-Host "❌ Erro na orquestração: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n🎯 Testes Concluídos!" -ForegroundColor Green
Write-Host "💻 Acesse http://localhost:8000 para interface web" -ForegroundColor Cyan
Write-Host "📖 Documentação completa no README.md" -ForegroundColor Cyan