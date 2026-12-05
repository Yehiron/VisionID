# Atajos de desarrollo de SARA. Requiere: docker, uv, node 22.
COMPOSE = docker compose -f infra/compose/docker-compose.yml --env-file .env
-include .env
export

TEST_DB = postgresql+psycopg://sara:$(POSTGRES_PASSWORD)@localhost:$(SARA_PG_PORT)/sara_test
TEST_REDIS = redis://localhost:$(SARA_REDIS_PORT)/15

.PHONY: up down infra seed test test-api test-web check logs

up:            ## Levanta todo el entorno (api, worker, web, postgres, redis, minio, mailpit)
	$(COMPOSE) up -d --build

down:          ## Detiene el entorno
	$(COMPOSE) down

infra:         ## Solo PostgreSQL y Redis (para pruebas locales)
	$(COMPOSE) up -d postgres redis
	$(COMPOSE) exec -T postgres psql -U sara -d sara -tc "SELECT 1 FROM pg_database WHERE datname='sara_test'" | grep -q 1 || \
	  $(COMPOSE) exec -T postgres psql -U sara -d sara -c "CREATE DATABASE sara_test"

seed:          ## Carga datos ficticios de demostración
	$(COMPOSE) exec api python -m sara.seeds

test: test-api test-web

test-api: infra
	cd apps/api && SARA_TEST_DATABASE_URL=$(TEST_DB) SARA_TEST_REDIS_URL=$(TEST_REDIS) SARA_REQUIRE_INTEGRATION=1 uv run pytest --cov

test-web:
	cd apps/web && npm test

check:         ## Lint, tipos y fronteras (igual que CI)
	cd apps/api && uv run ruff format --check . && uv run ruff check . && uv run mypy && PYTHONPATH=src uv run lint-imports
	cd apps/web && npm run lint && npm run typecheck

logs:
	$(COMPOSE) logs -f api worker
