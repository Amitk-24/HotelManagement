# modules/payment.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code
from datetime import date, datetime
from invoice_pdf import build_invoice_pdf
from mailer import send_invoice_pdf

def list_invoices():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
        SELECT i.id, i.code, g.name AS guest_name, i.subtotal, i.gst_pct, i.gst_amount, i.total, i.paid, i.paid_via, i.created_at
        FROM invoices i
        JOIN guests g ON i.guest_id=g.id
        ORDER BY i.id DESC
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)

def list_reserved_guests_and_rooms():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
        SELECT DISTINCT g.id, g.name, g.email
        FROM reservations r JOIN guests g ON r.guest_id=g.id
        WHERE r.status='Reserved' ORDER BY g.name
        """)
        guests = rows_to_dicts(cur)

        cur.execute("SELECT rm.id, rm.number FROM rooms rm WHERE rm.status='Reserved' ORDER BY rm.number")
        rooms = rows_to_dicts(cur)

        return guests, rooms
    finally:
        cur.close(); put_conn(conn)

def _nights(ci:date, co:date) -> int:
    n = (co - ci).days
    return max(1, n)

def create_invoice_for_guest_by_name(guest_name:str, room_number:str,
                                     paid_via:str="Cash", mark_paid:bool=True) -> int:
    """
    Creates invoice, emails PDF to the guest (email captured at guest creation),
    marks room -> Cleaning, removes reservation.
    Returns invoice_id.
    """
    conn=get_conn(); cur=conn.cursor()
    try:
        # --- guest
        cur.execute("SELECT id, email FROM guests WHERE name=%s ORDER BY id LIMIT 1", (guest_name,))
        gr=cur.fetchone()
        if not gr: raise ValueError("Guest not found.")
        guest_id, guest_email = gr
        if not guest_email:
            raise ValueError("Guest has no email saved. Please add an email first.")

        # --- reservation + room
        cur.execute("""
        SELECT r.id, r.room_id, r.checkin_date, r.checkout_date, rm.number, rm.type, rm.price
        FROM reservations r
        JOIN rooms rm ON r.room_id=rm.id
        WHERE r.guest_id=%s AND r.status='Reserved' AND rm.number=%s
        ORDER BY r.id DESC LIMIT 1
        """, (guest_id, room_number))
        rs=cur.fetchone()
        if not rs:
            raise ValueError("No reserved stay found for this guest & room.")
        res_id, room_id, ci, co, rm_number, rm_type, rm_price = rs
        room_price = float(rm_price)
        nights = _nights(ci, co)
        room_total = room_price * nights

        # --- services breakdown (for PDF) + total
        cur.execute("""
        SELECT sc.name, gs.qty, sc.price
        FROM guest_services gs
        JOIN service_catalog sc ON gs.service_id=sc.id
        WHERE gs.guest_id=%s
        """, (guest_id,))
        svc_rows = rows_to_dicts(cur)  # [{name, qty, price}]
        services_rows = []
        service_total = 0.0
        for r in svc_rows:
            qty = int(r["qty"] or 0)
            unit = float(r["price"] or 0.0)
            line = qty * unit
            service_total += line
            services_rows.append({
                "name": r["name"],
                "qty": qty,
                "unit_price": unit,
                "line_total": line
            })

        # --- totals
        subtotal = room_total + service_total
        gst = round(subtotal * 0.18, 2)
        grand_total = round(subtotal + gst, 2)

        # --- insert invoice
        code = next_code("invoice")
        cur.execute("""
            INSERT INTO invoices(code, guest_id, subtotal, gst_pct, gst_amount, total, paid, paid_via)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id, created_at
        """, (code, guest_id, subtotal, 18, gst, grand_total, bool(mark_paid), paid_via))
        invoice_id, created_at = cur.fetchone()

        # --- finalize room + reservation
        cur.execute("UPDATE rooms SET status='Cleaning' WHERE id=%s", (room_id,))
        cur.execute("DELETE FROM reservations WHERE id=%s", (res_id,))
        conn.commit()

        # --- build PDF
        pdf_path = build_invoice_pdf(
            hotel_name="Hotel Akshay",
            invoice_code=code,
            created_at=(created_at if isinstance(created_at, datetime) else datetime.now()),
            guest_name=guest_name,
            guest_email=guest_email,
            room_number=str(rm_number),
            room_type=str(rm_type),
            room_rate=room_price,
            nights=nights,
            services_rows=services_rows,
            subtotal=subtotal,
            gst_pct=18.0,
            gst_amount=gst,
            total=grand_total,
            paid_via=paid_via
        )

        # --- email PDF
        subject = f"Your Invoice {code} – Hotel Akshay"
        body = (
            f"Dear {guest_name},\n\n"
            f"Thank you for staying with us.\n"
            f"Please find your invoice attached.\n\n"
            f"Invoice Code: {code}\n"
            f"Total: ₹{grand_total:.2f}\n\n"
            f"Regards,\nHotel Akshay"
        )
        send_invoice_pdf(guest_email, subject, body, pdf_path)

        return invoice_id
    finally:
        cur.close(); put_conn(conn)
