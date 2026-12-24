"""Tests for manufacturing provenance summary endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product


@pytest.mark.django_db
def test_provenance_summary():
    admin = User.objects.create_superuser(email="prov@test.local", password="Password!1")
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    se = Manufacturer.objects.create(name="NordicWorks", country="Sweden")
    de = Manufacturer.objects.create(name="Helios", country="Germany")
    Product.objects.create(product_code="PV-1", name="A", category=cat, manufacturer=se, model_number="M1", serial_number="SN-PV1", manufacturing_date=date(2024, 1, 1))
    Product.objects.create(product_code="PV-2", name="B", category=cat, manufacturer=se, model_number="M1", serial_number="SN-PV2", manufacturing_date=date(2024, 1, 1))
    Product.objects.create(product_code="PV-3", name="C", category=cat, manufacturer=de, model_number="M2", serial_number="SN-PV3", manufacturing_date=date(2024, 1, 1))

    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get("/api/products/items/provenance_summary/")
    assert resp.status_code == 200
    assert resp.data["by_country"][0]["manufacturer__country"] == "Sweden"
    assert resp.data["by_country"][0]["count"] == 2
