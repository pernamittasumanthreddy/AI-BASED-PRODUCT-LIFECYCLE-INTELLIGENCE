"""Local PDF (ReportLab) and CSV report generator."""
import csv
from datetime import datetime
from pathlib import Path
import io

from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from apps.circularity.models import RecyclingRecord, RefurbishmentRecord
from apps.intelligence.models import MLModelVersion, Recommendation
from apps.operations.models import MaintenanceRecord, RepairRecord
from apps.products.models import Product
from ml_engine.sustainability_calc import compute_sustainability_overview

FOREST = colors.HexColor("#1B3B2B")
COPPER = colors.HexColor("#B86F43")
IVORY = colors.HexColor("#F7F3EC")
SAGE_LIGHT = colors.HexColor("#E6ECE8")
CHARCOAL = colors.HexColor("#1F2420")


def _gather_report_rows(report_type: str) -> tuple[str, list[str], list[list], str]:
    if report_type == "SUSTAINABILITY":
        ov = compute_sustainability_overview()
        headers = ["Indicator", "Value", "Classification"]
        rows = [
            ["Total Tracked Products", ov["products_total"], "Measured Inventory"],
            ["Products Reused", ov["products_reused"], "Measured Record"],
            ["Products Refurbished", ov["products_refurbished"], "Measured Record"],
            ["Products Recycled", ov["products_recycled"], "Measured Record"],
            ["Products Controlled Disposal", ov["products_disposed"], "Measured Record"],
            ["Circular Recovery Rate (%)", f"{ov['circular_recovery_rate_pct']}%", "Calculated Ratio"],
            ["Material Recovered (kg)", f"{ov['estimated_material_recovered_kg']} kg", "Facility Estimate"],
            ["Waste Avoided (kg)", f"{ov['estimated_waste_avoided_kg']} kg", "Modeled Estimate"],
            ["Lifecycle Extension (months)", f"{ov['estimated_lifecycle_extension_months']} mo", "Predicted Gain"],
            ["CO2e Avoided (kg)", f"{ov['estimated_co2_saved_kg']} kg", "Modeled Estimate"],
            ["Recovery Value (USD)", f"${ov['estimated_recovery_value_usd']:,.2f}", "Estimated Value"],
        ]
        note = "All environmental savings are modeled estimates derived from category embodied carbon and recovery factors."
        return "Sustainability & Circularity Impact Report", headers, rows, note

    if report_type == "MAINTENANCE":
        headers = ["Product Code", "Title", "Type", "Priority", "Status", "Scheduled", "Cost (USD)", "Downtime (h)"]
        rows = [
            [
                m.product.product_code,
                m.title[:36],
                m.maintenance_type,
                m.priority,
                m.status,
                str(m.scheduled_date),
                f"${float(m.cost_usd):,.2f}",
                f"{float(m.downtime_hours):.1f}",
            ]
            for m in MaintenanceRecord.objects.select_related("product")[:80]
        ]
        return "Maintenance Operations & Cost Report", headers, rows, "Includes up to 80 recent maintenance records."

    if report_type == "RISK_ASSESSMENT":
        headers = ["Product Code", "Product", "Health", "Condition", "RUL (mo)", "Risk", "Prob.", "Recommended Action"]
        rows = []
        for p in Product.objects.filter(is_archived=False).order_by("-failure_probability")[:80]:
            rec = p.recommendations.filter(status="ACTIVE").first()
            rows.append([
                p.product_code,
                p.name[:26],
                f"{float(p.current_health_score):.1f}",
                p.current_condition,
                f"{float(p.remaining_useful_life_months):.1f}",
                p.failure_risk_level,
                f"{float(p.failure_probability)*100:.0f}%",
                rec.action_label if rec else "—",
            ])
        return "Failure Risk & Health Assessment Report", headers, rows, "Sorted by highest ML-predicted failure probability."

    if report_type == "ML_PERFORMANCE":
        headers = ["Model Name", "Task", "Version", "Primary Metric", "Secondary Metric", "Train Rows", "Active"]
        rows = []
        for m in MLModelVersion.objects.all()[:20]:
            if m.task == "regression":
                p_met = f"R²={m.metrics.get('r2', 0)}"
                s_met = f"MAE={m.metrics.get('mae', 0)} mo"
            else:
                p_met = f"F1={m.metrics.get('f1_score', 0)}"
                s_met = f"Acc={m.metrics.get('accuracy', 0)}"
            rows.append([m.name, m.task.title(), m.version, p_met, s_met, m.training_rows, "Yes" if m.is_active else "No"])
        return "Local Machine Learning Model Evaluation Report", headers, rows, "Trained locally on labeled synthetic lifecycle dataset (zero external APIs)."

    # LIFECYCLE_SUMMARY
    headers = ["Code", "Name", "Category", "Stage", "Health", "RUL (mo)", "Risk", "Refurb."]
    rows = [
        [
            p.product_code,
            p.name[:26],
            p.category.name[:16],
            p.get_lifecycle_status_display()[:18],
            f"{float(p.current_health_score):.1f}",
            f"{float(p.remaining_useful_life_months):.1f}",
            p.failure_risk_level,
            "Yes" if p.is_refurbished else "No",
        ]
        for p in Product.objects.filter(is_archived=False).select_related("category")[:100]
    ]
    return "Product Lifecycle Registry Summary", headers, rows, "Generated locally from live platform database."


