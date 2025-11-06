import customtkinter as ctk
from modules import services

class ServiceEditPopup(ctk.CTkToplevel):
    def __init__(self, master, service_id: int, on_success=None):
        super().__init__(master)
        self.service_id = service_id
        self.on_success = on_success
        self.title("Edit Service")
        self.geometry("400x320")
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.FONT_TITLE  = ctk.CTkFont(size=20, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=16)

        data = services.get_catalog_by_id(service_id)
        if data is None:
            self.destroy()
            return

        frm = ctk.CTkFrame(self, corner_radius=12)
        frm.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(frm, text=f"Edit Service ID:{service_id}", font=self.FONT_TITLE).pack(pady=(6,12))

        # name
        ctk.CTkLabel(frm, text="Service Name", font=self.FONT_NORMAL).pack(anchor="w")
        self.name_e = ctk.CTkEntry(frm)
        self.name_e.insert(0, data["name"])
        self.name_e.pack(fill="x", pady=(2,10))

        # price
        ctk.CTkLabel(frm, text="Price (INR)", font=self.FONT_NORMAL).pack(anchor="w")
        self.price_e = ctk.CTkEntry(frm)
        self.price_e.insert(0, str(data["price"]))
        self.price_e.pack(fill="x", pady=(2,10))

        # free toggle
        self.free_var = ctk.BooleanVar(value=data["is_free"])
        self.free_chk = ctk.CTkCheckBox(frm, text="FREE service (0 INR)", variable=self.free_var)
        self.free_chk.pack(anchor="w", pady=(2,12))

        row = ctk.CTkFrame(frm, fg_color="transparent")
        row.pack(fill="x", pady=(2,2))
        ctk.CTkButton(row, text="Cancel", width=80, command=self.destroy).pack(side="right", padx=4)
        ctk.CTkButton(row, text="Save",   width=80, fg_color="green", command=self._save).pack(side="right", padx=4)

        self.bind("<Return>", lambda _e: self._save())

    def _save(self):
        name  = self.name_e.get().strip()
        price = self.price_e.get().strip()

        if not name:
            return
        try:
            price_f = float(price)
        except:
            price_f = 0.0

        is_free = self.free_var.get()

        services.update_catalog(self.service_id, name=name, price=price_f, is_free=is_free)

        if self.on_success: self.on_success()
        self.destroy()
