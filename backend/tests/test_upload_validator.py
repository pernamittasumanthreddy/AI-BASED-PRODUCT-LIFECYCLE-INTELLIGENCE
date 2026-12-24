"""Unit tests for strict CSV upload validator."""
from django.core.files.uploadedfile import SimpleUploadedFile
from config.validators import validate_csv_upload


def test_validate_csv_upload():
    bad_ext = SimpleUploadedFile("notes.txt", b"a,b\n1,2", content_type="text/plain")
    ok, msg = validate_csv_upload(bad_ext)
    assert ok is False and ".csv" in msg

    missing_hdr = SimpleUploadedFile("data.csv", b"foo,bar\n1,2", content_type="text/csv")
    ok, msg = validate_csv_upload(missing_hdr, required_headers=["name", "serial_number"])
    assert ok is False and "Missing" in msg

    good = SimpleUploadedFile("data.csv", b"name,serial_number\nLaptop,SN-1", content_type="text/csv")
    assert validate_csv_upload(good, required_headers=["name", "serial_number"]) == (True, "OK")
