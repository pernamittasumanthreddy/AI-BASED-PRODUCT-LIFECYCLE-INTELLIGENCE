"""Capture or update the current month's SustainabilityMetric snapshot."""
from datetime import date
from django.core.management.base import BaseCommand

from apps.circularity.models import SustainabilityMetric
from ml_engine.sustainability_calc import compute_sustainability_overview


class Command(BaseCommand):
    help = "Compute and persist the current period SustainabilityMetric snapshot."

    def add_arguments(self, parser):
        parser.add_argument("--period", type=str, default=date.today().strftime("%Y-%m"))

    def handle(self, *args, **options):
        period = options["period"]
        ov = compute_sustainability_overview()
        obj, created = SustainabilityMetric.objects.update_or_create(
            period_label=period,
            defaults={
                "products_reused": ov["products_reused"],
                "products_refurbished": ov["products_refurbished"],
                "products_recycled": ov["products_recycled"],
                "products_disposed": ov["products_disposed"],
                "estimated_material_recovered_kg": ov["estimated_material_recovered_kg"],
                "estimated_waste_avoided_kg": ov["estimated_waste_avoided_kg"],
                "estimated_lifecycle_extension_months": ov["estimated_lifecycle_extension_months"],
                "estimated_co2_saved_kg": ov["estimated_co2_saved_kg"],
            },
        )
        verb = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{verb} sustainability snapshot for {obj.period_label}"))
