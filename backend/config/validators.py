"""Reusable upload validators for local CSV imports."""
import csv
import io


def validate_csv_upload(uploaded_file, required_headers: list[str] | None = None, max_bytes: int = 5 * 1024 * 1024) -> tuple[bool, str]:
    if uploaded_file is None:
        return False, "No file uploaded."
    if not uploaded_file.name.lower().endswith(".csv"):
        return False, "Only .csv files are accepted."
    if uploaded_file.size == 0:
        return False, "Uploaded CSV file is empty."
    if uploaded_file.size > max_bytes:
        return False, f"File exceeds maximum allowed size ({max_bytes // (1024 * 1024)} MB)."

    pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
    raw = uploaded_file.read(4096)
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(pos)
    text = raw.decode("utf-8-sig", errors="replace") if isinstance(raw, (bytes, bytearray)) else str(raw)
    reader = csv.reader(io.StringIO(text))
    headers = next(reader, [])
    normalized = {h.strip().lower() for h in headers}
    if required_headers:
        missing = [h for h in required_headers if h.lower() not in normalized]
        if missing:
            return False, f"Missing required CSV headers: {', '.join(missing)}"
    return True, "OK"
