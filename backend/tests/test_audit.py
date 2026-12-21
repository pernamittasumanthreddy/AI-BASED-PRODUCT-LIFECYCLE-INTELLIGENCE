"""Audit log permission and notification isolation tests."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import RoleChoices, User
from apps.audit.services import create_notification, log_audit_event


@pytest.mark.django_db
def test_notification_isolation_and_mark_all_read():
    u1 = User.objects.create_user(email="n1@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    u2 = User.objects.create_user(email="n2@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    create_notification(u1, "Alert 1", "Body 1")
    create_notification(u1, "Alert 2", "Body 2")
    create_notification(u2, "Private", "Should not leak")

    client = APIClient()
    client.force_authenticate(user=u1)
    assert client.get("/api/audit/notifications/unread_count/").data["unread"] == 2
    assert client.get("/api/audit/notifications/").data["count"] == 2

    client.post("/api/audit/notifications/mark_all_read/")
    assert client.get("/api/audit/notifications/unread_count/").data["unread"] == 0


@pytest.mark.django_db
def test_audit_logs_restricted_to_admins():
    customer = User.objects.create_user(email="aud.c@test.local", password="Password!1", role=RoleChoices.CUSTOMER)
    admin = User.objects.create_superuser(email="aud.a@test.local", password="Password!1")
    log_audit_event(admin, "TEST_ACTION", "System", "1", "Sample audit event")

    client = APIClient()
    client.force_authenticate(user=customer)
    assert client.get("/api/audit/logs/").status_code == 403

    client.force_authenticate(user=admin)
    resp = client.get("/api/audit/logs/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
