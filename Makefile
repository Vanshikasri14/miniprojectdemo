.PHONY: help install start stop restart logs clean test lint format build deploy

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo '$(BLUE)AutoML Platform - Available Commands$(NC)'
	@echo ''
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Installation
install: ## Install all dependencies
	@echo '$(BLUE)Installing dependencies...$(NC)'
	@cd backend && pip install -r requirements.txt
	@cd frontend && npm install
	@echo '$(GREEN)✓ Dependencies installed$(NC)'

install-dev: ## Install development dependencies
	@echo '$(BLUE)Installing development dependencies...$(NC)'
	@cd backend && pip install -r requirements.txt && pip install -e .
	@cd frontend && npm install
	@echo '$(GREEN)✓ Development dependencies installed$(NC)'

# Docker Commands
start: ## Start all services with Docker Compose
	@echo '$(BLUE)Starting AutoML Platform...$(NC)'
	@docker-compose up -d
	@echo '$(GREEN)✓ Platform started$(NC)'
	@echo '$(YELLOW)Frontend: http://localhost:3000$(NC)'
	@echo '$(YELLOW)Backend: http://localhost:8000$(NC)'
	@echo '$(YELLOW)API Docs: http://localhost:8000/docs$(NC)'

stop: ## Stop all services
	@echo '$(BLUE)Stopping AutoML Platform...$(NC)'
	@docker-compose down
	@echo '$(GREEN)✓ Platform stopped$(NC)'

restart: ## Restart all services
	@echo '$(BLUE)Restarting AutoML Platform...$(NC)'
	@docker-compose restart
	@echo '$(GREEN)✓ Platform restarted$(NC)'

logs: ## View logs from all services
	@docker-compose logs -f

logs-backend: ## View backend logs
	@docker-compose logs -f backend

logs-frontend: ## View frontend logs
	@docker-compose logs -f frontend

ps: ## Show running services
	@docker-compose ps

# Development
dev-backend: ## Run backend in development mode
	@echo '$(BLUE)Starting backend in development mode...$(NC)'
	@cd backend && uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Run frontend in development mode
	@echo '$(BLUE)Starting frontend in development mode...$(NC)'
	@cd frontend && npm run dev

# Database
db-migrate: ## Run database migrations
	@echo '$(BLUE)Running database migrations...$(NC)'
	@cd backend && alembic upgrade head
	@echo '$(GREEN)✓ Migrations complete$(NC)'

db-rollback: ## Rollback last migration
	@echo '$(BLUE)Rolling back last migration...$(NC)'
	@cd backend && alembic downgrade -1
	@echo '$(GREEN)✓ Rollback complete$(NC)'

db-reset: ## Reset database (WARNING: deletes all data)
	@echo '$(RED)WARNING: This will delete all data!$(NC)'
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		docker-compose up -d postgres; \
		sleep 5; \
		cd backend && alembic upgrade head; \
		echo '$(GREEN)✓ Database reset complete$(NC)'; \
	fi

# Testing
test: ## Run all tests
	@echo '$(BLUE)Running tests...$(NC)'
	@cd backend && pytest tests/ -v
	@cd frontend && npm test
	@echo '$(GREEN)✓ Tests complete$(NC)'

test-backend: ## Run backend tests
	@echo '$(BLUE)Running backend tests...$(NC)'
	@cd backend && pytest tests/ -v --cov=src --cov-report=html
	@echo '$(GREEN)✓ Backend tests complete$(NC)'

test-frontend: ## Run frontend tests
	@echo '$(BLUE)Running frontend tests...$(NC)'
	@cd frontend && npm test
	@echo '$(GREEN)✓ Frontend tests complete$(NC)'

test-coverage: ## Run tests with coverage
	@echo '$(BLUE)Running tests with coverage...$(NC)'
	@cd backend && pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo '$(GREEN)✓ Coverage report generated$(NC)'
	@echo '$(YELLOW)Open backend/htmlcov/index.html to view$(NC)'

# Code Quality
lint: ## Run linters
	@echo '$(BLUE)Running linters...$(NC)'
	@cd backend && black --check . && ruff check . && mypy src/
	@cd frontend && npm run lint
	@echo '$(GREEN)✓ Linting complete$(NC)'

format: ## Format code
	@echo '$(BLUE)Formatting code...$(NC)'
	@cd backend && black . && ruff check --fix .
	@cd frontend && npm run lint -- --fix
	@echo '$(GREEN)✓ Code formatted$(NC)'

type-check: ## Run type checking
	@echo '$(BLUE)Running type checks...$(NC)'
	@cd backend && mypy src/
	@cd frontend && npx tsc --noEmit
	@echo '$(GREEN)✓ Type checking complete$(NC)'

