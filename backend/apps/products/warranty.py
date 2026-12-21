"""Warranty expiry query helpers for proactive lifecycle care."""
from datetime import date, timedelta


def classify_warranty_alerts(queryset, days_ahead: int = 90) -> dict:
    today = date.today()
    horizon = today + timedelta(days=max(1, min(365, days_ahead)))
    expiring_soon = []
    expired = []

    for product in queryset.filter(warranty_expiry__isnull=False).order_by("warranty_expiry"):
        delta = (product.warranty_expiry - today).days
        entry = {
            "id": str(product.id),
            "product_code": product.product_code,
            "name": product.name,
            "warranty_expiry": str(product.warranty_expiry),
            "days_remaining": delta,
            "health_score": float(product.current_health_score),
            "risk_level": product.failure_risk_level,
        }
        if delta < 0:
            expired.append(entry)
        elif product.warranty_expiry <= horizon:
            expiring_soon.append(entry)

    return {
        "window_days": days_ahead,
        "expiring_soon_count": len(expiring_soon),
        "expired_count": len(expired),
        "expiring_soon": expiring_soon[:50],
        "expired": expired[:50],
    }
