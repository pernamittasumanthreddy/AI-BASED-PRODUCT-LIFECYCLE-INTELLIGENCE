"""Bottom-up material recovery estimator based on tracked product components."""


def estimate_component_recovery(components) -> dict:
    total_kg = 0.0
    recoverable_kg = 0.0
    estimated_value_usd = 0.0
    estimated_co2_saved_kg = 0.0
    hazardous_count = 0

    for comp in components:
        mass_kg = float(comp.weight_grams or 0) / 1000.0
        total_kg += mass_kg
        if comp.is_hazardous:
            hazardous_count += 1
        mat = comp.material
        if not mat:
            continue
        rate = float(mat.recovery_rate_pct or 0) / 100.0
        rec_kg = mass_kg * rate
        recoverable_kg += rec_kg
        estimated_value_usd += rec_kg * float(mat.recovery_value_per_kg_usd or 0)
        estimated_co2_saved_kg += rec_kg * float(mat.co2_saved_per_kg_recycled or 0)

    return {
        "total_mass_kg": round(total_kg, 3),
        "estimated_recoverable_kg": round(recoverable_kg, 3),
        "recovery_ratio_pct": round((recoverable_kg / total_kg * 100.0) if total_kg > 0 else 0.0, 1),
        "estimated_value_usd": round(estimated_value_usd, 2),
        "estimated_co2_saved_kg": round(estimated_co2_saved_kg, 2),
        "hazardous_components_count": hazardous_count,
        "is_estimate": True,
    }
