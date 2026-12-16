"""
PDF Toolkit – desktop app (Python + CustomTkinter + pypdf)
Merge, extract pages, split and rotate PDFs without uploading them anywhere.

Run:  python app.py
"""

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

import pdf_tools


class PdfToolkit(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PDF Toolkit")
        self.geometry("760x520")
        ctk.set_appearance_mode("dark")
        self.files: list[Path] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text="PDF Toolkit", font=ctk.CTkFont(size=22, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 4))

        body = ctk.CTkFrame(self)
        body.grid(row=1, column=0, sticky="nsew", padx=16, pady=8)
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(body, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(bar, text="+ Add PDFs", command=self.add_files).pack(side="left")
        ctk.CTkButton(bar, text="Move up", width=90, fg_color="gray30", command=lambda: self.move(-1)).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Move down", width=90, fg_color="gray30", command=lambda: self.move(1)).pack(side="left")
        ctk.CTkButton(bar, text="Remove", width=80, fg_color="gray30", command=self.remove).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Clear", width=70, fg_color="gray30", command=self.clear).pack(side="left")

        self.listbox = ctk.CTkTextbox(body, font=ctk.CTkFont(family="Courier", size=13))
        self.listbox.grid(row=1, column=0, sticky="nsew", padx=10)
        self.selected = ctk.IntVar(value=0)

        actions = ctk.CTkFrame(body, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(actions, text="Merge all", command=self.do_merge).pack(side="left")
        self.ranges = ctk.CTkEntry(actions, width=120, placeholder_text="Pages e.g. 1-3,5")
        self.ranges.pack(side="left", padx=(16, 4))
        ctk.CTkButton(actions, text="Extract pages", command=self.do_extract).pack(side="left")
        ctk.CTkButton(actions, text="Split every page", command=self.do_split).pack(side="left", padx=16)
        ctk.CTkButton(actions, text="Rotate 90°", width=90, command=self.do_rotate).pack(side="left")

        self.status = ctk.CTkLabel(self, text="Add PDF files to start. Files never leave your computer.", anchor="w")
        self.status.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 12))
        self.render()

    # ----- list handling -----
    def render(self):
        self.listbox.configure(state="normal")
        self.listbox.delete("1.0", "end")
        for i, f in enumerate(self.files):
            marker = "▶" if i == self.selected.get() else " "
            try:
                pages = pdf_tools.page_count(f)
            except Exception:
                pages = "?"
            self.listbox.insert("end", f"{marker} {i + 1:>2}. {f.name:<45} {pages:>4} pages\n")
        if not self.files:
            self.listbox.insert("end", "  (no files yet)")
        self.listbox.configure(state="disabled")
        self.listbox.bind("<Button-1>", self.on_click)

    def on_click(self, event):
        line = int(self.listbox.index(f"@{event.x},{event.y}").split(".")[0]) - 1
        if 0 <= line < len(self.files):
            self.selected.set(line)
            self.render()

    def current(self) -> Path | None:
        if not self.files:
            messagebox.showwarning("No file", "Add a PDF first.")
            return None
        return self.files[self.selected.get()]

    def add_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF files", "*.pdf")])
        self.files.extend(Path(p) for p in paths)
        self.render()

    def move(self, step):
        i = self.selected.get()
        j = i + step
        if 0 <= j < len(self.files):
            self.files[i], self.files[j] = self.files[j], self.files[i]
            self.selected.set(j)
            self.render()

    def remove(self):
        if self.files:
            self.files.pop(self.selected.get())
            self.selected.set(max(0, min(self.selected.get(), len(self.files) - 1)))
            self.render()

    def clear(self):
        self.files.clear()
        self.selected.set(0)
        self.render()

    # ----- actions -----
    def run(self, func, *args, done_msg):
        try:
            result = func(*args)
        except Exception as err:
            messagebox.showerror("Something went wrong", str(err))
            return
        self.status.configure(text=done_msg(result))

    def ask_save(self, name):
        return filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=name,
                                            filetypes=[("PDF", "*.pdf")])

    def do_merge(self):
        out = self.ask_save("merged.pdf")
        if out:
            self.run(pdf_tools.merge, self.files, out, done_msg=lambda n: f"Merged into {out} ({n} pages)")

    def do_extract(self):
        f = self.current()
        if f and (out := self.ask_save(f"{f.stem}_extract.pdf")):
            self.run(pdf_tools.extract, f, self.ranges.get(), out,
                     done_msg=lambda n: f"Saved {n} pages to {out}")

    def do_split(self):
        f = self.current()
        if f and (folder := filedialog.askdirectory()):
            self.run(pdf_tools.split_all, f, folder,
                     done_msg=lambda files: f"Created {len(files)} files in {folder}")

    def do_rotate(self):
        f = self.current()
        if f and (out := self.ask_save(f"{f.stem}_rotated.pdf")):
            self.run(pdf_tools.rotate, f, 90, out, done_msg=lambda n: f"Rotated {n} pages → {out}")


if __name__ == "__main__":
    PdfToolkit().mainloop()
