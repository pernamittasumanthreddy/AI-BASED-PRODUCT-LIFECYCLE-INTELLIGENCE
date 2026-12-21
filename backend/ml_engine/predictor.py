"""Local inference loader for lifespan (RUL) regression and failure risk classification."""
from functools import lru_cache
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from .dataset_generator import FEATURE_COLUMNS
from .trainer import RISK_CLASS_LABELS


@lru_cache(maxsize=8)
def _load_artifact(path_str: str):
    return joblib.load(path_str)


def clear_model_cache() -> None:
    _load_artifact.cache_clear()


def load_training_summary(models_dir: Path) -> dict | None:
    summary_path = Path(models_dir) / "training_summary.json"
    if not summary_path.exists():
        return None
    return json.loads(summary_path.read_text(encoding="utf-8"))


def predict_lifecycle(features: dict, models_dir: Path) -> dict:
    """
    Run local ML inference across the active best regressor and best classifier.
    Returns remaining useful life (months), failure risk level, class probabilities,
    and contributing feature explanations.
    """
    models_dir = Path(models_dir)
    summary = load_training_summary(models_dir)
    if not summary:
        raise FileNotFoundError("No trained local ML models found. Run model training first.")

    reg_key = summary.get("best_regressor", "xgboost_regressor")
    clf_key = summary.get("best_classifier", "random_forest_classifier")

    reg_pipe = _load_artifact(str(models_dir / f"{reg_key}.joblib"))
    clf_pipe = _load_artifact(str(models_dir / f"{clf_key}.joblib"))

    row = {col: features.get(col) for col in FEATURE_COLUMNS}
    df = pd.DataFrame([row])

    rul_months = float(max(0.5, round(float(reg_pipe.predict(df)[0]), 1)))
    age_months = float(features.get("age_months", 0.0))
    total_lifespan_months = round(age_months + rul_months, 1)

    probs = clf_pipe.predict_proba(df)[0]
    classes = list(clf_pipe.classes_)
    prob_map = {RISK_CLASS_LABELS[int(c)]: round(float(p), 4) for c, p in zip(classes, probs)}
    pred_idx = int(np.argmax(probs))
    risk_level = RISK_CLASS_LABELS[int(classes[pred_idx])]
    # Weighted continuous failure risk score (0..1) emphasizing HIGH and CRITICAL classes
    failure_probability = round(
        float(
            min(
                0.99,
                0.10 * prob_map.get("LOW", 0.0)
                + 0.35 * prob_map.get("MEDIUM", 0.0)
                + 0.72 * prob_map.get("HIGH", 0.0)
                + 0.96 * prob_map.get("CRITICAL", 0.0),
            )
        ),
        4,
    )

    # Also evaluate secondary models for comparison transparency
    all_reg_preds = {}
    for rk, meta in summary.get("regressors", {}).items():
        try:
            pipe = _load_artifact(str(models_dir / meta["artifact_path"]))
            all_reg_preds[meta["name"]] = round(max(0.5, float(pipe.predict(df)[0])), 1)
        except Exception:
            pass

    # Local human-readable contributing factors based on global importances & input deviations
    reg_imp = summary["regressors"][reg_key].get("feature_importances", {})
    clf_imp = summary["classifiers"][clf_key].get("feature_importances", {})
    factors = []
    comp_cond = float(features.get("component_condition_avg", 75))
    expected_life = float(features.get("expected_lifespan_months", 60))
    wear_pct = round(min(150, (age_months / max(expected_life, 1)) * 100), 1)
    repairs = int(features.get("repair_count", 0))
    batt = float(features.get("battery_health_pct", 100))
    temp = float(features.get("avg_temperature_c", 38))
    maint = float(features.get("maintenance_frequency_per_year", 1))

    factors.append({"factor": "Product Age Ratio", "value": f"{wear_pct}% of expected life", "impact": "negative" if wear_pct > 65 else "positive", "weight": reg_imp.get("age_months", 0.25)})
    factors.append({"factor": "Component Health Average", "value": f"{comp_cond:.1f} / 100", "impact": "positive" if comp_cond >= 70 else "negative", "weight": clf_imp.get("component_condition_avg", 0.22)})
    if repairs > 0:
        factors.append({"factor": "Cumulative Repair Count", "value": f"{repairs} repairs", "impact": "negative" if repairs >= 2 else "neutral", "weight": clf_imp.get("repair_count", 0.12)})
    if batt < 99.5:
        factors.append({"factor": "Battery Health", "value": f"{batt:.1f}%", "impact": "negative" if batt < 72 else "positive", "weight": reg_imp.get("battery_health_pct", 0.10)})
    factors.append({"factor": "Maintenance Frequency", "value": f"{maint:.1f} / year", "impact": "positive" if maint >= 1.2 else "negative", "weight": reg_imp.get("maintenance_frequency_per_year", 0.08)})
    if temp > 52:
        factors.append({"factor": "Operating Temperature", "value": f"{temp:.1f} °C", "impact": "negative", "weight": reg_imp.get("avg_temperature_c", 0.06)})

    # Suggested maintenance priority
    if risk_level == "CRITICAL":
        priority = "URGENT"
    elif risk_level == "HIGH":
        priority = "HIGH"
    elif risk_level == "MEDIUM":
        priority = "SCHEDULED"
    else:
        priority = "ROUTINE"

    return {
        "model_version": summary.get("version", "unknown"),
        "regressor_used": summary["regressors"][reg_key]["name"],
        "classifier_used": summary["classifiers"][clf_key]["name"],
        "predicted_total_lifespan_months": total_lifespan_months,
        "predicted_remaining_useful_life_months": rul_months,
        "failure_risk_level": risk_level,
        "failure_probability": failure_probability,
        "risk_class_probabilities": prob_map,
        "all_regressor_estimates": all_reg_preds,
        "recommended_maintenance_priority": priority,
        "contributing_factors": sorted(factors, key=lambda x: x["weight"], reverse=True),
        "feature_snapshot": features,
    }
