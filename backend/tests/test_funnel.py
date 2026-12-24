"""Unit tests for lifecycle funnel ordering."""
from apps.analytics.funnel import build_lifecycle_funnel


def test_build_lifecycle_funnel_order():
    funnel = build_lifecycle_funnel({"ACTIVE_USAGE": 3, "RECYCLING": 1})
    assert len(funnel) == 13
    assert funnel[0]["stage"] == "RAW_MATERIAL_SOURCING"
    assert funnel[6]["stage"] == "ACTIVE_USAGE"
    assert funnel[6]["share_pct"] == 75.0
    assert funnel[-1]["stage"] == "FINAL_DISPOSAL"
