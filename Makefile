# SynBio Cloud Makefile
# Quick commands for development and deployment

.PHONY: help dev build test clean deploy

help: ## Show this help message
	@echo "SynBio Cloud - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Start all services in development mode
	@echo "Starting SynBio Cloud in development mode..."
	docker compose up --build

dev-detached: ## Start all services in background
	@echo "Starting SynBio Cloud in background..."
	docker compose up --build -d

stop: ## Stop all services
	@echo "Stopping SynBio Cloud..."
	docker compose down

logs: ## Show logs for all services
	docker compose logs -f

logs-api: ## Show API logs
	docker compose logs -f api

logs-web: ## Show web logs
	docker compose logs -f web

logs-worker: ## Show worker logs
	docker compose logs -f worker

build: ## Build all Docker images
	@echo "Building SynBio Cloud images..."
	docker compose build

test: ## Run tests
	@echo "Running tests..."
	cd apps/api && python -m pytest
	cd apps/web && npm test

clean: ## Clean up Docker resources
	@echo "Cleaning up..."
	docker compose down -v
	docker system prune -f

setup: ## Initial setup
	@echo "Setting up SynBio Cloud..."
	cp env.example .env
	@echo "Please edit .env file with your API keys"
	@echo "Then run 'make dev' to start the services"

migrate: ## Run database migrations
	@echo "Running database migrations..."
	cd apps/api && alembic upgrade head

seed: ## Seed database with demo data
	@echo "Seeding database..."
	cd apps/api && python scripts/seed_demo_data.py

deploy-dev: ## Deploy to development environment
	@echo "Deploying to development..."
	cd infra/terraform && terraform init
	cd infra/terraform && terraform plan -var-file="dev.tfvars"
	cd infra/terraform && terraform apply -var-file="dev.tfvars"

deploy-prod: ## Deploy to production environment
	@echo "Deploying to production..."
	cd infra/terraform && terraform init
	cd infra/terraform && terraform plan -var-file="prod.tfvars"
	cd infra/terraform && terraform apply -var-file="prod.tfvars"

destroy: ## Destroy infrastructure
	@echo "Destroying infrastructure..."
	cd infra/terraform && terraform destroy

status: ## Show service status
	@echo "SynBio Cloud Status:"
	@echo "==================="
	docker compose ps

health: ## Check service health
	@echo "Checking service health..."
	@curl -s http://localhost:8080/health | jq .
	@curl -s http://localhost:3000 | head -n 5

install-deps: ## Install dependencies
	@echo "Installing dependencies..."
	cd apps/api && pip install -r requirements.txt
	cd apps/worker && pip install -r requirements.txt
	cd apps/web && npm install
	cd packages/schemas && npm install
	cd packages/providers && npm install

lint: ## Run linting
	@echo "Running linting..."
	cd apps/api && black . && isort .
	cd apps/web && npm run lint

format: ## Format code
	@echo "Formatting code..."
	cd apps/api && black . && isort .
	cd apps/web && npm run format

type-check: ## Run type checking
	@echo "Running type checking..."
	cd apps/api && mypy .
	cd apps/web && npm run type-check

docs: ## Generate documentation
	@echo "Generating documentation..."
	cd apps/api && python -c "import uvicorn; uvicorn.run('main:app', host='0.0.0.0', port=8080)" &
	@echo "API docs available at http://localhost:8080/docs"

backup-db: ## Backup database
	@echo "Backing up database..."
	docker compose exec postgres pg_dump -U synbio synbio > backup_$(shell date +%Y%m%d_%H%M%S).sql

restore-db: ## Restore database from backup
	@echo "Restoring database..."
	@read -p "Enter backup file name: " file; \
	docker compose exec -T postgres psql -U synbio synbio < $$file



