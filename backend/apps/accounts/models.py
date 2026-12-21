"""Normalized Organization, Role, and custom User models with lockout tracking."""
from datetime import timedelta
import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class RoleChoices(models.TextChoices):
    SUPER_ADMIN = "SUPER_ADMIN", "Super Administrator"
    ORG_ADMIN = "ORG_ADMIN", "Organization Administrator"
    MAINTENANCE_ENGINEER = "MAINTENANCE_ENGINEER", "Maintenance Engineer"
    SUSTAINABILITY_MANAGER = "SUSTAINABILITY_MANAGER", "Sustainability Manager"
    CUSTOMER = "CUSTOMER", "Customer / Product Owner"


class Organization(models.Model):
    """Tenant organization owning manufactured, serviced, or recycled assets."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=180, unique=True)
    slug = models.SlugField(max_length=180, unique=True)
    industry = models.CharField(max_length=120, default="Electronics & Hardware")
    country = models.CharField(max_length=100, default="Global")
    city = models.CharField(max_length=100, blank=True)
    contact_email = models.EmailField(blank=True)
    sustainability_target_pct = models.DecimalField(max_digits=5, decimal_places=2, default=75.00)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, username=extra_fields.pop("username", email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", RoleChoices.SUPER_ADMIN)
        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom platform user authenticated via email and governed by explicit RBAC roles."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    role = models.CharField(
        max_length=32,
        choices=RoleChoices.choices,
        default=RoleChoices.CUSTOMER,
        db_index=True,
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )
    job_title = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    specialization = models.CharField(max_length=160, blank=True)
    preferred_theme = models.CharField(
        max_length=10,
        choices=[("light", "Light"), ("dark", "Dark")],
        default="light",
    )
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_active_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        ordering = ["email"]

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.email} ({self.get_role_display()})"

    @property
    def is_locked(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())

    def record_failed_login(self, max_attempts: int = 5, lockout_minutes: int = 15) -> None:
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= max_attempts:
            self.locked_until = timezone.now() + timedelta(minutes=lockout_minutes)
        self.save(update_fields=["failed_login_attempts", "locked_until"])

    def reset_login_attempts(self) -> None:
        self.failed_login_attempts = 0
        self.locked_until = None
        self.last_active_at = timezone.now()
        self.save(update_fields=["failed_login_attempts", "locked_until", "last_active_at"])
