"""Security sanitizers for CSV export and untrusted text values."""

DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value):
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return value
    text = str(value)
    if text.startswith(DANGEROUS_PREFIXES):
        return "'" + text
    return text


def sanitize_csv_row(row: list) -> list:
    return [sanitize_csv_cell(cell) for cell in row]
