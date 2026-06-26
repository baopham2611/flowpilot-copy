.PHONY: help setup dev migrate docker-up docker-down docker-logs \
        local-setup local-k8s-start local-k8s-stop local-k8s-deploy local-k8s-clean \
        local-k8s-forward local-k8s-logs-backend local-k8s-logs-worker local-status local-resources

# Default target
help:
	@echo "FlowPilot - Available Commands"
	@echo "=============================="
	@echo ""
	@echo "Setup & Development:"
	@echo "  make setup                  - Initial setup (venv, npm install)"
	@echo "  make dev                    - Start development (Docker DB + local services)"
	@echo "  make migrate msg='...'      - Create and run database migration"
	@echo ""
	@echo "Docker Compose (Simple Mode):"
	@echo "  make docker-up              - Start all services with Docker Compose"
	@echo "  make docker-down            - Stop all Docker Compose services"
	@echo "  make docker-logs            - View all logs"
	@echo "  make docker-clean           - Remove all containers and volumes"
	@echo ""
	@echo "Local Kubernetes (Enterprise Mode):"
	@echo "  make local-setup            - Verify tools installed"
	@echo "  make local-k8s-start        - Start Minikube cluster"
	@echo "  make local-k8s-stop         - Stop Minikube (keeps data)"
	@echo "  make local-k8s-deploy       - Deploy all services to Minikube"
	@echo "  make local-k8s-clean        - Delete Minikube cluster"
	@echo "  make local-k8s-forward      - Port forward services"
	@echo "  make local-k8s-logs-backend - View backend logs"
	@echo "  make local-k8s-logs-worker  - View worker logs"
	@echo ""
	@echo "Monitoring:"
	@echo "  make local-status           - Show status of all local services"
	@echo "  make local-resources        - Show resource usage"
	@echo ""

# ============================================================================
# Setup & Development
# ============================================================================

setup:
	@echo "🔧 Setting up FlowPilot..."
	cd backend && python -m venv venv && . venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install
	@echo "✅ Setup complete!"

dev:
	@echo "🚀 Starting development environment..."
	docker-compose up postgres redis -d
	@echo "⏳ Waiting for database to be ready..."
	@sleep 5
	cd backend && . venv/bin/activate && uvicorn app.main:app --reload --port 8000 &
	cd backend && . venv/bin/activate && celery -A app.services.engine.celery_app worker --loglevel=info &
	cd frontend && npm run dev

migrate:
	@echo "🗄️  Running database migration..."
	cd backend && . venv/bin/activate && alembic revision --autogenerate -m "$(msg)"
	cd backend && . venv/bin/activate && alembic upgrade head
	@echo "✅ Migration complete!"

# ============================================================================
# Docker Compose (Simple Mode)
# ============================================================================

docker-up:
	@echo "🐋 Starting Docker Compose services..."
	docker-compose up --build -d
	@echo "✅ Services started!"
	@echo ""
	@echo "Access:"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend:  http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/api/docs"
	@echo ""
	@echo "View logs: make docker-logs"

docker-down:
	@echo "🛑 Stopping Docker Compose services..."
	docker-compose down
	@echo "✅ Services stopped!"

docker-logs:
	docker-compose logs -f

docker-clean:
	@echo "⚠️  Warning: This will delete all data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		echo "✅ All containers and volumes removed!"; \
	fi

# ============================================================================
# Local Kubernetes (Enterprise Mode)
# ============================================================================

local-setup:
	@echo "🔍 Checking required tools..."
	@command -v docker >/dev/null 2>&1 || { echo "❌ Docker not found. Install Docker Desktop"; exit 1; }
	@command -v minikube >/dev/null 2>&1 || { echo "❌ Minikube not found. Run: curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64 && sudo install minikube-linux-amd64 /usr/local/bin/minikube"; exit 1; }
	@command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not found. Install from: https://kubernetes.io/docs/tasks/tools/"; exit 1; }
	@command -v helm >/dev/null 2>&1 || { echo "❌ Helm not found. Run: curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash"; exit 1; }
	@echo "✅ All tools installed!"
	@echo ""
	@echo "Tool versions:"
	@docker --version
	@minikube version
	@kubectl version --client --short 2>/dev/null || kubectl version --client
	@helm version --short

local-k8s-start:
	@echo "🚀 Starting Minikube cluster..."
	@if minikube status | grep -q "Running"; then \
		echo "✅ Minikube already running!"; \
	else \
		minikube start --driver=docker --cpus=4 --memory=8192 --disk-size=20g; \
		minikube addons enable ingress; \
		minikube addons enable metrics-server; \
	fi
	@kubectl config use-context minikube
	@echo "✅ Minikube cluster ready!"
	@echo ""
	@echo "Dashboard: minikube dashboard"
	@echo "Status: minikube status"

