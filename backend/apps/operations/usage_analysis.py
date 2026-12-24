"""Historical usage intensity and anomaly screening helper (no live hardware claims)."""


def analyze_usage_records(records, high_temp_c: float = 65.0, low_battery_pct: float = 70.0) -> dict:
    items = list(records)
    if not items:
        return {"record_count": 0, "avg_daily_hours": 0.0, "alerts": []}

    avg_hours = sum(float(r.daily_usage_hours) for r in items) / len(items)
    alerts = []
    for r in items:
        if r.avg_temperature_c is not None and float(r.avg_temperature_c) >= high_temp_c:
            alerts.append({"date": str(r.recorded_date), "type": "HIGH_TEMP", "value": float(r.avg_temperature_c)})
        if r.battery_health_pct is not None and float(r.battery_health_pct) <= low_battery_pct:
            alerts.append({"date": str(r.recorded_date), "type": "LOW_BATTERY", "value": float(r.battery_health_pct)})
        if float(r.daily_usage_hours) >= 14.0:
            alerts.append({"date": str(r.recorded_date), "type": "HEAVY_LOAD", "value": float(r.daily_usage_hours)})

    return {
        "record_count": len(items),
        "avg_daily_hours": round(avg_hours, 2),
        "alerts_count": len(alerts),
        "alerts": alerts,
    }
