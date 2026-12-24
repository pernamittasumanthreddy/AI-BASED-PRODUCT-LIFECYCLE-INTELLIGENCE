"""Regression tests covering all branches of recommendation_engine.py."""
from ml_engine.recommendation_engine import generate_recommendation


def test_continue_using_branch():
    r = generate_recommendation(
        health_score=90, rul_months=42, failure_risk_level="LOW",
        estimated_repair_cost_usd=0, replacement_cost_usd=1000, embodied_co2_kg=250,
        degraded_components=[], has_hazardous_materials=False, all_parts_available=True,
    )
    assert r["action"] == "CONTINUE_USING"


def test_schedule_maintenance_branch():
    r = generate_recommendation(
        health_score=68, rul_months=28, failure_risk_level="MEDIUM",
        estimated_repair_cost_usd=80, replacement_cost_usd=1000, embodied_co2_kg=250,
        degraded_components=[], has_hazardous_materials=False, all_parts_available=True,
    )
    assert r["action"] == "SCHEDULE_MAINTENANCE"


def test_refurbish_branch():
    r = generate_recommendation(
        health_score=48, rul_months=8, failure_risk_level="HIGH",
        estimated_repair_cost_usd=320, replacement_cost_usd=1000, embodied_co2_kg=250,
        degraded_components=[{"name": "Fan", "health": 40, "cost": 160}, {"name": "Battery", "health": 42, "cost": 160}],
        has_hazardous_materials=True, all_parts_available=True,
    )
    assert r["action"] == "REFURBISH"


def test_zero_replacement_cost_no_division_error():
    r = generate_recommendation(
        health_score=20, rul_months=2, failure_risk_level="CRITICAL",
        estimated_repair_cost_usd=100, replacement_cost_usd=0, embodied_co2_kg=100,
        degraded_components=[], has_hazardous_materials=False, all_parts_available=False,
    )
    assert r["action"] == "RECYCLE"
