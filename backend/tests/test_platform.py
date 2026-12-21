"""Comprehensive backend test suite covering auth, RBAC, lifecycle, QR, ML, recommendations, hazardous guardrails, and reports."""
from datetime import date
import pytest
from django.conf import settings
from rest_framework.test import APIClient

from apps.accounts.models import Organization, RoleChoices, User
from apps.catalog.models import Manufacturer, Material, ProductCategory
from apps.circularity.models import RecyclingFacility
from apps.products.models import LifecycleStage, Product, ProductComponent
from ml_engine.health_engine import calculate_health_score
from ml_engine.predictor import predict_lifecycle
from ml_engine.recommendation_engine import generate_recommendation


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def setup_data(db):
    org = Organization.objects.create(name="Test Circular Org", slug="test-circular-org")
    admin = User.objects.create_superuser(email="super@test.local", password="StrongPassword!1", first_name="Super", last_name="Admin", organization=org)
    owner = User.objects.create_user(email="owner@test.local", password="StrongPassword!1", role=RoleChoices.CUSTOMER, first_name="Alice", last_name="Owner", organization=org)
    engineer = User.objects.create_user(email="eng@test.local", password="StrongPassword!1", role=RoleChoices.MAINTENANCE_ENGINEER, first_name="Bob", last_name="Eng", organization=org)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT", expected_lifespan_months=60, avg_replacement_cost=1200, avg_embodied_co2_kg=280, supports_battery_health=True)
    mfg = Manufacturer.objects.create(name="NordicWorks", country="Sweden")
    haz_mat = Material.objects.create(name="Lithium Cell", code="LI-TST", is_hazardous=True, recyclability="SPECIALIZED")
    non_haz_fac = RecyclingFacility.objects.create(name="Basic Facility", city="Berlin", country="Germany", accepts_hazardous=False)
    haz_fac = RecyclingFacility.objects.create(name="Cert Haz Facility", city="Munich", country="Germany", accepts_hazardous=True)
    product = Product.objects.create(
        product_code="PLI-LPT-90001",
        name="TestBook 14",
        category=cat,
        manufacturer=mfg,
        organization=org,
        owner=owner,
        model_number="TB-14",
        serial_number="SN-TEST-90001",
        manufacturing_date=date(2024, 1, 10),
        purchase_date=date(2024, 2, 1),
        estimated_replacement_cost_usd=1200,
    )
    ProductComponent.objects.create(product=product, name="Battery", component_type="Battery", material=haz_mat, is_hazardous=True, health_score=55, replacement_cost_usd=160)
    return {"org": org, "admin": admin, "owner": owner, "engineer": engineer, "cat": cat, "mfg": mfg, "product": product, "non_haz_fac": non_haz_fac, "haz_fac": haz_fac}


def test_transparent_health_engine():
    result = calculate_health_score(
        age_months=18, expected_lifespan_months=60, usage_intensity="MODERATE",
        repair_count=0, maintenance_count=2, component_health_avg=88,
        physical_condition="GOOD", failure_count=0, battery_health_pct=86,
    )
    assert 65 <= result["overall_score"] <= 100
    assert result["grade"] in ("EXCELLENT", "GOOD")
    assert "component_condition" in result["factor_breakdown"]
    assert "battery_health" in result["factor_breakdown"]


def test_recommendation_engine_repair_and_recycle():
    rec_repair = generate_recommendation(
        health_score=64, rul_months=26, failure_risk_level="MEDIUM",
        estimated_repair_cost_usd=160, replacement_cost_usd=1200, embodied_co2_kg=280,
        degraded_components=[{"name": "Battery", "health": 50, "cost": 160}],
        has_hazardous_materials=True, all_parts_available=True,
    )
    assert rec_repair["action"] in ("REPLACE_COMPONENT", "REPAIR")
    assert rec_repair["net_savings_if_repaired_usd"] == 1040

    rec_recycle = generate_recommendation(
        health_score=22, rul_months=3, failure_risk_level="CRITICAL",
        estimated_repair_cost_usd=900, replacement_cost_usd=1200, embodied_co2_kg=280,
        degraded_components=[], has_hazardous_materials=True, all_parts_available=False,
    )
    assert rec_recycle["action"] == "RECYCLE"


