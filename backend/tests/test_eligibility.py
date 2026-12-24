"""Unit tests for refurbishment eligibility scorer."""
from apps.circularity.eligibility import evaluate_refurbishment_eligibility


def test_refurbishment_eligibility_cases():
    good = evaluate_refurbishment_eligibility(58, 250, 1200, parts_available=True, structural_ok=True)
    assert good["is_eligible"] is True
    assert good["suitability_score"] >= 80

    bad = evaluate_refurbishment_eligibility(20, 900, 1200, parts_available=False, structural_ok=False)
    assert bad["is_eligible"] is False
