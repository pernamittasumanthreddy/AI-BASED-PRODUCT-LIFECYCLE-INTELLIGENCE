"""
Local ML Training & Evaluation Pipeline.
Trains all 5 required models locally, evaluates with honest metrics on a held-out test set
plus 3-fold cross-validation, stores versioned .joblib artifacts, and records MLModelVersion rows.
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBRegressor

from .dataset_generator import FEATURE_COLUMNS, generate_synthetic_datasets
from .preprocessing import build_preprocessor, get_transformed_feature_names

RISK_CLASS_LABELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def _extract_importances(pipeline: Pipeline) -> dict[str, float]:
    prep = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]
    if not hasattr(model, "feature_importances_"):
        return {}
    names = get_transformed_feature_names(prep)
    raw = model.feature_importances_
    # Aggregate one-hot category importances back into readable base feature name
    grouped: dict[str, float] = {}
    for name, val in zip(names, raw):
        base = "category" if name.startswith("category_") else name
        grouped[base] = grouped.get(base, 0.0) + float(val)
    total = sum(grouped.values()) or 1.0
    sorted_items = sorted(grouped.items(), key=lambda kv: kv[1], reverse=True)
    return {k: round(v / total, 4) for k, v in sorted_items}


def train_all_models(datasets_dir: Path, models_dir: Path, force_regenerate: bool = False) -> dict:
    datasets_dir = Path(datasets_dir)
    models_dir = Path(models_dir)
    models_dir.mkdir(parents=True, exist_ok=True)

    train_path = datasets_dir / "lifecycle_train_synthetic.csv"
    val_path = datasets_dir / "lifecycle_val_synthetic.csv"
    test_path = datasets_dir / "lifecycle_test_synthetic.csv"

    if force_regenerate or not (train_path.exists() and val_path.exists() and test_path.exists()):
        generate_synthetic_datasets(datasets_dir, n_samples=3200, seed=42)

    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

    full_train = pd.concat([train_df, val_df], ignore_index=True)

    X_train = full_train[FEATURE_COLUMNS]
    y_train_rul = full_train["target_rul_months"].astype(float)
    y_train_risk = full_train["target_failure_risk_class"].astype(int)

    X_test = test_df[FEATURE_COLUMNS]
    y_test_rul = test_df["target_rul_months"].astype(float)
    y_test_risk = test_df["target_failure_risk_class"].astype(int)

    version_tag = datetime.now(timezone.utc).strftime("v%Y%m%d%H%M%S")

    regressors = {
        "random_forest_regressor": (
            "Random Forest Regressor",
            RandomForestRegressor(n_estimators=160, max_depth=14, min_samples_leaf=2, random_state=42, n_jobs=-1),
        ),
        "xgboost_regressor": (
            "XGBoost Regressor",
            XGBRegressor(
                n_estimators=180,
                max_depth=5,
                learning_rate=0.06,
                subsample=0.85,
                colsample_bytree=0.85,
                random_state=42,
                n_jobs=2,
                verbosity=0,
            ),
        ),
        "gradient_boosting_regressor": (
            "Gradient Boosting Regressor",
            GradientBoostingRegressor(n_estimators=160, max_depth=4, learning_rate=0.06, random_state=42),
        ),
    }

    classifiers = {
        "decision_tree_classifier": (
            "Decision Tree Classifier",
            DecisionTreeClassifier(max_depth=8, min_samples_leaf=4, class_weight="balanced", random_state=42),
        ),
        "random_forest_classifier": (
            "Random Forest Classifier",
            RandomForestClassifier(
                n_estimators=180, max_depth=12, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1
            ),
        ),
    }

    results = {"version": version_tag, "trained_at": datetime.now(timezone.utc).isoformat(), "regressors": {}, "classifiers": {}}

    best_reg_key, best_reg_r2 = None, -999.0
    for key, (label, estimator) in regressors.items():
        t0 = time.perf_counter()
        pipe = Pipeline([("preprocessor", build_preprocessor(scale_numeric=False)), ("model", estimator)])
        pipe.fit(X_train, y_train_rul)
        preds = np.clip(pipe.predict(X_test), 0.0, None)
        mae = float(mean_absolute_error(y_test_rul, preds))
        rmse = float(np.sqrt(mean_squared_error(y_test_rul, preds)))
        r2 = float(r2_score(y_test_rul, preds))
        cv_r2 = float(cross_val_score(pipe, X_train, y_train_rul, cv=3, scoring="r2").mean())
        duration_s = round(time.perf_counter() - t0, 2)
        importances = _extract_importances(pipe)

        artifact_path = models_dir / f"{key}.joblib"
        joblib.dump(pipe, artifact_path)

        results["regressors"][key] = {
            "name": label,
            "task": "regression",
            "version": version_tag,
            "artifact_path": str(artifact_path.name),
            "metrics": {
                "mae": round(mae, 3),
                "rmse": round(rmse, 3),
                "r2": round(r2, 4),
                "cv_r2_mean": round(cv_r2, 4),
            },
            "training_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "training_seconds": duration_s,
            "feature_importances": importances,
        }
        if r2 > best_reg_r2:
            best_reg_r2 = r2
            best_reg_key = key

    best_clf_key, best_clf_f1 = None, -1.0
    for key, (label, estimator) in classifiers.items():
        t0 = time.perf_counter()
        pipe = Pipeline([("preprocessor", build_preprocessor(scale_numeric=False)), ("model", estimator)])
        pipe.fit(X_train, y_train_risk)
        preds = pipe.predict(X_test)
        probs = pipe.predict_proba(X_test)
        acc = float(accuracy_score(y_test_risk, preds))
        prec = float(precision_score(y_test_risk, preds, average="weighted", zero_division=0))
        rec = float(recall_score(y_test_risk, preds, average="weighted", zero_division=0))
        f1 = float(f1_score(y_test_risk, preds, average="weighted", zero_division=0))
        try:
            auc = float(roc_auc_score(y_test_risk, probs, multi_class="ovr", average="weighted"))
        except ValueError:
            auc = 0.0
        cv_f1 = float(cross_val_score(pipe, X_train, y_train_risk, cv=3, scoring="f1_weighted").mean())
        duration_s = round(time.perf_counter() - t0, 2)
        importances = _extract_importances(pipe)

        artifact_path = models_dir / f"{key}.joblib"
        joblib.dump(pipe, artifact_path)

        results["classifiers"][key] = {
            "name": label,
            "task": "classification",
            "version": version_tag,
            "artifact_path": str(artifact_path.name),
            "metrics": {
                "accuracy": round(acc, 4),
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1_score": round(f1, 4),
                "roc_auc": round(auc, 4),
                "cv_f1_mean": round(cv_f1, 4),
            },
            "training_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "training_seconds": duration_s,
            "feature_importances": importances,
        }
        if f1 > best_clf_f1:
            best_clf_f1 = f1
            best_clf_key = key

    results["best_regressor"] = best_reg_key
    results["best_classifier"] = best_clf_key
    results["data_source"] = "synthetic"
    results["features"] = FEATURE_COLUMNS

    (models_dir / "training_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results
