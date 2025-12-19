# TensionField - Complete Development and Deployment Makefile
# ============================================================================
#
# This Makefile provides comprehensive commands for:
# - Development workflow management
# - Testing and quality assurance
# - Deployment and infrastructure
# - Maintenance and monitoring
#
# Usage: make <target>
#
# ============================================================================

# Configuration
.PHONY: help install dev test lint format clean build deploy docs monitor logs backup restore health-check update-dependencies security-scan performance-test load-test

# Default target
.DEFAULT_GOAL := help

# Colors for output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# ============================================================================
# HELP
# ============================================================================

help: ## Show this help message
	@echo "$(BLUE)🎭 TensionField - Complete Development Makefile$(NC)"
	@echo "======================================================"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "Examples:"
	@echo "  make install        # Install all dependencies"
	@echo "  make dev            # Start development environment"
	@echo "  make test           # Run full test suite"
	@echo "  make deploy         # Deploy to production"
	@echo ""

# ============================================================================
# INSTALLATION & SETUP
# ============================================================================

install: ## Install all dependencies for backend, frontend, and TFL
	@echo "$(BLUE)📦 Installing dependencies...$(NC)"
	@echo "$(YELLOW)Installing backend dependencies...$(NC)"
	cd backend && pip install -r requirements.txt
	@echo "$(YELLOW)Installing frontend dependencies...$(NC)"
	cd frontend && npm install
	@echo "$(YELLOW)Installing TFL dependencies...$(NC)"
	cd dsl/tfl && npm install
	@echo "$(GREEN)✅ All dependencies installed!$(NC)"

install-dev: ## Install development dependencies
	@echo "$(BLUE)🔧 Installing development dependencies...$(NC)"
	cd backend && pip install -r requirements-dev.txt
	cd frontend && npm install --include=dev
	cd dsl/tfl && npm install --include=dev
	@echo "$(GREEN)✅ Development dependencies installed!$(NC)"

setup: ## Complete project setup (install + database + build)
	@echo "$(BLUE)🚀 Setting up TensionField...$(NC)"
	make install
	make db-setup
	make build
	@echo "$(GREEN)✅ Setup complete!$(NC)"

# ============================================================================
# DEVELOPMENT
# ============================================================================

dev: ## Start development environment (all services)
	@echo "$(BLUE)🏃 Starting development environment...$(NC)"
	docker-compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up -d
	@echo "$(GREEN)✅ Development environment started!$(NC)"
	@echo "  📊 Frontend: http://localhost:3000"
	@echo "  🚀 Backend API: http://localhost:8000"
	@echo "  📚 API Docs: http://localhost:8000/docs"
	@echo "  🎯 TFL Service: http://localhost:4000"
	@echo "  📈 Grafana: http://localhost:3001"

dev-backend: ## Start only backend development server
	@echo "$(BLUE)🚀 Starting backend development server...$(NC)"
	cd backend && uvicorn app:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Start only frontend development server
	@echo "$(BLUE)⚛️  Starting frontend development server...$(NC)"
	cd frontend && npm start

dev-tfl: ## Start TFL development environment
	@echo "$(BLUE)🎯 Starting TFL development environment...$(NC)"
	cd dsl/tfl && npm run dev

stop: ## Stop all development services
	@echo "$(BLUE)🛑 Stopping development environment...$(NC)"
	docker-compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml down
	@echo "$(GREEN)✅ Development environment stopped!$(NC)"

# ============================================================================
# DATABASE
# ============================================================================

db-setup: ## Initialize and setup database
	@echo "$(BLUE)🗄️  Setting up database...$(NC)"
	docker-compose -f infra/docker-compose.yml up -d db
	@echo "Waiting for database to be ready..."
	@sleep 10
	cd backend && python -c "from db import engine; from models import Base; Base.metadata.create_all(bind=engine)"
	@echo "$(GREEN)✅ Database setup complete!$(NC)"

db-migrate: ## Run database migrations
	@echo "$(BLUE)🔄 Running database migrations...$(NC)"
	cd backend && alembic upgrade head
	@echo "$(GREEN)✅ Migrations completed!$(NC)"

db-reset: ## Reset database (WARNING: Destroys all data)
	@echo "$(RED)⚠️  WARNING: This will destroy all data!$(NC)"
	@echo "Continue? [y/N] " && read ans && [ $${ans:-N} = y ]
	@echo "$(BLUE)🔄 Resetting database...$(NC)"
	docker-compose -f infra/docker-compose.yml down -v
	make db-setup
	@echo "$(GREEN)✅ Database reset complete!$(NC)"

