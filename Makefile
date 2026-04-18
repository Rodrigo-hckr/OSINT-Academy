.PHONY: dev build test lint seed clean

# ── Desarrollo ─────────────────────────────────────────────────────
dev:
	docker compose up --build

dev-backend:
	cd backend && uvicorn main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

# ── Base de datos ──────────────────────────────────────────────────
migrate:
	docker compose exec backend alembic upgrade head

migration:
	docker compose exec backend alembic revision --autogenerate -m "$(name)"

seed:
	docker compose exec backend python -c "import asyncio; from services.seed import seed_db; asyncio.run(seed_db())"

# ── Build ──────────────────────────────────────────────────────────
build:
	docker compose build

build-prod:
	docker compose -f docker-compose.yml build

# ── Tests ──────────────────────────────────────────────────────────
test:
	docker compose exec backend pytest tests/ -v

test-local:
	cd backend && pytest tests/ -v

# ── Lint ───────────────────────────────────────────────────────────
lint:
	cd backend  && ruff check . && mypy . --ignore-missing-imports
	cd frontend && npm run lint && npm run type-check

# ── Limpieza ───────────────────────────────────────────────────────
clean:
	docker compose down -v
	find . -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	rm -rf frontend/dist frontend/node_modules
