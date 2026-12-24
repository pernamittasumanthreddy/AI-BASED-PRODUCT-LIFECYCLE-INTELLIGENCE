"""Unit tests for component recycling manifest builder."""
from types import SimpleNamespace
from apps.circularity.manifest import build_recycling_manifest


def test_build_recycling_manifest():
    comps = [
        SimpleNamespace(name="Battery", component_type="Battery", weight_grams=300, health_score=50, is_hazardous=True, is_reusable=False, is_recyclable=True),
        SimpleNamespace(name="RAM", component_type="Memory", weight_grams=40, health_score=90, is_hazardous=False, is_reusable=True, is_recyclable=True),
        SimpleNamespace(name="Shell", component_type="Enclosure", weight_grams=600, health_score=40, is_hazardous=False, is_reusable=False, is_recyclable=True),
        SimpleNamespace(name="Gasket", component_type="Seal", weight_grams=10, health_score=10, is_hazardous=False, is_reusable=False, is_recyclable=False),
    ]
    m = build_recycling_manifest(comps)
    assert m["requires_hazardous_facility"] is True
    assert m["counts"] == {"reuse_harvest": 1, "standard_recycling": 1, "hazardous_specialized": 1, "controlled_disposal": 1}
