"""Tests for maintenance effectiveness analytics endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.operations.models import MaintenanceRecord
from apps.products.models import Product


@pytest.mark.django_db
def test_maintenance_effectiveness():
    eng = User.objects.create_user(email="eff.e@test.local", password="Password!1", role=RoleChoices.MAINTENANCE_ENGINEER)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Germany")
    p = Product.objects.create(product_code="EF-1", name="P1", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-EF1", manufacturing_date=date(2024, 1, 1))
    MaintenanceRecord.objects.create(product=p, title="Service 1", status="COMPLETED", cost_usd=100, downtime_hours=2, health_before=60, health_after=76)
    MaintenanceRecord.objects.create(product=p, title="Service 2", status="COMPLETED", cost_usd=150, downtime_hours=4, health_before=70, health_after=82)

    client = APIClient()
    client.force_authenticate(user=eng)
    resp = client.get("/api/operations/maintenance/effectiveness/")
    assert resp.status_code == 200
    assert resp.data["completed_count"] == 2
    assert resp.data["avg_health_gain"] == 14.0
    assert resp.data["total_cost_usd"] == 250.0
    assert resp.data["total_downtime_hours"] == 6.0
