"""Analytics, 5 role dashboards, and report generation tests."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User


@pytest.mark.django_db
def test_public_overview_allows_anonymous_access():
    client = APIClient()
    resp = client.get("/api/analytics/public-overview/")
    assert resp.status_code == 200
    assert "total_products" in resp.data
    assert "trained_models_count" in resp.data


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role,expected_key",
    [
        (RoleChoices.SUPER_ADMIN, "lifecycle_distribution"),
        (RoleChoices.ORG_ADMIN, "lifecycle_distribution"),
        (RoleChoices.MAINTENANCE_ENGINEER, "critical_queue"),
        (RoleChoices.SUSTAINABILITY_MANAGER, "disposition_chart"),
        (RoleChoices.CUSTOMER, "products"),
    ],
)
def test_each_role_receives_distinct_dashboard(db, role, expected_key):
    user = User.objects.create_user(email=f"{role.lower()}@dash.test", password="Password!1", role=role)
    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.get("/api/analytics/dashboard/")
    assert resp.status_code == 200
    assert resp.data["role"] == role
    assert expected_key in resp.data


@pytest.mark.django_db
def test_report_rejects_invalid_format(db):
    user = User.objects.create_superuser(email="rep.admin@test.local", password="Password!1")
    client = APIClient()
    client.force_authenticate(user=user)
    bad = client.post("/api/analytics/reports/generate/", {"report_type": "LIFECYCLE_SUMMARY", "file_format": "XLSX"}, format="json")
    assert bad.status_code == 400
