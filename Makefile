.DEFAULT_GOAL := help

.PHONY: help env up down logs build restart ps \
        backend-install backend-run backend-lint backend-test \
        migrate makemigration seed \
        frontend-install frontend-run frontend-build frontend-typecheck

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'

env: ## Create .env from template if missing
	@test -f .env || cp .env.template .env && echo ".env ready"

up: env ## Start the whole stack (docker compose)
	docker compose up -d --build

down: ## Stop the stack
	docker compose down

logs: ## Tail logs
	docker compose logs -f --tail=100

build: ## Build images
	docker compose build

restart: down up ## Restart the stack

ps: ## List containers
	docker compose ps

# ---- Backend ----
backend-install: ## Install backend deps
	cd backend && pip install -r requirements.txt

backend-run: ## Run backend dev server
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

backend-lint: ## Lint & format backend
	cd backend && ruff check app && ruff format --check app

backend-test: ## Run backend tests
	cd backend && pytest -q

migrate: ## Apply DB migrations
	cd backend && alembic upgrade head

makemigration: ## Autogenerate a migration (use m="message")
	cd backend && alembic revision --autogenerate -m "$(m)"

seed: ## Seed demo data
	cd backend && python -m app.initial_data && python -m app.seed_demo

# ---- Frontend ----
frontend-install: ## Install frontend deps
	cd frontend && npm install

frontend-run: ## Run frontend dev server
	cd frontend && npm run dev

frontend-build: ## Build frontend for production
	cd frontend && npm run build

frontend-typecheck: ## Type-check frontend
	cd frontend && npm run typecheck
