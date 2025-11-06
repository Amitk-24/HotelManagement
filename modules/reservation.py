# modules/reservation.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code

def list_reservations():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
        SELECT r.id, r.code, g.name AS guest_name, rm.number AS room_number,
               r.checkin_date, r.checkout_date, r.checkin_time, r.checkout_time,
               r.status
        FROM reservations r
        JOIN guests g ON r.guest_id=g.id
        JOIN rooms rm ON r.room_id=rm.id
        ORDER BY r.id DESC
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)

def list_guests_without_reservation():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("""
        SELECT g.id, g.name FROM guests g
        WHERE NOT EXISTS (
          SELECT 1 FROM reservations r
          WHERE r.guest_id=g.id AND r.status IN ('Reserved','Occupied')
        )
        ORDER BY g.name
        """)
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)

def list_available_rooms():
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("SELECT id, number, type, price FROM rooms WHERE status='Available' ORDER BY number")
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)

def add_reservation_by_names(guest_name: str, room_number: str,
                             checkin_date: str, checkout_date: str,
                             checkin_time: str, checkout_time: str):
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("SELECT id FROM guests WHERE name=%s ORDER BY id LIMIT 1", (guest_name,))
        gr = cur.fetchone()
        if not gr: raise ValueError("Guest not found.")
        guest_id = gr[0]

        cur.execute("SELECT id FROM rooms WHERE number=%s AND status='Available' LIMIT 1", (room_number,))
        rr = cur.fetchone()
        if not rr: raise ValueError("Room not available.")
        room_id = rr[0]

        code = next_code("reservation")
        cur.execute("""
            INSERT INTO reservations(code, guest_id, room_id, checkin_date, checkout_date, checkin_time, checkout_time, status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,'Reserved') RETURNING id
        """, (code, guest_id, room_id, checkin_date, checkout_date, checkin_time, checkout_time))
        rid = cur.fetchone()[0]

        cur.execute("UPDATE rooms SET status='Reserved' WHERE id=%s", (room_id,))
        conn.commit()
        return rid, code
    finally:
        cur.close(); put_conn(conn)

def update_reservation(res_id:int, checkin_date:str=None, checkout_date:str=None,
                       checkin_time:str=None, checkout_time:str=None):
    sets=[]; vals=[]
    if checkin_date is not None:  sets.append("checkin_date=%s");  vals.append(checkin_date)
    if checkout_date is not None: sets.append("checkout_date=%s"); vals.append(checkout_date)
    if checkin_time is not None:  sets.append("checkin_time=%s");  vals.append(checkin_time)
    if checkout_time is not None: sets.append("checkout_time=%s"); vals.append(checkout_time)
    if not sets: return
    vals.append(res_id)
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute(f"UPDATE reservations SET {', '.join(sets)} WHERE id=%s", tuple(vals))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)

def delete_reservation(res_id:int):
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("SELECT room_id FROM reservations WHERE id=%s", (res_id,))
        r=cur.fetchone()
        room_id = r[0] if r else None
        cur.execute("DELETE FROM reservations WHERE id=%s", (res_id,))
        if room_id:
            cur.execute("UPDATE rooms SET status='Available' WHERE id=%s AND status='Reserved'", (room_id,))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)