db-backup: ## Backup database
	@echo "$(BLUE)💾 Backing up database...$(NC)"
	@mkdir -p backups
	docker exec tensionfield-db pg_dump -U tensionfield_user tensionfield > backups/tensionfield_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✅ Database backup created!$(NC)"

db-restore: ## Restore database from backup
	@echo "$(BLUE)📤 Restoring database...$(NC)"
	@echo "Available backups:"
	@ls -la backups/*.sql 2>/dev/null || echo "No backups found"
	@echo "Enter backup filename: " && read backup && docker exec -i tensionfield-db psql -U tensionfield_user tensionfield < backups/$$backup
	@echo "$(GREEN)✅ Database restored!$(NC)"

# ============================================================================
# TESTING
# ============================================================================

test: ## Run complete test suite
	@echo "$(BLUE)🧪 Running complete test suite...$(NC)"
	make test-backend
	make test-frontend
	make test-tfl
	make test-integration
	@echo "$(GREEN)✅ All tests completed!$(NC)"

test-backend: ## Run backend tests
	@echo "$(BLUE)🐍 Running backend tests...$(NC)"
	cd backend && python -m pytest tests/ -v --cov=backend --cov-report=html --cov-report=term
	@echo "$(GREEN)✅ Backend tests completed!$(NC)"

test-frontend: ## Run frontend tests
	@echo "$(BLUE)⚛️  Running frontend tests...$(NC)"
	cd frontend && npm test -- --coverage --watchAll=false
	@echo "$(GREEN)✅ Frontend tests completed!$(NC)"

test-tfl: ## Run TFL tests
	@echo "$(BLUE)🎯 Running TFL tests...$(NC)"
	cd dsl/tfl && npm test -- --coverage --watchAll=false
	@echo "$(GREEN)✅ TFL tests completed!$(NC)"

test-integration: ## Run integration tests
	@echo "$(BLUE)🔗 Running integration tests...$(NC)"
	docker-compose -f infra/docker-compose.test.yml up --abort-on-container-exit
	@echo "$(GREEN)✅ Integration tests completed!$(NC)"

test-performance: ## Run performance tests
	@echo "$(BLUE)⚡ Running performance tests...$(NC)"
	cd backend && python -m pytest tests/test_full_simulation.py::TestFullSimulationSystem::test_performance_and_scalability -v --benchmark-only
	@echo "$(GREEN)✅ Performance tests completed!$(NC)"

test-load: ## Run load tests
	@echo "$(BLUE)🔥 Running load tests...$(NC)"
	docker run --rm -v $(PWD):/app --network tensionfield-network artillery run infra/load-test.yml
	@echo "$(GREEN)✅ Load tests completed!$(NC)"

test-coverage: ## Generate test coverage report
	@echo "$(BLUE)📊 Generating test coverage report...$(NC)"
	cd backend && python -m pytest tests/ --cov=backend --cov-report=html
	cd frontend && npm run test:coverage
	cd dsl/tfl && npm run test:coverage
	@echo "$(GREEN)✅ Coverage reports generated!$(NC)"

# ============================================================================
# QUALITY ASSURANCE
# ============================================================================

lint: ## Run all linting checks
	@echo "$(BLUE)🔍 Running linting checks...$(NC)"
	make lint-backend
	make lint-frontend
	make lint-tfl
	@echo "$(GREEN)✅ Linting completed!$(NC)"

lint-backend: ## Lint backend code
	@echo "$(BLUE)🐍 Linting backend...$(NC)"
	cd backend && flake8 . --max-line-length=100 --extend-ignore=E203,W503
	cd backend && black --check --diff .
	cd backend && isort --check-only --diff .
	@echo "$(GREEN)✅ Backend linting completed!$(NC)"

lint-frontend: ## Lint frontend code
	@echo "$(BLUE)⚛️  Linting frontend...$(NC)"
	cd frontend && npm run lint
	@echo "$(GREEN)✅ Frontend linting completed!$(NC)"

lint-tfl: ## Lint TFL code
	@echo "$(BLUE)🎯 Linting TFL...$(NC)"
	cd dsl/tfl && npm run lint
	@echo "$(GREEN)✅ TFL linting completed!$(NC)"

format: ## Format all code
	@echo "$(BLUE)🎨 Formatting code...$(NC)"
	make format-backend
	make format-frontend
	make format-tfl
	@echo "$(GREEN)✅ Code formatting completed!$(NC)"

format-backend: ## Format backend code
	@echo "$(BLUE)🐍 Formatting backend...$(NC)"
	cd backend && black .
	cd backend && isort .
	@echo "$(GREEN)✅ Backend formatting completed!$(NC)"

format-frontend: ## Format frontend code
	@echo "$(BLUE)⚛️  Formatting frontend...$(NC)"
	cd frontend && npm run format
	@echo "$(GREEN)✅ Frontend formatting completed!$(NC)"

format-tfl: ## Format TFL code
	@echo "$(BLUE)🎯 Formatting TFL...$(NC)"
	cd dsl/tfl && npm run format
	@echo "$(GREEN)✅ TFL formatting completed!$(NC)"

type-check: ## Run type checking
	@echo "$(BLUE)🔍 Running type checks...$(NC)"
	cd backend && mypy . --ignore-missing-imports
	cd frontend && npm run type-check
	cd dsl/tfl && npm run type-check
	@echo "$(GREEN)✅ Type checking completed!$(NC)"

security-scan: ## Run security scans
	@echo "$(BLUE)🔒 Running security scans...$(NC)"
	cd backend && safety check
	cd backend && bandit -r .
	cd frontend && npm audit
	@echo "$(GREEN)✅ Security scans completed!$(NC)"

# ============================================================================
# BUILDING & DEPLOYMENT
# ============================================================================

build: ## Build all components
	@echo "$(BLUE)🔨 Building all components...$(NC)"
	make build-backend
	make build-frontend
	make build-tfl
	make build-docker
	@echo "$(GREEN)✅ All builds completed!$(NC)"

build-backend: ## Build backend
	@echo "$(BLUE)🐍 Building backend...$(NC)"
	cd backend && python -m pip install --upgrade build
	cd backend && python -m build
	@echo "$(GREEN)✅ Backend build completed!$(NC)"

build-frontend: ## Build frontend
	@echo "$(BLUE)⚛️  Building frontend...$(NC)"
	cd frontend && npm run build
	@echo "$(GREEN)✅ Frontend build completed!$(NC)"

build-tfl: ## Build TFL
	@echo "$(BLUE)🎯 Building TFL...$(NC)"
	cd dsl/tfl && npm run build
	@echo "$(GREEN)✅ TFL build completed!$(NC)"

build-docker: ## Build Docker images
	@echo "$(BLUE)🐳 Building Docker images...$(NC)"
	docker-compose -f infra/docker-compose.yml build --parallel
	@echo "$(GREEN)✅ Docker builds completed!$(NC)"

deploy: ## Deploy to production
	@echo "$(BLUE)🚀 Deploying to production...$(NC)"
	@echo "$(YELLOW)Pre-deployment checks...$(NC)"
	make health-check
	make test
	@echo "$(YELLOW)Deploying...$(NC)"
	docker-compose -f infra/docker-compose.yml -f infra/docker-compose.prod.yml up -d --scale worker=3
	@echo "$(YELLOW)Running post-deployment checks...$(NC)"
	sleep 30
	make health-check
	@echo "$(GREEN)✅ Deployment completed!$(NC)"

deploy-dev: ## Deploy to development
	@echo "$(BLUE)🚀 Deploying to development...$(NC)"
	docker-compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up -d
	@echo "$(GREEN)✅ Development deployment completed!$(NC)"

rollback: ## Rollback deployment
	@echo "$(BLUE)↩️  Rolling back deployment...$(NC)"
	docker-compose -f infra/docker-compose.yml down
	docker-compose -f infra/docker-compose.yml up -d --scale worker=2
	@echo "$(GREEN)✅ Rollback completed!$(NC)"

# ============================================================================
# MONITORING & MAINTENANCE
# ============================================================================

monitor: ## Start monitoring stack
	@echo "$(BLUE)📊 Starting monitoring stack...$(NC)"
	docker-compose -f infra/docker-compose.monitoring.yml up -d
	@echo "$(GREEN)✅ Monitoring started!$(NC)"
	@echo "  📈 Prometheus: http://localhost:9090"
	@echo "  📊 Grafana: http://localhost:3001"
	@echo "  📋 Loki: http://localhost:3100"

logs: ## Show logs from all services
	@echo "$(BLUE)📋 Showing all service logs...$(NC)"
	docker-compose -f infra/docker-compose.yml logs -f --tail=100

logs-backend: ## Show backend logs
	@echo "$(BLUE)📋 Showing backend logs...$(NC)"
	docker-compose -f infra/docker-compose.yml logs -f backend

logs-frontend: ## Show frontend logs
	@echo "$(BLUE)📋 Showing frontend logs...$(NC)"
	docker-compose -f infra/docker-compose.yml logs -f frontend

health-check: ## Run health checks
	@echo "$(BLUE)🏥 Running health checks...$(NC)"
	@echo "Checking database..."
	@docker-compose -f infra/docker-compose.yml exec -T db pg_isready -U tensionfield_user -d tensionfield > /dev/null && echo "✅ Database healthy" || echo "❌ Database unhealthy"
	@echo "Checking backend..."
	@curl -f http://localhost:8000/health > /dev/null 2>&1 && echo "✅ Backend healthy" || echo "❌ Backend unhealthy"
	@echo "Checking frontend..."
	@curl -f http://localhost:3000 > /dev/null 2>&1 && echo "✅ Frontend healthy" || echo "❌ Frontend unhealthy"
	@echo "Checking TFL service..."
	@curl -f http://localhost:4000/health > /dev/null 2>&1 && echo "✅ TFL service healthy" || echo "❌ TFL service unhealthy"

status: ## Show system status
	@echo "$(BLUE)📊 System Status$(NC)"
	@echo "=================="
	@echo "Docker containers:"
	@docker-compose -f infra/docker-compose.yml ps
	@echo ""
	@echo "Resource usage:"
	@docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

update-dependencies: ## Update all dependencies
	@echo "$(BLUE)⬆️  Updating dependencies...$(NC)"
	cd backend && pip install --upgrade -r requirements.txt
	cd frontend && npm update
	cd dsl/tfl && npm update
	@echo "$(GREEN)✅ Dependencies updated!$(NC)"

clean: ## Clean up build artifacts and temporary files
	@echo "$(BLUE)🧹 Cleaning up...$(NC)"
	# Backend cleanup
	find backend -type d -name __pycache__ -exec rm -rf {} +
	find backend -type f -name "*.pyc" -delete
	find backend -type f -name "*.pyo" -delete
	find backend -type d -name "*.egg" -exec rm -rf {} +
	find backend -type d -name .pytest_cache -exec rm -rf {} +
	find backend -type d -name .coverage -exec rm -rf {} +
	rm -rf backend/dist backend/build backend/*.egg-info

	# Frontend cleanup
	rm -rf frontend/build frontend/node_modules/.cache
	rm -rf frontend/coverage

	# TFL cleanup
	rm -rf dsl/tfl/dist dsl/tfl/node_modules/.cache
	rm -rf dsl/tfl/coverage

	# Docker cleanup
	docker system prune -f

	@echo "$(GREEN)✅ Cleanup completed!$(NC)"

clean-all: ## Deep clean (including volumes and images)
	@echo "$(RED)⚠️  WARNING: This will remove ALL Docker containers, volumes, and images!$(NC)"
	@echo "Continue? [y/N] " && read ans && [ $${ans:-N} = y ]
	@echo "$(BLUE)🧹 Deep cleaning...$(NC)"
	docker-compose -f infra/docker-compose.yml down -v --rmi all
	docker system prune -a -f --volumes
	make clean
	@echo "$(GREEN)✅ Deep cleanup completed!$(NC)"

# ============================================================================
# DEVELOPMENT WORKFLOW
# ============================================================================

new-scenario: ## Create a new TFL scenario template
	@echo "$(BLUE)📝 Creating new scenario template...$(NC)"
	@read -p "Scenario name: " name && \
	read -p "Description: " desc && \
	mkdir -p scenarios/$$name && \
	cp infra/templates/scenario_template.tfl scenarios/$$name/main.tfl && \
	sed -i "s/SCENARIO_NAME/$$name/g" scenarios/$$name/main.tfl && \
	sed -i "s/SCENARIO_DESC/$$desc/g" scenarios/$$name/main.tfl && \
	echo "✅ Scenario template created in scenarios/$$name/"

run-scenario: ## Run a TFL scenario
	@echo "$(BLUE)🎯 Running TFL scenario...$(NC)"
	@echo "Available scenarios:"
	@ls scenarios/ 2>/dev/null || echo "No scenarios found"
	@read -p "Scenario name: " name && \
	if [ -d "scenarios/$$name" ]; then \
		cd dsl/tfl && npm run build && \
		node dist/cli.js compile ../../scenarios/$$name/main.tfl -o ../../scenarios/$$name/compiled.json && \
		echo "✅ Scenario compiled successfully!"; \
	else \
		echo "❌ Scenario not found"; \
	fi

docs: ## Generate documentation
	@echo "$(BLUE)📚 Generating documentation...$(NC)"
	cd backend && pdoc --html --output-dir ../docs/api backend
	cd frontend && npm run build-docs
	cd dsl/tfl && npm run docs
	@echo "$(GREEN)✅ Documentation generated!$(NC)"

# ============================================================================
# UTILITY TARGETS
# ============================================================================

shell-backend: ## Open shell in backend container
	@echo "$(BLUE)🐚 Opening backend shell...$(NC)"
	docker-compose -f infra/docker-compose.yml exec backend /bin/bash

shell-db: ## Open shell in database container
	@echo "$(BLUE)🐚 Opening database shell...$(NC)"
	docker-compose -f infra/docker-compose.yml exec db psql -U tensionfield_user tensionfield

backup-all: ## Backup everything (database + files)
	@echo "$(BLUE)💾 Creating full backup...$(NC)"
	make db-backup
	@mkdir -p backups/files
	@tar -czf backups/files/tensionfield_files_$(shell date +%Y%m%d_%H%M%S).tar.gz --exclude='node_modules' --exclude='__pycache__' --exclude='.git' .
	@echo "$(GREEN)✅ Full backup created!$(NC)"

version: ## Show version information
	@echo "$(BLUE)🎭 TensionField Version Information$(NC)"
	@echo "======================================"
	@echo "Backend: $(shell cd backend && python -c "import pkg_resources; print(pkg_resources.get_distribution('tensionfield').version)" 2>/dev/null || echo "Not installed")"
	@echo "Frontend: $(shell cd frontend && node -p "require('./package.json').version" 2>/dev/null || echo "Not built")"
	@echo "TFL: $(shell cd dsl/tfl && node -p "require('./package.json').version" 2>/dev/null || echo "Not built")"
	@echo "Docker images:"
	@docker images | grep tensionfield || echo "No images built"

# ============================================================================
# SPECIAL TARGETS
# ============================================================================

.PHONY: demo
demo: ## Run demo scenario
	@echo "$(BLUE)🎪 Running TensionField demo...$(NC)"
	make dev
	@echo "Waiting for services to start..."
	@sleep 30
	@echo "Loading demo scenario..."
	@curl -X POST http://localhost:8000/tfl/compile \
		-H "Content-Type: application/json" \
		-d @infra/demo_scenario.tfl \
		-o demo_compiled.json
	@echo "Starting simulation..."
	@curl -X POST http://localhost:8000/scenarios \
		-H "Content-Type: application/json" \
		-d @demo_compiled.json \
		| jq -r '.scenario_id' > demo_scenario_id.txt
	@echo "Demo running! Open http://localhost:3000 to see the visualization"
	@echo "Demo scenario ID: $(shell cat demo_scenario_id.txt)"

.PHONY: benchmark
benchmark: ## Run comprehensive benchmarks
	@echo "$(BLUE)🏁 Running comprehensive benchmarks...$(NC)"
	make test-performance
	make test-load
	@echo "Generating benchmark report..."
	@python infra/benchmark_report.py
	@echo "$(GREEN)✅ Benchmarks completed!$(NC)"

# ============================================================================
# HELPERS
# ============================================================================

# Check if required tools are installed
check-tools:
	@echo "$(BLUE)🔧 Checking required tools...$(NC)"
	@command -v docker >/dev/null 2>&1 || { echo "❌ Docker is required but not installed."; exit 1; }
	@command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose is required but not installed."; exit 1; }
	@command -v node >/dev/null 2>&1 || { echo "❌ Node.js is required but not installed."; exit 1; }
	@command -v python >/dev/null 2>&1 || { echo "❌ Python is required but not installed."; exit 1; }
	@echo "$(GREEN)✅ All required tools are installed!$(NC)"

# ============================================================================
# INFORMATION
# ============================================================================

info: ## Show project information
	@echo "$(BLUE)🎭 TensionField - Role, Obligation & Expectation Conflict Engine$(NC)"
	@echo "=================================================================="
	@echo ""
	@echo "Project Structure:"
	@echo "├── backend/          # FastAPI backend with all engines"
	@echo "├── frontend/         # React frontend with visualizations"
	@echo "├── dsl/tfl/          # TFL DSL compiler and tools"
	@echo "├── infra/            # Infrastructure and deployment"
	@echo "└── docs/             # Documentation"
	@echo ""
	@echo "Key Features:"
	@echo "• Complete simulation engine with 20+ specialized engines"
	@echo "• TFL DSL for scenario definition"
	@echo "• Real-time visualization and analytics"
	@echo "• Comprehensive testing and monitoring"
	@echo "• Production-ready deployment with Docker"
	@echo ""
	@echo "Services:"
	@echo "• Backend API: http://localhost:8000"
	@echo "• Frontend UI: http://localhost:3000"
	@echo "• API Docs: http://localhost:8000/docs"
	@echo "• TFL Service: http://localhost:4000"
	@echo "• Grafana: http://localhost:3001"
	@echo "• Prometheus: http://localhost:9090"
