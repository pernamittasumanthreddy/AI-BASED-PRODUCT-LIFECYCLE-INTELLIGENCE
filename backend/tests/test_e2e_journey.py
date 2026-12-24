"""End-to-end backend integration test covering the complete product lifecycle."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.catalog.models import Manufacturer, Material, ProductCategory
from apps.circularity.models import RecyclingFacility


@pytest.mark.django_db
def test_complete_product_lifecycle_journey():
    org = Organization.objects.create(name="Journey Corp", slug="journey-corp")
    admin = User.objects.create_superuser(email="j@test.local", password="Password!1", organization=org)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT", expected_lifespan_months=60, avg_replacement_cost=1200, avg_embodied_co2_kg=290, supports_battery_health=True)
    mfg = Manufacturer.objects.create(name="NordicWorks", country="Sweden")
    mat = Material.objects.create(name="Li-ion", code="LI-J", is_hazardous=True, recyclability="SPECIALIZED")
    fac = RecyclingFacility.objects.create(name="GreenHub", city="Munich", country="Germany", accepts_hazardous=True)

    client = APIClient()
    client.force_authenticate(user=admin)

    # 1. Register product
    p = client.post("/api/products/items/", {
        "name": "JourneyBook 14", "category": str(cat.id), "manufacturer": str(mfg.id),
        "model_number": "JB-14", "serial_number": "SN-JOURNEY-1",
        "manufacturing_date": "2023-01-10", "purchase_date": "2023-02-01",
    }, format="json")
    assert p.status_code == 201
    pid = p.data["id"]

    # 2. Add hazardous component
    c = client.post("/api/products/components/", {
        "product": pid, "name": "Battery Pack", "component_type": "Battery",
        "material": str(mat.id), "health_score": 48, "is_hazardous": True, "replacement_cost_usd": 140,
    }, format="json")
    assert c.status_code == 201

    # 3. Log usage
    u = client.post("/api/operations/usage/", {
        "product": pid, "daily_usage_hours": 8.0, "operating_cycles": 600,
        "usage_intensity": "MODERATE", "battery_health_pct": 68.0,
    }, format="json")
    assert u.status_code == 201

    # 4. Run full local ML intelligence
    intel = client.post(f"/api/intelligence/product/{pid}/")
    assert intel.status_code == 200
    assert intel.data["prediction"]["predicted_remaining_useful_life_months"] > 0

    # 5. Recycle safely via certified facility
    rec = client.post("/api/circularity/recycling/", {
        "product": pid, "facility": str(fac.id), "disposition_type": "HAZARDOUS_TREATMENT",
        "total_weight_kg": 1.8, "recovered_material_kg": 1.5, "hazardous_handling_verified": True,
    }, format="json")
    assert rec.status_code == 201
    assert client.get(f"/api/products/items/{pid}/").data["lifecycle_status"] == "RECYCLING"
