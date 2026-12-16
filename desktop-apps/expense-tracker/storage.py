"""Data layer for the Expense Tracker: SQLite storage, totals and CSV export.
Kept separate from the window code so it can be tested without a screen."""

import csv
import sqlite3
from datetime import date
from pathlib import Path

CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Health", "Fun", "Other"]


class ExpenseStore:
    def __init__(self, db_path: str | Path = "expenses.db"):
        self.conn = sqlite3.connect(str(db_path))
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS expenses (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   day TEXT NOT NULL,
                   category TEXT NOT NULL,
                   description TEXT,
                   amount REAL NOT NULL CHECK (amount > 0))"""
        )
        self.conn.commit()

    def add(self, amount, category: str, description: str = "", day: str | None = None) -> int:
        try:
            amount = round(float(str(amount).replace(",", ".")), 2)
        except ValueError:
            raise ValueError("Amount must be a number") from None
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        if category not in CATEGORIES:
            raise ValueError(f"Unknown category: {category}")
        day = day or date.today().isoformat()
        date.fromisoformat(day)  # validates format YYYY-MM-DD
        cur = self.conn.execute(
            "INSERT INTO expenses (day, category, description, amount) VALUES (?, ?, ?, ?)",
            (day, category, description.strip(), amount),
        )
        self.conn.commit()
        return cur.lastrowid

    def delete(self, expense_id: int) -> None:
        self.conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()

    def list(self, month: str | None = None):
        """month = 'YYYY-MM' or None for all. Newest first."""
        sql, args = "SELECT id, day, category, description, amount FROM expenses", ()
        if month:
            sql, args = sql + " WHERE substr(day, 1, 7) = ?", (month,)
        return self.conn.execute(sql + " ORDER BY day DESC, id DESC", args).fetchall()

    def totals_by_category(self, month: str | None = None) -> dict:
        totals = {}
        for _, _, cat, _, amount in self.list(month):
            totals[cat] = round(totals.get(cat, 0) + amount, 2)
        return dict(sorted(totals.items(), key=lambda kv: -kv[1]))

    def export_csv(self, path: str | Path, month: str | None = None) -> int:
        rows = self.list(month)
        with open(path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["Date", "Category", "Description", "Amount"])
            for _, day, cat, desc, amount in rows:
                w.writerow([day, cat, desc, f"{amount:.2f}"])
        return len(rows)
