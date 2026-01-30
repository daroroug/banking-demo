.PHONY: up down logs seed load-test shell build clean

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f web

seed:
	docker compose exec web python manage.py seed_data

load-test:
	pip3 install -q requests 2>/dev/null; python3 load_test.py

shell:
	docker compose exec web python manage.py shell

build:
	docker compose build

clean:
	docker compose down -v --rmi local
