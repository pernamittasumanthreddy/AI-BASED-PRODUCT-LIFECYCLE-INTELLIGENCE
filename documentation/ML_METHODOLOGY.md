# Machine Learning Methodology & Evaluation

## 1. Local-Only Guarantee
All datasets, preprocessing pipelines, trained `.joblib` artifacts, and prediction explanations run strictly locally with `scikit-learn` and `xgboost`. Zero external AI APIs are used.

## 2. Synthetic Dataset Design
Generated reproducibly by `backend/ml_engine/dataset_generator.py` (`seed=42`, `n=3200`) across all 8 product categories:
- Train: 2,240 rows (70%)
- Validation: 480 rows (15%)
- Held-out Test: 480 rows (15%)
- Explicitly marked `data_source = "synthetic"`.

## 3. Anti-Leakage Controls
Prediction features strictly exclude every `target_*` column (`target_total_lifespan_months`, `target_rul_months`, `target_failure_risk_class`, `target_failure_binary`, `target_health_grade`).

## 4. Measured Held-Out Test Metrics (Version `v20261221045751`)

### Regressors (Remaining Useful Life in Months)
| Model | MAE | RMSE | R² | 3-Fold CV R² |
| :--- | ---: | ---: | ---: | ---: |
| XGBoost Regressor *(active best)* | 4.019 | 5.729 | 0.9724 | 0.9650 |
| Gradient Boosting Regressor | 4.208 | 5.897 | 0.9707 | 0.9615 |
| Random Forest Regressor | 4.800 | 7.012 | 0.9586 | 0.9539 |

### Classifiers (4-Class Failure Risk: LOW / MEDIUM / HIGH / CRITICAL)
| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Random Forest Classifier *(active best)* | 0.8500 | 0.8615 | 0.8500 | 0.8531 | 0.9641 |
| Decision Tree Classifier | 0.8000 | 0.8160 | 0.8000 | 0.8052 | 0.9169 |

## 5. Transparency & Explainability
- Health scores (`0–100`) expose every weighted component contribution (`health_engine.py`).
- Failure-risk assessments return per-class probabilities plus readable contributing factors (`predictor.py`).
- Repair-vs-replace recommendations disclose financial ratios and carbon-avoidance assumptions (`recommendation_engine.py`).
