"""
Transparent Product Health Scoring Engine (0 to 100).
Every score includes its exact weighted component contributions and formula breakdown.
"""

INTENSITY_SCORE_MAP = {
    "LIGHT": 92.0,
    "MODERATE": 78.0,
    "HEAVY": 56.0,
    "CONTINUOUS": 38.0,
}

CONDITION_SCORE_MAP = {
    "EXCELLENT": 95.0,
    "GOOD": 80.0,
    "MODERATE": 62.0,
    "POOR": 38.0,
    "CRITICAL": 18.0,
}


def classify_health_grade(score: float) -> str:
    if score >= 85:
        return "EXCELLENT"
    if score >= 70:
        return "GOOD"
    if score >= 50:
        return "MODERATE"
    if score >= 30:
        return "POOR"
    return "CRITICAL"


def calculate_health_score(
    age_months: float,
    expected_lifespan_months: float,
    usage_intensity: str,
    repair_count: int,
    maintenance_count: int,
    component_health_avg: float,
    physical_condition: str,
    failure_count: int,
    battery_health_pct: float | None = None,
) -> dict:
    """Compute a transparent weighted health index between 0 and 100."""
    life_ratio = age_months / max(expected_lifespan_months, 12.0)
    age_score = max(0.0, min(100.0, 100.0 - life_ratio * 65.0))
    usage_score = INTENSITY_SCORE_MAP.get(usage_intensity, 75.0)
    repair_score = max(0.0, 100.0 - repair_count * 14.0)
    years_active = max(0.5, age_months / 12.0)
    maint_rate = maintenance_count / years_active
    maintenance_score = min(100.0, 45.0 + maint_rate * 28.0)
    component_score = max(0.0, min(100.0, float(component_health_avg)))
    physical_score = CONDITION_SCORE_MAP.get(physical_condition, 75.0)
    failure_score = max(0.0, 100.0 - failure_count * 22.0)

    if battery_health_pct is not None:
        batt_score = max(0.0, min(100.0, float(battery_health_pct)))
        weights = {
            "component_condition": (0.22, component_score, "Component Health Average"),
            "age_factor": (0.17, age_score, "Product Age vs Expected Lifespan"),
            "battery_health": (0.14, batt_score, "Battery Capacity Health"),
            "physical_condition": (0.12, physical_score, "Physical & Enclosure Condition"),
            "failure_history": (0.12, failure_score, "Failure History Stability"),
            "repair_frequency": (0.09, repair_score, "Repair Frequency Penalty"),
            "usage_intensity": (0.08, usage_score, "Usage Intensity Load"),
            "maintenance_care": (0.06, maintenance_score, "Preventive Maintenance Care"),
        }
    else:
        weights = {
            "component_condition": (0.26, component_score, "Component Health Average"),
            "age_factor": (0.20, age_score, "Product Age vs Expected Lifespan"),
            "physical_condition": (0.14, physical_score, "Physical & Enclosure Condition"),
            "failure_history": (0.14, failure_score, "Failure History Stability"),
            "repair_frequency": (0.10, repair_score, "Repair Frequency Penalty"),
            "usage_intensity": (0.09, usage_score, "Usage Intensity Load"),
            "maintenance_care": (0.07, maintenance_score, "Preventive Maintenance Care"),
        }

    breakdown = {}
    total_score = 0.0
    for key, (weight, raw_val, label) in weights.items():
        contribution = round(raw_val * weight, 2)
        total_score += contribution
        breakdown[key] = {
            "label": label,
            "score": round(raw_val, 1),
            "weight_pct": int(round(weight * 100)),
            "weighted_contribution": contribution,
        }

    final_score = round(max(0.0, min(100.0, total_score)), 2)
    return {
        "overall_score": final_score,
        "grade": classify_health_grade(final_score),
        "factor_breakdown": breakdown,
        "methodology": (
            "Weighted linear composite (0–100) combining component condition, age ratio, "
            "usage intensity, preventive maintenance frequency, repair/failure penalties, "
            "physical condition, and battery health when applicable."
        ),
    }
