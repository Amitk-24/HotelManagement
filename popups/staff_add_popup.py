# popups/staff_add_popup.py
import customtkinter as ctk
from modules import staff as staff_mod

ROLES = ["Manager", "Receptionist", "Housekeeping"]

class StaffAddPopup(ctk.CTkToplevel):
    """
    Add Staff (locked role dropdown, with your validations enforced in modules.staff).
    Calls on_success() when done so you can refresh the table.
    """
    def __init__(self, master, on_success=None):
        super().__init__(master)
        self.title("Add Staff")
        self.geometry("520x400")
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.on_success = on_success
        self.FONT_TITLE = ctk.CTkFont(size=18, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=16)

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(frame, text="Add New Staff", font=self.FONT_TITLE).pack(pady=(10, 10))

        form = ctk.CTkFrame(frame, fg_color="transparent")
        form.pack(padx=12, pady=6, fill="x")

        # Name
        ctk.CTkLabel(form, text="Name", font=self.FONT_NORMAL).grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.name_e = ctk.CTkEntry(form, width=280, placeholder_text="Full name")
        self.name_e.grid(row=0, column=1, sticky="w", padx=6, pady=6)

        # Email
        ctk.CTkLabel(form, text="Email", font=self.FONT_NORMAL).grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.email_e = ctk.CTkEntry(form, width=280, placeholder_text="user@example.com")
        self.email_e.grid(row=1, column=1, sticky="w", padx=6, pady=6)

        # Password
        ctk.CTkLabel(form, text="Password", font=self.FONT_NORMAL).grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.pass_e = ctk.CTkEntry(form, width=280, placeholder_text="min 8 chars", show="*")
        self.pass_e.grid(row=2, column=1, sticky="w", padx=6, pady=6)

        # Role dropdown
        ctk.CTkLabel(form, text="Role", font=self.FONT_NORMAL).grid(row=3, column=0, sticky="w", padx=4, pady=6)
        self.role_om = ctk.CTkOptionMenu(form, values=ROLES)
        self.role_om.grid(row=3, column=1, sticky="w", padx=6, pady=6)

        # Shift
        ctk.CTkLabel(form, text="Shift", font=self.FONT_NORMAL).grid(row=4, column=0, sticky="w", padx=4, pady=6)
        self.shift_e = ctk.CTkEntry(form, width=280, placeholder_text="e.g., 09:00-18:00")
        self.shift_e.grid(row=4, column=1, sticky="w", padx=6, pady=6)

        self.msg = ctk.CTkLabel(frame, text="", text_color="tomato")
        self.msg.pack(pady=(4, 6))

        btns = ctk.CTkFrame(frame, fg_color="transparent")
        btns.pack(fill="x")
        ctk.CTkButton(btns, text="Cancel", command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", command=self._save).pack(side="right", padx=6)
        self.bind("<Return>", lambda _e: self._save())

    def _save(self):
        name = (self.name_e.get() or "").strip()
        email = (self.email_e.get() or "").strip()
        password = (self.pass_e.get() or "")
        role = self.role_om.get()
        shift = (self.shift_e.get() or "").strip() or None

        if not name:
            self.msg.configure(text="Name is required.")
            return
        try:
            staff_mod.add_staff(name, email, password, role, shift)
            if self.on_success:
                self.on_success()
            self.destroy()
        except Exception as e:
            self.msg.configure(text=str(e))
