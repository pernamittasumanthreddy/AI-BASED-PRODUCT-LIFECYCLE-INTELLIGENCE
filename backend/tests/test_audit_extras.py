"""Tests for audit log CSV export and diagnostics endpoints."""
import pytest
from rest_framework.test import APIClient
from apps.accounts.models import RoleChoices, User
from apps.audit.services import log_audit_event


@pytest.mark.django_db
def test_audit_csv_export_rbac():
    cust = User.objects.create_user(email="ae.c@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    admin = User.objects.create_superuser(email="ae.a@test.local", password="Password!1")
    log_audit_event(admin, "DEMO_EXPORT", "System", "1", "=1+1 check")

    client = APIClient()
    client.force_authenticate(user=cust)
    assert client.get("/api/audit/logs/export_csv/").status_code == 403

    client.force_authenticate(user=admin)
    resp = client.get("/api/audit/logs/export_csv/")
    assert resp.status_code == 200
    assert "text/csv" in resp["Content-Type"]
    assert "'=1+1 check" in resp.content.decode("utf-8")
    diag = client.get("/api/audit/diagnostics/")
    assert diag.status_code == 200
    assert diag.data["external_apis"] is False
