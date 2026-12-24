"""Tests for local ML sensitivity sweep helper."""
from django.conf import settings
from ml_engine.sensitivity import run_sensitivity_sweep


def test_sensitivity_sweep_returns_points():
    base = {
        "category": "Laptops", "age_months": 24, "daily_usage_hours": 7.0,
        "usage_intensity_score": 2, "operating_cycles": 700, "repair_count": 1,
        "maintenance_frequency_per_year": 1.0, "component_condition_avg": 75,
        "failure_history_count": 0, "avg_temperature_c": 46, "battery_health_pct": 82,
        "physical_condition_score": 80, "expected_lifespan_months": 60,
    }
    pts = run_sensitivity_sweep(base, "daily_usage_hours", [4.0, 8.0, 12.0], settings.ML_MODELS_DIR)
    assert len(pts) == 3
    assert all(p["rul_months"] > 0 for p in pts)
