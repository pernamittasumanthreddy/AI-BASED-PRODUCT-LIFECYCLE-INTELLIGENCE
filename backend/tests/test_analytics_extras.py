"""Tests for category risk matrix analytics endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product


@pytest.mark.django_db
def test_category_matrix():
    admin = User.objects.create_superuser(email="cm@test.local", password="Password!1")
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Sweden")
    Product.objects.create(product_code="CM-1", name="A", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-CM1", manufacturing_date=date(2024, 1, 1), failure_risk_level="LOW", current_health_score=88)
    Product.objects.create(product_code="CM-2", name="B", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-CM2", manufacturing_date=date(2021, 1, 1), failure_risk_level="CRITICAL", current_health_score=24)

    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get("/api/analytics/category_matrix/")
    assert resp.status_code == 200
    row = resp.data["results"][0]
    assert row["total"] == 2
    assert row["high_risk_pct"] == 50.0
