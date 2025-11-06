# manager_dashboard.py
import customtkinter as ctk
from datetime import date, datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# CTk global stability
ctk.set_default_color_theme("blue")
ctk.deactivate_animations = True
ctk.set_appearance_mode("dark")

# modules
from modules import (
    guest,
    rooms,
    reservation,
    services,
    payment,
    staff as staff_mod,
    inventory,
    supplier,
    reports,
)

from popups.room_status_popup import RoomStatusPopup

SIDEBAR_WIDTH = 330


class ManagerDashboard(ctk.CTk):
    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user or {}

        # fonts
        self.FONT_TITLE = ctk.CTkFont(size=22, weight="bold")
        self.FONT_HDR = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=18)

        self.title("Manager Dashboard")
        self.geometry("1800x1000")
        self.minsize(1700, 950)

        self.views = {}
        self.active_view = None

        self._build_layout()
        self.switch_view("Guests")

        self.mainloop()

    # ===== LAYOUT =====
    def _build_layout(self):
        self.grid_columnconfigure(0, minsize=SIDEBAR_WIDTH)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self._build_sidebar(self.sidebar)

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        # views
        self.views["Guests"] = self._make_guests_view(self.content)
        self.views["Rooms"] = self._make_rooms_view(self.content)
        self.views["Reservations"] = self._make_reservations_view(self.content)
        self.views["Services"] = self._make_services_view(self.content)
        self.views["Payments"] = self._make_payments_view(self.content)
        self.views["Staff"] = self._make_staff_view(self.content)
        self.views["Inventory"] = self._make_inventory_view(self.content)
        self.views["Suppliers"] = self._make_suppliers_view(self.content)
        self.views["Reports"] = self._make_reports_view(self.content)

    def _build_sidebar(self, parent):
        ctk.CTkLabel(parent, text="Hotel Admin", font=self.FONT_TITLE).pack(
            padx=20, pady=(20, 6), anchor="w"
        )
        ctk.CTkLabel(
            parent, text="Manager", text_color=("gray70", "gray80"), font=self.FONT_NORMAL
        ).pack(padx=20, pady=(0, 20), anchor="w")

        buttons = [
            ("👤  Guests", "Guests"),
            ("🚪  Rooms", "Rooms"),
            ("📅  Reservations", "Reservations"),
            ("🧩  Services", "Services"),
            ("💳  Payments", "Payments"),
            ("👥  Staff", "Staff"),
            ("📦  Inventory", "Inventory"),
            ("📇  Suppliers", "Suppliers"),
            ("📈  Reports", "Reports"),
        ]
        self.nav_buttons = {}

        for label, key in buttons:
            btn = ctk.CTkButton(
                parent,
                text=label,
                anchor="w",
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                text_color=("black", "white"),
                font=self.FONT_NORMAL,
                command=lambda k=key: self.switch_view(k),
            )
            btn.pack(padx=16, pady=4, fill="x")
            self.nav_buttons[key] = btn

        ctk.CTkLabel(parent, text="").pack(expand=True)
        ctk.CTkButton(
            parent,
            text="🚪  Logout",
            anchor="w",
            font=self.FONT_NORMAL,
            fg_color=("#e2e2e2", "#2b2b2b"),
            hover_color=("#d0d0d0", "#242424"),
            command=self.logout,
        ).pack(fill="x", padx=16, pady=(4, 20))

    def switch_view(self, key: str):
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color=("gray90", "#2d2d2d") if k == key else "transparent")

        if self.active_view:
            self.active_view.pack_forget()

        view = self.views[key]
        view.pack(fill="both", expand=True, padx=16, pady=16)
        self.active_view = view

    def logout(self):
        self.destroy()
        from main import LoginWindow

        LoginWindow().mainloop()

    def _toolbar(self, parent, title: str):
        bar = ctk.CTkFrame(parent)
        bar.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(bar, text=title, font=self.FONT_TITLE).pack(side="left", padx=8)
        return bar

    # ===== generic CTk table helpers =====
    def _make_table(self, parent, headers: list[str]):
        """
        Builds a scrollable table:
        - header row (bold)
        - data container (scrollable)
        Returns (container_frame, header_frame, scrollable_frame)
        """
        container = ctk.CTkFrame(parent)
        container.pack(fill="both", expand=True)

        header = ctk.CTkFrame(container)
        header.pack(fill="x", padx=6, pady=(2, 0))

        # equal weight columns
        for i in range(len(headers)):
            header.grid_columnconfigure(i, weight=1)
        for idx, h in enumerate(headers):
            ctk.CTkLabel(header, text=h, font=self.FONT_HDR).grid(
                row=0, column=idx, padx=6, pady=6, sticky="w"
            )

        body = ctk.CTkScrollableFrame(container, height=680)
        body.pack(fill="both", expand=True, padx=6, pady=8)

        # body has same number of columns
        for i in range(len(headers)):
            body.grid_columnconfigure(i, weight=1)

        return container, header, body

    def _add_row_widgets(self, frame, row, values, actions=None):
        """
        values: list[str] -> texts for each column (except last if actions provided)
        actions: list[(btn_text, callback)] -> will be placed in the last cell (horizontally)
        """
        col_count = frame.grid_size()[0] or len(values) + (1 if actions else 0)
        for i, text in enumerate(values):
            ctk.CTkLabel(frame, text=text, font=self.FONT_NORMAL, anchor="w").grid(
                row=row, column=i, padx=6, pady=6, sticky="w"
            )
        if actions:
            act_cell = ctk.CTkFrame(frame, fg_color="transparent")
            act_cell.grid(row=row, column=len(values), padx=6, pady=6, sticky="w")
            for (txt, cb) in actions:
                ctk.CTkButton(act_cell, text=txt, width=80, command=cb).pack(
                    side="left", padx=5
                )

    # ===================== GUESTS =====================
    def _make_guests_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "👤 Guests")

        ctk.CTkButton(bar, text="➕ Add", command=self._add_guest_popup, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )
        ctk.CTkButton(
            bar, text="🔄 Refresh", command=self.refresh_guests, font=self.FONT_NORMAL
        ).pack(side="right", padx=6)

        self.g_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.g_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Name", "Aadhar", "Email", "Phone", "Actions"]
        self.g_tbl, _, self.g_body = self._make_table(frame, headers)

        self.refresh_guests()
        return frame

    def _gsay(self, msg):
        self.g_msg.configure(text=msg)
        self.after(2500, lambda: self.g_msg.configure(text=""))

    def refresh_guests(self):
        for w in self.g_body.winfo_children():
            w.destroy()
        rows = guest.list_guests()
        for r, g in enumerate(rows, start=1):
            vals = [g["name"], g.get("aadhar") or "", g.get("email") or "", g.get("phone") or ""]
            gid = g["id"]

            def do_edit(gid=gid):
                self._edit_guest_popup(gid)

            def do_delete(gid=gid):
                try:
                    guest.delete_guest_checked(gid)
                    self.refresh_guests()
                except Exception as e:
                    self._gsay(str(e))

            self._add_row_widgets(self.g_body, r, vals, [("Edit", do_edit), ("Delete", do_delete)])

    def _add_guest_popup(self):
        win = ctk.CTkToplevel(self)
        win.title("Add Guest")
        win.geometry("420x360")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12)
        f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Add Guest", font=self.FONT_TITLE).pack(pady=(6, 8))

        e_name = ctk.CTkEntry(f, placeholder_text="Name"); e_name.pack(fill="x", pady=6)
        e_aad = ctk.CTkEntry(f, placeholder_text="Aadhar (12 digits or blank)"); e_aad.pack(fill="x", pady=6)
        e_email = ctk.CTkEntry(f, placeholder_text="Email"); e_email.pack(fill="x", pady=6)
        e_phone = ctk.CTkEntry(f, placeholder_text="Phone (10 digits or blank)"); e_phone.pack(fill="x", pady=6)
        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(2, 8))

        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(pady=(4, 6))
        def save():
            try:
                guest.add_guest(
                    e_name.get().strip(),
                    e_aad.get().strip(),
                    e_email.get().strip(),
                    e_phone.get().strip(),
                )
                self.refresh_guests()
                win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
                self.after(2500, lambda: msg.configure(text=""))
        ctk.CTkButton(row, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(row, text="Save", width=90, command=save).pack(side="right", padx=6)
        win.bind("<Return>", lambda _e: save())

    def _edit_guest_popup(self, gid: int):
        g = guest.get_guest_by_id(gid)
        if not g:
            self._gsay("Guest not found")
            return
        win = ctk.CTkToplevel(self)
        win.title("Edit Guest")
        win.geometry("420x360")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Guest", font=self.FONT_TITLE).pack(pady=(6, 8))

        e_name = ctk.CTkEntry(f); e_name.insert(0, g.get("name") or ""); e_name.pack(fill="x", pady=6)
        e_aad = ctk.CTkEntry(f); e_aad.insert(0, g.get("aadhar") or ""); e_aad.pack(fill="x", pady=6)
        e_email = ctk.CTkEntry(f); e_email.insert(0, g.get("email") or ""); e_email.pack(fill="x", pady=6)
        e_phone = ctk.CTkEntry(f); e_phone.insert(0, g.get("phone") or ""); e_phone.pack(fill="x", pady=6)
        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(2, 8))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(4, 6))
        def save():
            try:
                guest.update_guest(
                    gid,
                    name=e_name.get().strip(),
                    aadhar=e_aad.get().strip(),
                    email=e_email.get().strip(),
                    phone=e_phone.get().strip(),
                )
                self.refresh_guests(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
                self.after(2500, lambda: msg.configure(text=""))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== ROOMS =====================
    def _make_rooms_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "🚪 Rooms")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_rooms, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.r_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.r_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Room No", "Type", "Price (₹)", "Status", "Actions"]
        self.r_tbl, _, self.r_body = self._make_table(frame, headers)

        self.refresh_rooms()
        return frame

    def _rsay(self, msg):
        self.r_msg.configure(text=msg)
        self.after(2500, lambda: self.r_msg.configure(text=""))

    def refresh_rooms(self):
        for w in self.r_body.winfo_children():
            w.destroy()
        data = rooms.list_rooms()
        for r, rm in enumerate(data, start=1):
            vals = [rm["number"], rm["type"], f"{rm['price']}", rm["status"]]
            number = rm["number"]

            def change_status(number=number):
                def on_save(room_number, status):
                    rooms.update_room_status_by_number(room_number, status)
                    self.refresh_rooms()
                RoomStatusPopup(self, role="Manager", on_save=on_save)
                # prefill number:
                # (optional) could auto-fill, but CTkEntry set requires reference; skipping for simplicity.

            self._add_row_widgets(self.r_body, r, vals, [("Change", change_status)])

    # ===================== RESERVATIONS =====================
    def _make_reservations_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "📅 Reservations")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_res, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.res_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.res_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Guest", "Room No", "Check-in", "Check-out", "Status", "Actions"]
        self.res_tbl, _, self.res_body = self._make_table(frame, headers)

        self.refresh_res()
        return frame

    def _rsay2(self, msg):
        self.res_msg.configure(text=msg)
        self.after(2500, lambda: self.res_msg.configure(text=""))

    def refresh_res(self):
        for w in self.res_body.winfo_children():
            w.destroy()
        data = reservation.list_reservations()
        for r, rs in enumerate(data, start=1):
            vals = [
                rs["guest_name"],
                str(rs["room_number"]),
                f"{rs['checkin_date']} {rs.get('checkin_time') or ''}".strip(),
                f"{rs['checkout_date']} {rs.get('checkout_time') or ''}".strip(),
                rs["status"],
            ]
            resid = rs["id"]

            def do_edit(resid=resid):
                self._edit_reservation_popup(resid)

            def do_delete(resid=resid):
                try:
                    reservation.delete_reservation(resid)
                    self.refresh_res()
                except Exception as e:
                    self._rsay2(str(e))

            self._add_row_widgets(self.res_body, r, vals, [("Edit", do_edit), ("Delete", do_delete)])

    def _edit_reservation_popup(self, resid: int):
        data = reservation.get_reservation_by_id(resid)
        if not data:
            self._rsay2("Reservation not found"); return
        win = ctk.CTkToplevel(self)
        win.title("Edit Reservation")
        win.geometry("500x420")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Reservation", font=self.FONT_TITLE).pack(pady=(6, 8))

        # inputs
        row1 = ctk.CTkFrame(f, fg_color="transparent"); row1.pack(fill="x", pady=4)
        ctk.CTkLabel(row1, text="Check-in Date (YYYY-MM-DD)", width=220, anchor="w").pack(side="left")
        e_cid = ctk.CTkEntry(row1); e_cid.insert(0, str(data.get("checkin_date") or "")); e_cid.pack(side="left", padx=6)

        row2 = ctk.CTkFrame(f, fg_color="transparent"); row2.pack(fill="x", pady=4)
        ctk.CTkLabel(row2, text="Check-in Time (HH:MM)", width=220, anchor="w").pack(side="left")
        e_cit = ctk.CTkEntry(row2); e_cit.insert(0, str(data.get("checkin_time") or "")); e_cit.pack(side="left", padx=6)

        row3 = ctk.CTkFrame(f, fg_color="transparent"); row3.pack(fill="x", pady=4)
        ctk.CTkLabel(row3, text="Check-out Date (YYYY-MM-DD)", width=220, anchor="w").pack(side="left")
        e_cod = ctk.CTkEntry(row3); e_cod.insert(0, str(data.get("checkout_date") or "")); e_cod.pack(side="left", padx=6)

        row4 = ctk.CTkFrame(f, fg_color="transparent"); row4.pack(fill="x", pady=4)
        ctk.CTkLabel(row4, text="Check-out Time (HH:MM)", width=220, anchor="w").pack(side="left")
        e_cot = ctk.CTkEntry(row4); e_cot.insert(0, str(data.get("checkout_time") or "")); e_cot.pack(side="left", padx=6)

        row5 = ctk.CTkFrame(f, fg_color="transparent"); row5.pack(fill="x", pady=4)
        ctk.CTkLabel(row5, text="Status", width=220, anchor="w").pack(side="left")
        dd_status = ctk.CTkOptionMenu(row5, values=["Reserved", "Occupied", "Cleaning", "Maintenance"])
        dd_status.set(data.get("status") or "Reserved"); dd_status.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(2, 8))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack()
        def save():
            try:
                reservation.update_reservation(
                    resid,
                    checkin_date=e_cid.get().strip() or None,
                    checkin_time=e_cit.get().strip() or None,
                    checkout_date=e_cod.get().strip() or None,
                    checkout_time=e_cot.get().strip() or None,
                    status=dd_status.get().strip() or None,
                )
                self.refresh_res(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e)); self.after(2500, lambda: msg.configure(text=""))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===== SERVICES (Manager — table with Edit/Delete) =====
    def _make_services_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "🧩 Services (Catalog)")
        ctk.CTkButton(bar, text="➕ Add", command=self.add_service, font=self.FONT_NORMAL).pack(side="right", padx=6)
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_services, font=self.FONT_NORMAL).pack(side="right", padx=6)

        self.s_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.s_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Service", "Price (₹)", "Free", "Actions"]
        self.s_tbl = ctk.CTkFrame(frame); self.s_tbl.pack(fill="both", expand=True)
        # header
        hdr = ctk.CTkFrame(self.s_tbl); hdr.pack(fill="x", padx=6, pady=(2, 0))
        for i in range(4): hdr.grid_columnconfigure(i, weight=1)
        for idx, h in enumerate(headers):
            ctk.CTkLabel(hdr, text=h, font=self.FONT_HDR).grid(row=0, column=idx, padx=6, pady=6, sticky="w")
        # body
        self.s_body = ctk.CTkScrollableFrame(self.s_tbl, height=680); self.s_body.pack(fill="both", expand=True, padx=6, pady=8)
        for i in range(4): self.s_body.grid_columnconfigure(i, weight=1)

        self.refresh_services()
        return frame

    def _ssay(self, msg):
        self.s_msg.configure(text=msg)
        self.after(2500, lambda: self.s_msg.configure(text=""))

    def refresh_services(self):
        for w in self.s_body.winfo_children():
            w.destroy()
        data = services.list_catalog()
        for r, s in enumerate(data, start=1):
            sid = s["id"]
            vals = [s["name"], f"{s['price']}", "Yes" if s["is_free"] else "No"]

            def do_edit(sid=sid):
                self._edit_service_popup(sid)

            def do_delete(sid=sid):
                try:
                    services.delete_catalog(sid)
                    self.refresh_services()
                except Exception as e:
                    self._ssay(str(e))

            # row
            for i, text in enumerate(vals):
                ctk.CTkLabel(self.s_body, text=text, font=self.FONT_NORMAL, anchor="w").grid(
                    row=r, column=i, padx=6, pady=6, sticky="w"
                )
            act = ctk.CTkFrame(self.s_body, fg_color="transparent"); act.grid(row=r, column=len(vals), padx=6, pady=6, sticky="w")
            ctk.CTkButton(act, text="Edit", width=86, command=do_edit).pack(side="left", padx=5)
            ctk.CTkButton(act, text="Delete", width=86, command=do_delete).pack(side="left", padx=5)

    def add_service(self):
        win = ctk.CTkToplevel(self); win.title("Add Service"); win.geometry("420x320"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Add Service", font=self.FONT_TITLE).pack(pady=(6,8))

        en_name = ctk.CTkEntry(f, placeholder_text="Service name"); en_name.pack(fill="x", pady=6)
        en_price = ctk.CTkEntry(f, placeholder_text="Price (₹)"); en_price.pack(fill="x", pady=6)
        dd_free = ctk.CTkOptionMenu(f, values=["No","Yes"]); dd_free.set("No"); dd_free.pack(fill="x", pady=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()

        def save():
            try:
                name = en_name.get().strip()
                price = float(en_price.get().strip() or "0")
                is_free = (dd_free.get() == "Yes")
                services.add_catalog(name, price, is_free)
                self.refresh_services(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(8,4))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    def _edit_service_popup(self, service_id: int):
        s = services.get_catalog_by_id(service_id)
        if not s:
            self._ssay("Service not found"); return

        win = ctk.CTkToplevel(self); win.title("Edit Service"); win.geometry("420x360"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Service", font=self.FONT_TITLE).pack(pady=(6,8))

        en_name = ctk.CTkEntry(f); en_name.insert(0, s["name"]); en_name.pack(fill="x", pady=6)
        en_price = ctk.CTkEntry(f); en_price.insert(0, str(s["price"])); en_price.pack(fill="x", pady=6)
        dd_free = ctk.CTkOptionMenu(f, values=["No","Yes"]); dd_free.set("Yes" if s["is_free"] else "No"); dd_free.pack(fill="x", pady=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()

        def save():
            try:
                name = en_name.get().strip()
                price = float(en_price.get().strip() or "0")
                is_free = (dd_free.get() == "Yes")
                services.update_catalog(service_id, name, price, is_free)
                self.refresh_services(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(8,4))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== PAYMENTS (read-only rows) =====================
    def _make_payments_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "💳 Payments")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_invoices, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        headers = ["Guest", "Subtotal (₹)", "GST %", "GST (₹)", "Total (₹)", "Paid", "Via"]
        self.p_tbl, _, self.p_body = self._make_table(frame, headers)

        self.refresh_invoices()
        return frame

    def refresh_invoices(self):
        for w in self.p_body.winfo_children():
            w.destroy()
        for r, iv in enumerate(payment.list_invoices(), start=1):
            vals = [
                iv["guest_name"],
                f"{iv['subtotal']}",
                f"{iv['gst_pct']}",
                f"{iv['gst_amount']}",
                f"{iv['total']}",
                "Yes" if iv["paid"] else "No",
                iv.get("paid_via") or "",
            ]
            self._add_row_widgets(self.p_body, r, vals, actions=None)

    # ===================== STAFF =====================
    def _make_staff_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "👥 Staff")
        ctk.CTkButton(bar, text="➕ Add", command=self._add_staff_popup, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_staff, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.st_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.st_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Name", "Role", "Email", "Shift", "Actions"]
        self.st_tbl, _, self.st_body = self._make_table(frame, headers)

        self.refresh_staff()
        return frame

    def _stsay(self, msg):
        self.st_msg.configure(text=msg)
        self.after(2500, lambda: self.st_msg.configure(text=""))

    def refresh_staff(self):
        for w in self.st_body.winfo_children():
            w.destroy()
        for r, s in enumerate(staff_mod.list_staff(), start=1):
            vals = [s["name"], s["role"], s["email"], s.get("shift") or ""]
            sid = s["id"]

            def do_edit(sid=sid):
                self._edit_staff_popup(sid)

            def do_delete(sid=sid):
                try:
                    current_id = (self.current_user or {}).get("id")
                    staff_mod.delete_staff(sid, current_user_id=current_id)
                    self.refresh_staff()
                except Exception as e:
                    self._stsay(str(e))

            self._add_row_widgets(self.st_body, r, vals, [("Edit", do_edit), ("Delete", do_delete)])

    def _add_staff_popup(self):
        win = ctk.CTkToplevel(self); win.title("Add Staff"); win.geometry("520x420"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Add Staff", font=self.FONT_TITLE).pack(pady=(6, 8))
        e_name = ctk.CTkEntry(f, placeholder_text="Name"); e_name.pack(fill="x", pady=6)
        e_email = ctk.CTkEntry(f, placeholder_text="Email"); e_email.pack(fill="x", pady=6)
        e_pass = ctk.CTkEntry(f, placeholder_text="Password"); e_pass.pack(fill="x", pady=6)
        e_role = ctk.CTkEntry(f, placeholder_text="Role (Manager/Receptionist/Housekeeping)"); e_role.pack(fill="x", pady=6)
        e_shift = ctk.CTkEntry(f, placeholder_text="Shift (e.g. 09:00-18:00)"); e_shift.pack(fill="x", pady=6)
        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()
        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(6,6))
        def save():
            try:
                staff_mod.add_staff(
                    e_name.get().strip(),
                    e_email.get().strip(),
                    e_pass.get().strip(),
                    e_role.get().strip(),
                    e_shift.get().strip() or None,
                )
                self.refresh_staff(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    def _edit_staff_popup(self, sid: int):
        s = staff_mod.get_staff_by_id(sid)
        if not s:
            self._stsay("Staff not found"); return
        win = ctk.CTkToplevel(self); win.title("Edit Staff"); win.geometry("520x420"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Staff", font=self.FONT_TITLE).pack(pady=(6, 8))
        e_name = ctk.CTkEntry(f); e_name.insert(0, s.get("name") or ""); e_name.pack(fill="x", pady=6)
        e_email = ctk.CTkEntry(f); e_email.insert(0, s.get("email") or ""); e_email.pack(fill="x", pady=6)
        e_role = ctk.CTkEntry(f); e_role.insert(0, s.get("role") or ""); e_role.pack(fill="x", pady=6)
        e_shift = ctk.CTkEntry(f); e_shift.insert(0, s.get("shift") or ""); e_shift.pack(fill="x", pady=6)
        e_pass = ctk.CTkEntry(f, placeholder_text="(leave blank to keep)"); e_pass.pack(fill="x", pady=6)
        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()
        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(6,6))
        def save():
            try:
                kwargs = {
                    "name": e_name.get().strip(),
                    "email": e_email.get().strip(),
                    "role": e_role.get().strip(),
                    "shift": e_shift.get().strip(),
                }
                pw = e_pass.get().strip()
                if pw: kwargs["password"] = pw
                staff_mod.update_staff(sid, **kwargs)
                self.refresh_staff(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== INVENTORY =====================
    def _make_inventory_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "📦 Inventory")
        ctk.CTkButton(bar, text="➕ Add", command=self._add_inventory_popup, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_inventory, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.i_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.i_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Item", "Qty", "Unit", "Supplier", "Actions"]
        self.i_tbl, _, self.i_body = self._make_table(frame, headers)

        self.refresh_inventory()
        return frame

    def _isay(self, msg):
        self.i_msg.configure(text=msg)
        self.after(2500, lambda: self.i_msg.configure(text=""))

    def refresh_inventory(self):
        for w in self.i_body.winfo_children():
            w.destroy()
        data = inventory.list_inventory()
        for r, it in enumerate(data, start=1):
            vals = [it["name"], str(it["qty"]), it.get("unit") or "", it.get("supplier_name") or "-"]
            item_id = it["id"]

            def do_edit(item_id=item_id):
                self._edit_inventory_popup(item_id)

            def do_delete(item_id=item_id):
                try:
                    inventory.delete_inventory_item(item_id)
                    self.refresh_inventory()
                except Exception as e:
                    self._isay(str(e))

            self._add_row_widgets(self.i_body, r, vals, [("Edit", do_edit), ("Delete", do_delete)])

    def _add_inventory_popup(self):
        win = ctk.CTkToplevel(self); win.title("Add Inventory"); win.geometry("560x360"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Add Inventory Item", font=self.FONT_TITLE).pack(pady=(6, 8))

        r1 = ctk.CTkFrame(f, fg_color="transparent"); r1.pack(fill="x", pady=4)
        ctk.CTkLabel(r1, text="Name", width=130, anchor="w").pack(side="left")
        en_name = ctk.CTkEntry(r1); en_name.pack(side="left", padx=6, fill="x", expand=True)

        r2 = ctk.CTkFrame(f, fg_color="transparent"); r2.pack(fill="x", pady=4)
        ctk.CTkLabel(r2, text="Quantity", width=130, anchor="w").pack(side="left")
        en_qty = ctk.CTkEntry(r2, placeholder_text="integer"); en_qty.pack(side="left", padx=6, fill="x", expand=True)

        r3 = ctk.CTkFrame(f, fg_color="transparent"); r3.pack(fill="x", pady=4)
        ctk.CTkLabel(r3, text="Unit", width=130, anchor="w").pack(side="left")
        en_unit = ctk.CTkEntry(r3, placeholder_text="pcs/kg/etc"); en_unit.pack(side="left", padx=6, fill="x", expand=True)

        # supplier dropdown (name + ID shown only in dropdown)
        sups = supplier.list_suppliers()
        sup_map = {"(None)": None}
        values = ["(None)"]
        for s in sups:
            label = f"{s['name']} (ID {s['id']})"
            sup_map[label] = s["id"]
            values.append(label)

        r4 = ctk.CTkFrame(f, fg_color="transparent"); r4.pack(fill="x", pady=4)
        ctk.CTkLabel(r4, text="Supplier", width=130, anchor="w").pack(side="left")
        dd_sup = ctk.CTkOptionMenu(r4, values=values); dd_sup.set("(None)"); dd_sup.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()
        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(pady=(6,6))
        def save():
            name = en_name.get().strip()
            qty_txt = en_qty.get().strip() or "0"
            unit = (en_unit.get() or "").strip()
            sel = dd_sup.get(); supplier_id = sup_map.get(sel, None)
            try:
                qty = int(qty_txt)
            except:
                qty = 0
            if not name:
                msg.configure(text="Name required"); return
            try:
                inventory.add_inventory_item(name, qty, unit, supplier_id)
                self.refresh_inventory(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
        ctk.CTkButton(row, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(row, text="Save", width=90, command=save).pack(side="right", padx=6)

    def _edit_inventory_popup(self, item_id: int):
        it = inventory.get_inventory_by_id(item_id)
        if not it:
            self._isay("Item not found"); return
        win = ctk.CTkToplevel(self); win.title("Edit Inventory"); win.geometry("560x360"); win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Inventory Item", font=self.FONT_TITLE).pack(pady=(6, 8))

        r1 = ctk.CTkFrame(f, fg_color="transparent"); r1.pack(fill="x", pady=4)
        ctk.CTkLabel(r1, text="Name", width=130, anchor="w").pack(side="left")
        en_name = ctk.CTkEntry(r1); en_name.insert(0, it.get("name") or ""); en_name.pack(side="left", padx=6, fill="x", expand=True)

        r2 = ctk.CTkFrame(f, fg_color="transparent"); r2.pack(fill="x", pady=4)
        ctk.CTkLabel(r2, text="Quantity", width=130, anchor="w").pack(side="left")
        en_qty = ctk.CTkEntry(r2, placeholder_text="integer >= 0"); en_qty.insert(0, str(it.get("qty") or 0)); en_qty.pack(side="left", padx=6, fill="x", expand=True)

        r3 = ctk.CTkFrame(f, fg_color="transparent"); r3.pack(fill="x", pady=4)
        ctk.CTkLabel(r3, text="Unit", width=130, anchor="w").pack(side="left")
        en_unit = ctk.CTkEntry(r3, placeholder_text="pcs/kg/etc"); en_unit.insert(0, it.get("unit") or ""); en_unit.pack(side="left", padx=6, fill="x", expand=True)

        sups = supplier.list_suppliers()
        sup_map = {"(None)": None}
        values = ["(None)"]
        pre = "(None)"
        sid = it.get("supplier_id")
        for s in sups:
            label = f"{s['name']} (ID {s['id']})"
            sup_map[label] = s["id"]
            values.append(label)
            if sid is not None and s["id"] == sid:
                pre = label

        r4 = ctk.CTkFrame(f, fg_color="transparent"); r4.pack(fill="x", pady=4)
        ctk.CTkLabel(r4, text="Supplier", width=130, anchor="w").pack(side="left")
        dd_sup = ctk.CTkOptionMenu(r4, values=values); dd_sup.set(pre); dd_sup.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()
        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(pady=(6,6))
        def save():
            name = en_name.get().strip()
            qty_txt = en_qty.get().strip()
            unit = (en_unit.get() or "").strip()
            sel = dd_sup.get(); supplier_id = sup_map.get(sel, None)
            if not qty_txt.isdigit():
                msg.configure(text="Quantity must be integer"); return
            qv = int(qty_txt)
            if not name:
                msg.configure(text="Name required"); return
            try:
                inventory.update_inventory_item(item_id, name, qv, unit, supplier_id)
                self.refresh_inventory(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
        ctk.CTkButton(row, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(row, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===== SUPPLIERS (Manager — table with Edit/Delete) =====
    def _make_suppliers_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "📇 Suppliers")
        ctk.CTkButton(bar, text="➕ Add", command=self.add_supplier, font=self.FONT_NORMAL).pack(side="right", padx=6)
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_suppliers, font=self.FONT_NORMAL).pack(side="right", padx=6)

        self.sup_msg = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.sup_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Name", "Contact", "Email", "Actions"]
        self.sup_tbl = ctk.CTkFrame(frame); self.sup_tbl.pack(fill="both", expand=True)
        hdr = ctk.CTkFrame(self.sup_tbl); hdr.pack(fill="x", padx=6, pady=(2, 0))
        for i in range(4): hdr.grid_columnconfigure(i, weight=1)
        for idx, h in enumerate(headers):
            ctk.CTkLabel(hdr, text=h, font=self.FONT_HDR).grid(row=0, column=idx, padx=6, pady=6, sticky="w")

        self.sup_body = ctk.CTkScrollableFrame(self.sup_tbl, height=680); self.sup_body.pack(fill="both", expand=True, padx=6, pady=8)
        for i in range(4): self.sup_body.grid_columnconfigure(i, weight=1)

        self.refresh_suppliers()
        return frame

    def _susay(self, msg):
        self.sup_msg.configure(text=msg)
        self.after(2500, lambda: self.sup_msg.configure(text=""))

    def refresh_suppliers(self):
        for w in self.sup_body.winfo_children():
            w.destroy()
        data = supplier.list_suppliers()
        for r, s in enumerate(data, start=1):
            sid = s["id"]
            vals = [s["name"], s.get("contact") or "", s.get("email") or ""]

            def do_edit(sid=sid):
                self._edit_supplier_popup(sid)

            def do_delete(sid=sid):
                try:
                    supplier.delete_supplier(sid)
                    self.refresh_suppliers()
                except Exception as e:
                    self._susay(str(e))

            for i, text in enumerate(vals):
                ctk.CTkLabel(self.sup_body, text=text, font=self.FONT_NORMAL, anchor="w").grid(
                    row=r, column=i, padx=6, pady=6, sticky="w"
                )
            act = ctk.CTkFrame(self.sup_body, fg_color="transparent"); act.grid(row=r, column=len(vals), padx=6, pady=6, sticky="w")
            ctk.CTkButton(act, text="Edit", width=86, command=do_edit).pack(side="left", padx=5)
            ctk.CTkButton(act, text="Delete", width=86, command=do_delete).pack(side="left", padx=5)

    def add_supplier(self):
        win = ctk.CTkToplevel(self); win.title("Add Supplier"); win.geometry("440x320"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Add Supplier", font=self.FONT_TITLE).pack(pady=(6,8))

        en_name = ctk.CTkEntry(f, placeholder_text="Name"); en_name.pack(fill="x", pady=6)
        en_contact = ctk.CTkEntry(f, placeholder_text="Contact (10 digits)"); en_contact.pack(fill="x", pady=6)
        en_email = ctk.CTkEntry(f, placeholder_text="Email"); en_email.pack(fill="x", pady=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()

        def save():
            try:
                supplier.add_supplier(
                    en_name.get().strip(),
                    en_contact.get().strip(),
                    en_email.get().strip()
                )
                self.refresh_suppliers(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(8,4))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    def _edit_supplier_popup(self, supplier_id: int):
        data = supplier.get_supplier_by_id(supplier_id)
        if not data:
            self._susay("Supplier not found"); return

        win = ctk.CTkToplevel(self); win.title("Edit Supplier"); win.geometry("440x340"); win.attributes("-topmost", True)
        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Supplier", font=self.FONT_TITLE).pack(pady=(6,8))

        en_name = ctk.CTkEntry(f); en_name.insert(0, data["name"] or ""); en_name.pack(fill="x", pady=6)
        en_contact = ctk.CTkEntry(f); en_contact.insert(0, data.get("contact") or ""); en_contact.pack(fill="x", pady=6)
        en_email = ctk.CTkEntry(f); en_email.insert(0, data.get("email") or ""); en_email.pack(fill="x", pady=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()

        def save():
            try:
                supplier.update_supplier(
                    supplier_id,
                    en_name.get().strip(),
                    en_contact.get().strip(),
                    en_email.get().strip()
                )
                self.refresh_suppliers(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=(8,4))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    def delete_supplier(self):
        # If you still have a standalone delete via input dialog, keep it; but table row Delete covers it.
        sid = ctk.CTkInputDialog(text="Supplier row ID (internal) to delete", title="Delete Supplier").get_input()
        if not sid: return
        sid = sid.strip().upper().replace("ID","")
        if not sid.isdigit(): return
        try:
            supplier.delete_supplier(int(sid))
            self.refresh_suppliers()
        except Exception as e:
            self._susay(str(e))

    # ===================== REPORTS =====================
    def _make_reports_view(self, parent):
        frame = ctk.CTkFrame(parent)
        bar = self._toolbar(frame, "📈 Reports & Analysis")

        # Filters (kept simple)
        filt = ctk.CTkFrame(frame); filt.pack(fill="x", padx=8, pady=(0, 8))
        ctk.CTkLabel(filt, text="Mode", width=70, anchor="w", font=self.FONT_NORMAL).pack(side="left", padx=6)
        self.rep_mode = ctk.CTkOptionMenu(filt, values=["Daily", "Monthly", "Yearly"]); self.rep_mode.set("Monthly")
        self.rep_mode.pack(side="left", padx=6)

        years = [str(y) for y in range(2023, 2036)]
        months = [f"{m:02d}" for m in range(1, 13)]

        ctk.CTkLabel(filt, text="Year", width=60, anchor="w").pack(side="left", padx=(18,6))
        self.rep_year = ctk.CTkOptionMenu(filt, values=years); self.rep_year.set(str(date.today().year))
        self.rep_year.pack(side="left")

        ctk.CTkLabel(filt, text="Month", width=70, anchor="w").pack(side="left", padx=(18,6))
        self.rep_month = ctk.CTkOptionMenu(filt, values=months); self.rep_month.set(f"{date.today().month:02d}")
        self.rep_month.pack(side="left")

        ctk.CTkLabel(filt, text="Date (YYYY-MM-DD)", width=160, anchor="w").pack(side="left", padx=(18,6))
        self.rep_date = ctk.CTkEntry(filt, placeholder_text=str(date.today()))
        self.rep_date.pack(side="left")

        btns = ctk.CTkFrame(frame, fg_color="transparent"); btns.pack(fill="x", padx=8, pady=(0, 6))
        ctk.CTkButton(btns, text="🔄 Refresh Charts", command=self._draw_reports_charts, font=self.FONT_NORMAL).pack(side="left", padx=6)

        self.rep_err = ctk.CTkLabel(frame, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.rep_err.pack(padx=8, pady=(0, 6), anchor="w")

        # scrollable charts
        self.rep_scroll = ctk.CTkScrollableFrame(frame, width=1600, height=760)
        self.rep_scroll.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        self.figwrap_pie = ctk.CTkFrame(self.rep_scroll); self.figwrap_pie.pack(fill="both", expand=True, padx=8, pady=(8, 12))
        self.figwrap_rev = ctk.CTkFrame(self.rep_scroll); self.figwrap_rev.pack(fill="both", expand=True, padx=8, pady=(0, 12))

        self._draw_reports_charts()
        return frame

    def _rep_err(self, msg: str):
        self.rep_err.configure(text=msg)
        self.after(2500, lambda: self.rep_err.configure(text=""))

    def _clear_chart_frames(self):
        for w in self.figwrap_pie.winfo_children(): w.destroy()
        for w in self.figwrap_rev.winfo_children(): w.destroy()

    def _draw_reports_charts(self):
        self._clear_chart_frames()
        mode = (self.rep_mode.get() or "Monthly").lower()
        try: y = int(self.rep_year.get())
        except: y = date.today().year
        try: m = int(self.rep_month.get())
        except: m = date.today().month
        dtxt = (self.rep_date.get() or "").strip()
        try:
            d = datetime.strptime(dtxt, "%Y-%m-%d").date() if dtxt else date.today()
        except:
            d = date.today()

        # Occupancy pie
        if mode == "daily":
            occ = reports.occupancy_breakdown("daily", the_date=d)
            pie_title = f"Occupancy — {d.isoformat()}"
        elif mode == "monthly":
            occ = reports.occupancy_breakdown("monthly", year=y, month=m)
            pie_title = f"Occupancy — {y}-{m:02d}"
        else:
            occ = reports.occupancy_breakdown("yearly", year=y)
            pie_title = f"Occupancy — {y}"

        reserved = int(occ["reserved_nights"])
        occupied = int(occ["occupied_nights"])
        free = int(occ["free_nights"])

        fig_pie = plt.Figure(figsize=(9, 4)); axp = fig_pie.add_subplot(111)
        axp.pie([reserved, occupied, free], labels=["Reserved nights", "Occupied nights", "Free nights"], autopct="%1.1f%%", startangle=140)
        axp.set_title(pie_title + " (by nights)")
        canv_pie = FigureCanvasTkAgg(fig_pie, master=self.figwrap_pie); canv_pie.get_tk_widget().pack(fill="both", expand=True)

        # Revenue line
        if mode == "daily":
            ts = reports.revenue_timeseries("daily", the_date=d); rev_title = f"Revenue — {d.isoformat()}"; xlabel = "Hour/Day"
        elif mode == "monthly":
            ts = reports.revenue_timeseries("monthly", year=y, month=m); rev_title = f"Revenue — {y}-{m:02d}"; xlabel = "Day"
        else:
            ts = reports.revenue_timeseries("yearly", year=y); rev_title = f"Revenue — {y}"; xlabel = "Month"

        labels = [r["label"] for r in ts]
        values = [float(r["revenue"] or 0) for r in ts]

        fig_rev = plt.Figure(figsize=(9, 4)); axr = fig_rev.add_subplot(111)
        axr.plot(labels, values, marker="o")
        axr.set_title(rev_title); axr.set_xlabel(xlabel); axr.set_ylabel("INR"); axr.grid(True, linestyle="--", alpha=0.3)
        canv_rev = FigureCanvasTkAgg(fig_rev, master=self.figwrap_rev); canv_rev.get_tk_widget().pack(fill="both", expand=True)


# end of class
