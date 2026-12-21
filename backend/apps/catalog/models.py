"""Flexible ProductCategory engine, Manufacturer registry, and Material database."""
import uuid
from django.db import models


class ProductCategory(models.Model):
    """Dynamic product category supporting custom specification schemas without code changes."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    code = models.CharField(max_length=24, unique=True)
    description = models.TextField(blank=True)
    expected_lifespan_months = models.PositiveIntegerField(default=60)
    avg_replacement_cost = models.DecimalField(max_digits=12, decimal_places=2, default=800.00)
    avg_embodied_co2_kg = models.DecimalField(max_digits=10, decimal_places=2, default=220.00)
    avg_weight_kg = models.DecimalField(max_digits=8, decimal_places=3, default=2.000)
    maintenance_interval_months = models.PositiveIntegerField(default=12)
    supports_battery_health = models.BooleanField(default=False)
    supports_temperature = models.BooleanField(default=True)
    custom_attributes_schema = models.JSONField(default=dict, blank=True)
    icon_name = models.CharField(max_length=40, default="Box")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Product categories"

    def __str__(self) -> str:
        return self.name


class Manufacturer(models.Model):
    """Original equipment manufacturer metadata and circularity profile."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160, unique=True)
    country = models.CharField(max_length=100)
    facility_location = models.CharField(max_length=180, blank=True)
    iso_certifications = models.CharField(max_length=200, blank=True, default="ISO 9001, ISO 14001")
    repairability_index = models.DecimalField(max_digits=4, decimal_places=2, default=7.50)
    website_note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Material(models.Model):
    """Material composition record including recyclability, hazard, and CO2 recovery factors."""

    RECYCLABILITY_CHOICES = [
        ("HIGH", "High Recyclability"),
        ("MEDIUM", "Moderate Recyclability"),
        ("LOW", "Low Recyclability"),
        ("SPECIALIZED", "Specialized Recovery Required"),
        ("NON_RECYCLABLE", "Non-Recyclable"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=32, unique=True)
    material_class = models.CharField(max_length=80, default="Metal")
    recyclability = models.CharField(max_length=20, choices=RECYCLABILITY_CHOICES, default="HIGH")
    recovery_rate_pct = models.DecimalField(max_digits=5, decimal_places=2, default=75.00)
    is_hazardous = models.BooleanField(default=False)
    hazard_classification = models.CharField(max_length=180, blank=True)
    handling_guidelines = models.TextField(blank=True)
    co2_saved_per_kg_recycled = models.DecimalField(max_digits=8, decimal_places=2, default=2.50)
    recovery_value_per_kg_usd = models.DecimalField(max_digits=8, decimal_places=2, default=1.80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_recyclability_display()})"
