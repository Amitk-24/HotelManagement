# ui_tables.py
import tkinter as tk
from tkinter import ttk

class ActionTable(ttk.Treeview):
    """
    Treeview with an 'Actions' column that behaves like inline Edit/Delete buttons.
    You provide:
      - columns_def: [("Name","name"), ("Aadhar","aadhar"), ...]
      - on_edit(iid) and on_delete(iid) callbacks

    You can stash hidden data (like internal DB id) in self._rowmeta[iid] dict.
    """
    def __init__(self, master, columns_def, on_edit=None, on_delete=None, **kwargs):
        headings = [key for (_title, key) in columns_def] + ["_actions"]
        kwargs.setdefault("columns", headings)
        kwargs.setdefault("show", "headings")
        super().__init__(master, **kwargs)

        # headings + widths
        for title, key in columns_def:
            self.heading(key, text=title)
            self.column(key, width=180, stretch=True, anchor="w")

        self.heading("_actions", text="Actions")
        self.column("_actions", width=160, stretch=False, anchor="center")

        self._on_edit = on_edit
        self._on_delete = on_delete
        self._columns_def = columns_def
        self._rowmeta = {}  # iid -> dict you set (hidden values)

        self.bind("<Button-1>", self._on_click)

    def _on_click(self, event):
        item = self.identify_row(event.y)
        col = self.identify_column(event.x)  # e.g. '#1', '#2', ...
        if not item or not col:
            return

        actions_index = len(self._columns_def) + 1  # 1-based index of actions column
        try:
            clicked_index = int(col.replace("#",""))
        except:
            return
        if clicked_index != actions_index:
            return

        bbox = self.bbox(item, col)
        if not bbox:
            return
        x, y, w, h = bbox
        offset = event.x - x

        if offset < w / 2:
            if callable(self._on_edit):
                self._on_edit(item)
        else:
            if callable(self._on_delete):
                self._on_delete(item)

    def clear(self):
        for iid in self.get_children():
            self.delete(iid)
        self._rowmeta.clear()

    def add_row(self, values_dict: dict, rowmeta: dict | None = None):
        rowvals = [values_dict.get(k, "") for (_t, k) in self._columns_def]
        rowvals.append("✏ Edit     🗑 Delete")
        iid = self.insert("", "end", values=rowvals)
        if rowmeta:
            self._rowmeta[iid] = dict(rowmeta)
        return iid

    def get_rowmeta(self, iid):
        return self._rowmeta.get(iid, {})
