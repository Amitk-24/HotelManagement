# mailer.py
import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

# ===== CONFIG (hardcoded as requested) =====
FROM_NAME     = "Hotel Akshay"
SENDER_EMAIL  = "akshayhotelbilling@gmail.com"
APP_PASSWORD  = "hxmn qhup pron dpay"   # Gmail App Password (16 chars, spaces OK)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def send_invoice_pdf(to_email: str, subject: str, body_text: str, pdf_path: str):
    """
    Send an email with a single PDF attachment.
    Raises on error.
    """
    if not to_email:
        raise ValueError("Recipient email is empty.")

    msg = EmailMessage()
    msg["From"] = formataddr((FROM_NAME, SENDER_EMAIL))
    msg["To"]   = to_email
    msg["Subject"] = subject
    msg.set_content(body_text)

    p = Path(pdf_path)
    if not p.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # attach pdf
    with p.open("rb") as f:
        pdf_bytes = f.read()
    msg.add_attachment(pdf_bytes,
                       maintype="application",
                       subtype="pdf",
                       filename=p.name)

    # SMTP send
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.login(SENDER_EMAIL, APP_PASSWORD)
        smtp.send_message(msg)
