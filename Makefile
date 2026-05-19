.PHONY: up down test migrate migrate-undo install

## Start Docker services (PostgreSQL dev + test, MinIO)
up:
	docker compose up -d --wait

## Stop and remove Docker services
down:
	docker compose down -v

## Install Python dependencies into the virtual environment
install:
	python3 -m venv .venv
	.venv/bin/pip install -e ".[dev]"

## Run the full pytest suite
test:
	.venv/bin/pytest

## Run Flyway migrate against the dev database
migrate:
	flyway migrate

## Undo the last Flyway migration on the dev database
migrate-undo:
	flyway undo

## Run Flyway migrate against the test database
migrate-test:
	flyway \
	  -flyway.url=jdbc:postgresql://localhost:5433/skillconnect_test \
	  -flyway.user=skillconnect \
	  -flyway.password=skillconnect \
	  -flyway.locations=filesystem:./migrations \
	  migrate
