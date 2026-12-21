"""Operations module API tests."""
from datetime import date
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.catalog.models import Manufacturer, ProductCategory
from apps.products.models import LifecycleStage, Product, ProductComponent


@pytest.fixture
def ops_env(db):
    eng = User.objects.create_user(email="ops.eng@test.local", password="Password!1", role=RoleChoices.MAINTENANCE_ENGINEER)
    cat = ProductCategory.objects.create(name="Laptops", slug="laptops", code="LPT", expected_lifespan_months=60, avg_replacement_cost=1100, supports_battery_health=True)
    mfg = Manufacturer.objects.create(name="Kestrel", country="South Korea")
    prod = Product.objects.create(
        product_code="PLI-LPT-88001", name="Kestrel 14", category=cat, manufacturer=mfg,
        model_number="K14", serial_number="SN-OPS-88001", manufacturing_date=date(2023, 5, 1),
        estimated_replacement_cost_usd=1100,
    )
    comp = ProductComponent.objects.create(product=prod, name="Cooling Fan", component_type="Thermal", health_score=42, status="DEGRADED")
    return {"eng": eng, "prod": prod, "comp": comp}


@pytest.mark.django_db
def test_usage_updates_product_and_maintenance_completion_logs_event(ops_env):
    client = APIClient()
    client.force_authenticate(user=ops_env["eng"])
    prod = ops_env["prod"]

    u = client.post("/api/operations/usage/", {
        "product": str(prod.id),
        "daily_usage_hours": 9.5,
        "operating_cycles": 640,
        "usage_intensity": "HEAVY",
        "battery_health_pct": 74.0,
    }, format="json")
    assert u.status_code == 201
    prod.refresh_from_db()
    assert float(prod.latest_battery_health_pct) == 74.0
    assert prod.usage_intensity == "HEAVY"

    m = client.post("/api/operations/maintenance/", {
        "product": str(prod.id),
        "title": "Clean Fan Assembly",
        "priority": "HIGH",
        "status": "SCHEDULED",
    }, format="json")
    assert m.status_code == 201
    done = client.patch(f"/api/operations/maintenance/{m.data['id']}/", {"status": "COMPLETED"}, format="json")
    assert done.status_code == 200
    assert prod.lifecycle_events.filter(stage=LifecycleStage.MAINTENANCE).exists()


@pytest.mark.django_db
def test_component_replacement_restores_component_health(ops_env):
    client = APIClient()
    client.force_authenticate(user=ops_env["eng"])
    comp = ops_env["comp"]
    resp = client.post("/api/operations/replacements/", {
        "product": str(ops_env["prod"].id),
        "component": str(comp.id),
        "component_name": comp.name,
        "cost_usd": 45,
        "old_part_disposition": "RECYCLE",
    }, format="json")
    assert resp.status_code == 201
    comp.refresh_from_db()
    assert float(comp.health_score) >= 95.0
    assert comp.replacement_count == 1
    assert comp.status == "ACTIVE"
