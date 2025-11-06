# popups/inventory_popup.py
import customtkinter as ctk

class InventoryPopup(ctk.CTkToplevel):
    """
    Inventory adjust popup for Housekeeping (and can be used elsewhere).
    Operation dropdown: Add Qty / Remove Qty.
    Calls on_save(item_id:int, qty:int, op:str) where op in {"Add","Remove"}.
    """
    def __init__(self, master, on_save):
        super().__init__(master)
        self.title("Adjust Inventory")
        self.geometry("600x400")
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.on_save = on_save

        self.FONT_TITLE = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=16)

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(frame, text="Adjust Inventory Item", font=self.FONT_TITLE).pack(pady=(10, 8))

        form = ctk.CTkFrame(frame, fg_color="transparent")
        form.pack(padx=12, pady=6, fill="x")

        ctk.CTkLabel(form, text="Item ID", font=self.FONT_NORMAL).pack(anchor="w")
        self.item_id_entry = ctk.CTkEntry(form, placeholder_text="e.g., 12", width=220)
        self.item_id_entry.pack(anchor="w", pady=(4, 10))

        ctk.CTkLabel(form, text="Quantity", font=self.FONT_NORMAL).pack(anchor="w")
        self.qty_entry = ctk.CTkEntry(form, placeholder_text="e.g., 5", width=220)
        self.qty_entry.pack(anchor="w", pady=(4, 10))

        ctk.CTkLabel(form, text="Operation", font=self.FONT_NORMAL).pack(anchor="w")
        self.op_om = ctk.CTkOptionMenu(form, values=["Add", "Remove"])
        self.op_om.pack(anchor="w", pady=(4, 6))

        self.msg = ctk.CTkLabel(frame, text="", text_color="tomato")
        self.msg.pack(pady=(4, 6))

        btns = ctk.CTkFrame(frame, fg_color="transparent")
        btns.pack(fill="x", pady=(6, 6))
        ctk.CTkButton(btns, text="Cancel", command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", command=self._save).pack(side="right", padx=6)

        self.bind("<Return>", lambda _e: self._save())

    def _save(self):
        iid_raw = (self.item_id_entry.get() or "").strip().upper().replace("ID", "")
        qty_raw = (self.qty_entry.get() or "").strip()
        op = self.op_om.get()

        if not iid_raw.isdigit():
            self.msg.configure(text="Item ID must be a number.")
            return
        if not qty_raw.lstrip("-").isdigit():
            self.msg.configure(text="Quantity must be a number.")
            return

        iid = int(iid_raw)
        qty = int(qty_raw)
        if qty <= 0:
            self.msg.configure(text="Quantity must be > 0.")
            return

        try:
            self.on_save(iid, qty, op)
            self.destroy()
        except Exception as e:
            self.msg.configure(text=str(e))
