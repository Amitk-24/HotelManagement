# invoice_pdf.py
import os
from datetime import datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

INVOICE_DIR = Path("invoices")  # PDFs will be saved here
INVOICE_DIR.mkdir(exist_ok=True)

def _mm(x): return x * mm


def build_invoice_pdf(
    *,
    hotel_name: str,
    invoice_code: str,
    created_at: datetime,
    guest_name: str,
    guest_email: str | None,
    room_number: str,
    room_type: str,
    room_rate: float,
    nights: int,
    services_rows: list[dict],  # [{name, qty, unit_price, line_total}]
    subtotal: float,
    gst_pct: float,
    gst_amount: float,
    total: float,
    paid_via: str
) -> str:
    """
    Creates a PDF invoice and returns the file path.
    """
    fname = f"{invoice_code.replace('/', '-')}.pdf"
    out_path = INVOICE_DIR / fname

    c = canvas.Canvas(str(out_path), pagesize=A4)
    W, H = A4

    y = H - _mm(20)

    # Header
    c.setFont("Helvetica-Bold", 18)
    c.drawString(_mm(15), y, hotel_name)
    c.setFont("Helvetica", 12)
    y -= _mm(8)
    c.drawString(_mm(15), y, "Tax Invoice")

    # Invoice meta
    y -= _mm(12)
    c.setFont("Helvetica", 10)
    c.drawString(_mm(15), y, f"Invoice Code: {invoice_code}")
    y -= _mm(6)
    c.drawString(_mm(15), y, f"Date: {created_at.strftime('%Y-%m-%d %H:%M')}")
    y -= _mm(6)
    c.drawString(_mm(15), y, f"Paid via: {paid_via}")

    # Guest info
    y -= _mm(12)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(_mm(15), y, "Billed To:")
    c.setFont("Helvetica", 10)
    y -= _mm(6)
    c.drawString(_mm(15), y, f"Guest: {guest_name}")
    y -= _mm(6)
    if guest_email:
        c.drawString(_mm(15), y, f"Email: {guest_email}")
        y -= _mm(6)

    # Stay info
    y -= _mm(8)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(_mm(15), y, "Stay Details:")
    c.setFont("Helvetica", 10)
    y -= _mm(6)
    c.drawString(_mm(15), y, f"Room: {room_number}  ({room_type})")
    y -= _mm(6)
    c.drawString(_mm(15), y, f"Room Rate: ₹{room_rate:.2f} per night   Nights: {nights}   Room Total: ₹{room_rate*nights:.2f}")

    # Services
    y -= _mm(10)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(_mm(15), y, "Services:")
    y -= _mm(7)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(_mm(15), y, "Name")
    c.drawString(_mm(90), y, "Qty")
    c.drawString(_mm(110), y, "Unit ₹")
    c.drawString(_mm(140), y, "Total ₹")
    c.setFont("Helvetica", 10)
    y -= _mm(5)

    if services_rows:
        for s in services_rows:
            if y < _mm(30):
                c.showPage(); y = H - _mm(20)
            c.drawString(_mm(15), y, str(s.get("name","")))
            c.drawString(_mm(92), y, str(s.get("qty",0)))
            c.drawRightString(_mm(130), y, f"{float(s.get('unit_price',0)):.2f}")
            c.drawRightString(_mm(170), y, f"{float(s.get('line_total',0)):.2f}")
            y -= _mm(6)
    else:
        c.drawString(_mm(15), y, "No extra services.")
        y -= _mm(6)

    # Totals
    y -= _mm(10)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(_mm(15), y, "Summary:")
    c.setFont("Helvetica", 10)
    y -= _mm(6)
    c.drawRightString(_mm(170), y, f"Subtotal: ₹{subtotal:.2f}")
    y -= _mm(6)
    c.drawRightString(_mm(170), y, f"GST ({gst_pct:.0f}%): ₹{gst_amount:.2f}")
    y -= _mm(6)
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(_mm(170), y, f"TOTAL: ₹{total:.2f}")

    # Footer
    y -= _mm(15)
    c.setFont("Helvetica", 9)
    c.drawString(_mm(15), y, "Thank you for staying with us!")
    y -= _mm(5)
    c.drawString(_mm(15), y, "This is a system generated invoice.")

    c.showPage()
    c.save()
    return str(out_path)
