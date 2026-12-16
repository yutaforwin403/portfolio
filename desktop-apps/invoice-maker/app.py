"""
Invoice Maker – desktop app (Python + CustomTkinter + ReportLab)
Fill in seller, client and items, then save a professional PDF invoice.

Run:  python app.py
"""

import json
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

import theme as t
from invoice import Invoice, next_number, render_pdf

SETTINGS = Path(__file__).with_name("settings.json")


class InvoiceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        t.setup(self, "Invoice Maker", "1080x720")
        self.minsize(960, 640)
        self.settings = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
        self.invoice = self.new_invoice()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar, self.badge = t.header(self, "≡", "Invoice Maker", self.invoice.number)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(18, 12))
        t.button(bar, "Save PDF", self.save_pdf, width=120).pack(side="right")
        t.button(bar, "New invoice", self.reset, kind="ghost", width=120).pack(side="right", padx=8)

        self._build_left()
        self._build_right()
        self.refresh()

    def new_invoice(self) -> Invoice:
        return Invoice(number=next_number(self.settings.get("last_number")),
                       seller=self.settings.get("seller", ""), client="")

    # ---------- helpers ----------
    def _label(self, parent, text):
        t.muted(parent, text.upper(), 11).pack(fill="x", padx=16, pady=(10, 2))

    def _text(self, parent, value, height):
        box = ctk.CTkTextbox(parent, height=height, corner_radius=10, fg_color=t.CARD_2,
                             border_width=1, border_color=t.BORDER, text_color=t.TEXT)
        box.insert("1.0", value)
        box.pack(fill="x", padx=16)
        return box

    # ---------- left: details ----------
    def _build_left(self):
        left = t.card(self, width=340)
        left.grid(row=1, column=0, sticky="nsew", padx=(20, 6), pady=(0, 20))
        inner = ctk.CTkScrollableFrame(left, fg_color="transparent", width=310)
        inner.pack(fill="both", expand=True, padx=2, pady=8)

        t.section_title(inner, "Invoice details").pack(fill="x", padx=16, pady=(4, 0))
        self._label(inner, "Invoice number")
        self.number = t.entry(inner)
        self.number.insert(0, self.invoice.number)
        self.number.pack(fill="x", padx=16)
        self._label(inner, "From (your business)")
        self.seller = self._text(inner, self.invoice.seller, 74)
        self._label(inner, "Bill to")
        self.client = self._text(inner, "", 60)

        nums = ctk.CTkFrame(inner, fg_color="transparent")
        nums.pack(fill="x", padx=16, pady=(10, 0))
        self.tax = self.discount = self.currency = None
        for i, (attr, label, val) in enumerate([("tax", "Tax %", "0"), ("discount", "Discount", "0"),
                                                ("currency", "Currency", self.settings.get("currency", "$"))]):
            nums.grid_columnconfigure(i, weight=1)
            t.muted(nums, label.upper(), 11).grid(row=0, column=i, sticky="w", padx=(0 if i == 0 else 6, 0))
            e = t.entry(nums, width=80)
            e.insert(0, val)
            e.grid(row=1, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0))
            e.bind("<KeyRelease>", lambda _e: self.refresh())
            setattr(self, attr, e)

        self._label(inner, "Notes / payment details")
        self.notes = self._text(inner, "Thank you for your business!", 56)

    # ---------- right: items + totals ----------
    def _build_right(self):
        right = t.card(self)
        right.grid(row=1, column=1, sticky="nsew", padx=(6, 20), pady=(0, 20))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(2, weight=1)

        t.section_title(right, "Items").grid(row=0, column=0, sticky="w", padx=16, pady=(14, 6))
        add = ctk.CTkFrame(right, fg_color="transparent")
        add.grid(row=1, column=0, sticky="ew", padx=16)
        self.item_desc = t.entry(add, "Item or service")
        self.item_desc.pack(side="left", fill="x", expand=True)
        self.item_qty = t.entry(add, "Qty", width=64)
        self.item_qty.pack(side="left", padx=6)
        self.item_price = t.entry(add, "Price", width=96)
        self.item_price.pack(side="left")
        t.button(add, "+ Add", self.add_item, width=74).pack(side="left", padx=(6, 0))
        self.item_price.bind("<Return>", lambda _e: self.add_item())

        self.items_frame = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.items_frame.grid(row=2, column=0, sticky="nsew", padx=8, pady=10)
        self.items_frame.grid_columnconfigure(0, weight=1)

        self.totals = t.card(right, fg_color=t.CARD_2)
        self.totals.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 16))

    def _item_row(self, r, item):
        inv = self.invoice
        row = ctk.CTkFrame(self.items_frame, fg_color=t.CARD_2, corner_radius=10)
        row.grid(row=r, column=0, sticky="ew", padx=4, pady=3)
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row, text=f"{r + 1:02d}", width=32, height=28, corner_radius=8, fg_color=t.ACCENT_DARK,
                     text_color=t.ACCENT, font=t.mono(12)).grid(row=0, column=0, padx=10, pady=8)
        ctk.CTkLabel(row, text=item.description, text_color=t.TEXT, anchor="w").grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(row, text=f"{item.quantity:g} × {inv.money(item.unit_price)}", text_color=t.MUTED,
                     font=t.mono(12)).grid(row=0, column=2, padx=10)
        ctk.CTkLabel(row, text=inv.money(item.total), font=t.font(14, "bold"), text_color=t.TEXT,
                     width=90, anchor="e").grid(row=0, column=3, padx=6)
        ctk.CTkButton(row, text="✕", width=30, height=30, corner_radius=8, fg_color=t.DANGER_DARK,
                      hover_color="#4A1C28", text_color=t.DANGER,
                      command=lambda i=r: self.remove_item(i)).grid(row=0, column=4, padx=(4, 10))

    def sync(self):
        inv = self.invoice
        inv.number = self.number.get().strip()
        inv.seller = self.seller.get("1.0", "end").strip()
        inv.client = self.client.get("1.0", "end").strip()
        inv.notes = self.notes.get("1.0", "end").strip()
        inv.currency = self.currency.get().strip() or "$"
        for attr, widget in (("tax_rate", self.tax), ("discount", self.discount)):
            try:
                setattr(inv, attr, float(widget.get().replace(",", ".") or 0))
            except ValueError:
                setattr(inv, attr, 0.0)

    def refresh(self):
        self.sync()
        inv = self.invoice
        self.badge.configure(text=f"●  {inv.number}")
        for w in self.items_frame.winfo_children():
            w.destroy()
        for r, item in enumerate(inv.items):
            self._item_row(r, item)
        if not inv.items:
            t.muted(self.items_frame, "No items yet. Add a product or service above.").grid(row=0, column=0, pady=30)

        for w in self.totals.winfo_children():
            w.destroy()
        lines = [("Subtotal", inv.money(inv.subtotal))]
        if inv.discount:
            lines.append(("Discount", "-" + inv.money(inv.discount)))
        if inv.tax_rate:
            lines.append((f"Tax ({inv.tax_rate:g}%)", inv.money(inv.tax)))
        for label, value in lines:
            line = ctk.CTkFrame(self.totals, fg_color="transparent")
            line.pack(fill="x", padx=16, pady=(8, 0))
            t.muted(line, label, 13).pack(side="left")
            ctk.CTkLabel(line, text=value, text_color=t.TEXT, font=t.mono(13)).pack(side="right")
        line = ctk.CTkFrame(self.totals, fg_color="transparent")
        line.pack(fill="x", padx=16, pady=(6, 12))
        ctk.CTkLabel(line, text="Total due", text_color=t.TEXT, font=t.font(15, "bold")).pack(side="left")
        ctk.CTkLabel(line, text=inv.money(inv.total), text_color=t.ACCENT, font=t.font(24, "bold")).pack(side="right")

    def add_item(self):
        try:
            self.invoice.add_item(self.item_desc.get(), self.item_qty.get() or 1, self.item_price.get())
        except ValueError as err:
            messagebox.showerror("Check the item", str(err))
            return
        for w in (self.item_desc, self.item_qty, self.item_price):
            w.delete(0, "end")
        self.refresh()

    def remove_item(self, index):
        self.invoice.items.pop(index)
        self.refresh()

    def save_pdf(self):
        self.sync()
        if not self.invoice.client:
            messagebox.showwarning("Missing client", "Please fill in 'Bill to'.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{self.invoice.number}.pdf",
                                            filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        try:
            render_pdf(self.invoice, path)
        except ValueError as err:
            messagebox.showerror("Cannot save", str(err))
            return
        self.settings.update(last_number=self.invoice.number, seller=self.invoice.seller,
                             currency=self.invoice.currency)
        SETTINGS.write_text(json.dumps(self.settings, indent=2))
        messagebox.showinfo("Saved", f"Invoice saved to\n{path}")

    def reset(self):
        self.invoice = self.new_invoice()
        self.number.delete(0, "end")
        self.number.insert(0, self.invoice.number)
        self.client.delete("1.0", "end")
        self.refresh()


if __name__ == "__main__":
    InvoiceApp().mainloop()
