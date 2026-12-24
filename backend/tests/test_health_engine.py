"""Boundary tests for transparent weighted health scoring engine."""
from ml_engine.health_engine import calculate_health_score, classify_health_grade


def test_grade_boundaries():
    assert classify_health_grade(85) == "EXCELLENT"
    assert classify_health_grade(70) == "GOOD"
    assert classify_health_grade(50) == "MODERATE"
    assert classify_health_grade(30) == "POOR"
    assert classify_health_grade(29.9) == "CRITICAL"


def test_non_battery_weights_sum_to_100():
    res = calculate_health_score(
        age_months=10, expected_lifespan_months=120, usage_intensity="LIGHT",
        repair_count=0, maintenance_count=1, component_health_avg=92,
        physical_condition="EXCELLENT", failure_count=0, battery_health_pct=None,
    )
    assert "battery_health" not in res["factor_breakdown"]
    total_w = sum(v["weight_pct"] for v in res["factor_breakdown"].values())
    assert total_w == 100


def test_extreme_penalties_clamp_to_valid_range():
    res = calculate_health_score(
        age_months=300, expected_lifespan_months=40, usage_intensity="CONTINUOUS",
        repair_count=20, maintenance_count=0, component_health_avg=5,
        physical_condition="CRITICAL", failure_count=15, battery_health_pct=10,
    )
    assert 0.0 <= res["overall_score"] <= 100.0
    assert res["grade"] == "CRITICAL"
