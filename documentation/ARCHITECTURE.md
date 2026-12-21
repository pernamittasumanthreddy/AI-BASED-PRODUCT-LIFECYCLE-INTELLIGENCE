# System Architecture & Technical Documentation

## 1. Abstract & Objectives

AI-Based Product Lifecycle Intelligence transforms disconnected hardware records into actionable circular-economy decisions. It answers origin, material composition, usage duration, maintenance history, transparent health condition, remaining useful life (RUL), failure risk, repair-vs-replace economics, and safe end-of-life routing without relying on any external cloud API.

## 2. System Architecture

```mermaid
flowchart LR
    UI["React 18 + TypeScript + Vite\n(Local Fonts, Images, Framer Motion, Recharts)"]
    API["Django + DRF + SimpleJWT\n(Internal REST Endpoints, RBAC, Audit)"]
    ML["Local ML Engine\n(scikit-learn + XGBoost + joblib)"]
    DB["PostgreSQL (or SQLite fallback)"]
    EXP["Local Generators\n(ReportLab PDF, CSV, qrcode PNG)"]

    UI <-->|HTTP/JSON via /api| API
    API <--> DB
    API <--> ML
    API --> EXP
```

## 3. Core Database ER Overview

```mermaid
erDiagram
    ORGANIZATION ||--o{ USER : employs
    ORGANIZATION ||--o{ PRODUCT : owns
    PRODUCT_CATEGORY ||--o{ PRODUCT : classifies
    MANUFACTURER ||--o{ PRODUCT : manufactures
    PRODUCT ||--o{ PRODUCT_COMPONENT : contains
    MATERIAL ||--o{ PRODUCT_COMPONENT : composes
    PRODUCT ||--o{ PRODUCT_LIFECYCLE_EVENT : tracks
    PRODUCT ||--o{ USAGE_RECORD : logs
    PRODUCT ||--o{ MAINTENANCE_RECORD : services
    PRODUCT ||--o{ REPAIR_RECORD : repairs
    PRODUCT ||--o{ PRODUCT_HEALTH_ASSESSMENT : scores
    PRODUCT ||--o{ LIFESPAN_PREDICTION : forecasts
    PRODUCT ||--o{ FAILURE_RISK_ASSESSMENT : evaluates
    PRODUCT ||--o{ RECOMMENDATION : advises
    PRODUCT ||--o{ REFURBISHMENT_RECORD : restores
    PRODUCT ||--o{ RECYCLING_RECORD : recovers
    RECYCLING_FACILITY ||--o{ RECYCLING_RECORD : processes
```

## 4. Machine Learning Methodology & Anti-Leakage Design

- **Dataset:** Reproducibly generated locally (`backend/ml_engine/dataset_generator.py`) and saved as `train` (70%), `validation` (15%), and `test` (15%) CSV splits under `backend/datasets/`. Explicitly tagged `data_source = "synthetic"`.
- **Anti-Leakage:** Feature columns (`age_months`, `daily_usage_hours`, `usage_intensity_score`, `operating_cycles`, `repair_count`, `maintenance_frequency_per_year`, `component_condition_avg`, `failure_history_count`, `avg_temperature_c`, `battery_health_pct`, `physical_condition_score`, `expected_lifespan_months`, `category`) strictly exclude all future outcome targets.
- **Models Evaluated Locally:**
  - Regressors (target: RUL in months): `RandomForestRegressor`, `XGBRegressor`, `GradientBoostingRegressor` (evaluated with MAE, RMSE, R², and 3-fold CV R²).
  - Classifiers (target: 4-level failure risk LOW/MEDIUM/HIGH/CRITICAL): `DecisionTreeClassifier`, `RandomForestClassifier` (evaluated with Accuracy, Weighted Precision/Recall/F1, ROC-AUC, and 3-fold CV F1).

## 5. Sustainability Calculation Disclosures

All carbon, waste-avoidance, and lifecycle-extension metrics are explicitly labeled as **modeled operational estimates**, not third-party verified LCA certificates. Refurbishment assumes ~68% avoided category embodied CO₂e; recycling sums material-specific recovery emission factors logged at certified facilities.

## 6. Security Controls

- Password hashing (Django PBKDF2), JWT access/refresh tokens, account lockout after 5 consecutive failed logins.
- Role-based permissions across `SUPER_ADMIN`, `ORG_ADMIN`, `MAINTENANCE_ENGINEER`, `SUSTAINABILITY_MANAGER`, and `CUSTOMER`.
- File upload extension and size validation on CSV imports.
- Audit log trails capturing auth events, mutations, ML retraining, imports, and report exports.
