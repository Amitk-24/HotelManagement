# modules/reports.py
from datetime import date, datetime, timedelta
from calendar import monthrange
from db_config import get_conn, put_conn
from .db_helpers import rows_to_dicts

# ---------- Helpers: date ranges ----------
def _range_for_daily(d: date):
    start = d
    end = d + timedelta(days=1)
    return start, end

def _range_for_month(year: int, month: int):
    days = monthrange(year, month)[1]
    start = date(year, month, 1)
    end = start + timedelta(days=days)  # exclusive
    return start, end

def _range_for_year(year: int):
    start = date(year, 1, 1)
    end = date(year + 1, 1, 1)  # exclusive
    return start, end

# ---------- Revenue time series ----------
def revenue_timeseries(granularity: str, *, the_date: date | None = None,
                       year: int | None = None, month: int | None = None):
    """
    Returns list of dicts: [{label, revenue}]
    granularity: 'daily' | 'monthly' | 'yearly'
    """
    conn = get_conn(); cur = conn.cursor()
    try:
        if granularity == "daily":
            if not the_date: the_date = date.today()
            s, e = _range_for_daily(the_date)
            cur.execute("""
                SELECT to_char(created_at, 'YYYY-MM-DD') AS label,
                       COALESCE(SUM(total),0) AS revenue
                FROM invoices
                WHERE created_at >= %s AND created_at < %s
                GROUP BY 1 ORDER BY 1
            """, (s, e))

        elif granularity == "monthly":
            if not (year and month):  # default to current
                now = date.today(); year, month = now.year, now.month
            s, e = _range_for_month(year, month)
            cur.execute("""
                SELECT to_char(date_trunc('day', created_at), 'YYYY-MM-DD') AS label,
                       COALESCE(SUM(total),0) AS revenue
                FROM invoices
                WHERE created_at >= %s AND created_at < %s
                GROUP BY 1 ORDER BY 1
            """, (s, e))

        elif granularity == "yearly":
            if not year: year = date.today().year
            s, e = _range_for_year(year)
            cur.execute("""
                SELECT to_char(date_trunc('month', created_at), 'YYYY-MM') AS label,
                       COALESCE(SUM(total),0) AS revenue
                FROM invoices
                WHERE created_at >= %s AND created_at < %s
                GROUP BY 1 ORDER BY 1
            """, (s, e))
        else:
            return []

        return rows_to_dicts(cur)
    finally:
        cur.close(); put_conn(conn)

# ---------- Historical occupancy (by reservations overlap) ----------
def occupancy_breakdown(granularity: str, *, the_date: date | None = None,
                        year: int | None = None, month: int | None = None):
    """
    Returns dict:
    {
      'reserved_nights': int,
      'occupied_nights': int,
      'free_nights': int,
      'total_capacity_nights': int,
      'range_start': date, 'range_end': date
    }
    Occupancy is computed from reservations that overlap the selected range.
    Capacity = (#rooms) * (#days in range).
    """
    if granularity == "daily":
        if not the_date: the_date = date.today()
        s, e = _range_for_daily(the_date)
    elif granularity == "monthly":
        if not (year and month):
            now = date.today(); year, month = now.year, now.month
        s, e = _range_for_month(year, month)
    elif granularity == "yearly":
        if not year:
            year = date.today().year
        s, e = _range_for_year(year)
    else:
        now = date.today(); s, e = _range_for_daily(now)

    conn = get_conn(); cur = conn.cursor()
    try:
        # rooms count
        cur.execute("SELECT COUNT(*) FROM rooms")
        rooms_count = int(cur.fetchone()[0] or 0)
        total_days = (e - s).days
        capacity = rooms_count * total_days

        # Sum overlapped nights by reservation status
        # Overlap nights formula (date subtraction yields integer days):
        # LEAST(checkout_date, e) - GREATEST(checkin_date, s), max with 0
        cur.execute("""
            SELECT status,
                   SUM(GREATEST(0, (LEAST(checkout_date, %s) - GREATEST(checkin_date, %s)))) AS nights
            FROM reservations
            WHERE NOT (checkout_date <= %s OR checkin_date >= %s)
            GROUP BY status
        """, (e, s, s, e))
        rows = rows_to_dicts(cur)

        reserved = 0
        occupied = 0
        for r in rows:
            st = (r["status"] or "").capitalize()
            nights = int(r["nights"] or 0)
            if st == "Reserved":
                reserved += nights
            elif st == "Occupied":
                occupied += nights
            else:
                # include any other statuses if present
                reserved += nights

        booked = reserved + occupied
        free = max(0, capacity - booked)

        return {
            "reserved_nights": reserved,
            "occupied_nights": occupied,
            "free_nights": free,
            "total_capacity_nights": capacity,
            "range_start": s,
            "range_end": e
        }
    finally:
        cur.close(); put_conn(conn)

# ---------- Excel export ----------
def export_report_excel(granularity: str, *, the_date: date | None = None,
                        year: int | None = None, month: int | None = None,
                        outfile_path: str | None = None) -> str:
    """
    Writes an .xlsx with 2 sheets: Revenue + Occupancy.
    Returns saved file path.
    """
    from openpyxl import Workbook

    # fetch data
    ts = revenue_timeseries(granularity, the_date=the_date, year=year, month=month)
    occ = occupancy_breakdown(granularity, the_date=the_date, year=year, month=month)

    # create workbook
    wb = Workbook()
    ws_rev = wb.active
    ws_rev.title = "Revenue"

    ws_rev.append(["Label", "Revenue"])
    for row in ts:
        ws_rev.append([row["label"], float(row["revenue"] or 0)])

    ws_occ = wb.create_sheet("Occupancy")
    ws_occ.append(["Metric", "Nights"])
    ws_occ.append(["Reserved", occ["reserved_nights"]])
    ws_occ.append(["Occupied", occ["occupied_nights"]])
    ws_occ.append(["Free", occ["free_nights"]])
    ws_occ.append(["Capacity", occ["total_capacity_nights"]])
    ws_occ.append(["Range Start", occ["range_start"].isoformat()])
    ws_occ.append(["Range End (exclusive)", occ["range_end"].isoformat()])

    # save
    if not outfile_path:
        tsuffix = datetime.now().strftime("%Y%m%d_%H%M%S")
        outfile_path = f"report_{granularity}_{tsuffix}.xlsx"
    wb.save(outfile_path)
    return outfile_path
