import uuid
from django.conf import settings
from django.db import models


class Report(models.Model):
    REPORT_TYPES = [
        ("LIFECYCLE_SUMMARY", "Lifecycle Summary Report"),
        ("SUSTAINABILITY", "Sustainability & Circularity Report"),
        ("MAINTENANCE", "Maintenance & Repair Cost Report"),
        ("RISK_ASSESSMENT", "Failure Risk & Health Report"),
        ("ML_PERFORMANCE", "Machine Learning Evaluation Report"),
    ]
    FORMAT_CHOICES = [("PDF", "PDF"), ("CSV", "CSV")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=32, choices=REPORT_TYPES)
    file_format = models.CharField(max_length=8, choices=FORMAT_CHOICES, default="PDF")
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    file_path = models.CharField(max_length=300, blank=True)
    record_count = models.PositiveIntegerField(default=0)
    parameters = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
