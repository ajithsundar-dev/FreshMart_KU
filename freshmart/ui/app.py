"""The main window. It shows the login screen, then the admin or customer screen."""
import sys
import tkinter as tk

from freshmart.ui.admin_window import K2703191_AdminWindow
from freshmart.ui.customer_window import K2703191_CustomerWindow
from freshmart.ui.login_window import K2703191_LoginWindow
from freshmart.ui.theme import BACKGROUND, apply_theme, px


class K2703191_App(tk.Tk):

    def __init__(self, system):
        super().__init__()
        self.system = system
        self.title("FreshMart Grocery Delivery System")
        self.configure(bg=BACKGROUND)
        apply_theme(self)

        # open at a size that fits the screen, maximised on Windows
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        width, height = min(px(1280), int(screen_w * 0.9)), min(px(780), int(screen_h * 0.85))
        self.geometry(f"{width}x{height}+{(screen_w - width) // 2}+{(screen_h - height) // 3}")
        self.minsize(min(px(980), screen_w), min(px(620), int(screen_h * 0.8)))
        if sys.platform == "win32":
            self.state("zoomed")

        self.screen = None
        self.show_login()

    def change_screen(self, new_screen):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = new_screen
        self.screen.pack(fill="both", expand=True)

    def show_login(self):
        self.change_screen(K2703191_LoginWindow(self, self.system, self.after_login))

    def after_login(self, user):
        if user.role() == "admin":
            self.change_screen(K2703191_AdminWindow(self, self.system, user, self.show_login))
        else:
            self.change_screen(K2703191_CustomerWindow(self, self.system, user, self.show_login))
