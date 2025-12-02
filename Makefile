.PHONY: \
install-base \
install-full \
typecheck-basedpyright \
format-code \
run \
makemigrations \
migrate \
docker-run \
docker-run-build \
docker-reload \
docker-reload-build \
docker-down \
docker-logs \
docker-postgres-logs

install-base:
	uv sync --no-dev

install-full:
	uv sync --all-groups

typecheck-basedpyright:
	uv run --no-sync basedpyright

format-code:
	uv run --no-sync autoflake .
	uv run --no-sync ruff check --fix --show-fixes
	-uv run --no-sync ruff format --diff
	uv run --no-sync ruff format

run:
	uv run --no-sync src/main.py

makemigrations:
	uv run alembic -c src/alembic.ini revision --autogenerate -m "${msg}"

migrate:
	uv run alembic -c src/alembic.ini upgrade head

docker-run:
	docker compose up -d

docker-run-build:
	docker compose up -d --build

docker-reload:
	sh -c "docker compose down && docker compose up -d" 

docker-reload-build:
	docker compose up -d --build --force-recreate

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f backend-fastapi

docker-postgres-logs:
	docker compose logs -f backend-fastapi-postgres

docker-makemigration:
	docker compose exec backend-fastapi \
	uv run --no-sync alembic -c ./src/backend_fastapi/alembic_migrations/alembic.ini \
	revision --autogenerate -m "${msg}";

	docker compose exec backend-fastapi \
	find ./src/backend_fastapi/alembic_migrations/versions -type f -name "*.py" \
	-exec chmod 666 {} + ;

docker-migrate:
	docker compose exec backend-fastapi \
	uv run --no-sync alembic -c ./src/backend_fastapi/alembic_migrations/alembic.ini \
	upgrade head

docker-downgrade:
	docker compose exec backend-fastapi \
	uv run --no-sync alembic -c ./src/backend_fastapi/alembic_migrations/alembic.ini \
	downgrade -1

run-tests:
	make init-test-database && uv run pytest .

docker-postgres-create-backup:
	 docker-compose -f docker-compose.yml --env-file .env exec backend-fastapi-postgres backup

docker-postgres-restore:
	cp ./restore.sql.gz ./backups
	docker-compose -f docker-compose.yml --env-file .env exec backend-fastapi-postgres restore restore.sql.gz
	rm ./backups/restore.sql.gz

init-prod-db:
	cd src && uv run -m database_manip.manip_prod.init_prod_db