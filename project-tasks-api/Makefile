.PHONY: run migrate seed test clean

run:
	docker-compose up api

build:
	docker-compose build

migrate:
	docker-compose run --rm migrations

seed:
	docker-compose run --rm seed

test:
	docker-compose run --rm api pytest -v

test-cov:
	docker-compose run --rm api pytest --cov=app --cov-report=html

down:
	docker-compose down

clean:
	docker-compose down -v

logs:
	docker-compose logs -f api

db-shell:
	docker-compose exec db psql -U postgres -d project_tasks