"""Tests for component dependency tree builder and endpoint."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product, ProductComponent


@pytest.mark.django_db
def test_dependency_tree_endpoint():
    admin = User.objects.create_superuser(email="dep@test.local", password="Password!1")
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Germany")
    p = Product.objects.create(
        product_code="DEP-1", name="DepBook", category=cat, manufacturer=mfg,
        model_number="D1", serial_number="SN-DEP-1", manufacturing_date=date(2024, 1, 1),
    )
    board = ProductComponent.objects.create(product=p, name="Mainboard", component_type="PCB", health_score=85)
    ProductComponent.objects.create(product=p, name="Battery", component_type="Battery", depends_on=board, is_hazardous=True, health_score=62)

    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get(f"/api/products/items/{p.id}/dependency_tree/")
    assert resp.status_code == 200
    assert len(resp.data["tree"]) == 1
    assert resp.data["tree"][0]["name"] == "Mainboard"
    assert resp.data["tree"][0]["dependents"][0]["name"] == "Battery"
