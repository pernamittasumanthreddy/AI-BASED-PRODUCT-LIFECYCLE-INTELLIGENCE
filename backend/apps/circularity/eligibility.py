"""Transparent refurbishment eligibility scorer."""


def evaluate_refurbishment_eligibility(
    health_score: float,
    estimated_refurb_cost: float,
    replacement_cost: float,
    parts_available: bool = True,
    structural_ok: bool = True,
) -> dict:
    cost_ratio = estimated_refurb_cost / max(replacement_cost, 1.0)
    score = 100.0
    reasons = []

    if not structural_ok:
        score -= 50.0
        reasons.append("Structural integrity check failed.")
    if not parts_available:
        score -= 30.0
        reasons.append("Required replacement components are currently unavailable.")
    if cost_ratio > 0.55:
        score -= 35.0
        reasons.append(f"Refurbishment cost ({cost_ratio*100:.0f}%) exceeds 55% of replacement cost.")
    elif cost_ratio <= 0.30:
        reasons.append(f"Attractive refurbishment economics ({cost_ratio*100:.0f}% of replacement).")
    if health_score < 28:
        score -= 30.0
        reasons.append("Overall health below minimum refurbishment threshold (28).")
    elif health_score >= 45:
        reasons.append("Baseline hardware condition supports grade A/B restoration.")

    final_score = round(max(0.0, min(100.0, score)), 1)
    eligible = final_score >= 55.0 and structural_ok
    return {
        "is_eligible": eligible,
        "suitability_score": final_score,
        "cost_ratio": round(cost_ratio, 3),
        "reasons": reasons,
    }
