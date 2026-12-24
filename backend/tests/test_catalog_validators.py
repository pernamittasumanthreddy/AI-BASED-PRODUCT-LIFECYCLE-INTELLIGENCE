"""Unit tests for dynamic category attribute validator."""
from apps.catalog.validators import validate_custom_attributes


def test_validate_custom_attributes_types():
    schema = {"voltage_rating": "string", "wattage": "number", "waterproof": "boolean"}
    assert validate_custom_attributes({"voltage_rating": "24V", "wattage": 120, "waterproof": True}, schema) == []
    errs = validate_custom_attributes({"voltage_rating": 24, "wattage": True, "waterproof": "yes"}, schema)
    assert len(errs) == 3
