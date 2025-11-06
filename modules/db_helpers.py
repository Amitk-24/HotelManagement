# modules/db_helpers.py

def rows_to_dicts(cur):
    """Convert psycopg2 cursor.fetchall() rows to list of dicts."""
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]