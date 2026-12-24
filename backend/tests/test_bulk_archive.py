"""Tests for bulk archive RBAC and soft-delete behavior."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product


@pytest.mark.django_db
def test_bulk_archive_rbac_and_execution():
    admin = User.objects.create_superuser(email="ba.a@test.local", password="Password!1")
    cust = User.objects.create_user(email="ba.c@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT")
    mfg = Manufacturer.objects.create(name="OEM", country="Japan")
    p1 = Product.objects.create(product_code="BA-1", name="One", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-BA1", manufacturing_date=date(2024, 1, 1))
    p2 = Product.objects.create(product_code="BA-2", name="Two", category=cat, manufacturer=mfg, model_number="M", serial_number="SN-BA2", manufacturing_date=date(2024, 1, 1))

    client = APIClient()
    client.force_authenticate(user=cust)
    assert client.post("/api/products/items/bulk_archive/", {"ids": [str(p1.id)]}, format="json").status_code == 403

    client.force_authenticate(user=admin)
    resp = client.post("/api/products/items/bulk_archive/", {"ids": [str(p1.id), str(p2.id)]}, format="json")
    assert resp.status_code == 200
    assert resp.data["archived"] == 2
    assert Product.objects.filter(is_archived=True).count() == 2
