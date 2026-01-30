# Banking System - Docker Demo

Dockerized banking system for local demo and load testing.

## Quick Start

```bash
make up
# Visit http://localhost:8000
# Admin: admin@bank.com / admin123
# Demo users: alice@demo.com through james@demo.com (password: demo1234)
```

## Load Test

```bash
make load-test              # 50 rounds (default)
python3 load_test.py --rounds 200  # custom rounds
```

## Commands

| Command | Description |
|---------|-------------|
| `make up` | Build and start all services |
| `make down` | Stop and remove all services + volumes |
| `make logs` | Tail web service logs |
| `make seed` | Re-run seed data |
| `make load-test` | Run load test against localhost:8000 |
| `make shell` | Django shell inside container |
| `make clean` | Remove everything including images |

## Services

- **web**: Django app on port 8000
- **db**: PostgreSQL 15 on port 5433 (host)
- **redis**: Redis 7 on port 6380 (host)
- **celery**: Background task worker

## Demo Accounts

| Email | Password | Type | Initial Balance |
|-------|----------|------|-----------------|
| admin@bank.com | admin123 | Current | KES 1,000,000 |
| alice@demo.com | demo1234 | Savings | KES 50,000 |
| bob@demo.com | demo1234 | Current | KES 125,000 |
| carol@demo.com | demo1234 | Savings | KES 75,000 |
| david@demo.com | demo1234 | Current | KES 200,000 |
| eve@demo.com | demo1234 | Savings | KES 30,000 |
| frank@demo.com | demo1234 | Current | KES 90,000 |
| grace@demo.com | demo1234 | Savings | KES 150,000 |
| henry@demo.com | demo1234 | Current | KES 45,000 |
| irene@demo.com | demo1234 | Savings | KES 60,000 |
| james@demo.com | demo1234 | Current | KES 110,000 |
