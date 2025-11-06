# popups/room_status_popup.py
import customtkinter as ctk

MANAGER_RECEPTION_STATUSES = ["Available", "Reserved", "Occupied", "Cleaning", "Maintenance"]
HOUSEKEEPING_STATUSES = ["Cleaning", "Completed"]  # Completed -> Available

class RoomStatusPopup(ctk.CTkToplevel):
    def __init__(self, master, role: str, on_save):
        super().__init__(master)
        self.title("Change Room Status")
        self.geometry("420x240")
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.on_save = on_save
        self.role = role

        self.FONT_TITLE = ctk.CTkFont(size=20, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=18)

        container = ctk.CTkFrame(self, corner_radius=12)
        container.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(container, text="Change Room Status", font=self.FONT_TITLE).pack(pady=(10, 8))

        # Room NUMBER (not ID)
        ctk.CTkLabel(container, text="Room Number", font=self.FONT_NORMAL).pack(anchor="w")
        self.room_no_entry = ctk.CTkEntry(container, placeholder_text="e.g. 101")
        self.room_no_entry.pack(anchor="w", pady=(4, 10))

        # dropdown
        ctk.CTkLabel(container, text="New Status", font=self.FONT_NORMAL).pack(anchor="w")
        values = MANAGER_RECEPTION_STATUSES if role in ("Manager", "Receptionist") else HOUSEKEEPING_STATUSES
        self.status_om = ctk.CTkOptionMenu(container, values=values)
        self.status_om.pack(anchor="w", pady=(4, 10))

        self.msg = ctk.CTkLabel(container, text="", text_color="tomato", font=self.FONT_NORMAL)
        self.msg.pack(pady=(2,8))

        # buttons row
        btns = ctk.CTkFrame(container, fg_color="transparent")
        btns.pack(fill="x")

        ctk.CTkButton(btns, text="Cancel", width=80, command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save",  width=80, fg_color="green", command=self._save).pack(side="right", padx=6)

        self.bind("<Return>", lambda _e: self._save())

    def _save(self):
        rnum = (self.room_no_entry.get() or "").strip()
        if not rnum:
            self.msg.configure(text="Room number required.")
            return

        status = self.status_om.get()
        if self.role == "Housekeeping" and status == "Completed":
            status = "Available"

        try:
            self.on_save(rnum, status)  # << passes room number
            self.destroy()
        except Exception as e:
            self.msg.configure(text=str(e))
