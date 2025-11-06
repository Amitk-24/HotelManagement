# modules/supplier.py
import re
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code

# ===== validation helpers =====
def _no_long_repeat(s: str, limit: int = 10) -> bool:
    """Return True if any character repeats consecutively more than 'limit' times."""
    if not s:
        return True
    return re.search(r"(.)\1{" + str(limit) + r",}", s) is None

def _validate_email(email: str | None):
    if not email:
        return  # allow blank; enforce only when provided
    if "@" not in email:
        raise ValueError("Email must contain '@'.")
    if not _no_long_repeat(email, 10):
        raise ValueError("Email cannot have a character repeating more than 10 times.")

def _validate_contact(contact: str | None):
    if not contact:
        return  # allow blank
    if not re.fullmatch(r"\d{10}", contact):
        raise ValueError("Contact must be exactly 10 digits.")
    if not _no_long_repeat(contact, 10):
        raise ValueError("Contact cannot have a character repeating more than 10 times.")


# ===== CRUD =====
def list_suppliers():
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, code, name, contact, email FROM suppliers ORDER BY id DESC")
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def get_supplier_by_id(supplier_id: int):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, code, name, contact, email FROM suppliers WHERE id=%s", (supplier_id,))
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        cur.close(); put_conn(conn)


def add_supplier(name: str, contact: str, email: str):
    if not name or not name.strip():
        raise ValueError("Supplier name is required.")
    _validate_contact(contact.strip() if contact else "")
    _validate_email(email.strip() if email else "")

    conn = get_conn(); cur = conn.cursor()
    try:
        code = next_code("supplier")
        cur.execute(
            "INSERT INTO suppliers(code, name, contact, email) VALUES (%s,%s,%s,%s)",
            (code, name.strip(), contact.strip() if contact else None, email.strip() if email else None)
        )
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def update_supplier(supplier_id: int, name: str, contact: str, email: str):
    if not supplier_id:
        raise ValueError("Missing supplier id.")
    if not name or not name.strip():
        raise ValueError("Supplier name is required.")
    _validate_contact(contact.strip() if contact else "")
    _validate_email(email.strip() if email else "")

    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE suppliers SET name=%s, contact=%s, email=%s WHERE id=%s",
            (name.strip(), contact.strip() if contact else None, email.strip() if email else None, supplier_id)
        )
        if cur.rowcount == 0:
            raise ValueError("Supplier not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def delete_supplier(supplier_id: int):
    if not supplier_id:
        raise ValueError("Missing supplier id.")
    conn = get_conn(); cur = conn.cursor()
    try:
        # Optional safety: block delete if used by inventory
        cur.execute("SELECT 1 FROM inventory WHERE supplier_id=%s LIMIT 1", (supplier_id,))
        if cur.fetchone():
            raise ValueError("Cannot delete: supplier is linked to inventory items.")
        cur.execute("DELETE FROM suppliers WHERE id=%s", (supplier_id,))
        if cur.rowcount == 0:
            raise ValueError("Supplier not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
