# modules/inventory.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code

def list_inventory():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
        SELECT i.id, i.code, i.name, i.qty, i.unit, s.name AS supplier_name, i.supplier_id
        FROM inventory i
        LEFT JOIN suppliers s ON i.supplier_id=s.id
        ORDER BY i.id DESC
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def _validate_qty(qty):
    if not isinstance(qty, int):
        raise ValueError("Quantity must be integer.")
    if qty < 0:
        raise ValueError("Quantity cannot be negative.")


def add_inventory_item(name: str, qty: int, unit: str, supplier_id: int | None):
    _validate_qty(qty)

    conn=get_conn(); cur=conn.cursor()
    try:
        code = next_code("inventory")
        cur.execute(
            "INSERT INTO inventory(code,name,qty,unit,supplier_id) VALUES (%s,%s,%s,%s,%s)",
            (code, name, qty, unit, supplier_id)
        )
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def add_qty(item_id:int, qty:int):
    _validate_qty(qty)

    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("UPDATE inventory SET qty = qty + %s WHERE id=%s", (qty, item_id))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def sub_qty(item_id:int, qty:int):
    if qty < 0: qty = abs(qty)
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("UPDATE inventory SET qty = qty - %s WHERE id=%s AND qty >= %s", (qty, item_id, qty))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


# ===== NEW =====

def delete_inventory_item(item_id:int):
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("DELETE FROM inventory WHERE id=%s", (item_id,))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def update_inventory_item(item_id:int, name:str, qty:int, unit:str, supplier_id:int|None):
    _validate_qty(qty)

    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
            UPDATE inventory
            SET name=%s, qty=%s, unit=%s, supplier_id=%s
            WHERE id=%s
        """, (name, qty, unit, supplier_id, item_id))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
def get_inventory_by_id(item_id: int):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, code, name, qty, unit, supplier_id
            FROM inventory
            WHERE id=%s
        """, (item_id,))
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        cur.close(); put_conn(conn)