def build_report_bytes(report_type: str, file_format: str) -> tuple[bytes, str, int]:
    title, headers, rows, note = _gather_report_rows(report_type)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = file_format.lower()
    filename = f"PLI_{report_type.lower()}_{timestamp}.{ext}"

    if file_format == "CSV":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow([title])
        writer.writerow([f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {note}"])
        writer.writerow([])
        writer.writerow(headers)
        for r in rows:
            writer.writerow(r)
        return buf.getvalue().encode("utf-8"), filename, len(rows)

    # PDF via ReportLab
    pdf_buf = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buf,
        pagesize=A4,
        leftMargin=1.4 * cm,
        rightMargin=1.4 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("PLITitle", parent=styles["Heading1"], textColor=FOREST, fontSize=18, spaceAfter=6)
    sub_style = ParagraphStyle("PLISub", parent=styles["Normal"], textColor=CHARCOAL, fontSize=9, spaceAfter=14)
    note_style = ParagraphStyle("PLINote", parent=styles["Italic"], textColor=colors.HexColor("#5C7365"), fontSize=8, spaceBefore=12)

    elements = [
        Paragraph("AI-BASED PRODUCT LIFECYCLE INTELLIGENCE", ParagraphStyle("Brand", textColor=COPPER, fontSize=8, spaceAfter=4)),
        Paragraph(title, title_style),
        Paragraph(f"Generated locally on {datetime.now().strftime('%B %d, %Y at %H:%M')} · {len(rows)} records", sub_style),
    ]

    table_data = [headers] + [[str(cell) for cell in row] for row in rows]
    available_width = A4[0] - 2.8 * cm
    col_w = available_width / max(len(headers), 1)
    table = Table(table_data, colWidths=[col_w] * len(headers), repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), FOREST),
                ("TEXTCOLOR", (0, 0), (-1, 0), IVORY),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 7.5),
                ("FONTSIZE", (0, 1), (-1, -1), 7),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SAGE_LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CDD8D0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    elements.append(table)
    elements.append(Paragraph(f"Methodology note: {note}", note_style))
    doc.build(elements)

    # Also persist a local copy under backend/reports/
    out_path = Path(settings.REPORTS_DIR) / filename
    out_bytes = pdf_buf.getvalue()
    out_path.write_bytes(out_bytes)
    return out_bytes, filename, len(rows)
