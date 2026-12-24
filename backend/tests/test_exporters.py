"""Unit tests for JSON and XLSX export helpers."""
import json
from apps.analytics.exporters import rows_to_json_bytes, rows_to_xlsx_bytes


def test_json_and_xlsx_exporters():
    jb = rows_to_json_bytes(["Code", "Health"], [["PLI-1", 90]], title="Sample")
    parsed = json.loads(jb.decode("utf-8"))
    assert parsed["count"] == 1
    assert parsed["results"][0]["Code"] == "PLI-1"

    xb = rows_to_xlsx_bytes(["Code", "Health"], [["PLI-1", 90]], sheet_title="Summary")
    assert xb[:2] == b"PK"  # Valid ZIP/XLSX container signature
