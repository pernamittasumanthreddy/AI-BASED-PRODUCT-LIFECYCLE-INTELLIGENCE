"""Tests for hazardous compliance audit endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.circularity.models import RecyclingFacility, RecyclingRecord
from apps.products.models import Product


@pytest.mark.django_db
def test_hazardous_audit():
    mgr = User.objects.create_user(email="ha@test.local", password="Password!1", role=RoleChoices.SUSTAINABILITY_MANAGER)
    cat = ProductCategory.objects.create(name="Batteries", slug="batteries", code="BAT")
    mfg = Manufacturer.objects.create(name="OEM", country="Japan")
    fac = RecyclingFacility.objects.create(name="SafeLab", city="Osaka", country="Japan", accepts_hazardous=True)
    p = Product.objects.create(product_code="HA-1", name="Pack", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-HA1", manufacturing_date=date(2022, 1, 1))
    RecyclingRecord.objects.create(product=p, facility=fac, contains_hazardous_materials=True, hazardous_handling_verified=True, total_weight_kg=2, recovered_material_kg=1.5)
    RecyclingRecord.objects.create(product=p, facility=fac, contains_hazardous_materials=True, hazardous_handling_verified=False, total_weight_kg=2, recovered_material_kg=1.5)

    client = APIClient()
    client.force_authenticate(user=mgr)
    resp = client.get("/api/circularity/recycling/hazardous_audit/")
    assert resp.status_code == 200
    assert resp.data["total_hazardous_records"] == 2
    assert resp.data["verified_count"] == 1
    assert resp.data["unverified_count"] == 1
    assert resp.data["compliance_rate_pct"] == 50.0