local-k8s-stop:
	@echo "⏸️  Stopping Minikube cluster..."
	minikube stop
	@echo "✅ Minikube stopped (data preserved)"

local-k8s-clean:
	@echo "⚠️  Warning: This will delete the entire cluster and all data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		minikube delete; \
		echo "✅ Minikube cluster deleted!"; \
	fi

local-k8s-deploy:
	@echo "📦 Building Docker images..."
	docker build -t flowpilot-backend:local ./backend
	docker build -t flowpilot-frontend:local ./frontend
	@echo "📤 Loading images into Minikube..."
	minikube image load flowpilot-backend:local
	minikube image load flowpilot-frontend:local
	@echo "🚀 Deploying to Kubernetes..."
	kubectl apply -f devops/k8s/local/base/
	kubectl apply -f devops/k8s/local/apps/
	@echo "⏳ Waiting for pods to be ready..."
	@sleep 10
	kubectl wait --for=condition=ready pod -l app=postgres -n flowpilot-dev --timeout=120s || true
	kubectl wait --for=condition=ready pod -l app=redis -n flowpilot-dev --timeout=120s || true
	kubectl wait --for=condition=ready pod -l app=backend -n flowpilot-dev --timeout=120s || true
	kubectl wait --for=condition=ready pod -l app=frontend -n flowpilot-dev --timeout=120s || true
	@echo ""
	@echo "✅ Deployment complete!"
	@echo ""
	@echo "Services:"
	@minikube service list -n flowpilot-dev
	@echo ""
	@echo "Access services:"
	@echo "  Backend:  minikube service backend -n flowpilot-dev"
	@echo "  Frontend: minikube service frontend -n flowpilot-dev"
	@echo ""
	@echo "Or use port forwarding:"
	@echo "  make local-k8s-forward"

local-k8s-forward:
	@echo "🔌 Setting up port forwarding..."
	@pkill -f "kubectl port-forward" || true
	@sleep 2
	kubectl port-forward -n flowpilot-dev svc/backend 8000:8000 > /dev/null 2>&1 &
	kubectl port-forward -n flowpilot-dev svc/frontend 3000:3000 > /dev/null 2>&1 &
	kubectl port-forward -n flowpilot-dev svc/postgres 5432:5432 > /dev/null 2>&1 &
	kubectl port-forward -n flowpilot-dev svc/redis 6379:6379 > /dev/null 2>&1 &
	@sleep 3
	@echo "✅ Port forwarding active!"
	@echo ""
	@echo "Access:"
	@echo "  Backend:  http://localhost:8000"
	@echo "  Frontend: http://localhost:3000"
	@echo "  API Docs: http://localhost:8000/api/docs"
	@echo "  Postgres: localhost:5432"
	@echo "  Redis:    localhost:6379"
	@echo ""
	@echo "Stop with: pkill -f 'kubectl port-forward'"

local-k8s-logs-backend:
	kubectl logs -n flowpilot-dev -l app=backend -f

local-k8s-logs-worker:
	kubectl logs -n flowpilot-dev -l app=worker -f

# ============================================================================
# Monitoring & Status
# ============================================================================

local-status:
	@echo "================================"
	@echo "FlowPilot Local Status"
	@echo "================================"
	@echo ""
	@echo "=== Docker Compose Status ==="
	@docker-compose ps 2>/dev/null || echo "Not running"
	@echo ""
	@echo "=== Minikube Status ==="
	@minikube status 2>/dev/null || echo "Not running"
	@echo ""
	@if kubectl config current-context 2>/dev/null | grep -q minikube; then \
		echo "=== Kubernetes Pods (flowpilot-dev) ==="; \
		kubectl get pods -n flowpilot-dev 2>/dev/null || echo "No pods"; \
		echo ""; \
		echo "=== Kubernetes Services ==="; \
		kubectl get svc -n flowpilot-dev 2>/dev/null || echo "No services"; \
	fi

local-resources:
	@echo "================================"
	@echo "Resource Usage"
	@echo "================================"
	@echo ""
	@echo "=== Docker Container Resources ==="
	@docker stats --no-stream 2>/dev/null || echo "Docker not running"
	@echo ""
	@echo "=== Minikube Resources ==="
	@if minikube status | grep -q "Running"; then \
		echo "CPU/Memory:"; \
		minikube ssh "top -bn1 | head -5"; \
		echo ""; \
		echo "Disk:"; \
		minikube ssh "df -h | grep -E 'Filesystem|/dev/vda1'"; \
	else \
		echo "Minikube not running"; \
	fi
