"""Tests for repair cost summary endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.operations.models import RepairRecord
from apps.products.models import Product


@pytest.mark.django_db
def test_repair_cost_summary():
    eng = User.objects.create_user(email="rep.e@test.local", password="Password!1", role=RoleChoices.MAINTENANCE_ENGINEER)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Germany")
    p = Product.objects.create(product_code="RP-1", name="P1", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-RP1", manufacturing_date=date(2024, 1, 1))
    RepairRecord.objects.create(product=p, fault_summary="Fan", action_taken="Swap", severity="MINOR", repair_cost_usd=60, downtime_hours=2, warranty_covered=True)
    RepairRecord.objects.create(product=p, fault_summary="Board", action_taken="Repair", severity="MAJOR", repair_cost_usd=240, downtime_hours=12, warranty_covered=False)

    client = APIClient()
    client.force_authenticate(user=eng)
    resp = client.get("/api/operations/repairs/cost_summary/")
    assert resp.status_code == 200
    assert resp.data["total_repairs"] == 2
    assert resp.data["total_cost_usd"] == 300.0
    assert resp.data["warranty_covered_count"] == 1
    dt = client.get("/api/operations/repairs/downtime_summary/")
    assert dt.status_code == 200
    assert dt.data["total_downtime_hours"] == 14.0
    assert dt.data["avg_downtime_hours"] == 7.0
