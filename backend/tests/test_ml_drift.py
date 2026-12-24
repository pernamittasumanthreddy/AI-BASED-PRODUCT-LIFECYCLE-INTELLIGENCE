"""Unit tests for covariate drift detection."""
from ml_engine.drift import detect_feature_drift


def test_detect_feature_drift():
    baseline = {"age_months": {"mean": 24.0, "std": 10.0}, "avg_temperature_c": {"mean": 40.0, "std": 5.0}}
    recent = [{"age_months": 46.0, "avg_temperature_c": 41.0}, {"age_months": 50.0, "avg_temperature_c": 39.0}]
    res = detect_feature_drift(baseline, recent, z_threshold=1.5)
    assert res["drifted"] is True
    assert "age_months" in res["flagged_features"]
    assert "avg_temperature_c" not in res["flagged_features"]
