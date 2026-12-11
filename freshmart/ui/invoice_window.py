"""Pop-up window that shows an invoice and can save it as a text file."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from freshmart.ui.theme import BACKGROUND, BORDER, TEXT, center_window, label, px


class K2703191_InvoiceWindow(tk.Toplevel):

    def __init__(self, parent, invoice):
        super().__init__(parent, bg=BACKGROUND)
        self.title("Invoice " + invoice.invoice_no)
        self.invoice = invoice
        text = invoice.to_text()

        label(self, "Invoice " + invoice.invoice_no, "heading").pack(anchor="w", padx=px(20), pady=(px(16), px(10)))
        buttons = tk.Frame(self, bg=BACKGROUND)
        buttons.pack(side="bottom", fill="x", padx=px(20), pady=(px(10), px(16)))
        ttk.Button(buttons, text="Close", command=self.destroy).pack(side="right")
        ttk.Button(buttons, text="Save as .txt", style="Accent.TButton", command=self.save).pack(
            side="right", padx=(0, px(8)))

        box = tk.Frame(self, bg="white", highlightthickness=1, highlightbackground=BORDER)
        box.pack(fill="both", expand=True, padx=px(20))
        rows = text.splitlines()
        height = min(len(rows) + 1, int(self.winfo_screenheight() * 0.6 / px(18)))
        text_box = tk.Text(box, width=90, height=height, font=("Consolas", 10), padx=px(16), pady=px(12),
                           relief="flat", fg=TEXT, highlightthickness=0)
        scrollbar = ttk.Scrollbar(box, orient="vertical", command=text_box.yview)
        text_box.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        text_box.pack(side="left", fill="both", expand=True)
        text_box.insert("1.0", text)
        text_box.configure(state="disabled")  # read only

        self.transient(parent)
        center_window(self, parent)

    def save(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".txt",
                                            initialfile=self.invoice.invoice_no + ".txt",
                                            filetypes=[("Text files", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self.invoice.to_text())
            messagebox.showinfo("Saved", "Invoice saved to\n" + path, parent=self)
