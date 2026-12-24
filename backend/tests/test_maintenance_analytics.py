"""Tests for overdue maintenance endpoint."""
from datetime import date, timedelta
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.operations.models import MaintenanceRecord
from apps.products.models import Product


@pytest.mark.django_db
def test_overdue_maintenance_endpoint():
    eng = User.objects.create_user(email="ov.e@test.local", password="Password!1", role=RoleChoices.MAINTENANCE_ENGINEER)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Germany")
    p = Product.objects.create(product_code="OV-1", name="P1", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-OV1", manufacturing_date=date(2024, 1, 1))
    MaintenanceRecord.objects.create(product=p, title="Late Check", status="SCHEDULED", scheduled_date=date.today() - timedelta(days=5))
    MaintenanceRecord.objects.create(product=p, title="Future Check", status="SCHEDULED", scheduled_date=date.today() + timedelta(days=10))

    client = APIClient()
    client.force_authenticate(user=eng)
    resp = client.get("/api/operations/maintenance/overdue/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
    assert resp.data["results"][0]["title"] == "Late Check"
    rem = client.get("/api/operations/maintenance/reminders/?days=14")
    assert rem.status_code == 200
    assert rem.data["count"] == 1
    assert rem.data["results"][0]["title"] == "Future Check"
