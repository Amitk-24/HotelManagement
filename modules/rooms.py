# modules/rooms.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts

def list_rooms():
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, number, type, price, status
            FROM rooms
            ORDER BY number
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)


def update_room_status(room_id: int, status: str):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("UPDATE rooms SET status=%s WHERE id=%s", (status, room_id))
        if cur.rowcount == 0:
            raise ValueError("Room id not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)


def update_room_status_by_number(number: str, status: str):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("UPDATE rooms SET status=%s WHERE number=%s", (status, number))
        if cur.rowcount == 0:
            raise ValueError("Room number not found.")
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
