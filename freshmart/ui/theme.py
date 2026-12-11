"""Colours, fonts and small helper functions shared by every screen.

Sizes are written for a normal 96 dpi screen and passed through px(), so the
layout keeps its shape on laptop screens scaled to 125% or 150%.
"""
import tkinter as tk
from tkinter import messagebox, ttk

from freshmart.utils import K2703191_FreshMartError, K2703191_ValidationError

GREEN = "#1f7a3f"
DARK_GREEN = "#17602f"
LIGHT_GREEN = "#e3f2e8"
SIDEBAR = "#123d26"
SIDEBAR_HOVER = "#1a4f32"
SIDEBAR_ACTIVE = "#21603d"
SIDEBAR_TEXT = "#c4dccb"
BACKGROUND = "#f3f5f4"
BORDER = "#dfe5e1"
TEXT = "#1d2b23"
MUTED = "#66756c"
RED = "#c0392b"
BLUE = "#1f6fb2"
ORANGE = "#f0a020"
GREY = "#9a9a9a"
FONT = "Segoe UI"
BOLD = "Segoe UI Semibold"

scale = 1.0


def px(size):
    """Convert a 96 dpi size into real screen pixels."""
    return int(round(size * scale))


def apply_theme(root):
    """Set the ttk styles once when the window opens."""
    global scale
    scale = max(1.0, root.winfo_fpixels("1i") / 96.0)  # 1.25 on a 125% screen

    style = ttk.Style(root)
    style.theme_use("clam")
    root.option_add("*Font", (FONT, 10))
    style.configure(".", font=(FONT, 10), background=BACKGROUND, foreground=TEXT, bordercolor=BORDER)

    # buttons: normal (light grey), Accent (green) and Danger (red text)
    style.configure("TButton", padding=(px(14), px(7)), background="#edf1ee", font=(BOLD, 10),
                    relief="flat", lightcolor="#edf1ee", darkcolor="#edf1ee", bordercolor="#cdd7d0")
    style.map("TButton", background=[("active", "#e2e8e4")])
    style.configure("Accent.TButton", background=GREEN, foreground="white", bordercolor=GREEN,
                    lightcolor=GREEN, darkcolor=GREEN)
    style.map("Accent.TButton", background=[("active", DARK_GREEN)])
    style.configure("Danger.TButton", foreground=RED, background="#fdf1ef", lightcolor="#fdf1ef",
                    darkcolor="#fdf1ef", bordercolor="#ebc3bd")
    style.map("Danger.TButton", background=[("active", "#f9dfdb")])
    style.configure("Big.Accent.TButton", padding=(px(14), px(10)), font=(BOLD, 11))

    # text boxes and drop-down lists
    for widget in ("TEntry", "TCombobox", "TSpinbox"):
        style.configure(widget, padding=(px(8), px(5)), fieldbackground="white", bordercolor=BORDER,
                        lightcolor="white", darkcolor="white", background="white")
        style.map(widget, bordercolor=[("focus", GREEN)], fieldbackground=[("readonly", "white")])

    # tables
    style.configure("Treeview", background="white", fieldbackground="white", rowheight=px(30), borderwidth=0)
    style.map("Treeview", background=[("selected", LIGHT_GREEN)], foreground=[("selected", TEXT)])
    style.configure("Treeview.Heading", background="#f6f8f7", foreground=MUTED, font=(BOLD, 9),
                    relief="flat", padding=(px(8), px(7)))


# ---------------------------------------------------------------- small building blocks
def label(parent, text, kind="body"):
    """A label whose background matches its parent. 'kind' picks the font and colour."""
    styles = {"body": ((FONT, 10), TEXT), "muted": ((FONT, 9), MUTED), "field": ((BOLD, 9), MUTED),
              "title": ((BOLD, 18), TEXT), "heading": ((BOLD, 12), TEXT), "strong": ((BOLD, 10), TEXT),
              "total": ((BOLD, 14), GREEN), "big number": ((BOLD, 20), TEXT)}
    font, colour = styles[kind]
    return tk.Label(parent, text=text, font=font, fg=colour, bg=parent["bg"], anchor="w", justify="left")


def card(parent, padding=16):
    """A white box with a thin border. Returns (outer frame, inner frame to put widgets in)."""
    outer = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=BORDER)
    inner = tk.Frame(outer, bg="white")
    inner.pack(fill="both", expand=True, padx=px(padding), pady=px(padding))
    return outer, inner


def form_field(parent, text, row, column=0, colspan=1, width=28, show=""):
    """A label with a text box under it, placed on a grid. Returns the StringVar of the box."""
    label(parent, text, "field").grid(row=row * 2, column=column, columnspan=colspan, sticky="w",
                                      padx=(0, px(12)), pady=(px(8), px(3)))
    var = tk.StringVar()
    entry = ttk.Entry(parent, textvariable=var, width=width, show=show)
    entry.grid(row=row * 2 + 1, column=column, columnspan=colspan, sticky="ew", padx=(0, px(12)))
    var.entry = entry  # kept so a screen can disable the box or bind the Enter key
    return var


def stat_tile(parent, title, colour):
    """A small summary box with a coloured edge. Returns the label that shows the number."""
    outer, inner = card(parent, padding=12)
    tk.Frame(outer, bg=colour, width=px(4)).place(x=0, y=0, relheight=1)
    label(inner, title, "muted").pack(anchor="w")
    number = label(inner, "0", "big number")
    number.pack(anchor="w")
    outer.pack(side="left", fill="x", expand=True, padx=(0, px(12)))
    return number


def make_table(parent, columns, height=10):
    """A table (Treeview) with a scrollbar. columns is a list of (heading, width, anchor).

    Returns (frame, table). Pack the frame; use the table to add rows.
    """
    frame = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=BORDER)
    table = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings", height=height,
                         selectmode="browse")
    for heading, width, anchor in columns:
        table.heading(heading, text=heading, anchor=anchor)
        table.column(heading, width=px(width), minwidth=px(40), anchor=anchor)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)
    # row colours used by the screens
    table.tag_configure("low", background="#fff6db")
    table.tag_configure("out", background="#f1f1f1", foreground=GREY)
    table.tag_configure("grey", foreground=GREY)
    table.tag_configure("bold", font=(BOLD, 10))
    return frame, table


def clear_table(table):
    table.delete(*table.get_children())


def selected_id(table, what):
    """Return the id of the selected row, or show a message and return None."""
    selection = table.selection()
    if not selection:
        messagebox.showinfo("Nothing selected", f"Please select {what} first.", parent=table)
        return None
    return selection[0]


def show_error(error, parent):
    """Show a friendly message for an error raised by the system."""
    if isinstance(error, K2703191_ValidationError):
        text = "Please fix the following:\n\n" + "\n".join("• " + e for e in error.errors)
    elif isinstance(error, K2703191_FreshMartError):
        text = str(error)
    else:
        text = f"Unexpected error: {error}"
    messagebox.showerror("FreshMart", text, parent=parent)


def center_window(window, parent):
    """Place a pop-up window in the middle of the main window."""
    window.update_idletasks()
    top = parent.winfo_toplevel()
    x = top.winfo_rootx() + (top.winfo_width() - window.winfo_reqwidth()) // 2
    y = top.winfo_rooty() + (top.winfo_height() - window.winfo_reqheight()) // 3
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
