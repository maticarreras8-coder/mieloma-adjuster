from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from datetime import datetime
import os

def export_pdf_hb(
    output_path: str,
    patient_id: str,
    header_title: str,
    data: dict,
    recommendation_text: str,
    logo_path: str | None = None,
):
    c = canvas.Canvas(output_path, pagesize=A4)
    w, h = A4

    # Header band
    c.setFillColorRGB(0.05, 0.23, 0.55)  # azul HB aprox
    c.rect(0, h - 3.2 * cm, w, 3.2 * cm, fill=1, stroke=0)

    # Logo (opcional)
    if logo_path and os.path.exists(logo_path):
        c.drawImage(
            logo_path,
            w - 4.2 * cm,
            h - 2.8 * cm,
            width=3.2 * cm,
            height=2.2 * cm,
            mask="auto",
        )

    # Title + subtitle
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(1.5 * cm, h - 1.2 * cm, header_title)

    c.setFont("Helvetica", 9)
    c.drawString(1.5 * cm, h - 2.0 * cm, "Hospital Británico · Dr. Matías Carreras")
    c.drawRightString(w - 1.5 * cm, h - 2.0 * cm, datetime.now().strftime("%Y-%m-%d %H:%M"))

    y = h - 4.2 * cm
    c.setFillColorRGB(0, 0, 0)

    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5 * cm, y, f"Paciente ID: {patient_id or '-'}")
    y -= 0.7 * cm

    c.setFont("Helvetica", 10)
    for k, v in data.items():
        c.drawString(1.5 * cm, y, f"{k}: {v}")
        y -= 0.5 * cm
        if y < 4.0 * cm:
            c.showPage()
            y = h - 2.0 * cm
            c.setFont("Helvetica", 10)

    y -= 0.2 * cm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5 * cm, y, "Recomendación")
    y -= 0.6 * cm

    c.setFont("Helvetica", 9)
    textobj = c.beginText(1.5 * cm, y)
    for line in recommendation_text.splitlines():
        textobj.textLine(line)
    c.drawText(textobj)

    c.setFont("Helvetica", 9)
    c.drawRightString(w - 1.5 * cm, 2.0 * cm, "Dr. Matías Carreras")

    c.save()
