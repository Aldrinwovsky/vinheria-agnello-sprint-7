.PHONY: help build up down logs clean test

help: ## Mostrar este help
	@echo "Vinheria Agnello - Microsserviços"
	@echo "Comandos disponíveis:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build de todos os serviços
	docker-compose build --no-cache

up: ## Subir todos os serviços
	docker-compose up -d
	@echo "Serviços disponíveis em:"
	@echo "  API Gateway: http://localhost:8000"
	@echo "  Wine Catalog: http://localhost:8001"
	@echo "  Inventory: http://localhost:8002"
	@echo "  "
	@echo "Autenticação: admin/admin"

down: ## Parar todos os serviços
	docker-compose down

logs: ## Ver logs de todos os serviços
	docker-compose logs -f

logs-gateway: ## Ver logs do API Gateway
	docker-compose logs -f api-gateway

logs-wine: ## Ver logs do Wine Catalog
	docker-compose logs -f wine-catalog-service

logs-inventory: ## Ver logs do Inventory
	docker-compose logs -f inventory-service

clean: ## Limpar containers e volumes
	docker-compose down -v
	docker system prune -f

restart: ## Reiniciar todos os serviços
	docker-compose down
	docker-compose up -d

test: ## Testar APIs
	@echo "Testando APIs..."
	@echo "1. Health Check:"
	curl -u admin:admin http://localhost:8000/health || echo "Gateway não disponível"
	@echo ""
	@echo "2. Listar Vinhos:"
	curl -u admin:admin http://localhost:8000/api/wines || echo "Wine Catalog não disponível"
	@echo ""
	@echo "3. Listar Estoque:"
	curl -u admin:admin http://localhost:8000/api/inventory || echo "Inventory não disponível"

status: ## Status dos serviços
	docker-compose ps

dev: ## Modo desenvolvimento - rebuild e up
	docker-compose down
	docker-compose build
	docker-compose up