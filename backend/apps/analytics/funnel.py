"""Ordered 13-stage lifecycle funnel aggregation helper."""
from apps.products.models import LifecycleStage


def build_lifecycle_funnel(stage_counts: dict[str, int]) -> list[dict]:
    total = sum(stage_counts.values()) or 1
    out = []
    for idx, (key, label) in enumerate(LifecycleStage.choices, start=1):
        count = int(stage_counts.get(key, 0))
        out.append({
            "order": idx,
            "stage": key,
            "label": label,
            "count": count,
            "share_pct": round(count / total * 100.0, 1) if sum(stage_counts.values()) else 0.0,
        })
    return out
