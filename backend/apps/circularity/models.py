"""Refurbishment workflows, Recycling facilities/records, and Sustainability analytics."""
from datetime import date
import uuid

from django.conf import settings
from django.db import models

from apps.products.models import Product


class RefurbishmentRecord(models.Model):
    STATUS_CHOICES = [
        ("EVALUATED", "Evaluated"),
        ("APPROVED", "Approved"),
        ("IN_REFURBISHMENT", "In Refurbishment"),
        ("COMPLETED", "Completed & Certified"),
        ("REUSED", "Returned to Reuse"),
        ("DECLINED", "Declined"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="refurbishment_records")
    managed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="EVALUATED", db_index=True)
    is_eligible = models.BooleanField(default=True)
    required_components = models.JSONField(default=list, blank=True)
    estimated_cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    actual_cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    predicted_lifespan_gain_months = models.DecimalField(max_digits=6, decimal_places=1, default=24.0)
    post_refurb_health_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    reuse_suitability_score = models.DecimalField(max_digits=5, decimal_places=2, default=80.00)
    certification_grade = models.CharField(max_length=24, blank=True, default="Grade A")
    start_date = models.DateField(default=date.today)
    completed_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date", "-created_at"]


class RecyclingFacility(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=180, unique=True)
    certification = models.CharField(max_length=120, default="R2v3 / e-Stewards")
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    accepts_hazardous = models.BooleanField(default=True)
    accepts_batteries = models.BooleanField(default=True)
    material_recovery_rate_pct = models.DecimalField(max_digits=5, decimal_places=2, default=86.00)
    contact_email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Recycling facilities"

    def __str__(self) -> str:
        return f"{self.name} ({self.city})"


class RecyclingRecord(models.Model):
    DISPOSITION_CHOICES = [
        ("RECYCLED", "Material Recycling"),
        ("COMPONENT_HARVEST", "Component Harvesting & Recycling"),
        ("HAZARDOUS_TREATMENT", "Certified Hazardous Treatment"),
        ("CONTROLLED_DISPOSAL", "Controlled Final Disposal"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="recycling_records")
    facility = models.ForeignKey(
        RecyclingFacility, on_delete=models.PROTECT, related_name="recycling_records"
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    processed_date = models.DateField(default=date.today, db_index=True)
    disposition_type = models.CharField(max_length=32, choices=DISPOSITION_CHOICES, default="RECYCLED")
    total_weight_kg = models.DecimalField(max_digits=8, decimal_places=3, default=0.000)
    recovered_material_kg = models.DecimalField(max_digits=8, decimal_places=3, default=0.000)
    reusable_components_count = models.PositiveIntegerField(default=0)
    contains_hazardous_materials = models.BooleanField(default=False)
    hazardous_handling_verified = models.BooleanField(default=False)
    estimated_co2_saved_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    recovery_value_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    certificate_reference = models.CharField(max_length=120, blank=True)
    disposal_documentation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-processed_date", "-created_at"]


class SustainabilityMetric(models.Model):
    """Documented monthly snapshot of estimated sustainability indicators and assumptions."""

    period_label = models.CharField(max_length=20, unique=True)  # e.g., 2026-12
    products_reused = models.PositiveIntegerField(default=0)
    products_refurbished = models.PositiveIntegerField(default=0)
    products_recycled = models.PositiveIntegerField(default=0)
    products_disposed = models.PositiveIntegerField(default=0)
    estimated_material_recovered_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    estimated_waste_avoided_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    estimated_lifecycle_extension_months = models.DecimalField(max_digits=12, decimal_places=1, default=0.0)
    estimated_co2_saved_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    methodology_note = models.TextField(
        default="All environmental indicators are modeled estimates using category-level embodied carbon and material recovery factors, not verified field measurements."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["period_label"]
