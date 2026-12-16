"""Shared look & feel: dark theme with a green accent, card layout, pills and buttons."""

import customtkinter as ctk

BG = "#0A1214"
CARD = "#101B1E"
CARD_2 = "#142327"
BORDER = "#1E3236"
TEXT = "#E6F1EF"
MUTED = "#7F9A97"
ACCENT = "#1FCB8B"
ACCENT_DARK = "#0F3D2E"
DANGER = "#F0607A"
DANGER_DARK = "#3A1620"
WARN = "#F2B84B"
INFO = "#5AB8F0"

MONO = ("Consolas", "DejaVu Sans Mono", "Courier")


def font(size=13, weight="normal"):
    return ctk.CTkFont(size=size, weight=weight)


def mono(size=12):
    return ctk.CTkFont(family=MONO[0], size=size)


def setup(window: ctk.CTk, title: str, size: str):
    ctk.set_appearance_mode("dark")
    window.title(title)
    window.geometry(size)
    window.configure(fg_color=BG)


def card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=kw.pop("fg_color", CARD), corner_radius=14,
                        border_width=1, border_color=kw.pop("border_color", BORDER), **kw)


def pill(parent, text, color=ACCENT, bg=ACCENT_DARK, dot=True):
    return ctk.CTkLabel(parent, text=("●  " if dot else "") + text, text_color=color, fg_color=bg,
                        corner_radius=10, font=font(12, "bold"), height=24, padx=10)


def icon_box(parent, glyph, size=40):
    return ctk.CTkLabel(parent, text=glyph, width=size, height=size, corner_radius=10,
                        fg_color=ACCENT_DARK, text_color=ACCENT, font=font(18, "bold"))


def header(parent, glyph, title, badge_text):
    bar = ctk.CTkFrame(parent, fg_color="transparent")
    icon_box(bar, glyph).pack(side="left")
    ctk.CTkLabel(bar, text=title, font=font(19, "bold"), text_color=TEXT).pack(side="left", padx=12)
    badge = pill(bar, badge_text)
    badge.pack(side="left")
    return bar, badge


def button(parent, text, command=None, kind="primary", **kw):
    styles = {
        "primary": dict(fg_color=ACCENT, hover_color="#19B07A", text_color="#04140E"),
        "ghost": dict(fg_color=CARD_2, hover_color=BORDER, text_color=TEXT,
                      border_width=1, border_color=BORDER),
        "danger": dict(fg_color=DANGER_DARK, hover_color="#4A1C28", text_color=DANGER,
                       border_width=1, border_color="#5A2533"),
    }
    return ctk.CTkButton(parent, text=text, command=command, corner_radius=10, height=kw.pop("height", 38),
                         font=font(13, "bold"), **styles[kind], **kw)


def entry(parent, placeholder="", **kw):
    return ctk.CTkEntry(parent, placeholder_text=placeholder, height=kw.pop("height", 38), corner_radius=10,
                        fg_color=CARD_2, border_color=BORDER, text_color=TEXT, **kw)


def section_title(parent, text):
    return ctk.CTkLabel(parent, text=text, font=font(14, "bold"), text_color=TEXT, anchor="w")


def muted(parent, text, size=12):
    return ctk.CTkLabel(parent, text=text, font=font(size), text_color=MUTED, anchor="w", justify="left")
