# widgets/table.py
# Universal centered grid table for CustomTkinter (dark theme)
# - Strict columns, centered text
# - Only horizontal separators (#3A3A3A)
# - Header has darker bg band
# - Row actions with colored icon-buttons (edit blue / delete red)
# - Smart column weights (widths computed from base px * weight)
# - Vertical scroll; optional horizontal expand
# - No external messagebox: use provided modal helpers if needed

import customtkinter as ctk

LINE_COLOR = "#3A3A3A"
HEADER_BG   = "#1F1F1F"
ROW_FONT_SZ = 18

class Table(ctk.CTkFrame):
    """
    Table(parent,
          columns=[("Name", 3), ("Aadhar", 2), ("Email", 3), ("Phone", 2), ("Edit",1), ("Del",1)],
          base_px=200)

    Use:
      tbl = Table(parent, columns=[("Col A",2),("Col B",1)], base_px=200)
      tbl.pack(fill="both", expand=True)
      tbl.set_rows([
         (["A value","B value"], [("✏️", on_edit), ("🗑️", on_del)]),
         ...
      ])
      # OR
      tbl.clear_rows(); tbl.add_row(values, actions)
    """
    def __init__(self, parent, columns, base_px=200):
        super().__init__(parent)
        self.columns = columns[:]  # list of (title, weight)
        self.base_px = base_px

        # fonts
        self.font_header = ctk.CTkFont(size=ROW_FONT_SZ, weight="bold")
        self.font_row    = ctk.CTkFont(size=ROW_FONT_SZ)

        # layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # header band
        self.header = ctk.CTkFrame(self, fg_color=HEADER_BG, corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self._build_header()

        # body scroll
        self.body = ctk.CTkScrollableFrame(self, corner_radius=0)
        self.body.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        # calculate grid
        self._config_body_columns()

        # store current row index
        self._row_index = 0

    def _build_header(self):
        # configure header columns
        for i in range(len(self.columns)):
            self.header.grid_columnconfigure(i, weight=self.columns[i][1], uniform="tbl")
        # titles
        for col_idx, (title, _w) in enumerate(self.columns):
            lbl = ctk.CTkLabel(
                self.header, text=title, font=self.font_header, anchor="center", justify="center"
            )
            lbl.grid(row=0, column=col_idx, padx=8, pady=10, sticky="nsew")

    def _config_body_columns(self):
        for i in range(len(self.columns)):
            self.body.grid_columnconfigure(i, weight=self.columns[i][1], uniform="tbl")

    def clear_rows(self):
        for w in self.body.winfo_children():
            w.destroy()
        self._row_index = 0

    def _hline(self):
        # create a thin horizontal separator line
        line = ctk.CTkFrame(self.body, height=1, fg_color=LINE_COLOR, corner_radius=0)
        # span all columns
        line.grid(row=self._row_index, column=0, columnspan=len(self.columns), sticky="ew")
        self._row_index += 1

    def add_row(self, values, actions=None):
        """
        values: list[str] with len == len(columns) OR len == len(columns)-1 (if last is actions)
        actions: list of (label, callback) for action buttons in the last column
        """
        # add line BEFORE each row (except if it's the first visible row)
        if self._row_index > 0:
            self._hline()

        col_count = len(self.columns)
        # if actions provided, we render values for first (col_count-1)
        max_val_cols = col_count if actions is None else col_count - 1
        # center labels
        for c in range(max_val_cols):
            txt = values[c] if c < len(values) else ""
            lbl = ctk.CTkLabel(
                self.body, text=str(txt), font=self.font_row, anchor="center", justify="center"
            )
            lbl.grid(row=self._row_index, column=c, padx=8, pady=10, sticky="nsew")

        if actions is not None:
            # action cell
            act_cell = ctk.CTkFrame(self.body, fg_color="transparent")
            act_cell.grid(row=self._row_index, column=col_count - 1, padx=8, pady=6, sticky="nsew")

            # colored small buttons: edit (blue), delete (red)
            for (label, cb) in actions:
                # choose color by label heuristic
                _txt = label.strip()
                if "✏" in _txt or "edit" in _txt.lower():
                    fg = "#2563EB"  # blue-600
                    hov = "#1D4ED8"
                elif "🗑" in _txt or "del" in _txt.lower():
                    fg = "#DC2626"  # red-600
                    hov = "#B91C1C"
                else:
                    fg = "#4B5563"  # gray
                    hov = "#374151"
                b = ctk.CTkButton(
                    act_cell,
                    text=_txt,
                    width=48,
                    height=34,
                    fg_color=fg,
                    hover_color=hov,
                    text_color="white",
                    corner_radius=6,
                    command=cb,
                )
                b.pack(side="left", padx=6)

        self._row_index += 1

    def set_rows(self, rows):
        """
        rows: iterable of tuples (values, actions)
        values: list[str]
        actions: list[(label, cb)] or None
        """
        self.clear_rows()
        for (vals, acts) in rows:
            self.add_row(vals, acts)

    # convenience modal (center blocking)
    def show_modal(self, title="Info", message=""):
        win = ctk.CTkToplevel(self)
        win.title(title)
        win.geometry("420x220")
        win.attributes("-topmost", True)
        frm = ctk.CTkFrame(win, corner_radius=12)
        frm.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(frm, text=title, font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(4, 12))
        ctk.CTkLabel(frm, text=message, wraplength=360, justify="center").pack(pady=(0, 16))
        ctk.CTkButton(frm, text="OK", width=90, command=win.destroy).pack()

    def confirm_modal(self, title="Confirm", message="Are you sure?", ok_text="Delete"):
        """
        Returns a function that, when called, opens a confirm dialog and returns True/False via closure flag.
        Use like:

            go = [False]
            def on_ok(): go[0] = True; win.destroy()

        For simplicity, we instead block by waiting on variable via wait_window.
        """
        res = {"ok": False}
        win = ctk.CTkToplevel(self)
        win.title(title)
        win.geometry("460x240")
        win.attributes("-topmost", True)
        frm = ctk.CTkFrame(win, corner_radius=12)
        frm.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(frm, text=title, font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(4, 12))
        ctk.CTkLabel(frm, text=message, wraplength=400, justify="center").pack(pady=(0, 16))

        btns = ctk.CTkFrame(frm, fg_color="transparent")
        btns.pack()

        def do_ok():
            res["ok"] = True
            win.destroy()

        ctk.CTkButton(btns, text="Cancel", width=90, command=win.destroy).pack(side="left", padx=8)
        ctk.CTkButton(btns, text=ok_text, width=90, fg_color="#DC2626", hover_color="#B91C1C",
                      command=do_ok).pack(side="left", padx=8)

        # block until closed
        win.grab_set()
        win.wait_window()
        return res["ok"]
