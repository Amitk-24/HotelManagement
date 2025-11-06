# housekeeping_dashboard.py
import customtkinter as ctk
from modules import rooms, inventory

# Global CTk stability + theme
ctk.set_default_color_theme("blue")
ctk.deactivate_animations = True
ctk.set_appearance_mode("dark")

SIDEBAR_WIDTH = 330


class HousekeepingDashboard(ctk.CTk):
    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user or {}

        # Fonts
        self.FONT_TITLE = ctk.CTkFont(size=22, weight="bold")
        self.FONT_HDR = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=18)

        self.title("Housekeeping Dashboard")
        self.geometry("1800x1000")
        self.minsize(1700, 950)

        self.views = {}
        self.active_view = None

        self._build_layout()
        self.switch_view("Rooms")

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

        # Views
        self.views["Rooms"] = self._make_rooms_view(self.content)
        self.views["Inventory"] = self._make_inventory_view(self.content)

    def _build_sidebar(self, parent):
        ctk.CTkLabel(parent, text="Hotel Admin", font=self.FONT_TITLE).pack(
            padx=20, pady=(20, 6), anchor="w"
        )
        ctk.CTkLabel(
            parent, text="Housekeeping", text_color=("gray70", "gray80"), font=self.FONT_NORMAL
        ).pack(padx=20, pady=(0, 20), anchor="w")

        btns = [
            ("🚪  Rooms", "Rooms"),
            ("📦  Inventory", "Inventory"),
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

    def _ok_popup(self, message: str):
        pop = ctk.CTkToplevel(self)
        pop.title("Info")
        pop.geometry("280x150")
        pop.attributes("-topmost", True)
        box = ctk.CTkFrame(pop, corner_radius=12)
        box.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(box, text=message, font=self.FONT_NORMAL).pack(pady=(12, 12))
        ctk.CTkButton(box, text="OK", width=80, command=pop.destroy).pack()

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
        # Only "Cleaning" or "Completed" allowed; Completed → Available
        win = ctk.CTkToplevel(self)
        win.title("Update Room Status")
        win.geometry("420x240")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12)
        f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text="Update Room Status", font=self.FONT_TITLE).pack(pady=(6, 10))

        r1 = ctk.CTkFrame(f, fg_color="transparent"); r1.pack(fill="x", pady=4)
        ctk.CTkLabel(r1, text="Room Number", width=140, anchor="w").pack(side="left")
        en_num = ctk.CTkEntry(r1); en_num.insert(0, str(room_number)); en_num.pack(side="left", padx=6)

        r2 = ctk.CTkFrame(f, fg_color="transparent"); r2.pack(fill="x", pady=4)
        ctk.CTkLabel(r2, text="New Status", width=140, anchor="w").pack(side="left")
        dd = ctk.CTkOptionMenu(r2, values=["Cleaning", "Completed"])
        dd.set("Cleaning")
        dd.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(4, 8))
        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack()

        def save():
            try:
                new_status = dd.get().strip()
                # Completed maps to Available in the system
                if new_status == "Completed":
                    new_status = "Available"
                rooms.update_room_status_by_number(en_num.get().strip(), new_status)
                self.refresh_rooms()
                win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)

    # ===================== Inventory =====================
    def _make_inventory_view(self, parent):
        f = ctk.CTkFrame(parent)
        bar = self._toolbar(f, "📦 Inventory")
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.refresh_inventory, font=self.FONT_NORMAL).pack(
            side="right", padx=6
        )

        self.i_msg = ctk.CTkLabel(f, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.i_msg.pack(pady=(0, 6), anchor="w")

        # SupplierColumn = S-No → columns: Item | Qty | Unit | Actions
        headers = ["Item", "Qty", "Unit", "Actions"]
        self.i_tbl, _, self.i_body = self._make_table(f, headers)

        self.refresh_inventory()
        return f

    def _isay(self, msg):
        self.i_msg.configure(text=msg)
        self.after(2500, lambda: self.i_msg.configure(text=""))

    def refresh_inventory(self):
        for w in self.i_body.winfo_children():
            w.destroy()
        data = inventory.list_inventory()
        for r, it in enumerate(data, start=1):
            vals = [it["name"], str(it["qty"]), it.get("unit") or ""]
            item_id = it["id"]

            def add_qty(item_id=item_id):
                self._qty_popup(item_id, mode="add")

            def remove_qty(item_id=item_id):
                self._qty_popup(item_id, mode="remove")

            self._add_row_widgets(self.i_body, r, vals, [("Add", add_qty), ("Remove", remove_qty)])

    def _qty_popup(self, item_id: int, mode: str = "add"):
        win = ctk.CTkToplevel(self)
        win.title("Update Quantity")
        win.geometry("380x220")
        win.attributes("-topmost", True)

        f = ctk.CTkFrame(win, corner_radius=12)
        f.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(f, text=("Add Quantity" if mode == "add" else "Remove Quantity"), font=self.FONT_TITLE).pack(pady=(6, 10))

        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(fill="x", pady=6)
        ctk.CTkLabel(row, text="Quantity (positive integer)", width=220, anchor="w").pack(side="left")
        en = ctk.CTkEntry(row, placeholder_text="e.g. 5"); en.pack(side="left", padx=6)

        msg = ctk.CTkLabel(f, text="", text_color="tomato"); msg.pack(pady=(6, 8))

        btns = ctk.CTkFrame(f, fg_color="transparent"); btns.pack()

        def save():
            qty_txt = (en.get() or "").strip()
            if not qty_txt.isdigit():
                msg.configure(text="Enter a positive integer"); return
            q = int(qty_txt)
            if q <= 0:
                msg.configure(text="Quantity must be > 0"); return
            try:
                if mode == "add":
                    inventory.add_qty(item_id, q)
                else:
                    inventory.sub_qty(item_id, q)
                self.refresh_inventory()
                win.destroy()
            except Exception as e:
                msg.configure(text=str(e))

        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=90, command=save).pack(side="right", padx=6)


# end
