"""Documented sustainability analytics calculator (all outputs clearly labeled as estimates)."""
from django.db.models import Sum

from apps.circularity.models import RecyclingRecord, RefurbishmentRecord
from apps.products.models import LifecycleStage, Product


def compute_sustainability_overview() -> dict:
    products = Product.objects.filter(is_archived=False).select_related("category")
    refurbs = RefurbishmentRecord.objects.filter(status__in=["COMPLETED", "REUSED"])
    recycled_recs = RecyclingRecord.objects.all()

    reused_count = products.filter(lifecycle_status=LifecycleStage.REUSE).count()
    refurbished_count = products.filter(is_refurbished=True).count()
    recycled_count = recycled_recs.exclude(disposition_type="CONTROLLED_DISPOSAL").count()
    disposed_count = recycled_recs.filter(disposition_type="CONTROLLED_DISPOSAL").count()

    recovered_kg = float(recycled_recs.aggregate(total=Sum("recovered_material_kg"))["total"] or 0.0)
    recycle_co2_kg = float(recycled_recs.aggregate(total=Sum("estimated_co2_saved_kg"))["total"] or 0.0)
    recovery_value_usd = float(recycled_recs.aggregate(total=Sum("recovery_value_usd"))["total"] or 0.0)

    ext_months = float(refurbs.aggregate(total=Sum("predicted_lifespan_gain_months"))["total"] or 0.0)
    refurb_waste_avoided_kg = sum(float(r.product.weight_kg) for r in refurbs.select_related("product"))
    refurb_co2_saved_kg = sum(float(r.product.category.avg_embodied_co2_kg) * 0.68 for r in refurbs.select_related("product__category"))

    total_end_or_ext = reused_count + refurbished_count + recycled_count + disposed_count
    circular_rate_pct = round(
        ((reused_count + refurbished_count + recycled_count) / total_end_or_ext * 100.0)
        if total_end_or_ext > 0
        else 0.0,
        1,
    )

    return {
        "products_total": products.count(),
        "products_reused": reused_count,
        "products_refurbished": refurbished_count,
        "products_recycled": recycled_count,
        "products_disposed": disposed_count,
        "circular_recovery_rate_pct": circular_rate_pct,
        "estimated_material_recovered_kg": round(recovered_kg, 2),
        "estimated_waste_avoided_kg": round(refurb_waste_avoided_kg + recovered_kg, 2),
        "estimated_lifecycle_extension_months": round(ext_months, 1),
        "estimated_co2_saved_kg": round(recycle_co2_kg + refurb_co2_saved_kg, 2),
        "estimated_recovery_value_usd": round(recovery_value_usd, 2),
        "is_estimate": True,
        "methodology_assumptions": [
            "Refurbishment carbon avoidance uses 68% of category-average embodied CO₂e per completed refurbishment.",
            "Material recycling CO₂e savings sum material-specific recovery emission factors recorded at certified facilities.",
            "Lifecycle extension aggregates predicted post-refurbishment lifespan gain in months.",
            "All values are modeled operational estimates for internal planning, not third-party verified audits.",
        ],
    }