def test_local_ml_inference_executes():
    out = predict_lifecycle(
        {
            "category": "Laptops", "age_months": 24, "daily_usage_hours": 7.5,
            "usage_intensity_score": 2, "operating_cycles": 680, "repair_count": 1,
            "maintenance_frequency_per_year": 1.5, "component_condition_avg": 78,
            "failure_history_count": 0, "avg_temperature_c": 46, "battery_health_pct": 82,
            "physical_condition_score": 80, "expected_lifespan_months": 60,
        },
        settings.ML_MODELS_DIR,
    )
    assert out["predicted_remaining_useful_life_months"] > 0
    assert out["failure_risk_level"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL")
    assert len(out["all_regressor_estimates"]) == 3


@pytest.mark.django_db
def test_auth_login_and_rbac(api_client, setup_data):
    resp = api_client.post("/api/auth/login/", {"email": "owner@test.local", "password": "StrongPassword!1"}, format="json")
    assert resp.status_code == 200
    assert "access" in resp.data

    # Customer cannot access admin users endpoint
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
    forbidden = api_client.get("/api/auth/users/")
    assert forbidden.status_code == 403

    # Health check confirms offline mode
    health = api_client.get("/api/audit/health/")
    assert health.status_code == 200
    assert health.data["external_apis"] is False


@pytest.mark.django_db
def test_product_qr_lifecycle_and_hazardous_guardrail(api_client, setup_data):
    api_client.force_authenticate(user=setup_data["admin"])
    product = setup_data["product"]

    # QR PNG generation locally
    qr_resp = api_client.get(f"/api/products/items/{product.id}/qrcode/")
    assert qr_resp.status_code == 200
    assert qr_resp["Content-Type"] == "image/png"

    # Append lifecycle event updates product status
    ev = api_client.post("/api/products/lifecycle-events/", {
        "product": str(product.id),
        "stage": LifecycleStage.MAINTENANCE,
        "title": "Thermal Service",
    }, format="json")
    assert ev.status_code == 201
    product.refresh_from_db()
    assert product.lifecycle_status == LifecycleStage.MAINTENANCE

    # Hazardous guardrail blocks non-certified facility
    blocked = api_client.post("/api/circularity/recycling/", {
        "product": str(product.id),
        "facility": str(setup_data["non_haz_fac"].id),
        "disposition_type": "RECYCLED",
        "total_weight_kg": 1.8,
        "recovered_material_kg": 1.4,
    }, format="json")
    assert blocked.status_code == 400

    # Certified facility succeeds
    allowed = api_client.post("/api/circularity/recycling/", {
        "product": str(product.id),
        "facility": str(setup_data["haz_fac"].id),
        "disposition_type": "HAZARDOUS_TREATMENT",
        "total_weight_kg": 1.8,
        "recovered_material_kg": 1.5,
        "hazardous_handling_verified": True,
    }, format="json")
    assert allowed.status_code == 201


@pytest.mark.django_db
def test_pdf_and_csv_report_generation(api_client, setup_data):
    api_client.force_authenticate(user=setup_data["admin"])
    pdf_resp = api_client.post("/api/analytics/reports/generate/", {"report_type": "SUSTAINABILITY", "file_format": "PDF"}, format="json")
    assert pdf_resp.status_code == 200
    assert pdf_resp["Content-Type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")

    csv_resp = api_client.post("/api/analytics/reports/generate/", {"report_type": "LIFECYCLE_SUMMARY", "file_format": "CSV"}, format="json")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp["Content-Type"]
