"""
PDF Toolkit – desktop app (Python + CustomTkinter + pypdf)
Merge, extract pages, split and rotate PDFs without uploading them anywhere.

Run:  python app.py
"""

from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

import pdf_tools
import theme as t


class PdfToolkit(ctk.CTk):
    def __init__(self):
        super().__init__()
        t.setup(self, "PDF Toolkit", "980x760")
        self.minsize(860, 680)
        self.files: list[Path] = []
        self.selected = 0
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar, self.badge = t.header(self, "⧉", "PDF Toolkit", "Offline")
        bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))
        t.button(bar, "Clear", self.clear, kind="ghost", width=80).pack(side="right")
        t.button(bar, "+  Add PDFs", self.add_files, width=130).pack(side="right", padx=8)

        self._build_files()
        self._build_actions()
        self._build_log()
        self.render()
        self.log("Ready. Files are processed on this computer and never uploaded.", t.ACCENT)

    # ---------- file list ----------
    def _build_files(self):
        wrap = t.card(self)
        wrap.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 12))
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(1, weight=1)
        head = ctk.CTkFrame(wrap, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 6))
        t.section_title(head, "Files").pack(side="left")
        self.summary = t.muted(head, "")
        self.summary.pack(side="left", padx=10)
        t.button(head, "▼", lambda: self.move(1), kind="ghost", width=36, height=30).pack(side="right")
        t.button(head, "▲", lambda: self.move(-1), kind="ghost", width=36, height=30).pack(side="right", padx=4)
        t.button(head, "Remove", self.remove, kind="danger", width=80, height=30).pack(side="right", padx=4)
        self.list_frame = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.list_frame.grid_columnconfigure(0, weight=1)

    # ---------- action tiles ----------
    def _build_actions(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 12))
        tiles = [
            ("Merge", "Combine all files in this order", "Merge all", self.do_merge),
            ("Extract", "Keep only some pages", "Extract", self.do_extract),
            ("Split", "One PDF per page", "Split", self.do_split),
            ("Rotate", "Turn pages 90° clockwise", "Rotate", self.do_rotate),
        ]
        for i, (title, hint, label, cmd) in enumerate(tiles):
            row.grid_columnconfigure(i, weight=1)
            c = t.card(row)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0))
            t.section_title(c, title).pack(fill="x", padx=14, pady=(12, 0))
            t.muted(c, hint, 11).pack(fill="x", padx=14)
            if title == "Extract":
                self.ranges = t.entry(c, "Pages e.g. 1-3,5", height=32)
                self.ranges.pack(fill="x", padx=14, pady=(8, 0))
            t.button(c, label, cmd, kind="primary" if i == 0 else "ghost", height=34).pack(
                fill="x", padx=14, pady=(8, 12), side="bottom")

    # ---------- console log ----------
    def _build_log(self):
        wrap = t.card(self)
        wrap.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        t.section_title(wrap, "Activity log").pack(fill="x", padx=16, pady=(12, 4))
        self.console = ctk.CTkTextbox(wrap, height=120, fg_color=t.BG, corner_radius=10,
                                      font=t.mono(12), text_color=t.TEXT, border_width=1,
                                      border_color=t.BORDER)
        self.console.pack(fill="x", padx=12, pady=(0, 12))
        for name, color in [("ok", t.ACCENT), ("warn", t.WARN), ("err", t.DANGER), ("time", t.MUTED)]:
            self.console.tag_config(name, foreground=color)

    def log(self, text, color=t.TEXT):
        tag = {t.ACCENT: "ok", t.WARN: "warn", t.DANGER: "err"}.get(color)
        self.console.configure(state="normal")
        self.console.insert("end", f"{datetime.now():%H:%M:%S}  ", "time")
        self.console.insert("end", text + "\n", tag)
        self.console.see("end")
        self.console.configure(state="disabled")

    # ---------- list handling ----------
    def render(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        total_pages = 0
        for i, f in enumerate(self.files):
            try:
                pages = pdf_tools.page_count(f)
                total_pages += pages
            except Exception:
                pages = "?"
            active = i == self.selected
            row = ctk.CTkFrame(self.list_frame, fg_color=t.CARD_2, corner_radius=10, border_width=1,
                               border_color=t.ACCENT if active else t.CARD_2)
            row.grid(row=i, column=0, sticky="ew", padx=4, pady=3)
            row.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(row, text=f"{i + 1:02d}", width=34, height=30, corner_radius=8, fg_color=t.ACCENT_DARK,
                         text_color=t.ACCENT, font=t.mono(12)).grid(row=0, column=0, padx=10, pady=8)
            ctk.CTkLabel(row, text=f.name, text_color=t.TEXT, anchor="w", font=t.font(13)).grid(
                row=0, column=1, sticky="w")
            ctk.CTkLabel(row, text=f"{pages} page{'' if pages == 1 else 's'}", text_color=t.ACCENT if active else t.MUTED,
                         fg_color=t.BG, corner_radius=8, font=t.font(12, "bold"), padx=10).grid(
                row=0, column=2, padx=12)
            for w in (row, *row.winfo_children()):
                w.bind("<Button-1>", lambda _e, idx=i: self.select(idx))
        if not self.files:
            t.muted(self.list_frame, "No files yet. Click “+ Add PDFs” to start.").grid(row=0, column=0, pady=30)
        self.summary.configure(text=f"{len(self.files)} files · {total_pages} pages" if self.files else "")
        self.badge.configure(text=f"●  {len(self.files)} files loaded" if self.files else "●  Offline")

    def select(self, idx):
        self.selected = idx
        self.render()

    def current(self) -> Path | None:
        if not self.files:
            messagebox.showwarning("No file", "Add a PDF first.")
            return None
        return self.files[self.selected]

    def add_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF files", "*.pdf")])
        self.files.extend(Path(p) for p in paths)
        if paths:
            self.log(f"Added {len(paths)} file(s).")
        self.render()

    def move(self, step):
        i, j = self.selected, self.selected + step
        if 0 <= j < len(self.files):
            self.files[i], self.files[j] = self.files[j], self.files[i]
            self.selected = j
            self.render()

    def remove(self):
        if self.files:
            removed = self.files.pop(self.selected)
            self.selected = max(0, min(self.selected, len(self.files) - 1))
            self.log(f"Removed {removed.name}", t.WARN)
            self.render()

    def clear(self):
        self.files.clear()
        self.selected = 0
        self.render()

    # ---------- actions ----------
    def run(self, func, *args, done_msg):
        try:
            result = func(*args)
        except Exception as err:
            self.log(f"Error: {err}", t.DANGER)
            messagebox.showerror("Something went wrong", str(err))
            return
        self.log(done_msg(result), t.ACCENT)

    def ask_save(self, name):
        return filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=name,
                                            filetypes=[("PDF", "*.pdf")])

    def do_merge(self):
        if (out := self.ask_save("merged.pdf")):
            self.run(pdf_tools.merge, self.files, out, done_msg=lambda n: f"Merged into {Path(out).name} ({n} pages)")

    def do_extract(self):
        f = self.current()
        if f and (out := self.ask_save(f"{f.stem}_extract.pdf")):
            self.run(pdf_tools.extract, f, self.ranges.get(), out,
                     done_msg=lambda n: f"Extracted {n} pages from {f.name}")

    def do_split(self):
        f = self.current()
        if f and (folder := filedialog.askdirectory()):
            self.run(pdf_tools.split_all, f, folder, done_msg=lambda files: f"Split {f.name} into {len(files)} files")

    def do_rotate(self):
        f = self.current()
        if f and (out := self.ask_save(f"{f.stem}_rotated.pdf")):
            self.run(pdf_tools.rotate, f, 90, out, done_msg=lambda n: f"Rotated {n} pages of {f.name}")


if __name__ == "__main__":
    PdfToolkit().mainloop()
