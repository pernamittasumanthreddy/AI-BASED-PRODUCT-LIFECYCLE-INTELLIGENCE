# Local PostgreSQL Setup Guide

## Option 1 — Docker Compose (Recommended)
```bash
docker compose up -d postgres
```

## Option 2 — Local PostgreSQL 16 Installation
Create the database locally:
```sql
CREATE DATABASE lifecycle_intelligence;
```

## Configure Environment Variables
Copy `.env.example` to `.env` and ensure:
```env
DB_ENGINE=postgres
DB_NAME=lifecycle_intelligence
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=127.0.0.1
DB_PORT=5432
```

## Migrate & Seed
```bash
cd backend
python manage.py migrate
python manage.py seed_platform
```

Verify active backend at `http://127.0.0.1:8000/api/audit/health/` — `database_engine` will read `django.db.backends.postgresql`.
