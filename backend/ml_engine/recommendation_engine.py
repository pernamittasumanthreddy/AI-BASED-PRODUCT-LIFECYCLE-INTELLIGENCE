"""
Smart Repair vs Replace vs Refurbish vs Recycle Recommendation Engine.
Produces transparent financial comparisons, environmental trade-offs, and explainable rationale.
"""


def generate_recommendation(
    health_score: float,
    rul_months: float,
    failure_risk_level: str,
    estimated_repair_cost_usd: float,
    replacement_cost_usd: float,
    embodied_co2_kg: float,
    degraded_components: list[dict],
    has_hazardous_materials: bool,
    all_parts_available: bool,
) -> dict:
    replacement_cost = max(replacement_cost_usd, 1.0)
    repair_ratio = estimated_repair_cost_usd / replacement_cost
    estimated_co2_avoided_by_extending = round(embodied_co2_kg * 0.72, 1)
    refurb_cost = round(max(estimated_repair_cost_usd * 1.15, replacement_cost * 0.24), 2)
    refurb_ratio = refurb_cost / replacement_cost

    reasons = []
    if health_score >= 76 and failure_risk_level == "LOW" and not degraded_components:
        action = "CONTINUE_USING"
        action_label = "Continue Using"
        confidence = 0.91
        reasons.append(f"Health score ({health_score:.1f}/100) and LOW failure risk indicate dependable service life.")
        reasons.append(f"Estimated remaining useful life is {rul_months:.1f} months with no degraded components.")
    elif health_score >= 62 and failure_risk_level in ("LOW", "MEDIUM") and not degraded_components:
        action = "SCHEDULE_MAINTENANCE"
        action_label = "Schedule Maintenance"
        confidence = 0.85
        reasons.append("Preventive servicing will stabilize component degradation and extend useful lifespan.")
        reasons.append(f"Routine maintenance avoids premature replacement ({estimated_co2_avoided_by_extending} kg CO₂e estimated savings).")
    elif degraded_components and all_parts_available and repair_ratio <= 0.42 and rul_months >= 10:
        if len(degraded_components) == 1:
            action = "REPLACE_COMPONENT"
            action_label = "Replace Component"
            reasons.append(f"Single degraded component ({degraded_components[0]['name']}) is in stock and modularly replaceable.")
        else:
            action = "REPAIR"
            action_label = "Repair"
            reasons.append(f"Targeted repair of {len(degraded_components)} components costs {repair_ratio*100:.0f}% of replacement.")
        confidence = 0.88
        reasons.append(f"Repair (${estimated_repair_cost_usd:,.0f}) saves ${replacement_cost - estimated_repair_cost_usd:,.0f} vs replacement (${replacement_cost:,.0f}).")
    elif health_score >= 38 and refurb_ratio <= 0.55 and all_parts_available:
        action = "REFURBISH"
        action_label = "Refurbish"
        confidence = 0.82
        reasons.append(f"Refurbishment (${refurb_cost:,.0f}) restores the unit for a secondary lifecycle at {refurb_ratio*100:.0f}% of new cost.")
        reasons.append(f"Estimated avoided embodied emissions: {estimated_co2_avoided_by_extending} kg CO₂e.")
    elif rul_months < 6 or health_score < 28 or (repair_ratio > 0.68 and failure_risk_level == "CRITICAL"):
        action = "RECYCLE"
        action_label = "Recycle"
        confidence = 0.89
        reasons.append(f"Remaining useful life ({rul_months:.1f} mo) and health ({health_score:.1f}/100) make further repair uneconomical.")
        reasons.append(f"Repair/replacement ratio ({repair_ratio*100:.0f}%) exceeds the 65% circular sustainability threshold.")
        if has_hazardous_materials:
            reasons.append("Safety alert: unit contains hazardous components requiring a certified R2v3/e-Stewards facility.")
    else:
        action = "REPLACE_PRODUCT"
        action_label = "Replace Complete Product"
        confidence = 0.78
        reasons.append(f"Elevated repair cost ({repair_ratio*100:.0f}% of new) and {failure_risk_level} risk favor full replacement.")
        reasons.append("Route retired unit into refurbishment evaluation or certified material recycling.")

    return {
        "action": action,
        "action_label": action_label,
        "confidence": confidence,
        "repair_cost_usd": round(estimated_repair_cost_usd, 2),
        "refurbish_cost_usd": refurb_cost,
        "replacement_cost_usd": round(replacement_cost, 2),
        "repair_vs_replace_ratio": round(repair_ratio, 3),
        "net_savings_if_repaired_usd": round(replacement_cost - estimated_repair_cost_usd, 2),
        "estimated_co2_avoided_kg": estimated_co2_avoided_by_extending,
        "reasons": reasons,
        "environmental_note": (
            "Estimated savings assume extending active service avoids ~72% of category embodied manufacturing emissions. "
            "Values are modeled estimates, not audited LCA certificates."
        ),
    }
