# modules/guest.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code

# ----------------------------
# helpers: simple validations
# ----------------------------
def _is_all_same_char(s: str) -> bool:
    if not s:
        return False
    return all(ch == s[0] for ch in s)

def _validate_email(email: str | None) -> None:
    if not email:
        return
    e = email.strip()
    if "@" not in e:
        raise ValueError("Email must contain '@'.")
    if _is_all_same_char(e):
        raise ValueError("Email cannot be a single repeated character.")

def _validate_phone(phone: str | None) -> None:
    if not phone:
        return
    p = phone.strip()
    if not (len(p) == 10 and p.isdigit()):
        raise ValueError("Phone must be exactly 10 digits (0-9).")

def _validate_aadhar(aadhar: str | None) -> None:
    if not aadhar:
        return
    a = aadhar.strip()
    if not (len(a) == 12 and a.isdigit()):
        raise ValueError("Aadhar must be exactly 12 digits (0-9).")


# ----------------------------
# queries
# ----------------------------
def list_guests():
    """Return recent guests with code, aligned to dashboards (show code)."""
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, code, name, aadhar, email, phone, created_at
            FROM guests
            ORDER BY id DESC
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def get_guest_by_id(guest_id: int) -> dict | None:
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, code, name, aadhar, email, phone, created_at
            FROM guests WHERE id=%s
        """, (guest_id,))
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        cur.close(); put_conn(conn)


def find_guest_id_by_name(name: str) -> int | None:
    """First match by exact name; used by some dropdown flows (not required if you pass IDs)."""
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM guests WHERE name=%s ORDER BY id LIMIT 1", (name,))
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        cur.close(); put_conn(conn)


# ----------------------------
# create / update / delete
# ----------------------------
def add_guest(name: str, aadhar: str | None, email: str | None, phone: str | None):
    """Insert guest with generated alphanumeric code."""
    _validate_aadhar(aadhar)
    _validate_email(email)
    _validate_phone(phone)

    conn = get_conn(); cur = conn.cursor()
    try:
        code = next_code("guest")
        cur.execute("""
            INSERT INTO guests(code, name, aadhar, email, phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (code, name.strip(), aadhar.strip() if aadhar else None,
              email.strip() if email else None,
              phone.strip() if phone else None))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def update_guest(guest_id: int, name: str | None = None,
                 aadhar: str | None = None, email: str | None = None,
                 phone: str | None = None):
    """Edit any/all fields. Validates inputs. Leaves unspecified fields unchanged."""
    # Validate first
    if aadhar is not None: _validate_aadhar(aadhar)
    if email  is not None: _validate_email(email)
    if phone  is not None: _validate_phone(phone)

    sets = []; vals = []
    if name is not None:
        sets.append("name=%s");   vals.append(name.strip())
    if aadhar is not None:
        sets.append("aadhar=%s"); vals.append(aadhar.strip() if aadhar else None)
    if email is not None:
        sets.append("email=%s");  vals.append(email.strip() if email else None)
    if phone is not None:
        sets.append("phone=%s");  vals.append(phone.strip() if phone else None)

    if not sets:
        return

    vals.append(guest_id)

    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute(f"UPDATE guests SET {', '.join(sets)} WHERE id=%s", tuple(vals))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def delete_guest_checked(guest_id: int):
    """
    Delete the guest ONLY if not referenced by reservations, guest_services, or invoices.
    If referenced -> raise ValueError (UI should show a RED warning popup).
    """
    conn = get_conn(); cur = conn.cursor()
    try:
        # count references
        cur.execute("SELECT COUNT(*) FROM reservations WHERE guest_id=%s", (guest_id,))
        res_cnt = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM guest_services WHERE guest_id=%s", (guest_id,))
        svc_cnt = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM invoices WHERE guest_id=%s", (guest_id,))
        inv_cnt = cur.fetchone()[0]

        if (res_cnt or svc_cnt or inv_cnt):
            raise ValueError("Cannot delete. Guest is in use (reservations/services/invoices exist).")

        cur.execute("DELETE FROM guests WHERE id=%s", (guest_id,))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
