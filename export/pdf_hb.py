from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
import datetime
import os


HB_RED = HexColor("#B11226")
HB_BLUE = HexColor("#003A8F")


def generate_pdf_hb(rec, patient_id=None):
    filename = "recomendacion_mieloma_HB.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    # Header
    if os.path.exists("assets/hb_logo.png"):
        c.drawImage("assets/hb_logo.png", 1.5 * cm, height - 3 * cm, width=4 * cm, preserveAspectRatio=True)

    c.setFillColor(HB_BLUE)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(7 * cm, height - 2 * cm, "Hospital Británico")

    c.setFont("Helvetica", 10)
    c.drawString(7 * cm, height - 2.7 * cm, "Ajuste de Drogas – Mieloma Múltiple")

    # Fecha
    c.setFont("Helvetica", 9)
    c.drawRightString(width - 1.5 * cm, height - 2.5 * cm,
                      datetime.date.today().strftime("%d/%m/%Y"))

    y = height - 4 * cm

    # Paciente
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5 * cm, y, "Paciente")
    y -= 0.6 * cm

    c.setFont("Helvetica", 10)
    if patient_id:
        c.drawString(1.5 * cm, y, f"ID: {patient_id}")
        y -= 0.5 * cm

    # Recomendación
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5 * cm, y, "Recomendación")
    y -= 0.6 * cm

    c.setFont("Helvetica", 10)
    for line in rec.split("\n"):
        c.drawString(1.8 * cm, y, line)
        y -= 0.45 * cm
        if y < 3 * cm:
            c.showPage()
            y = height - 3 * cm

    # Firma
    y -= 0.8 * cm
    if os.path.exists("assets/firma_matias.png"):
        c.drawImage("assets/firma_matias.png", 1.5 * cm, y - 2 * cm, width=6 * cm, preserveAspectRatio=True)

    c.setFont("Helvetica", 9)
    c.drawString(1.5 * cm, y - 2.3 * cm, "Dr. Matías Carreras")
    c.drawString(1.5 * cm, y - 2.8 * cm, "Hematología · Hospital Británico")

    c.save()
    return filename

