"""Sensitivity curve generator sweeping one feature across local ML inference."""
from pathlib import Path
from .predictor import predict_lifecycle


def run_sensitivity_sweep(base_features: dict, feature_name: str, values: list, models_dir: Path) -> list[dict]:
    points = []
    for val in values:
        feats = dict(base_features)
        feats[feature_name] = val
        pred = predict_lifecycle(feats, models_dir)
        points.append({
            "value": val,
            "rul_months": pred["predicted_remaining_useful_life_months"],
            "failure_probability": pred["failure_probability"],
            "risk_level": pred["failure_risk_level"],
        })
    return points
