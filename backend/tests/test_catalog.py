"""Catalog API tests: categories, manufacturers, and materials."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, Material, ProductCategory


@pytest.fixture
def catalog_users(db):
    admin = User.objects.create_superuser(email="cat.admin@test.local", password="Password!1")
    owner = User.objects.create_user(email="cat.owner@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    return admin, owner


@pytest.mark.django_db
def test_category_creation_is_admin_only(catalog_users):
    admin, owner = catalog_users
    client = APIClient()
    payload = {"name": "Solar Inverters", "slug": "solar-inverters", "code": "SOL", "expected_lifespan_months": 120}

    client.force_authenticate(user=owner)
    assert client.post("/api/catalog/categories/", payload, format="json").status_code == 403

    client.force_authenticate(user=admin)
    resp = client.post("/api/catalog/categories/", payload, format="json")
    assert resp.status_code == 201
    assert ProductCategory.objects.filter(code="SOL").exists()


@pytest.mark.django_db
def test_material_hazardous_filtering_and_manufacturer_search(catalog_users):
    admin, owner = catalog_users
    Material.objects.create(name="Recycled Aluminum", code="ALU-T", is_hazardous=False, recyclability="HIGH")
    Material.objects.create(name="Lead Solder", code="PB-T", is_hazardous=True, recyclability="SPECIALIZED")
    Manufacturer.objects.create(name="Helios Systems", country="Germany", repairability_index=8.5)
    Manufacturer.objects.create(name="NordicWorks", country="Sweden", repairability_index=9.0)

    client = APIClient()
    client.force_authenticate(user=owner)

    haz = client.get("/api/catalog/materials/?is_hazardous=true")
    assert haz.status_code == 200
    assert haz.data["count"] == 1
    assert haz.data["results"][0]["code"] == "PB-T"

    mfg = client.get("/api/catalog/manufacturers/?search=Helios")
    assert mfg.status_code == 200
    assert mfg.data["count"] == 1
