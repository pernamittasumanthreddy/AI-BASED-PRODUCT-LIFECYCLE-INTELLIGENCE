# System Diagrams (DFD, Use-Case & Sequence)

## 1. Data Flow Diagram (Level 1)
```mermaid
flowchart LR
    Owner["Product Owner / Engineer"] -->|"Register & Usage Logs"| API["Django REST API"]
    API -->|"Persist"| DB["PostgreSQL / SQLite"]
    API -->|"Feature Vector"| ML["Local ML Engine"]
    ML -->|"RUL + Risk + Factors"| API
    API -->|"PDF / CSV / QR"| Export["Local Exporters"]
    API -->|"JSON"| UI["React + TypeScript UI"]
```

## 2. Prediction & Recommendation Sequence
```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant F as React Frontend
    participant A as Django API
    participant M as Local ML Engine
    participant D as Database

    U->>F: Click "Run Local ML"
    F->>A: POST /api/intelligence/product/{id}/
    A->>D: Load product, components, usage, repairs
    A->>M: Calculate transparent health score
    A->>M: Predict RUL (XGBoost) & Failure Risk (RF)
    A->>M: Evaluate Repair vs Replace vs Recycle
    A->>D: Save assessments & update Product summary
    A-->>F: Return full intelligence payload
    F-->>U: Render health breakdown, chart, and advice
```

## 3. Role Capability Flow
```mermaid
flowchart TD
    SA["Super Admin"] -->|"Orgs, Users, Categories, Retrain ML"| Platform["Lifecycle Platform"]
    OA["Org Admin"] -->|"Products, CSV Import, Reports"| Platform
    ME["Maintenance Engineer"] -->|"Inspections, Repairs, Work Orders"| Platform
    SM["Sustainability Manager"] -->|"Refurbish, Recycle, Carbon Estimates"| Platform
    CO["Customer / Owner"] -->|"My Devices, Usage Updates, Advice"| Platform
```
