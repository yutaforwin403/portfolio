"""
Expense Tracker – desktop app (Python + CustomTkinter + SQLite)

Run:  python app.py
Data is saved in expenses.db next to this file.
"""

from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from storage import CATEGORIES, ExpenseStore

DB_PATH = Path(__file__).with_name("expenses.db")


class ExpenseApp(ctk.CTk):
    def __init__(self, store: ExpenseStore):
        super().__init__()
        self.store = store
        self.title("Expense Tracker")
        self.geometry("820x560")
        self.minsize(720, 480)
        ctk.set_appearance_mode("dark")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_form()
        self._build_list()
        self.refresh()

    # ---------- left side: add form + summary ----------
    def _build_form(self):
        side = ctk.CTkFrame(self, width=260)
        side.grid(row=0, column=0, sticky="ns", padx=12, pady=12)

        ctk.CTkLabel(side, text="Add expense", font=ctk.CTkFont(size=18, weight="bold")).pack(
            anchor="w", padx=16, pady=(16, 8))

        self.amount = ctk.CTkEntry(side, placeholder_text="Amount (e.g. 12.50)")
        self.amount.pack(fill="x", padx=16, pady=4)
        self.category = ctk.CTkOptionMenu(side, values=CATEGORIES)
        self.category.pack(fill="x", padx=16, pady=4)
        self.desc = ctk.CTkEntry(side, placeholder_text="Description (optional)")
        self.desc.pack(fill="x", padx=16, pady=4)
        self.day = ctk.CTkEntry(side, placeholder_text="Date YYYY-MM-DD")
        self.day.insert(0, date.today().isoformat())
        self.day.pack(fill="x", padx=16, pady=4)
        ctk.CTkButton(side, text="Add", command=self.add_expense).pack(fill="x", padx=16, pady=(8, 16))
        self.amount.bind("<Return>", lambda _e: self.add_expense())

        ctk.CTkLabel(side, text="Month", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=16)
        self.month = ctk.CTkEntry(side)
        self.month.insert(0, date.today().strftime("%Y-%m"))
        self.month.pack(fill="x", padx=16, pady=4)
        self.month.bind("<Return>", lambda _e: self.refresh())

        self.summary = ctk.CTkLabel(side, text="", justify="left", anchor="w")
        self.summary.pack(fill="x", padx=16, pady=8)
        ctk.CTkButton(side, text="Export CSV", fg_color="gray30",
                      command=self.export).pack(fill="x", padx=16, pady=(4, 16), side="bottom")

    # ---------- right side: expense list ----------
    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self, label_text="Expenses")
        self.list_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
        self.list_frame.grid_columnconfigure(2, weight=1)

    def refresh(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        month = self.month.get().strip() or None
        rows = self.store.list(month)
        for r, (eid, day, cat, desc, amount) in enumerate(rows):
            ctk.CTkLabel(self.list_frame, text=day).grid(row=r, column=0, padx=6, pady=2, sticky="w")
            ctk.CTkLabel(self.list_frame, text=cat).grid(row=r, column=1, padx=6, sticky="w")
            ctk.CTkLabel(self.list_frame, text=desc or "-").grid(row=r, column=2, padx=6, sticky="w")
            ctk.CTkLabel(self.list_frame, text=f"{amount:,.2f}").grid(row=r, column=3, padx=6, sticky="e")
            ctk.CTkButton(self.list_frame, text="✕", width=28, fg_color="gray30",
                          command=lambda i=eid: self.remove(i)).grid(row=r, column=4, padx=6)
        if not rows:
            ctk.CTkLabel(self.list_frame, text="No expenses for this month yet.").grid(row=0, column=0)

        totals = self.store.totals_by_category(month)
        lines = [f"{cat:<10} {amt:>10,.2f}" for cat, amt in totals.items()]
        total = sum(totals.values())
        self.summary.configure(text="\n".join(lines + [f"{'TOTAL':<10} {total:>10,.2f}"]),
                               font=ctk.CTkFont(family="Courier", size=13))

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
