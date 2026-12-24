"""Component-wise recycling classification and safety manifest builder."""


def build_recycling_manifest(components) -> dict:
    buckets = {
        "reuse_harvest": [],
        "standard_recycling": [],
        "hazardous_specialized": [],
        "controlled_disposal": [],
    }
    for c in components:
        entry = {"name": c.name, "component_type": c.component_type, "weight_grams": float(c.weight_grams or 0), "health_score": float(c.health_score or 0)}
        if c.is_hazardous:
            buckets["hazardous_specialized"].append(entry)
        elif c.is_reusable and float(c.health_score or 0) >= 65:
            buckets["reuse_harvest"].append(entry)
        elif c.is_recyclable:
            buckets["standard_recycling"].append(entry)
        else:
            buckets["controlled_disposal"].append(entry)

    return {
        "requires_hazardous_facility": len(buckets["hazardous_specialized"]) > 0,
        "counts": {k: len(v) for k, v in buckets.items()},
        "buckets": buckets,
    }
