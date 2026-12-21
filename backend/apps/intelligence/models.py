"""Database models for transparent health assessments, ML predictions, risks, and recommendations."""
import uuid
from django.conf import settings
from django.db import models

from apps.products.models import ConditionGrade, Product


class MLModelVersion(models.Model):
    TASK_CHOICES = [("regression", "Regression (Lifespan/RUL)"), ("classification", "Classification (Failure Risk)")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model_key = models.CharField(max_length=80, db_index=True)
    name = models.CharField(max_length=140)
    task = models.CharField(max_length=24, choices=TASK_CHOICES)
    version = models.CharField(max_length=40, db_index=True)
    artifact_filename = models.CharField(max_length=200)
    metrics = models.JSONField(default=dict)
    feature_importances = models.JSONField(default=dict)
    training_rows = models.PositiveIntegerField(default=0)
    test_rows = models.PositiveIntegerField(default=0)
    training_seconds = models.FloatField(default=0.0)
    data_source = models.CharField(max_length=40, default="synthetic")
    is_active = models.BooleanField(default=False, db_index=True)
    trained_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-trained_at", "model_key"]

    def __str__(self) -> str:
        return f"{self.name} ({self.version})"


class ProductHealthAssessment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="health_assessments")
    overall_score = models.DecimalField(max_digits=5, decimal_places=2)
    grade = models.CharField(max_length=16, choices=ConditionGrade.choices)
    factor_breakdown = models.JSONField(default=dict)
    methodology = models.TextField(blank=True)
    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    assessed_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-assessed_at"]


class LifespanPrediction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="lifespan_predictions")
    model_version = models.CharField(max_length=40)
    regressor_name = models.CharField(max_length=120)
    predicted_total_lifespan_months = models.DecimalField(max_digits=6, decimal_places=1)
    predicted_rul_months = models.DecimalField(max_digits=6, decimal_places=1)
    all_regressor_estimates = models.JSONField(default=dict)
    recommended_maintenance_priority = models.CharField(max_length=24, default="ROUTINE")
    feature_snapshot = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class FailureRiskAssessment(models.Model):
    RISK_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="failure_risk_assessments")
    model_version = models.CharField(max_length=40)
    classifier_name = models.CharField(max_length=120)
    risk_level = models.CharField(max_length=16, choices=RISK_CHOICES, db_index=True)
    risk_probability = models.DecimalField(max_digits=5, decimal_places=4)
    class_probabilities = models.JSONField(default=dict)
    contributing_factors = models.JSONField(default=list)
    inspection_priority = models.CharField(max_length=24, default="ROUTINE")
    preventive_action = models.TextField(blank=True)
    assessed_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-assessed_at"]


class Recommendation(models.Model):
    ACTION_CHOICES = [
        ("CONTINUE_USING", "Continue Using"),
        ("SCHEDULE_MAINTENANCE", "Schedule Maintenance"),
        ("REPAIR", "Repair"),
        ("REPLACE_COMPONENT", "Replace Component"),
        ("REFURBISH", "Refurbish"),
        ("REPLACE_PRODUCT", "Replace Complete Product"),
        ("RECYCLE", "Recycle"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="recommendations")
    action = models.CharField(max_length=32, choices=ACTION_CHOICES, db_index=True)
    action_label = models.CharField(max_length=80)
    confidence = models.DecimalField(max_digits=4, decimal_places=2, default=0.85)
    repair_cost_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    refurbish_cost_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    replacement_cost_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    repair_vs_replace_ratio = models.DecimalField(max_digits=6, decimal_places=3, default=0.000)
    net_savings_if_repaired_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    estimated_co2_avoided_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    reasons = models.JSONField(default=list)
    environmental_note = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=[("ACTIVE", "Active"), ("ACCEPTED", "Accepted"), ("DISMISSED", "Dismissed")],
        default="ACTIVE",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class PredictionLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, blank=True, related_name="prediction_logs")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    mode = models.CharField(max_length=24, default="product")  # product | simulation
    input_features = models.JSONField(default=dict)
    output_summary = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
