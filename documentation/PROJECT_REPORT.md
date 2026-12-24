# Project Report — AI-Based Product Lifecycle Intelligence

## Abstract
AI-Based Product Lifecycle Intelligence is an offline-first full-stack web platform combining normalized lifecycle tracking across 13 product stages with local machine learning models to forecast remaining useful life, detect failure risk, score product health transparently, and recommend repair, refurbishment, reuse, or certified recycling decisions without relying on external APIs.

## Problem Statement
Organizations manage serialized hardware across disconnected records, causing premature replacements, missed preventive maintenance, poor visibility into hazardous components, and unnecessary e-waste.

## Existing System vs. Proposed System
| Dimension | Existing Approaches | Proposed Platform |
|---|---|---|
| Record Continuity | Fragmented spreadsheets / ERP silos | Unified 13-stage lifecycle ledger with QR tags |
| AI Dependency | Cloud LLM / external APIs | 100% local scikit-learn & XGBoost pipelines |
| Scoring Transparency | Arbitrary or opaque ratings | Exact weighted 0–100 health breakdown |
| End-of-Life Safety | Manual routing | Automated hazardous-material facility guardrails |
| Decision Economics | Reactive purchasing | Itemized repair vs. refurbish vs. replace comparisons |

## Key Objectives
1. Track serialized assets across 8 extensible categories and 13 lifecycle stages.
2. Predict remaining useful life and 4-class failure risk locally with honest held-out metrics.
3. Enforce role-based access across 5 distinct user personas.
4. Quantify estimated circular recovery and carbon avoidance transparently.

## Research & Engineering Contributions
- Zero-leakage local synthetic dataset generator modeling multi-category degradation physics.
- Side-by-side comparison of 5 local ML estimators (`R² = 0.9724` XGBoost Regressor; `F1 = 0.8531` Random Forest Classifier on held-out synthetic test split).
- Transparent linear health index and cost-aware circular decision engine.
