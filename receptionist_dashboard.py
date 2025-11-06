# receptionist_dashboard.py
import customtkinter as ctk
from datetime import date, datetime
from modules import guest, rooms, reservation, services, payment

# Global CTk stability + theme
ctk.set_default_color_theme("blue")
ctk.deactivate_animations = True
ctk.set_appearance_mode("dark")

SIDEBAR_WIDTH = 330


class ReceptionistDashboard(ctk.CTk):
    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user or {}

        # Fonts
        self.FONT_TITLE = ctk.CTkFont(size=22, weight="bold")
        self.FONT_HDR = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=18)

        self.title("Receptionist Dashboard")
        self.geometry("1800x1000")
        self.minsize(1700, 950)

        self.views = {}
        self.active_view = None

        self._build_layout()
        self.switch_view("Reservations")

        self.mainloop()

    # ===== layout =====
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

        self.views["Guests"] = self._make_guests_view(self.content)
        self.views["Rooms"] = self._make_rooms_view(self.content)
        self.views["Reservations"] = self._make_reservations_view(self.content)
        self.views["Services"] = self._make_services_view(self.content)
        self.views["Payments"] = self._make_payments_view(self.content)

    def _build_sidebar(self, parent):
        ctk.CTkLabel(parent, text="Hotel Admin", font=self.FONT_TITLE).pack(
            padx=20, pady=(20, 6), anchor="w"
        )
        ctk.CTkLabel(
            parent, text="Receptionist", text_color=("gray70", "gray80"), font=self.FONT_NORMAL
        ).pack(padx=20, pady=(0, 20), anchor="w")

        btns = [
            ("📅  Reservations", "Reservations"),
            ("👤  Guests", "Guests"),
            ("🚪  Rooms", "Rooms"),
            ("🧩  Services", "Services"),
            ("💳  Payments", "Payments"),
        ]
        self.nav = {}
        for label, key in btns:
            b = ctk.CTkButton(
                parent,
                text=label,
                anchor="w",
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                text_color=("black", "white"),
                font=self.FONT_NORMAL,
                command=lambda k=key: self.switch_view(k),
            )
            b.pack(padx=16, pady=4, fill="x")
            self.nav[key] = b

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
        for k, b in self.nav.items():
            b.configure(fg_color=("gray90", "#2d2d2d") if k == key else "transparent")
        if self.active_view:
            self.active_view.pack_forget()

        v = self.views[key]
        v.pack(fill="both", expand=True, padx=16, pady=16)
        self.active_view = v

        if key == "Services":
            self._reload_services_guest_dropdown()
        if key == "Payments":
            self._reload_payment_dropdowns()
        if key == "Reservations":
            self._reload_reservation_dropdowns()

    def logout(self):
        self.destroy()
        from main import LoginWindow

        LoginWindow().mainloop()

    # ===== reusable helpers =====
    def _toolbar(self, parent, title: str):
        bar = ctk.CTkFrame(parent)
        bar.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(bar, text=title, font=self.FONT_TITLE).pack(side="left", padx=8)
        return bar

    def _make_table(self, parent, headers: list[str]):
        container = ctk.CTkFrame(parent)
        container.pack(fill="both", expand=True)

        header = ctk.CTkFrame(container)
        header.pack(fill="x", padx=6, pady=(2, 0))
        for i in range(len(headers)):
            header.grid_columnconfigure(i, weight=1)
        for idx, h in enumerate(headers):
            ctk.CTkLabel(header, text=h, font=self.FONT_HDR).grid(
                row=0, column=idx, padx=6, pady=6, sticky="w"
            )

        body = ctk.CTkScrollableFrame(container, height=680)
        body.pack(fill="both", expand=True, padx=6, pady=8)
        for i in range(len(headers)):
            body.grid_columnconfigure(i, weight=1)

        return container, header, body

    def _add_row_widgets(self, frame, row, values, actions=None):
        for i, text in enumerate(values):
            ctk.CTkLabel(frame, text=text, font=self.FONT_NORMAL, anchor="w").grid(
                row=row, column=i, padx=6, pady=6, sticky="w"
            )
        if actions:
            act = ctk.CTkFrame(frame, fg_color="transparent")
            act.grid(row=row, column=len(values), padx=6, pady=6, sticky="w")
            for (txt, cb) in actions:
                ctk.CTkButton(act, text=txt, width=86, command=cb).pack(side="left", padx=5)

    # ===================== Guests =====================
    def _make_guests_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "👤 Guests")
        ctk.CTkButton(bar, text="➕ Add", command=self._add_guest_popup, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_guests, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.g_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.g_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Name", "Aadhar", "Email", "Phone", "Actions"]
        self.g_tbl, _, self.g_body = self._make_table(f, headers)

        self.refresh_guests()
        return f

    def _gsay(self, msg):
        self.g_msg.configure(text=msg)
        self.after(2500, lambda: self.g_msg.configure(text=""))

    def refresh_guests(self):
        for w in self.g_body.winfo_children():
            w.destroy()
        for r, g in enumerate(guest.list_guests(), start=1):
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
                self.refresh_guests(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e)); self.after(2500, lambda: msg.configure(text=""))
        ctk.CTkButton(row, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(row, text="Save", width=90, command=save).pack(side="right", padx=6)
        win.bind("<Return>", lambda _e: save())

    def _edit_guest_popup(self, gid: int):
        g = guest.get_guest_by_id(gid)
        if not g:
            self._gsay("Guest not found"); return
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
                msg.configure(text=str(e)); self.after(2500, lambda: msg.configure(text=""))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== Rooms =====================
    def _make_rooms_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "🚪 Rooms")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_rooms, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.r_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.r_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Room No", "Type", "Price (₹)", "Status", "Actions"]
        self.r_tbl, _, self.r_body = self._make_table(f, headers)

        self.refresh_rooms()
        return f

    def _rsay(self, msg):
        self.r_msg.configure(text=msg)
        self.after(2500, lambda: self.r_msg.configure(text=""))

    def refresh_rooms(self):
        for w in self.r_body.winfo_children():
            w.destroy()
        for r, rm in enumerate(rooms.list_rooms(), start=1):
            vals = [rm["number"], rm["type"], f"{rm['price']}", rm["status"]]
            number = rm["number"]

            def change_status(num=number):
                self._change_room_status_popup(num)

            self._add_row_widgets(self.r_body, r, vals, [("Change", change_status)])

    def _change_room_status_popup(self, room_number: str):
        win = ctk.CTkToplevel(self)
        win.title("Change Room Status")
        win.geometry("420x240")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Change Room Status", font=self.FONT_TITLE).pack(pady=(6, 10))

        row1 = ctk.CTkFrame(f, fg_color="transparent"); row1.pack(fill="x", pady=4)
        ctk.CTkLabel(row1, text="Room Number", width=140, anchor="w").pack(side="left")
        en_num = ctk.CTkEntry(row1); en_num.insert(0, str(room_number)); en_num.pack(side="left", padx=6)

        row2 = ctk.CTkFrame(f, fg_color="transparent"); row2.pack(fill="x", pady=4)
        ctk.CTkLabel(row2, text="New Status", width=140, anchor="w").pack(side="left")
        dd = ctk.CTkOptionMenu(row2, values=["Available", "Reserved", "Occupied", "Cleaning", "Maintenance"])
        dd.set("Available"); dd.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(4, 8))
        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack()
        def save():
            try:
                rooms.update_room_status_by_number(en_num.get().strip(), dd.get().strip())
                self.refresh_rooms(); win.destroy()
            except Exception as e:
                msg.configure(text=str(e))
        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== Reservations =====================
    def _make_reservations_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "📅 Reservations")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_res, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        # create form
        form = ctk.CTkFrame(f); form.pack(pady=6, padx=8, fill="x")
        left = ctk.CTkFrame(form); left.pack(side="left", padx=(0, 8), pady=8)
        right = ctk.CTkFrame(form); right.pack(side="left", padx=(8, 0), pady=8)

        ctk.CTkLabel(left, text="Guest (no active reservation)", font=self.FONT_NORMAL).pack(anchor="w")
        self.guest_dd = ctk.CTkOptionMenu(left, values=[]); self.guest_dd.pack(anchor="w", pady=(4, 8), padx=4)

        ctk.CTkLabel(left, text="Room (Available)", font=self.FONT_NORMAL).pack(anchor="w")
        self.room_dd = ctk.CTkOptionMenu(left, values=[]); self.room_dd.pack(anchor="w", pady=(4, 8), padx=4)

        ctk.CTkLabel(right, text="Check-in (YYYY-MM-DD / HH:MM)", font=self.FONT_NORMAL).pack(anchor="w")
        cin = ctk.CTkFrame(right, fg_color="transparent"); cin.pack(anchor="w")
        self.cin_date = ctk.CTkEntry(cin, width=150, placeholder_text=str(date.today())); self.cin_date.pack(side="left", padx=(0, 4))
        self.cin_time = ctk.CTkEntry(cin, width=90, placeholder_text="12:00"); self.cin_time.pack(side="left")

        ctk.CTkLabel(right, text="Check-out (YYYY-MM-DD / HH:MM)", font=self.FONT_NORMAL).pack(anchor="w", pady=(8, 0))
        cout = ctk.CTkFrame(right, fg_color="transparent"); cout.pack(anchor="w")
        self.cout_date = ctk.CTkEntry(cout, width=150, placeholder_text=str(date.today())); self.cout_date.pack(side="left", padx=(0, 4))
        self.cout_time = ctk.CTkEntry(cout, width=90, placeholder_text="11:00"); self.cout_time.pack(side="left")

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack(pady=6)
        ctk.CTkButton(btns, text="➕ Create Reservation", command=self._create_res_by_dropdown).pack(side="left", padx=6)
        ctk.CTkButton(btns, text="✏️ Edit Reservation", command=self._edit_reservation).pack(side="left", padx=6)
        ctk.CTkButton(btns, text="🗑️ Delete Reservation", command=self._delete_reservation).pack(side="left", padx=6)
        ctk.CTkButton(btns, text="🔄 Reload Dropdowns", command=self._reload_reservation_dropdowns).pack(side="left", padx=6)

        self.res_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL); self.res_msg.pack(pady=(0,6), anchor="w")

        headers = ["Guest", "Room No", "Check-in", "Check-out", "Status", "Actions"]
        self.res_tbl, _, self.res_body = self._make_table(f, headers)

        self._reload_reservation_dropdowns()
        self.refresh_res()
        return f

    def _rsay(self, msg):
        self.res_msg.configure(text=msg)
        self.after(2500, lambda: self.res_msg.configure(text=""))

    def _reload_reservation_dropdowns(self):
        gs = reservation.list_guests_without_reservation()
        rs = reservation.list_available_rooms()
        gvals = [g["name"] for g in gs] or [""]
        rvals = [str(r["number"]) for r in rs] or [""]
        self.guest_dd.configure(values=gvals); self.guest_dd.set(gvals[0] if gvals else "")
        self.room_dd.configure(values=rvals);  self.room_dd.set(rvals[0] if rvals else "")

    def _create_res_by_dropdown(self):
        gname = self.guest_dd.get().strip()
        rnum = self.room_dd.get().strip()
        if not gname or not rnum:
            self._rsay("Select guest and room"); return
        cin_d = self.cin_date.get().strip() or str(date.today())
        cout_d = self.cout_date.get().strip() or str(date.today())
        cin_t = self.cin_time.get().strip() or "12:00"
        cout_t = self.cout_time.get().strip() or "11:00"
        try:
            reservation.add_reservation_by_names(gname, rnum, cin_d, cout_d, cin_t, cout_t)
            self.refresh_res(); self._reload_reservation_dropdowns()
            # auto clear times
            self.cin_time.delete(0, "end"); self.cout_time.delete(0, "end")
            self._rsay("Reservation created")
        except Exception as e:
            self._rsay(str(e))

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
                    self.refresh_res(); self._reload_reservation_dropdowns()
                except Exception as e:
                    self._rsay(str(e))

            self._add_row_widgets(self.res_body, r, vals, [("Edit", do_edit), ("Delete", do_delete)])

    def _edit_reservation(self):
        # simple ID prompt to reduce complexity (row buttons already cover edit)
        rid = ctk.CTkInputDialog(text="Reservation ID to edit", title="Edit Reservation").get_input()
        if not rid: return
        rid = rid.upper().replace("ID", "").strip()
        if not rid.isdigit(): return
        self._edit_reservation_popup(int(rid))

    def _delete_reservation(self):
        rid = ctk.CTkInputDialog(text="Reservation ID to delete", title="Delete Reservation").get_input()
        if not rid: return
        rid = rid.upper().replace("ID","").strip()
        if not rid.isdigit(): return
        try:
            reservation.delete_reservation(int(rid))
            self.refresh_res(); self._reload_reservation_dropdowns()
        except Exception as e:
            self._rsay(str(e))

    def _edit_reservation_popup(self, resid: int):
        data = reservation.get_reservation_by_id(resid)
        if not data:
            self._rsay("Reservation not found"); return

        win = ctk.CTkToplevel(self)
        win.title("Edit Reservation")
        win.geometry("500x420")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Edit Reservation", font=self.FONT_TITLE).pack(pady=(6, 8))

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

    # ===================== Services (assign to reserved guests) =====================
    def _make_services_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "🧩 Services (Assign to Guest)")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_services, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.s_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.s_msg.pack(pady=(0, 6), anchor="w")

        # Catalog table (receptionist cannot edit catalog; manager does)
        headers = ["Service", "Price (₹)", "Free", "Actions"]
        self.s_tbl, _, self.s_body = self._make_table(f, headers)

        # hidden dropdown data for popup usage
        self._reserved_guest_names = []

        self.refresh_services()
        self._reload_services_guest_dropdown()  # refresh guests list for popup
        return f

    def _ssay(self, msg):
        self.s_msg.configure(text=msg)
        self.after(2000, lambda: self.s_msg.configure(text=""))

    def refresh_services(self):
        for w in self.s_body.winfo_children():
            w.destroy()
        data = services.list_catalog()
        for r, s in enumerate(data, start=1):
            vals = [s["name"], f"{s['price']}", "Yes" if s["is_free"] else "No"]
            sid = s["id"]

            def assign(sid=sid, sname=s["name"]):
                self._assign_service_popup(sid, sname)

            self._add_row_widgets(self.s_body, r, vals, [("Assign", assign)])

    def _reload_services_guest_dropdown(self):
        g = services.list_reserved_guests()
        self._reserved_guest_names = [x["name"] for x in g]

    def _assign_service_popup(self, service_id: int, service_name: str):
        win = ctk.CTkToplevel(self)
        win.title("Assign Service")
        win.geometry("420x280")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12); f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text=f"Assign: {service_name}", font=self.FONT_TITLE).pack(pady=(6, 8))

        ctk.CTkLabel(f, text="Guest (Reserved)").pack(anchor="w")
        dd_guest = ctk.CTkOptionMenu(f, values=self._reserved_guest_names or [""])
        if self._reserved_guest_names:
            dd_guest.set(self._reserved_guest_names[0])
        dd_guest.pack(fill="x", pady=(4, 8))

        ctk.CTkLabel(f, text="Quantity").pack(anchor="w")
        en_qty = ctk.CTkEntry(f, placeholder_text="1"); en_qty.pack(fill="x", pady=(4, 8))

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack()

        # Confirmation mini-popup
        def ok_popup(message: str):
            pop = ctk.CTkToplevel(self)
            pop.title("Info"); pop.geometry("260x140"); pop.attributes("-topmost", True)
            box = ctk.CTkFrame(pop, corner_radius=12); box.pack(fill="both", expand=True, padx=12, pady=12)
            ctk.CTkLabel(box, text=message, font=self.FONT_NORMAL).pack(pady=(12, 12))
            ctk.CTkButton(box, text="OK", width=80, command=pop.destroy).pack()

        def save():
            gname = dd_guest.get().strip()
            qty = en_qty.get().strip() or "1"
            if not gname:
                msg.configure(text="Choose a guest"); return
            if not qty.isdigit():
                msg.configure(text="Qty must be a positive integer"); return
            try:
                services.add_service_to_guest_by_name(gname, service_id, int(qty))
                ok_popup("Service added")
                win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(pady=(6,6))
        ctk.CTkButton(row, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(row, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== Payments (view + generate) =====================
    def _make_payments_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "💳 Payments / Invoices")

        form = ctk.CTkFrame(f); form.pack(pady=8, padx=8, fill="x")
        ctk.CTkLabel(form, text="Guest (Reserved)", font=self.FONT_NORMAL).grid(row=0, column=0, sticky="w", padx=6, pady=6)
        self.p_guest_dd = ctk.CTkOptionMenu(form, values=[]); self.p_guest_dd.grid(row=0, column=1, sticky="w", padx=6, pady=6)

        ctk.CTkLabel(form, text="Room (Reserved)", font=self.FONT_NORMAL).grid(row=1, column=0, sticky="w", padx=6, pady=6)
        self.p_room_dd = ctk.CTkOptionMenu(form, values=[]); self.p_room_dd.grid(row=1, column=1, sticky="w", padx=6, pady=6)

        ctk.CTkLabel(form, text="Paid via", font=self.FONT_NORMAL).grid(row=2, column=0, sticky="w", padx=6, pady=6)
        self.paid_via_dd = ctk.CTkOptionMenu(form, values=["Cash", "Card", "UPI"]); self.paid_via_dd.grid(row=2, column=1, sticky="w", padx=6, pady=6)

        ctk.CTkButton(form, text="Create Invoice + Checkout", command=self._create_and_finalize, font=self.FONT_NORMAL).grid(
            row=0, column=2, rowspan=3, padx=10
        )

        self.pay_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.pay_msg.pack(pady=(0, 6), anchor="w")

        headers = ["Guest", "Subtotal (₹)", "GST %", "GST (₹)", "Total (₹)", "Paid", "Via"]
        self.p_tbl, _, self.p_body = self._make_table(f, headers)

        self._reload_payment_dropdowns()
        self.refresh_invoices()
        return f

    def _psay(self, msg):
        self.pay_msg.configure(text=msg)
        self.after(2500, lambda: self.pay_msg.configure(text=""))

    def _reload_payment_dropdowns(self):
        guests_, rooms_ = payment.list_reserved_guests_and_rooms()
        gv = [g["name"] for g in guests_] or [""]
        rv = [str(r["number"]) for r in rooms_] or [""]
        self.p_guest_dd.configure(values=gv); self.p_guest_dd.set(gv[0] if gv else "")
        self.p_room_dd.configure(values=rv);  self.p_room_dd.set(rv[0] if rv else "")

    def _create_and_finalize(self):
        gname = self.p_guest_dd.get().strip()
        rnum = self.p_room_dd.get().strip()
        paid_via = self.paid_via_dd.get()
        if not gname or not rnum:
            self._psay("Pick guest and room"); return
        try:
            _ = payment.create_invoice_for_guest_by_name(gname, rnum, paid_via=paid_via, mark_paid=True)
            self.refresh_invoices()
            self._reload_payment_dropdowns()
            self._reload_reservation_dropdowns()
            self._psay("Invoice created, checkout done")
        except Exception as e:
            self._psay(str(e))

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


# end
