"""Product registry, validation, CSV I/O, QR, and ownership tests."""
from datetime import date
import io
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.accounts.models import Organization, RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import Product


@pytest.fixture
def prod_env(db):
    org = Organization.objects.create(name="Prod Org", slug="prod-org")
    admin = User.objects.create_superuser(email="p.admin@test.local", password="Password!1", organization=org)
    owner = User.objects.create_user(email="p.owner@test.local", password="Password!1", role=RoleChoices.CUSTOMER, organization=org)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT", expected_lifespan_months=60, avg_replacement_cost=1200)
    mfg = Manufacturer.objects.create(name="Alder Systems", country="USA")
    return {"org": org, "admin": admin, "owner": owner, "cat": cat, "mfg": mfg}


@pytest.mark.django_db
def test_serial_uniqueness_and_date_validation(prod_env):
    client = APIClient()
    client.force_authenticate(user=prod_env["admin"])
    base = {
        "name": "WorkBook 15",
        "category": str(prod_env["cat"].id),
        "manufacturer": str(prod_env["mfg"].id),
        "model_number": "WB-15",
        "serial_number": "SN-UNIQ-1",
        "manufacturing_date": "2024-06-10",
        "purchase_date": "2024-06-01",  # Invalid: before mfg date
    }
    assert client.post("/api/products/items/", base, format="json").status_code == 400

    base["purchase_date"] = "2024-07-01"
    created = client.post("/api/products/items/", base, format="json")
    assert created.status_code == 201

    dup = client.post("/api/products/items/", base, format="json")
    assert dup.status_code == 400


@pytest.mark.django_db
def test_csv_import_export_and_ownership_transfer(prod_env):
    client = APIClient()
    client.force_authenticate(user=prod_env["admin"])
    csv_body = (
        "name,serial_number,category,manufacturer,model_number,manufacturing_date,purchase_date,purchase_price_usd\n"
        "Imported Laptop,SN-CSV-001,Laptops,Alder Systems,IMP-1,2024-03-01,2024-04-01,950\n"
        "Bad Row,,Laptops,Alder Systems,IMP-2,2024-03-01,2024-04-01,950\n"
    ).encode("utf-8")
    upload = SimpleUploadedFile("import.csv", csv_body, content_type="text/csv")
    res = client.post("/api/products/items/import_csv/", {"file": upload}, format="multipart")
    assert res.status_code == 200
    assert res.data["created"] == 1
    assert len(res.data["errors"]) == 1

    product = Product.objects.get(serial_number="SN-CSV-001")
    transfer = client.post(
        f"/api/products/items/{product.id}/transfer_ownership/",
        {"owner_name": "Design Lab B", "transfer_reason": "Internal redeployment"},
        format="json",
    )
    assert transfer.status_code == 201

    export = client.get("/api/products/items/export_csv/")
    assert export.status_code == 200
    assert "SN-CSV-001" in export.content.decode("utf-8")
