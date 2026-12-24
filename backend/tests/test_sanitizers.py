"""Unit tests for CSV formula injection sanitizer."""
from config.sanitizers import sanitize_csv_cell, sanitize_csv_row


def test_sanitize_csv_cell():
    assert sanitize_csv_cell("=CMD|' /C calc'!A0") == "'=CMD|' /C calc'!A0"
    assert sanitize_csv_cell("+123") == "'+123"
    assert sanitize_csv_cell("@SUM(A1)") == "'@SUM(A1)"
    assert sanitize_csv_cell("Normal Laptop") == "Normal Laptop"
    assert sanitize_csv_cell(42.5) == 42.5
    assert sanitize_csv_row(["=1+1", "ok"]) == ["'=1+1", "ok"]
