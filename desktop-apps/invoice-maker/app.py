"""
Invoice Maker – desktop app (Python + CustomTkinter + ReportLab)
Fill in seller, client and items, then save a professional PDF invoice.

Run:  python app.py
"""

import json
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from invoice import Invoice, next_number, render_pdf

SETTINGS = Path(__file__).with_name("settings.json")


class InvoiceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Invoice Maker")
        self.geometry("900x600")
        ctk.set_appearance_mode("dark")
        self.settings = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
        self.invoice = self.new_invoice()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_left()
        self._build_right()
        self.refresh()

    def new_invoice(self) -> Invoice:
        return Invoice(number=next_number(self.settings.get("last_number")),
                       seller=self.settings.get("seller", ""), client="")

    def _entry(self, parent, label, value="", height=None):
        ctk.CTkLabel(parent, text=label, anchor="w").pack(fill="x", padx=14, pady=(8, 0))
        if height:
            box = ctk.CTkTextbox(parent, height=height)
            box.insert("1.0", value)
        else:
            box = ctk.CTkEntry(parent)
            box.insert(0, value)
        box.pack(fill="x", padx=14)
        return box

    def _build_left(self):
        left = ctk.CTkScrollableFrame(self, width=300, label_text="Invoice details")
        left.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self.number = self._entry(left, "Invoice number", self.invoice.number)
        self.seller = self._entry(left, "Your business (name, address, email)", self.invoice.seller, 70)
        self.client = self._entry(left, "Bill to (client)", "", 70)
        self.tax = self._entry(left, "Tax %", "0")
        self.discount = self._entry(left, "Discount (amount)", "0")
        self.currency = self._entry(left, "Currency symbol", self.settings.get("currency", "$"))
        self.notes = self._entry(left, "Notes / payment details", "Thank you for your business!", 60)
        for w in (self.tax, self.discount, self.currency):
            w.bind("<KeyRelease>", lambda _e: self.refresh())

    def _build_right(self):
        right = ctk.CTkFrame(self)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        add = ctk.CTkFrame(right, fg_color="transparent")
        add.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.item_desc = ctk.CTkEntry(add, placeholder_text="Item / service")
        self.item_desc.pack(side="left", fill="x", expand=True)
        self.item_qty = ctk.CTkEntry(add, width=60, placeholder_text="Qty")
        self.item_qty.pack(side="left", padx=6)
        self.item_price = ctk.CTkEntry(add, width=90, placeholder_text="Price")
        self.item_price.pack(side="left")
        ctk.CTkButton(add, text="Add", width=60, command=self.add_item).pack(side="left", padx=6)
        self.item_price.bind("<Return>", lambda _e: self.add_item())

        self.preview = ctk.CTkTextbox(right, font=ctk.CTkFont(family="Courier", size=13))
        self.preview.grid(row=1, column=0, sticky="nsew", padx=10)

        bottom = ctk.CTkFrame(right, fg_color="transparent")
        bottom.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(bottom, text="Remove last item", fg_color="gray30", command=self.remove_last).pack(side="left")
        ctk.CTkButton(bottom, text="New invoice", fg_color="gray30", command=self.reset).pack(side="left", padx=6)
        ctk.CTkButton(bottom, text="Save PDF", command=self.save_pdf).pack(side="right")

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
        lines = [f"{'Item':<30}{'Qty':>6}{'Price':>12}{'Amount':>12}", "-" * 60]
        lines += [f"{i.description[:29]:<30}{i.quantity:>6g}{inv.money(i.unit_price):>12}{inv.money(i.total):>12}"
                  for i in inv.items] or ["(no items yet)"]
        lines += ["-" * 60, f"{'Subtotal':>48}{inv.money(inv.subtotal):>12}"]
        if inv.discount:
            lines.append(f"{'Discount':>48}{'-' + inv.money(inv.discount):>12}")
        if inv.tax_rate:
            lines.append(f"{f'Tax {inv.tax_rate:g}%':>48}{inv.money(inv.tax):>12}")
        lines.append(f"{'TOTAL':>48}{inv.money(inv.total):>12}")
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", "\n".join(lines))
        self.preview.configure(state="disabled")

    def add_item(self):
        try:
            self.invoice.add_item(self.item_desc.get(), self.item_qty.get() or 1, self.item_price.get())
        except ValueError as err:
            messagebox.showerror("Check the item", str(err))
            return
        for w in (self.item_desc, self.item_qty, self.item_price):
            w.delete(0, "end")
        self.refresh()

    def remove_last(self):
        if self.invoice.items:
            self.invoice.items.pop()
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
