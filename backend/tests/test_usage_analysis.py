"""Unit tests for historical usage anomaly detection."""
from datetime import date
from types import SimpleNamespace
from apps.operations.usage_analysis import analyze_usage_records


def test_analyze_usage_records_flags_anomalies():
    recs = [
        SimpleNamespace(recorded_date=date(2026, 1, 1), daily_usage_hours=15.0, avg_temperature_c=71.0, battery_health_pct=65.0),
        SimpleNamespace(recorded_date=date(2026, 1, 2), daily_usage_hours=6.0, avg_temperature_c=38.0, battery_health_pct=92.0),
    ]
    res = analyze_usage_records(recs)
    assert res["record_count"] == 2
    assert res["avg_daily_hours"] == 10.5
    types = {a["type"] for a in res["alerts"]}
    assert types == {"HIGH_TEMP", "LOW_BATTERY", "HEAVY_LOAD"}
