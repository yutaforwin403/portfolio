"""
Expense Tracker – desktop app (Python + CustomTkinter + SQLite)

Run:  python app.py
Data is saved in expenses.db next to this file.
"""

from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

import theme as t
from storage import CATEGORIES, ExpenseStore

DB_PATH = Path(__file__).with_name("expenses.db")
CATEGORY_COLORS = {
    "Food": t.ACCENT, "Transport": t.INFO, "Bills": t.WARN, "Shopping": "#B48CF2",
    "Health": "#F28CB4", "Fun": "#8CE0F2", "Other": t.MUTED,
}


class ExpenseApp(ctk.CTk):
    def __init__(self, store: ExpenseStore):
        super().__init__()
        self.store = store
        t.setup(self, "Expense Tracker", "1040x740")
        self.minsize(900, 600)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        bar, self.badge = t.header(self, "$", "Expense Tracker", "0 entries")
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(18, 10))
        t.button(bar, "Export CSV", self.export, kind="ghost", width=120).pack(side="right")
        self.month = t.entry(bar, width=110)
        self.month.insert(0, date.today().strftime("%Y-%m"))
        self.month.pack(side="right", padx=8)
        self.month.bind("<Return>", lambda _e: self.refresh())
        t.muted(bar, "Month").pack(side="right")

        self._build_kpis()
        self._build_form()
        self._build_list()
        self.refresh()

    # ---------- top: KPI cards ----------
    def _build_kpis(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 12))
        self.kpi = {}
        for i, (key, label) in enumerate([("total", "SPENT THIS MONTH"), ("count", "ENTRIES"),
                                          ("top", "TOP CATEGORY"), ("avg", "AVERAGE / ENTRY")]):
            row.grid_columnconfigure(i, weight=1)
            c = t.card(row)
            c.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0))
            t.muted(c, label, 11).pack(anchor="w", padx=16, pady=(12, 0))
            self.kpi[key] = ctk.CTkLabel(c, text="-", font=t.font(22, "bold"),
                                         text_color=t.ACCENT if key == "total" else t.TEXT)
            self.kpi[key].pack(anchor="w", padx=16, pady=(0, 12))

    # ---------- left: add form + breakdown ----------
    def _build_form(self):
        side = t.card(self, width=300)
        side.grid(row=2, column=0, sticky="nsew", padx=(20, 6), pady=(0, 20))
        side.pack_propagate(False)

        t.section_title(side, "Add expense").pack(fill="x", padx=16, pady=(14, 8))
        self.amount = t.entry(side, "Amount (e.g. 12.50)")
        self.amount.pack(fill="x", padx=16, pady=4)
        self.category = ctk.CTkOptionMenu(side, values=CATEGORIES, height=38, corner_radius=10,
                                          fg_color=t.CARD_2, button_color=t.BORDER,
                                          button_hover_color=t.ACCENT_DARK, text_color=t.TEXT)
        self.category.pack(fill="x", padx=16, pady=4)
        self.desc = t.entry(side, "Description (optional)")
        self.desc.pack(fill="x", padx=16, pady=4)
        self.day = t.entry(side, "Date YYYY-MM-DD")
        self.day.insert(0, date.today().isoformat())
        self.day.pack(fill="x", padx=16, pady=4)
        t.button(side, "+  Add expense", self.add_expense).pack(fill="x", padx=16, pady=(8, 14))
        self.amount.bind("<Return>", lambda _e: self.add_expense())

        t.section_title(side, "By category").pack(fill="x", padx=16, pady=(4, 6))
        self.breakdown = ctk.CTkFrame(side, fg_color="transparent")
        self.breakdown.pack(fill="both", expand=True, padx=16, pady=(0, 12))

    # ---------- right: expense list ----------
    def _build_list(self):
        wrap = t.card(self)
        wrap.grid(row=2, column=1, sticky="nsew", padx=(6, 20), pady=(0, 20))
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(1, weight=1)
        t.section_title(wrap, "Recent expenses").grid(row=0, column=0, sticky="w", padx=16, pady=(14, 4))
        self.list_frame = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.list_frame.grid_columnconfigure(0, weight=1)

    def _expense_row(self, r, eid, day, cat, desc, amount):
        row = ctk.CTkFrame(self.list_frame, fg_color=t.CARD_2, corner_radius=10)
        row.grid(row=r, column=0, sticky="ew", padx=4, pady=3)
        row.grid_columnconfigure(2, weight=1)
        color = CATEGORY_COLORS.get(cat, t.MUTED)
        ctk.CTkLabel(row, text=day, font=t.mono(12), text_color=t.MUTED).grid(row=0, column=0, padx=(12, 8), pady=10)
        ctk.CTkLabel(row, text=cat, text_color=color, fg_color=t.BG, corner_radius=8, width=86,
                     font=t.font(12, "bold")).grid(row=0, column=1, padx=4)
        ctk.CTkLabel(row, text=desc or "-", text_color=t.TEXT, anchor="w").grid(row=0, column=2, sticky="w", padx=10)
        ctk.CTkLabel(row, text=f"{amount:,.2f}", font=t.font(14, "bold"), text_color=t.TEXT).grid(row=0, column=3, padx=8)
        ctk.CTkButton(row, text="✕", width=30, height=30, corner_radius=8, fg_color=t.DANGER_DARK,
                      hover_color="#4A1C28", text_color=t.DANGER,
                      command=lambda i=eid: self.remove(i)).grid(row=0, column=4, padx=(4, 10))

    def refresh(self):
        month = self.month.get().strip() or None
        rows = self.store.list(month)
        for w in self.list_frame.winfo_children():
            w.destroy()
        for r, data in enumerate(rows):
            self._expense_row(r, *data)
        if not rows:
            t.muted(self.list_frame, "No expenses for this month yet.").grid(row=0, column=0, pady=20)

        totals = self.store.totals_by_category(month)
        total = sum(totals.values())
        self.badge.configure(text=f"●  {len(rows)} entries")
        self.kpi["total"].configure(text=f"{total:,.2f}")
        self.kpi["count"].configure(text=str(len(rows)))
        self.kpi["top"].configure(text=next(iter(totals), "-"))
        self.kpi["avg"].configure(text=f"{total / len(rows):,.2f}" if rows else "-")

        for w in self.breakdown.winfo_children():
            w.destroy()
        for cat, amt in totals.items():
            line = ctk.CTkFrame(self.breakdown, fg_color="transparent")
            line.pack(fill="x", pady=(3, 0))
            ctk.CTkLabel(line, text=cat, text_color=t.TEXT, font=t.font(12), height=20).pack(side="left")
            ctk.CTkLabel(line, text=f"{amt:,.2f}", text_color=t.MUTED, font=t.mono(12), height=20).pack(side="right")
            bar = ctk.CTkProgressBar(self.breakdown, height=6, corner_radius=3, fg_color=t.CARD_2,
                                     progress_color=CATEGORY_COLORS.get(cat, t.MUTED))
            bar.set(amt / total if total else 0)
            bar.pack(fill="x", pady=(2, 4))

    def add_expense(self):
        try:
            self.store.add(self.amount.get(), self.category.get(), self.desc.get(), self.day.get().strip())
        except ValueError as err:
            messagebox.showerror("Check your input", str(err))
            return
        self.amount.delete(0, "end")
        self.desc.delete(0, "end")
        self.refresh()

    def remove(self, expense_id: int):
        self.store.delete(expense_id)
        self.refresh()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            n = self.store.export_csv(path, self.month.get().strip() or None)
            messagebox.showinfo("Exported", f"{n} expenses saved to\n{path}")


if __name__ == "__main__":
    ExpenseApp(ExpenseStore(DB_PATH)).mainloop()
