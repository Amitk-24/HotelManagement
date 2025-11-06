# modules/staff.py
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts
from .ids import next_code

ALLOWED_ROLES = {"Manager", "Receptionist", "Housekeeping"}

def _is_all_same_char(s: str) -> bool:
    if not s:
        return False
    return all(ch == s[0] for ch in s)

def validate_email(email: str) -> tuple[bool, str]:
    if not email or "@" not in email:
        return False, "Email must contain '@'."
    if _is_all_same_char(email.strip()):
        return False, "Email cannot be a single repeated character."
    return True, ""

def validate_password(password: str, min_len: int = 8) -> tuple[bool, str]:
    if not password or len(password) < min_len:
        return False, f"Password must be at least {min_len} characters."
    if _is_all_same_char(password):
        return False, "Password cannot be a single repeated character."
    return True, ""

def _validate_role(role: str) -> tuple[bool, str]:
    if role not in ALLOWED_ROLES:
        return False, f"Role must be one of: {', '.join(sorted(ALLOWED_ROLES))}"
    return True, ""

def verify_staff(email: str, password: str):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, code, name, email, role, shift FROM staff WHERE email=%s AND password=%s",
            (email, password)
        )
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        cur.close(); put_conn(conn)

def add_staff(name: str, email: str, password: str, role: str, shift: str | None = None):
    ok, msg = validate_email(email)
    if not ok: raise ValueError(msg)
    ok, msg = validate_password(password, min_len=8)
    if not ok: raise ValueError(msg)
    ok, msg = _validate_role(role)
    if not ok: raise ValueError(msg)

    conn = get_conn(); cur = conn.cursor()
    try:
        code = next_code("staff")
        cur.execute(
            "INSERT INTO staff(code,name,email,password,role,shift) VALUES (%s,%s,%s,%s,%s,%s)",
            (code, name, email, password, role, shift)
        )
        conn.commit()
    finally:
        cur.close(); put_conn(conn)

def update_staff(staff_id: int, name=None, email=None, password=None, role=None, shift=None):
    sets=[]; vals=[]
    if name is not None: sets.append("name=%s"); vals.append(name)
    if email is not None:
        ok, msg = validate_email(email)
        if not ok: raise ValueError(msg)
        sets.append("email=%s"); vals.append(email)
    if password is not None:
        ok, msg = validate_password(password, min_len=8)
        if not ok: raise ValueError(msg)
        sets.append("password=%s"); vals.append(password)
    if role is not None:
        ok, msg = _validate_role(role)
        if not ok: raise ValueError(msg)
        sets.append("role=%s"); vals.append(role)
    if shift is not None: sets.append("shift=%s"); vals.append(shift)
    if not sets: return
    vals.append(staff_id)

    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute(f"UPDATE staff SET {', '.join(sets)} WHERE id=%s", tuple(vals))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)

def delete_staff(staff_id: int, current_user_id: int | None = None):
    if current_user_id is not None and int(current_user_id) == int(staff_id):
        raise PermissionError("You cannot delete your own account.")
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("DELETE FROM staff WHERE id=%s", (staff_id,))
        conn.commit()
    finally:
        cur.close(); put_conn(conn)

def get_staff_by_id(staff_id: int) -> dict | None:
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, code, name, email, role, shift, created_at FROM staff WHERE id=%s", (staff_id,))
        row = cur.fetchone()
        if not row: return None
        cols=[d[0] for d in cur.description]
        return dict(zip(cols,row))
    finally:
        cur.close(); put_conn(conn)

def list_staff():
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("SELECT id, code, name, email, role, shift, created_at FROM staff ORDER BY id DESC")
        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)
