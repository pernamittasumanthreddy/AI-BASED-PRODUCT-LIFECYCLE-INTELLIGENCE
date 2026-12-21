# AI-Based Product Lifecycle Intelligence

**Tagline:** *Every Product Has a Story. Understand Its Entire Journey.*

A full-stack, offline-first, local Machine Learning web application that tracks serialized products across all 13 lifecycle stages—from raw material sourcing and factory assembly through active usage, maintenance, repair, refurbishment, reuse, and certified recycling.

## Key Guarantees

- **Zero External APIs:** No OpenAI, Gemini, Claude, cloud AI, CDN fonts, or remote image URLs.
- **100% Local ML:** Five trained models (`RandomForestRegressor`, `XGBRegressor`, `GradientBoostingRegressor`, `DecisionTreeClassifier`, `RandomForestClassifier`) evaluated honestly on held-out synthetic test splits.
- **Local Assets:** All photography, SVG marks, icons, and fonts (`@fontsource/fraunces`, `@fontsource/plus-jakarta-sans`, `@fontsource/jetbrains-mono`) are stored locally.
- **PostgreSQL Ready:** Set `DB_ENGINE=postgres` with credentials in `.env` (or use `docker-compose up postgres`), with zero-setup SQLite fallback for instant local evaluation.

## Demo Accounts (Seeded by `manage.py seed_platform`)

| Role | Email | Password |
|------|-------|----------|
| Super Administrator | `admin@lifecycle.local` | `LifecycleAdmin!2026` |
| Organization Administrator | `orgadmin@lifecycle.local` | `OrgAdmin!2026` |
| Maintenance Engineer | `engineer@lifecycle.local` | `Engineer!2026` |
| Sustainability Manager | `sustainability@lifecycle.local` | `Sustain!2026` |
| Customer / Product Owner | `owner@lifecycle.local` | `Owner!2026` |

## Local Quickstart

```bash
# Backend
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_platform
python manage.py runserver 127.0.0.1:8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Visit **http://127.0.0.1:5173** to explore the landing page, login, and role-based dashboards.

## Testing & LOC Measurement

```bash
cd backend && pytest
cd frontend && npm test
python scripts/count_loc.py
```

## Documentation

See [documentation/ARCHITECTURE.md](documentation/ARCHITECTURE.md) for system architecture, ER diagram, ML methodology, data-leakage safeguards, and sustainability assumptions.
