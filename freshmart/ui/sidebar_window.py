"""K2703191_SidebarWindow - the layout used after login.

A green menu on the left and the chosen page on the right. The admin and
customer screens inherit from this class: they call add_page() once for each
page and then show_page() to open the first one.
"""
import tkinter as tk

from freshmart.ui.theme import (BACKGROUND, BOLD, FONT, SIDEBAR, SIDEBAR_ACTIVE, SIDEBAR_HOVER, SIDEBAR_TEXT,
                      label, px)


class K2703191_SidebarWindow(tk.Frame):

    def __init__(self, parent, user_name, role_text, on_logout):
        super().__init__(parent, bg=BACKGROUND)
        self.pages = {}         # page key -> {"frame", "button", "text", "on_show"}
        self.current = None

        # ---- left: sidebar
        sidebar = tk.Frame(self, bg=SIDEBAR, width=px(220))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)  # keep the fixed width
        tk.Label(sidebar, text="FreshMart", font=(BOLD, 18), fg="white", bg=SIDEBAR).pack(
            anchor="w", padx=px(22), pady=(px(24), 0))
        tk.Label(sidebar, text="Grocery Delivery System", font=(FONT, 9), fg=SIDEBAR_TEXT, bg=SIDEBAR).pack(
            anchor="w", padx=px(22), pady=(0, px(28)))
        self.menu = tk.Frame(sidebar, bg=SIDEBAR)
        self.menu.pack(fill="x")

        # user name and log out button at the bottom of the sidebar
        logout = tk.Button(sidebar, text="Log out", font=(BOLD, 10), fg="white", bg=SIDEBAR_HOVER,
                           activebackground=SIDEBAR_ACTIVE, activeforeground="white", relief="flat", bd=0, highlightthickness=0,
                           cursor="hand2", command=on_logout)
        logout.pack(side="bottom", fill="x", padx=px(22), pady=(px(10), px(20)))
        tk.Label(sidebar, text=role_text, font=(FONT, 9), fg=SIDEBAR_TEXT, bg=SIDEBAR).pack(
            side="bottom", anchor="w", padx=px(22))
        tk.Label(sidebar, text=user_name, font=(BOLD, 10), fg="white", bg=SIDEBAR, wraplength=px(176),
                 justify="left").pack(side="bottom", anchor="w", padx=px(22))

        # ---- right: the page area
        self.main = tk.Frame(self, bg=BACKGROUND)
        self.main.pack(side="left", fill="both", expand=True)

    def add_page(self, key, menu_text, title, subtitle, on_show=None):
        """Create a page and its menu button. Returns (action bar, page body)."""
        page = tk.Frame(self.main, bg=BACKGROUND)
        header = tk.Frame(page, bg=BACKGROUND)
        header.pack(fill="x", padx=px(28), pady=(px(22), px(14)))
        actions = tk.Frame(header, bg=BACKGROUND)   # buttons on the right of the title
        actions.pack(side="right", anchor="s")
        label(header, title, "title").pack(anchor="w")
        label(header, subtitle, "muted").pack(anchor="w")
        body = tk.Frame(page, bg=BACKGROUND)
        body.pack(fill="both", expand=True, padx=px(28), pady=(0, px(24)))

        button = tk.Button(self.menu, text=menu_text, font=(FONT, 11), fg=SIDEBAR_TEXT, bg=SIDEBAR,
                           activebackground=SIDEBAR_HOVER, activeforeground="white", relief="flat",
                           anchor="w", padx=px(22), pady=px(8), bd=0, highlightthickness=0, cursor="hand2",
                           command=lambda: self.show_page(key))
        button.pack(fill="x")
        self.pages[key] = {"frame": page, "button": button, "text": menu_text, "on_show": on_show}
        return actions, body

    def show_page(self, key):
        """Hide the current page, then refresh and show the chosen one."""
        if self.current is not None:
            old = self.pages[self.current]
            old["frame"].pack_forget()
            old["button"].configure(bg=SIDEBAR, fg=SIDEBAR_TEXT, font=(FONT, 11))
        self.current = key
        page = self.pages[key]
        page["button"].configure(bg=SIDEBAR_ACTIVE, fg="white", font=(BOLD, 11))
        if page["on_show"] is not None:
            page["on_show"]()
        page["frame"].pack(fill="both", expand=True)

    def set_count(self, key, count):
        """Show a number next to a menu item, for example 'Inbox (2)'."""
        text = self.pages[key]["text"]
        self.pages[key]["button"].configure(text=f"{text}  ({count})" if count else text)
