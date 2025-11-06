# popups/staff_edit_popup.py
import customtkinter as ctk
from modules import staff as staff_mod

ROLES = ["Manager", "Receptionist", "Housekeeping"]

class StaffEditPopup(ctk.CTkToplevel):
    """
    Edit Staff (ALL fields editable; password blank keeps old).
    Calls on_success() when done so you can refresh the table.
    """
    def __init__(self, master, staff_id: int, on_success=None):
        super().__init__(master)
        self.title(f"Edit Staff — ID {staff_id}")
        self.geometry("520x440")
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.staff_id = staff_id
        self.on_success = on_success

        self.FONT_TITLE = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=16)

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(frame, text=f"Edit Staff — ID {staff_id}", font=self.FONT_TITLE).pack(pady=(10, 10))

        form = ctk.CTkFrame(frame, fg_color="transparent")
        form.pack(padx=12, pady=6, fill="x")

        # Fetch current data
        data = staff_mod.get_staff_by_id(staff_id) or {}

        # Name
        ctk.CTkLabel(form, text="Name", font=self.FONT_NORMAL).grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.name_e = ctk.CTkEntry(form, width=280)
        self.name_e.grid(row=0, column=1, sticky="w", padx=6, pady=6)
        self.name_e.insert(0, data.get("name",""))

        # Email
        ctk.CTkLabel(form, text="Email", font=self.FONT_NORMAL).grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.email_e = ctk.CTkEntry(form, width=280)
        self.email_e.grid(row=1, column=1, sticky="w", padx=6, pady=6)
        self.email_e.insert(0, data.get("email",""))

        # Password (blank keep)
        ctk.CTkLabel(form, text="Password (leave blank to keep)", font=self.FONT_NORMAL).grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.pass_e = ctk.CTkEntry(form, width=280, show="*")
        self.pass_e.grid(row=2, column=1, sticky="w", padx=6, pady=6)

        # Role dropdown
        ctk.CTkLabel(form, text="Role", font=self.FONT_NORMAL).grid(row=3, column=0, sticky="w", padx=4, pady=6)
        self.role_om = ctk.CTkOptionMenu(form, values=ROLES)
        self.role_om.grid(row=3, column=1, sticky="w", padx=6, pady=6)
        # set current role if present
        current_role = data.get("role","Manager")
        if current_role in ROLES:
            self.role_om.set(current_role)

        # Shift
        ctk.CTkLabel(form, text="Shift", font=self.FONT_NORMAL).grid(row=4, column=0, sticky="w", padx=4, pady=6)
        self.shift_e = ctk.CTkEntry(form, width=280)
        self.shift_e.grid(row=4, column=1, sticky="w", padx=6, pady=6)
        if data.get("shift"):
            self.shift_e.insert(0, data["shift"])

        self.msg = ctk.CTkLabel(frame, text="", text_color="tomato")
        self.msg.pack(pady=(4, 6))

        btns = ctk.CTkFrame(frame, fg_color="transparent")
        btns.pack(fill="x")
        ctk.CTkButton(btns, text="Cancel", command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", command=self._save).pack(side="right", padx=6)
        self.bind("<Return>", lambda _e: self._save())

    def _save(self):
        kwargs = {}

        name = (self.name_e.get() or "").strip()
        email = (self.email_e.get() or "").strip()
        password = (self.pass_e.get() or "")
        role = self.role_om.get()
        shift = (self.shift_e.get() or "").strip()

        if name: kwargs["name"] = name
        if email: kwargs["email"] = email
        if password != "": kwargs["password"] = password  # blank keeps old
        if role: kwargs["role"] = role
        # allow blank shift to be saved as NULL (None)
        kwargs["shift"] = shift if shift != "" else None

        try:
            if kwargs:
                staff_mod.update_staff(self.staff_id, **kwargs)
            if self.on_success:
                self.on_success()
            self.destroy()
        except Exception as e:
            self.msg.configure(text=str(e))
