# modules/ids.py
from db_config import get_conn, put_conn

PREFIXES = {
    "guest": "GST",
    "reservation": "RSV",
    "invoice": "INV",
    "staff": "STF",
    "inventory": "ITM",
    "supplier": "SUP",
}

def next_code(entity: str, width: int = 6) -> str:
    """
    Atomically increments id_counters for `entity` and returns PREFIX + zero-padded number.
    e.g., GST000123
    """
    prefix = PREFIXES.get(entity, entity[:3].upper())
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT next_val FROM id_counters WHERE entity=%s FOR UPDATE", (entity,))
        row = cur.fetchone()
        if not row:
            cur.execute("INSERT INTO id_counters(entity,next_val) VALUES (%s,1) RETURNING next_val", (entity,))
            row = cur.fetchone()
        n = row[0]
        cur.execute("UPDATE id_counters SET next_val = next_val + 1 WHERE entity=%s", (entity,))
        conn.commit()
        return f"{prefix}{str(n).zfill(width)}"
    finally:
        cur.close(); put_conn(conn)
