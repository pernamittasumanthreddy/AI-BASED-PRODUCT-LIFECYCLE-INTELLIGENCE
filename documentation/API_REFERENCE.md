# Internal REST API Reference

Interactive Swagger UI is also hosted locally at `http://127.0.0.1:8000/api/docs/`.

## Authentication (`/api/auth/`)
- `POST /api/auth/register/` — Create customer owner account (public)
- `POST /api/auth/login/` — Obtain JWT access & refresh tokens (lockout after 5 failures)
- `POST /api/auth/refresh/` — Rotate access token
- `GET / PATCH /api/auth/me/` — Current user profile
- `POST /api/auth/change-password/` — Update password
- `CRUD /api/auth/organizations/` — Organizations (write: Super Admin)
- `CRUD /api/auth/users/` — User directory (Admin only)

## Catalog (`/api/catalog/`)
- `CRUD /api/catalog/categories/` — Dynamic product categories
- `CRUD /api/catalog/manufacturers/` — OEM manufacturers
- `CRUD /api/catalog/materials/` — Material recyclability & hazard database

## Products & Lifecycle (`/api/products/`)
- `CRUD /api/products/items/` — Serialized product registry (search, filter, paginate)
- `GET /api/products/items/{id}/qrcode/` — Local PNG QR tag
- `GET /api/products/items/export_csv/` — CSV export
- `POST /api/products/items/import_csv/` — Bulk CSV import
- `POST /api/products/items/{id}/transfer_ownership/` — Transfer chain of custody
- `CRUD /api/products/components/` — Sub-components & dependency mapping
- `CRUD /api/products/lifecycle-events/` — 13-stage timeline ledger

## Operations (`/api/operations/`)
- `CRUD /api/operations/usage/` — Usage updates
- `CRUD /api/operations/maintenance/` — Work orders
- `CRUD /api/operations/repairs/` — Fault repairs
- `CRUD /api/operations/inspections/` — Technical inspections
- `CRUD /api/operations/replacements/` — Component swaps

## Local ML Intelligence (`/api/intelligence/`)
- `GET /api/intelligence/models/summary/` — Real metrics & feature importances (public)
- `POST /api/intelligence/models/train/` — Retrain all 5 local ML models (Admin)
- `GET / POST /api/intelligence/product/{id}/` — Retrieve or recompute full intelligence
- `POST /api/intelligence/simulate/` — Interactive what-if simulator
- `CRUD /api/intelligence/recommendations/` — Accept or dismiss recommendations

## Circularity (`/api/circularity/`)
- `CRUD /api/circularity/refurbishments/` — Refurbishment pipeline
- `CRUD /api/circularity/facilities/` — Certified recycling facilities
- `CRUD /api/circularity/recycling/` — Recycling records with hazardous guardrails
- `GET /api/circularity/sustainability/overview/` — Modeled impact overview

## Analytics & Audit (`/api/analytics/`, `/api/audit/`)
- `GET /api/analytics/public-overview/` — Non-sensitive landing counters (public)
- `GET /api/analytics/dashboard/` — Role-tailored dashboard payload
- `GET /api/analytics/overview/` — Full analytics distributions
- `POST /api/analytics/reports/generate/` — Generate PDF or CSV download
- `GET /api/audit/health/` — Offline health check (public)
- `GET /api/audit/logs/` — Admin audit trail
- `GET /api/audit/notifications/` — User-scoped notifications
