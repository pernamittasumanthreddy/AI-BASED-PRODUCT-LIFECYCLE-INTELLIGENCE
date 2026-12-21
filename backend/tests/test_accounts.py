"""Authentication, login lockout, profile, and RBAC tests."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, RoleChoices, User


@pytest.fixture
def accounts_env(db):
    org = Organization.objects.create(name="North Star Hardware", slug="north-star-hw")
    super_admin = User.objects.create_superuser(
        email="super.acc@test.local", password="ValidPassword!1", first_name="S", last_name="Admin", organization=org
    )
    org_admin = User.objects.create_user(
        email="org.acc@test.local", password="ValidPassword!1", role=RoleChoices.ORG_ADMIN, organization=org
    )
    customer = User.objects.create_user(
        email="cust.acc@test.local", password="ValidPassword!1", role=RoleChoices.CUSTOMER, organization=org
    )
    return {"org": org, "super_admin": super_admin, "org_admin": org_admin, "customer": customer}


@pytest.mark.django_db
def test_register_creates_customer_account(accounts_env):
    client = APIClient()
    resp = client.post(
        "/api/auth/register/",
        {
            "email": "newowner@test.local",
            "first_name": "New",
            "last_name": "Owner",
            "password": "SafePassword!23",
            "password_confirm": "SafePassword!23",
            "organization_name": "Campus Lab",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["user"]["role"] == RoleChoices.CUSTOMER
    assert "access" in resp.data


@pytest.mark.django_db
def test_register_rejects_mismatched_passwords(accounts_env):
    client = APIClient()
    resp = client.post(
        "/api/auth/register/",
        {
            "email": "mismatch@test.local",
            "first_name": "Bad",
            "last_name": "Pass",
            "password": "SafePassword!23",
            "password_confirm": "Different!99",
        },
        format="json",
    )
    assert resp.status_code == 400


@pytest.mark.django_db
def test_login_lockout_after_five_failures(accounts_env):
    client = APIClient()
    for _ in range(5):
        r = client.post("/api/auth/login/", {"email": "cust.acc@test.local", "password": "wrong"}, format="json")
        assert r.status_code == 400
    user = User.objects.get(email="cust.acc@test.local")
    assert user.is_locked is True
    blocked = client.post("/api/auth/login/", {"email": "cust.acc@test.local", "password": "ValidPassword!1"}, format="json")
    assert blocked.status_code == 400


@pytest.mark.django_db
def test_rbac_user_management_permissions(accounts_env):
    client = APIClient()
    client.force_authenticate(user=accounts_env["customer"])
    assert client.get("/api/auth/users/").status_code == 403

    client.force_authenticate(user=accounts_env["org_admin"])
    assert client.get("/api/auth/users/").status_code == 200

    client.force_authenticate(user=accounts_env["super_admin"])
    assert client.post(
        "/api/auth/organizations/",
        {"name": "Second Org", "slug": "second-org", "country": "Sweden"},
        format="json",
    ).status_code == 201


@pytest.mark.django_db
def test_change_password_and_profile_update(accounts_env):
    client = APIClient()
    client.force_authenticate(user=accounts_env["customer"])
    upd = client.patch("/api/auth/me/", {"job_title": "Asset Owner", "preferred_theme": "dark"}, format="json")
    assert upd.status_code == 200
    assert upd.data["preferred_theme"] == "dark"

    bad = client.post("/api/auth/change-password/", {"current_password": "nope", "new_password": "NewPassword!9"}, format="json")
    assert bad.status_code == 400

    ok = client.post(
        "/api/auth/change-password/",
        {"current_password": "ValidPassword!1", "new_password": "NewPassword!9"},
        format="json",
    )
    assert ok.status_code == 200
