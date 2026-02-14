.PHONY: up down logs seed load-test stress-test e2e shell build clean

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

e2e:
	cd e2e && pip3 install -q -r requirements.txt && python3 -m playwright install chromium && pytest -v

stress-test:
	pip3 install -q requests 2>/dev/null; python3 concurrent_load_test.py --threads 10 --rounds 200

clean:
	docker compose down -v --rmi local
