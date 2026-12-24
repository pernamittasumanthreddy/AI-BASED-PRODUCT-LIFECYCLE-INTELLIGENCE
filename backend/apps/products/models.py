"""Core Product, LifecycleEvent (13 stages), Component, MaterialComposition, and Ownership models."""
from datetime import date
import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.accounts.models import Organization
from apps.catalog.models import Manufacturer, Material, ProductCategory


class LifecycleStage(models.TextChoices):
    RAW_MATERIAL_SOURCING = "RAW_MATERIAL_SOURCING", "Raw Material Sourcing"
    COMPONENT_MANUFACTURING = "COMPONENT_MANUFACTURING", "Component Manufacturing"
    PRODUCT_ASSEMBLY = "PRODUCT_ASSEMBLY", "Product Assembly"
    QUALITY_INSPECTION = "QUALITY_INSPECTION", "Quality Inspection"
    DISTRIBUTION = "DISTRIBUTION", "Distribution"
    PURCHASE = "PURCHASE", "Purchase"
    ACTIVE_USAGE = "ACTIVE_USAGE", "Active Usage"
    MAINTENANCE = "MAINTENANCE", "Maintenance"
    REPAIR = "REPAIR", "Repair"
    REFURBISHMENT = "REFURBISHMENT", "Refurbishment"
    REUSE = "REUSE", "Reuse"
    RECYCLING = "RECYCLING", "Recycling"
    FINAL_DISPOSAL = "FINAL_DISPOSAL", "Final Disposal"


class UsageIntensity(models.TextChoices):
    LIGHT = "LIGHT", "Light"
    MODERATE = "MODERATE", "Moderate"
    HEAVY = "HEAVY", "Heavy"
    CONTINUOUS = "CONTINUOUS", "Continuous / Industrial"


class ConditionGrade(models.TextChoices):
    EXCELLENT = "EXCELLENT", "Excellent"
    GOOD = "GOOD", "Good"
    MODERATE = "MODERATE", "Moderate"
    POOR = "POOR", "Poor"
    CRITICAL = "CRITICAL", "Critical"


class Product(models.Model):
    """Master record representing an individual serialized physical product."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=200, db_index=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, related_name="products")
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="owned_products"
    )
    assigned_engineer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_products",
    )
    model_number = models.CharField(max_length=100, db_index=True)
    serial_number = models.CharField(max_length=120, unique=True, db_index=True)
    manufacturing_location = models.CharField(max_length=180, blank=True)
    manufacturing_date = models.DateField()
    purchase_date = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)
    purchase_price_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    estimated_replacement_cost_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    weight_kg = models.DecimalField(max_digits=8, decimal_places=3, default=1.500)
    initial_condition = models.CharField(
        max_length=16, choices=ConditionGrade.choices, default=ConditionGrade.EXCELLENT
    )
    current_condition = models.CharField(
        max_length=16, choices=ConditionGrade.choices, default=ConditionGrade.GOOD, db_index=True
    )
    usage_intensity = models.CharField(
        max_length=16, choices=UsageIntensity.choices, default=UsageIntensity.MODERATE
    )
    lifecycle_status = models.CharField(
        max_length=32, choices=LifecycleStage.choices, default=LifecycleStage.ACTIVE_USAGE, db_index=True
    )
    current_health_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=85.00,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    remaining_useful_life_months = models.DecimalField(max_digits=6, decimal_places=1, default=42.0)
    failure_risk_level = models.CharField(max_length=16, default="LOW", db_index=True)
    failure_probability = models.DecimalField(max_digits=5, decimal_places=4, default=0.0800)
    latest_battery_health_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    custom_attributes = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    is_refurbished = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "lifecycle_status"]),
            models.Index(fields=["current_condition", "failure_risk_level"]),
            models.Index(fields=["organization", "lifecycle_status"], name="products_pr_org_stage_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.product_code} — {self.name} ({self.serial_number})"

    @property
    def age_months(self) -> float:
        ref_date = self.purchase_date or self.manufacturing_date
        days = max(0, (date.today() - ref_date).days)
        return round(days / 30.4375, 1)

    @property
    def warranty_active(self) -> bool:
        return bool(self.warranty_expiry and self.warranty_expiry >= date.today())


class ProductComponent(models.Model):
    """Tracked internal or modular sub-component with dependency mapping and material linkage."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="components")
    name = models.CharField(max_length=150)
    component_type = models.CharField(max_length=80)
    part_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    material = models.ForeignKey(Material, on_delete=models.SET_NULL, null=True, blank=True, related_name="components")
    depends_on = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="dependent_components"
    )
    weight_grams = models.DecimalField(max_digits=10, decimal_places=2, default=120.00)
    health_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=90.00, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    installed_date = models.DateField(default=date.today)
    expected_lifespan_months = models.PositiveIntegerField(default=48)
    replacement_cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=50.00)
    is_replaceable = models.BooleanField(default=True)
    is_reusable = models.BooleanField(default=True)
    is_recyclable = models.BooleanField(default=True)
    is_hazardous = models.BooleanField(default=False)
    is_available_in_stock = models.BooleanField(default=True)
    replacement_count = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "Active"),
            ("DEGRADED", "Degraded"),
            ("REPLACED", "Replaced"),
            ("RECOVERED", "Recovered for Reuse"),
            ("RECYCLED", "Recycled"),
        ],
        default="ACTIVE",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["component_type", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.product.product_code})"


class ProductLifecycleEvent(models.Model):
    """Immutable-style historical timeline record across all 13 lifecycle stages."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="lifecycle_events")
    stage = models.CharField(max_length=32, choices=LifecycleStage.choices, db_index=True)
    event_date = models.DateField(default=date.today, db_index=True)
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=180, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="recorded_events"
    )
    cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-event_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.product.product_code} — {self.get_stage_display()} ({self.event_date})"


class ProductOwnership(models.Model):
    """Chain-of-custody ownership history."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="ownership_history")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="ownership_records"
    )
    owner_name = models.CharField(max_length=160)
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="ownership_records"
    )
    acquired_date = models.DateField(default=date.today)
    released_date = models.DateField(null=True, blank=True)
    transfer_reason = models.CharField(max_length=180, blank=True)
    is_current = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-acquired_date", "-created_at"]
