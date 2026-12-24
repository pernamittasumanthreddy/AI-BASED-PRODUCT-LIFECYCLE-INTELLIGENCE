"""Tests for warranty alert classification helper and REST endpoint."""
from datetime import date, timedelta
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product
from apps.products.warranty import classify_warranty_alerts


@pytest.mark.django_db
def test_classify_warranty_alerts():
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="TestOEM", country="Germany")
    today = date.today()
    Product.objects.create(
        product_code="W-1", name="Expired Unit", category=cat, manufacturer=mfg,
        model_number="M1", serial_number="SN-W1", manufacturing_date=today - timedelta(days=800),
        warranty_expiry=today - timedelta(days=10),
    )
    Product.objects.create(
        product_code="W-2", name="Soon Unit", category=cat, manufacturer=mfg,
        model_number="M2", serial_number="SN-W2", manufacturing_date=today - timedelta(days=340),
        warranty_expiry=today + timedelta(days=25),
    )
    Product.objects.create(
        product_code="W-3", name="Safe Unit", category=cat, manufacturer=mfg,
        model_number="M3", serial_number="SN-W3", manufacturing_date=today - timedelta(days=30),
        warranty_expiry=today + timedelta(days=300),
    )
    result = classify_warranty_alerts(Product.objects.all(), days_ahead=90)
    assert result["expired_count"] == 1
    assert result["expiring_soon_count"] == 1

    admin = User.objects.create_superuser(email="war@test.local", password="Password!1")
    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get("/api/products/items/warranty_alerts/?days=60")
    assert resp.status_code == 200
    assert resp.data["expired_count"] == 1
    assert resp.data["expiring_soon_count"] == 1
