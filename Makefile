# Punto de entrada común del monorepo. `make help` lista los comandos.
.PHONY: help install dev down logs test lint format migrate notebooks gen-client

help:
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

install: ## Instala dependencias de Python (uv) y TypeScript (pnpm)
	uv sync --all-packages
	pnpm install

dev: ## Levanta PostgreSQL, Redis, API y worker
	docker compose up -d --build

down: ## Detiene el entorno local
	docker compose down

logs: ## Muestra los logs de la API y el worker
	docker compose logs -f api worker

test: ## Corre todas las pruebas
	uv run pytest
	pnpm -r test

lint: ## Revisa estilo y tipos
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy apps packages
	pnpm -r lint

format: ## Formatea el código
	uv run ruff check --fix .
	uv run ruff format .

migrate: ## Aplica las migraciones de base de datos
	uv run --package omnistay-db alembic -c packages/db/alembic.ini upgrade head

notebooks: ## Abre JupyterLab con la librería de ML disponible
	uv run --group notebooks jupyter lab ml/notebooks

gen-client: ## Regenera el cliente TypeScript desde el OpenAPI de la API
	pnpm gen:api-client
