# modules/services.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts

# Table name is **service_catalog** (singular). Make sure your schema matches.


def list_catalog():
    """Return all services: id, name, price, is_free (for internal use; UI hides id)."""
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, name, price, is_free FROM service_catalog ORDER BY id")
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def get_catalog_by_id(service_id: int):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, name, price, is_free FROM service_catalog WHERE id=%s", (service_id,))
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        cur.close(); put_conn(conn)


def add_catalog(name: str, price: float, is_free: bool=False):
    if not name or not name.strip():
        raise ValueError("Service name is required.")
    try:
        price = float(price)
    except:
        raise ValueError("Price must be a number.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if price == 0:
        is_free = True

    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO service_catalog(name, price, is_free) VALUES (%s,%s,%s)",
            (name.strip(), price, bool(is_free))
        )
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def update_catalog(service_id: int, name: str, price: float, is_free: bool):
    """Edit Name + Price + is_free (A2)."""
    if not service_id:
        raise ValueError("Missing service id.")
    if not name or not name.strip():
        raise ValueError("Service name is required.")
    try:
        price = float(price)
    except:
        raise ValueError("Price must be a number.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if price == 0:
        is_free = True

    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE service_catalog SET name=%s, price=%s, is_free=%s WHERE id=%s",
            (name.strip(), price, bool(is_free), service_id)
        )
        if cur.rowcount == 0:
            raise ValueError("Service not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def delete_catalog(service_id: int):
    if not service_id:
        raise ValueError("Missing service id.")
    conn = get_conn(); cur = conn.cursor()
    try:
        # Optional: block delete if service used in guest_services
        cur.execute("SELECT 1 FROM guest_services WHERE service_id=%s LIMIT 1", (service_id,))
        used = cur.fetchone()
        if used:
            raise ValueError("Cannot delete: service already used by guests.")

        cur.execute("DELETE FROM service_catalog WHERE id=%s", (service_id,))
        if cur.rowcount == 0:
            raise ValueError("Service not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


# Reception-style helpers (unchanged)
def list_reserved_guests():
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("""
        SELECT DISTINCT g.id, g.name
        FROM reservations r
        JOIN guests g ON r.guest_id=g.id
        WHERE r.status='Reserved'
        ORDER BY g.name
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def add_service_to_guest_by_name(guest_name: str, service_id: int, qty: int = 1):
    if not guest_name or not str(guest_name).strip():
        raise ValueError("Guest is required.")
    if not str(qty).isdigit() or int(qty) <= 0:
        raise ValueError("Quantity must be a positive integer.")

    conn = get_conn(); cur = conn.cursor()
    try:
        # ensure guest is currently reserved
        cur.execute("""
        SELECT DISTINCT g.id
        FROM reservations r JOIN guests g ON r.guest_id=g.id
        WHERE r.status='Reserved' AND g.name=%s
        ORDER BY g.id LIMIT 1
        """, (guest_name,))
        gr = cur.fetchone()
        if not gr:
            raise ValueError("Guest not currently reserved.")
        guest_id = gr[0]

        # ensure service exists
        cur.execute("SELECT 1 FROM service_catalog WHERE id=%s", (service_id,))
        if not cur.fetchone():
            raise ValueError("Service not found.")

        cur.execute(
            "INSERT INTO guest_services(guest_id, service_id, qty) VALUES (%s,%s,%s)",
            (guest_id, service_id, int(qty))
        )
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
