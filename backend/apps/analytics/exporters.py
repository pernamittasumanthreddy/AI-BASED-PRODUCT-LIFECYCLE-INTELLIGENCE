"""Reusable JSON and Excel (openpyxl) export helpers."""
import io
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


def rows_to_json_bytes(headers: list[str], rows: list[list], title: str = "") -> bytes:
    payload = {
        "title": title,
        "count": len(rows),
        "results": [dict(zip(headers, row)) for row in rows],
    }
    return json.dumps(payload, indent=2, default=str).encode("utf-8")


def rows_to_xlsx_bytes(headers: list[str], rows: list[list], sheet_title: str = "Report") -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title[:31]
    ws.append(headers)
    header_fill = PatternFill(start_color="1B3B2B", end_color="1B3B2B", fill_type="solid")
    header_font = Font(color="F7F3EC", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
    for row in rows:
        ws.append([str(v) if v is not None else "" for v in row])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
