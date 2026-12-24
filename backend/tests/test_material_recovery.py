"""Tests for component-level material recovery estimator."""
from datetime import date
import pytest

from apps.catalog.models import Manufacturer, Material, ProductCategory
from apps.catalog.recovery import estimate_component_recovery
from apps.products.models import Product, ProductComponent


@pytest.mark.django_db
def test_estimate_component_recovery():
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Sweden")
    cu = Material.objects.create(name="Copper", code="CU-EST", recovery_rate_pct=90, recovery_value_per_kg_usd=10, co2_saved_per_kg_recycled=4)
    p = Product.objects.create(product_code="RC-1", name="Test", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-RC1", manufacturing_date=date(2024, 1, 1))
    ProductComponent.objects.create(product=p, name="Heatsink", component_type="Thermal", material=cu, weight_grams=500, is_hazardous=False)
    est = estimate_component_recovery(p.components.select_related("material"))
    assert est["total_mass_kg"] == 0.5
    assert est["estimated_recoverable_kg"] == 0.45
    assert est["estimated_value_usd"] == 4.5
    assert est["is_estimate"] is True
