# utils.py
import os
from datetime import datetime
from reportlab.pdfgen import canvas
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# ==================== SMTP CONFIG ====================
# Fill these from your email provider (e.g., Gmail app password or transactional SMTP)
SMTP_CONFIG = {
    "host": "smtp.example.com",
    "port": 587,
    "username": "your@domain.com",
    "password": "your_app_password",
    "use_tls": True
}
# =====================================================


def generate_invoice_pdf(filename: str, invoice_data: dict):
    """
    invoice_data keys expected:
      - guest_name: str
      - guest_email: str | None
      - items: list[str]
      - room_price: float
      - services_price: float
      - total: float
      - invoice_id: int | None
    """
    c = canvas.Canvas(filename)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, 800, "Hotel Invoice")

    c.setFont("Helvetica", 10)
    c.drawString(40, 780, f"Invoice ID: {invoice_data.get('invoice_id','-')}")
    c.drawString(40, 766, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    c.drawString(40, 752, f"Guest: {invoice_data.get('guest_name','')}")
    if invoice_data.get('guest_email'):
        c.drawString(40, 738, f"Email: {invoice_data['guest_email']}")

    y = 710
    c.drawString(40, y, "Items:")
    y -= 15
    for it in invoice_data.get("items", []):
        c.drawString(50, y, f"• {it}")
        y -= 12
        if y < 80:  # paginate if long
            c.showPage(); y = 800

    y -= 8
    c.drawString(40, y, f"Room price: INR {invoice_data.get('room_price', 0):.2f}")
    y -= 12
    c.drawString(40, y, f"Services price: INR {invoice_data.get('services_price', 0):.2f}")
    y -= 12
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, f"Total: INR {invoice_data.get('total', 0):.2f}")

    c.save()


def send_email_with_attachment(to_email: str, subject: str, body: str, attachment_path: str | None = None):
    msg = MIMEMultipart()
    msg["From"] = SMTP_CONFIG.get("username")
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    if attachment_path and os.path.exists(attachment_path):
        part = MIMEBase('application', "octet-stream")
        with open(attachment_path, "rb") as f:
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename="{os.path.basename(attachment_path)}"')
        msg.attach(part)

    server = smtplib.SMTP(SMTP_CONFIG["host"], SMTP_CONFIG["port"])
    if SMTP_CONFIG.get("use_tls", True):
        server.starttls()
    server.login(SMTP_CONFIG["username"], SMTP_CONFIG["password"])
    server.sendmail(SMTP_CONFIG["username"], [to_email], msg.as_string())
    server.quit()