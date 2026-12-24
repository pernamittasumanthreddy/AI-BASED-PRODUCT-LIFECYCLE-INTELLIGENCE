"""Tests for per-product lifecycle history CSV export."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import LifecycleStage, Product, ProductLifecycleEvent


@pytest.mark.django_db
def test_export_lifecycle_csv():
    admin = User.objects.create_superuser(email="exp@test.local", password="Password!1")
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Sweden")
    product = Product.objects.create(
        product_code="PLI-EXP-1", name="ExportBook", category=cat, manufacturer=mfg,
        model_number="EB1", serial_number="SN-EXP-1", manufacturing_date=date(2024, 1, 1),
    )
    ProductLifecycleEvent.objects.create(
        product=product, stage=LifecycleStage.QUALITY_INSPECTION,
        event_date=date(2024, 1, 5), title="Factory QA Passed", location="Gothenburg",
    )
    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get(f"/api/products/items/{product.id}/export_lifecycle_csv/")
    assert resp.status_code == 200
    assert "text/csv" in resp["Content-Type"]
    text = resp.content.decode("utf-8")
    assert "Factory QA Passed" in text
    assert "Quality Inspection" in text