# Build
build: ## Build Docker images
	@echo '$(BLUE)Building Docker images...$(NC)'
	@docker-compose build
	@echo '$(GREEN)✓ Images built$(NC)'

build-backend: ## Build backend Docker image
	@echo '$(BLUE)Building backend image...$(NC)'
	@docker-compose build backend
	@echo '$(GREEN)✓ Backend image built$(NC)'

build-frontend: ## Build frontend Docker image
	@echo '$(BLUE)Building frontend image...$(NC)'
	@docker-compose build frontend
	@echo '$(GREEN)✓ Frontend image built$(NC)'

# Ollama
ollama-pull: ## Pull Ollama model
	@echo '$(BLUE)Pulling Ollama model...$(NC)'
	@docker-compose exec ollama ollama pull llama2
	@echo '$(GREEN)✓ Model pulled$(NC)'

ollama-list: ## List Ollama models
	@docker-compose exec ollama ollama list

# MinIO
minio-setup: ## Setup MinIO bucket
	@echo '$(BLUE)Setting up MinIO bucket...$(NC)'
	@docker-compose exec minio mc alias set local http://localhost:9000 minioadmin minioadmin
	@docker-compose exec minio mc mb local/automl-artifacts --ignore-existing
	@echo '$(GREEN)✓ MinIO bucket created$(NC)'

# Cleanup
clean: ## Clean up generated files
	@echo '$(BLUE)Cleaning up...$(NC)'
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name ".coverage" -delete 2>/dev/null || true
	@cd frontend && rm -rf dist node_modules/.vite 2>/dev/null || true
	@echo '$(GREEN)✓ Cleanup complete$(NC)'

clean-all: clean ## Clean everything including Docker volumes
	@echo '$(RED)Cleaning everything including data...$(NC)'
	@docker-compose down -v
	@docker system prune -f
	@echo '$(GREEN)✓ Deep cleanup complete$(NC)'

# Deployment
deploy-staging: ## Deploy to staging
	@echo '$(BLUE)Deploying to staging...$(NC)'
	@git push origin main
	@echo '$(GREEN)✓ Pushed to staging$(NC)'

deploy-prod: ## Deploy to production
	@echo '$(BLUE)Deploying to production...$(NC)'
	@echo '$(YELLOW)This requires manual approval in GitHub Actions$(NC)'
	@git push origin main
	@echo '$(GREEN)✓ Deployment initiated$(NC)'

# Monitoring
metrics: ## Open Prometheus metrics
	@echo '$(BLUE)Opening Prometheus...$(NC)'
	@open http://localhost:9090 || xdg-open http://localhost:9090 || start http://localhost:9090

grafana: ## Open Grafana dashboards
	@echo '$(BLUE)Opening Grafana...$(NC)'
	@open http://localhost:3001 || xdg-open http://localhost:3001 || start http://localhost:3001

minio-console: ## Open MinIO console
	@echo '$(BLUE)Opening MinIO console...$(NC)'
	@open http://localhost:9001 || xdg-open http://localhost:9001 || start http://localhost:9001

# Documentation
docs: ## Generate documentation
	@echo '$(BLUE)Generating documentation...$(NC)'
	@echo '$(YELLOW)Documentation available in:$(NC)'
	@echo '  - README.md'
	@echo '  - QUICK_START.md'
	@echo '  - RUN_GUIDE.md'
	@echo '  - COMPLETE_SYSTEM_OVERVIEW.md'

# Health Check
health: ## Check health of all services
	@echo '$(BLUE)Checking service health...$(NC)'
	@echo -n 'Backend: '
	@curl -s http://localhost:8000/health > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'
	@echo -n 'Frontend: '
	@curl -s http://localhost:3000 > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'
	@echo -n 'PostgreSQL: '
	@docker-compose exec -T postgres pg_isready -U automl > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'
	@echo -n 'Redis: '
	@docker-compose exec -T redis redis-cli ping > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'
	@echo -n 'MinIO: '
	@curl -s http://localhost:9000/minio/health/live > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'
	@echo -n 'Ollama: '
	@curl -s http://localhost:11434/api/tags > /dev/null && echo '$(GREEN)✓$(NC)' || echo '$(RED)✗$(NC)'

# Quick Setup
setup: ## Complete setup (install + start + migrate + ollama)
	@echo '$(BLUE)Running complete setup...$(NC)'
	@make install
	@make start
	@sleep 10
	@make db-migrate
	@make ollama-pull
	@make minio-setup
	@echo '$(GREEN)✓ Setup complete!$(NC)'
	@echo ''
	@echo '$(YELLOW)Platform is ready at:$(NC)'
	@echo '  Frontend: http://localhost:3000'
	@echo '  Backend: http://localhost:8000'
	@echo '  API Docs: http://localhost:8000/docs'

# Default target
.DEFAULT_GOAL := help
