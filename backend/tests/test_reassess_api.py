"""Tests for batch high-risk reassessment endpoint."""
import pytest
from rest_framework.test import APIClient
from apps.accounts.models import RoleChoices, User


@pytest.mark.django_db
def test_reassess_high_risk_rbac_and_run():
    cust = User.objects.create_user(email="rh.c@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    admin = User.objects.create_superuser(email="rh.a@test.local", password="Password!1")
    client = APIClient()

    client.force_authenticate(user=cust)
    assert client.post("/api/intelligence/reassess_high_risk/").status_code == 403

    client.force_authenticate(user=admin)
    resp = client.post("/api/intelligence/reassess_high_risk/")
    assert resp.status_code == 200
    assert "reassessed" in resp.data
