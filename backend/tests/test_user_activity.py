"""Tests for user activation/deactivation and personal activity history."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.audit.services import log_audit_event


@pytest.mark.django_db
def test_activate_deactivate_and_self_guard():
    admin = User.objects.create_superuser(email="act.a@test.local", password="Password!1")
    target = User.objects.create_user(email="act.u@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    client = APIClient()
    client.force_authenticate(user=admin)

    assert client.post(f"/api/auth/users/{admin.id}/deactivate/").status_code == 400
    assert client.post(f"/api/auth/users/{target.id}/deactivate/").status_code == 200
    target.refresh_from_db()
    assert target.is_active is False

    assert client.post(f"/api/auth/users/{target.id}/activate/").status_code == 200
    target.refresh_from_db()
    assert target.is_active is True


@pytest.mark.django_db
def test_user_activity_scoped_to_self():
    u1 = User.objects.create_user(email="a1@test.local", password="Password!1")
    u2 = User.objects.create_user(email="a2@test.local", password="Password!1")
    log_audit_event(u1, "USER_LOGIN", "User", str(u1.id), "u1 login")
    log_audit_event(u2, "USER_LOGIN", "User", str(u2.id), "u2 login")

    client = APIClient()
    client.force_authenticate(user=u1)
    resp = client.get("/api/auth/me/activity/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
