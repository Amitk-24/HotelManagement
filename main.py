# main.py
import customtkinter as ctk
from modules import staff
from manager_dashboard import ManagerDashboard
from receptionist_dashboard import ReceptionistDashboard
from housekeeping_dashboard import HousekeepingDashboard

# Appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
ctk.deactivate_animations = True  # reduce rare click/after issues on close


def _is_all_same_char(s: str) -> bool:
    """
    Rule D: block only if the ENTIRE string is made of the same character.
    e.g., 'aaaaaaaa', '11111111' -> True (invalid); 'aaab' -> False (valid)
    """
    if not s:
        return False
    first = s[0]
    for ch in s:
        if ch != first:
            return False
    return True


def validate_email(email: str) -> tuple[bool, str]:
    """
    Email must contain '@' and must NOT be entirely one repeated character.
    """
    if not email or '@' not in email:
        return False, "Email must contain '@'."
    # remove trivial separators to catch cases like '........' (still the same char)
    core = email.strip()
    if _is_all_same_char(core):
        return False, "Email cannot be a single repeated character."
    return True, ""


def validate_password(pwd: str) -> tuple[bool, str]:
    """
    Password must be at least 8 characters and must NOT be entirely one repeated character.
    """
    if not pwd or len(pwd) < 8:
        return False, "Password must be at least 8 characters."
    if _is_all_same_char(pwd):
        return False, "Password cannot be a single repeated character."
    return True, ""


class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window
        self.title("Hotel Management System — Login")
        self.geometry("900x600")
        self.minsize(820, 520)
        self._center_window(900, 600)

        # Fonts (must be after super().__init__)
        self.FONT_TITLE = ctk.CTkFont(size=24, weight="bold")
        self.FONT_NORMAL = ctk.CTkFont(size=18)

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Background container
        bg = ctk.CTkFrame(self, fg_color="transparent")
        bg.grid(row=0, column=0, sticky="nsew")

        # Card (glassy style)
        self.card = ctk.CTkFrame(bg, corner_radius=18)
        self.card.place(relx=0.5, rely=0.5, anchor="center")

        # Card inner layout
        self._build_card()

        # Focus email
        self.email_entry.focus_set()

        # Enter to login
        self.bind("<Return>", lambda _evt: self.on_login())

        self.mainloop()

    def _center_window(self, w: int, h: int):
        try:
            self.update_idletasks()
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            x = int((sw / 2) - (w / 2))
            y = int((sh / 2) - (h / 2))
            self.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    def _build_card(self):
        # Card grid sizing
        for c in range(2):
            self.card.grid_columnconfigure(c, weight=1)
        self.card.grid_rowconfigure(0, weight=0)
        self.card.grid_rowconfigure(1, weight=0)
        self.card.grid_rowconfigure(2, weight=0)
        self.card.grid_rowconfigure(3, weight=0)
        self.card.grid_rowconfigure(4, weight=0)
        self.card.grid_rowconfigure(5, weight=0)

        # Logo (hotel building) + Title
        logo = ctk.CTkLabel(self.card, text="🏨", font=ctk.CTkFont(size=46, weight="bold"))
        logo.grid(row=0, column=0, columnspan=2, pady=(28, 6))

        title = ctk.CTkLabel(self.card, text="Hotel Management — Sign in", font=self.FONT_TITLE)
        title.grid(row=1, column=0, columnspan=2, pady=(0, 24), padx=26)

        # Email
        email_label = ctk.CTkLabel(self.card, text="Email", font=self.FONT_NORMAL)
        email_label.grid(row=2, column=0, sticky="w", padx=26)
        self.email_entry = ctk.CTkEntry(self.card, placeholder_text="you@example.com", width=400)
        self.email_entry.grid(row=3, column=0, columnspan=2, padx=26, pady=(6, 12), sticky="ew")

        # Password + show/hide
        pass_label = ctk.CTkLabel(self.card, text="Password", font=self.FONT_NORMAL)
        pass_label.grid(row=4, column=0, sticky="w", padx=26)

        pw_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        pw_frame.grid(row=5, column=0, columnspan=2, padx=24, pady=(6, 6), sticky="ew")
        pw_frame.grid_columnconfigure(0, weight=1)
        pw_frame.grid_columnconfigure(1, weight=0)

        self.password_entry = ctk.CTkEntry(pw_frame, placeholder_text="Enter your password", show="*", width=400)
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(2, 6))

        self._pw_visible = False
        self.show_btn = ctk.CTkButton(
            pw_frame, text="👁️", width=44, command=self._toggle_pw, fg_color="transparent",
            hover_color=("gray85", "gray25")
        )
        self.show_btn.grid(row=0, column=1)

        # Error message area
        self.msg = ctk.CTkLabel(self.card, text="", text_color="tomato", font=ctk.CTkFont(size=15))
        self.msg.grid(row=6, column=0, columnspan=2, pady=(2, 2))

        # Login button
        login_btn = ctk.CTkButton(self.card, text="Sign in", width=420, height=40, command=self.on_login)
        login_btn.grid(row=7, column=0, columnspan=2, pady=(6, 22), padx=26)

        # Footer hint
        hint = ctk.CTkLabel(self.card, text="Use your staff email and password.\nExample admin: admin@example.com / admin123",
                            text_color=("gray70", "gray70"))
        hint.grid(row=8, column=0, columnspan=2, pady=(0, 18))

    def _toggle_pw(self):
        self._pw_visible = not self._pw_visible
        if self._pw_visible:
            self.password_entry.configure(show="")
            self.show_btn.configure(text="🙈")
        else:
            self.password_entry.configure(show="*")
            self.show_btn.configure(text="👁️")

    def on_login(self):
        email = (self.email_entry.get() or "").strip()
        pwd = (self.password_entry.get() or "")

        # Validate email
        ok, err = validate_email(email)
        if not ok:
            self._show_error(err)
            return

        # Validate password
        ok, err = validate_password(pwd)
        if not ok:
            self._show_error(err)
            return

        # Verify against DB (plain text compare via modules.staff.verify_staff)
        try:
            user = staff.verify_staff(email, pwd)
        except Exception as e:
            self._show_error(f"Database error: {e}")
            return

        if not user:
            self._show_error("Invalid email or password.")
            return

       # Route by role
        self._show_error("")  # clear
        self.destroy()
        role = user.get("role")
        if role == "Manager":
            ManagerDashboard(current_user=user)   # pass the user dict
        elif role == "Receptionist":
            ReceptionistDashboard(current_user=user)
        else:
            HousekeepingDashboard(current_user=user)


    def _show_error(self, text: str):
        self.msg.configure(text=text)


if __name__ == "__main__":
    # If you use a Postgres pool that must be initialized, import & init here.
    try:
        from db_config import init_pool
        init_pool()
    except Exception:
        # If db_config not present or init optional, safely ignore for local UI testing
        pass

    LoginWindow().mainloop()
