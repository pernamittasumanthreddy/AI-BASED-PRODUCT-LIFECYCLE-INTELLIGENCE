"""Usage Monitoring, Inspections, Maintenance Scheduling, Repairs, and Component Replacement."""
from datetime import date
import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.products.models import ConditionGrade, Product, ProductComponent, UsageIntensity


class UsageRecord(models.Model):
    """Periodic owner-submitted or logged usage telemetry (not claiming live hardware sensors)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="usage_records")
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="usage_logs"
    )
    recorded_date = models.DateField(default=date.today, db_index=True)
    daily_usage_hours = models.DecimalField(
        max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(24)]
    )
    operating_cycles = models.PositiveIntegerField(default=0)
    usage_intensity = models.CharField(
        max_length=16, choices=UsageIntensity.choices, default=UsageIntensity.MODERATE
    )
    avg_temperature_c = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    battery_health_pct = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    performance_condition = models.CharField(
        max_length=16, choices=ConditionGrade.choices, default=ConditionGrade.GOOD
    )
    physical_condition = models.CharField(
        max_length=16, choices=ConditionGrade.choices, default=ConditionGrade.GOOD
    )
    reported_issues = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_date", "-created_at"]


class MaintenanceRecord(models.Model):
    """Scheduled or completed preventive/corrective maintenance record."""

    STATUS_CHOICES = [
        ("SCHEDULED", "Scheduled"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ("OVERDUE", "Overdue"),
        ("CANCELLED", "Cancelled"),
    ]
    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]
    TYPE_CHOICES = [
        ("PREVENTIVE", "Preventive"),
        ("CORRECTIVE", "Corrective"),
        ("CALIBRATION", "Calibration"),
        ("CLEANING", "Deep Cleaning & Thermal Service"),
        ("FIRMWARE", "Software / Firmware Update"),
        ("INSPECTION", "Routine Inspection"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="maintenance_records")
    assigned_engineer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_maintenance",
    )
    maintenance_type = models.CharField(max_length=24, choices=TYPE_CHOICES, default="PREVENTIVE")
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM", db_index=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="SCHEDULED", db_index=True)
    scheduled_date = models.DateField(default=date.today, db_index=True)
    completed_date = models.DateField(null=True, blank=True)
    reminder_date = models.DateField(null=True, blank=True)
    cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    downtime_hours = models.DecimalField(max_digits=7, decimal_places=2, default=0.00)
    health_before = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    health_after = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    outcome_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-scheduled_date", "-created_at"]
        indexes = [models.Index(fields=["status", "scheduled_date"], name="ops_maint_status_date_idx")]

    @property
    def health_delta(self) -> float | None:
        if self.health_before is not None and self.health_after is not None:
            return round(float(self.health_after) - float(self.health_before), 2)
        return None


class RepairRecord(models.Model):
    """Specific fault repair record capturing root cause, downtime, and financial cost."""

    SEVERITY_CHOICES = [
        ("MINOR", "Minor"),
        ("MODERATE", "Moderate"),
        ("MAJOR", "Major"),
        ("CRITICAL", "Critical Failure"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="repair_records")
    engineer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="repairs_performed"
    )
    repair_date = models.DateField(default=date.today, db_index=True)
    fault_summary = models.CharField(max_length=200)
    root_cause = models.TextField(blank=True)
    action_taken = models.TextField()
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="MODERATE")
    repair_cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    labor_hours = models.DecimalField(max_digits=6, decimal_places=2, default=1.50)
    downtime_hours = models.DecimalField(max_digits=7, decimal_places=2, default=4.00)
    was_successful = models.BooleanField(default=True)
    warranty_covered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-repair_date", "-created_at"]
        indexes = [models.Index(fields=["product", "repair_date"], name="ops_repair_prod_date_idx")]


class InspectionRecord(models.Model):
    """Formal technical inspection assessing health, safety, and replacement needs."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="inspection_records")
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="inspections"
    )
    inspection_date = models.DateField(default=date.today, db_index=True)
    overall_condition = models.CharField(
        max_length=16, choices=ConditionGrade.choices, default=ConditionGrade.GOOD
    )
    structural_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=85.00, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    electrical_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=85.00, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    thermal_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=85.00, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    safety_passed = models.BooleanField(default=True)
    recommended_action = models.CharField(max_length=180, blank=True)
    component_replacement_needed = models.BooleanField(default=False)
    findings = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-inspection_date", "-created_at"]


class ComponentReplacement(models.Model):
    """Tracks every modular component swapped during repair or refurbishment."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="component_replacements")
    component = models.ForeignKey(
        ProductComponent, on_delete=models.SET_NULL, null=True, blank=True, related_name="replacement_logs"
    )
    component_name = models.CharField(max_length=150)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    replacement_date = models.DateField(default=date.today)
    old_part_serial = models.CharField(max_length=100, blank=True)
    new_part_serial = models.CharField(max_length=100, blank=True)
    cost_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    reason = models.TextField(blank=True)
    old_part_disposition = models.CharField(
        max_length=24,
        choices=[("REUSE", "Reused"), ("REFURBISH", "Refurbished"), ("RECYCLE", "Recycled"), ("DISPOSE", "Disposed")],
        default="RECYCLE",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-replacement_date", "-created_at"]
