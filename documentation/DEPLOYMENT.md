# Deployment & Offline Operation Checklist

## Pre-Flight Security
- Set a strong random `DJANGO_SECRET_KEY` in `.env`
- Set `DJANGO_DEBUG=False` for production
- Configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`

## Full Stack via Docker Compose
```bash
docker compose up --build -d
docker compose exec backend python manage.py seed_platform
```

## Offline Readiness Verification
1. Disconnect internet access after dependencies are installed.
2. Run `python scripts/smoke_check.py`.
3. Confirm `/api/audit/health/` returns `"offline_ready": true` and `"external_apis": false`.
4. Confirm fonts load locally from `dist/assets/*.woff2` and photography from `/assets/*.jpg`.

## Backup Recommendations
- Periodically back up PostgreSQL (`pg_dump lifecycle_intelligence`)
- Archive `backend/models/` and `backend/datasets/` alongside database snapshots
