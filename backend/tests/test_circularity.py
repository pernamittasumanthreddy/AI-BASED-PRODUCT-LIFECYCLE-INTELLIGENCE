"""Refurbishment, recycling safety guardrails, and sustainability tests."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, Material, ProductCategory
from apps.circularity.models import RecyclingFacility
from apps.products.models import LifecycleStage, Product, ProductComponent


@pytest.fixture
def circ_env(db):
    mgr = User.objects.create_user(email="circ.mgr@test.local", password="Password!1", role=RoleChoices.SUSTAINABILITY_MANAGER)
    cat = ProductCategory.objects.create(name="Batteries", slug="batteries", code="BAT", expected_lifespan_months=48, avg_replacement_cost=300, avg_embodied_co2_kg=120)
    mfg = Manufacturer.objects.create(name="Solstice Labs", country="Netherlands")
    mat = Material.objects.create(name="NMC Cathode", code="NMC-T", is_hazardous=True, recyclability="SPECIALIZED")
    prod = Product.objects.create(
        product_code="PLI-BAT-77001", name="VoltPack 48V", category=cat, manufacturer=mfg,
        model_number="VP-48", serial_number="SN-CIRC-77001", manufacturing_date=date(2022, 1, 1), weight_kg=3.2,
    )
    ProductComponent.objects.create(product=prod, name="Cell Stack", component_type="Battery", material=mat, is_hazardous=True)
    basic = RecyclingFacility.objects.create(name="Basic Hub", city="Paris", country="France", accepts_hazardous=False)
    certified = RecyclingFacility.objects.create(name="HazCert Hub", city="Munich", country="Germany", accepts_hazardous=True)
    return {"mgr": mgr, "prod": prod, "basic": basic, "certified": certified}


@pytest.mark.django_db
def test_refurbishment_marks_product_reused(circ_env):
    client = APIClient()
    client.force_authenticate(user=circ_env["mgr"])
    prod = circ_env["prod"]
    r = client.post("/api/circularity/refurbishments/", {
        "product": str(prod.id),
        "status": "REUSED",
        "predicted_lifespan_gain_months": 24,
        "post_refurb_health_score": 88,
        "certification_grade": "Grade A",
    }, format="json")
    assert r.status_code == 201
    prod.refresh_from_db()
    assert prod.is_refurbished is True
    assert prod.lifecycle_status == LifecycleStage.REUSE


@pytest.mark.django_db
def test_hazardous_disposal_requires_verified_compliance(circ_env):
    client = APIClient()
    client.force_authenticate(user=circ_env["mgr"])
    prod = circ_env["prod"]

    assert client.post("/api/circularity/recycling/", {
        "product": str(prod.id), "facility": str(circ_env["basic"].id), "disposition_type": "RECYCLED",
    }, format="json").status_code == 400

    assert client.post("/api/circularity/recycling/", {
        "product": str(prod.id), "facility": str(circ_env["certified"].id),
        "disposition_type": "CONTROLLED_DISPOSAL", "hazardous_handling_verified": False,
    }, format="json").status_code == 400

    ok = client.post("/api/circularity/recycling/", {
        "product": str(prod.id), "facility": str(circ_env["certified"].id),
        "disposition_type": "CONTROLLED_DISPOSAL", "hazardous_handling_verified": True,
        "total_weight_kg": 3.2, "recovered_material_kg": 2.1, "estimated_co2_saved_kg": 48.0,
    }, format="json")
    assert ok.status_code == 201

    ov = client.get("/api/circularity/sustainability/overview/")
    assert ov.status_code == 200
    assert ov.data["is_estimate"] is True
