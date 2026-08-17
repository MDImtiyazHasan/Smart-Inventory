# views/inventory_frame.py
import customtkinter as ctk
from tkinter import messagebox, ttk
from models.product import Product
from utils.session import session
from utils.helpers import format_currency
from ui.theme import COLORS, FONTS


class InventoryFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left")
        ctk.CTkLabel(left, text="Inventory", font=FONTS["heading"], text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(left, text="Stock levels across all products", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        self.search_var = ctk.StringVar()
        search_box = ctk.CTkFrame(actions, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        search_box.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(search_box, text="🔍", font=("Segoe UI", 13), width=28).pack(side="left", padx=(8, 0))
        self.search_entry = ctk.CTkEntry(
            search_box, placeholder_text="Search inventory...",
            textvariable=self.search_var, width=200, height=36,
            border_width=0, fg_color="transparent",
            text_color=COLORS["text_primary"], placeholder_text_color=COLORS["text_muted"], font=FONTS["body"],
        )
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        self.show_low_stock = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            actions, text="Low stock only", variable=self.show_low_stock,
            command=self.load_data, font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            actions, text="Refresh", command=self.load_data,
            width=90, height=36, corner_radius=8, font=FONTS["body_bold"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_input"],
            text_color=COLORS["text_secondary"], border_width=1, border_color=COLORS["border"],
        ).pack(side="left")

        self.stats_row = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_row.pack(fill="x", padx=28, pady=(4, 12))
        self.stat_total = self._stat("Total", "0", COLORS["primary"])
        self.stat_in = self._stat("In Stock", "0", COLORS["success"])
        self.stat_low = self._stat("Low Stock", "0", COLORS["warning"])
        self.stat_out = self._stat("Out of Stock", "0", COLORS["danger"])

        card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=28, pady=(0, 8))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Inv.Treeview", background=COLORS["bg_card"], foreground=COLORS["text_primary"],
                        fieldbackground=COLORS["bg_card"], borderwidth=0, font=("Segoe UI", 11), rowheight=38)
        style.configure("Inv.Treeview.Heading", background=COLORS["bg_card"], foreground=COLORS["text_muted"],
                        font=("Segoe UI", 10, "bold"), borderwidth=0, relief="flat")
        style.map("Inv.Treeview", background=[("selected", COLORS["primary_light"])], foreground=[("selected", COLORS["primary"])])
        style.layout("Inv.Treeview", [("Inv.Treeview.treearea", {"sticky": "nswe"})])
        style.configure("Inv.Vertical.TScrollbar", background=COLORS["border"], troughcolor=COLORS["bg_card"],
                        bordercolor=COLORS["bg_card"], arrowcolor=COLORS["text_muted"], relief="flat", width=10)

        wrap = ctk.CTkFrame(card, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=8, pady=12)

        cols = ("ID", "Name", "Category", "Supplier", "Price", "Stock", "Reorder", "Status")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", style="Inv.Treeview", height=16)
        cfg = {"ID": ("#", 48), "Name": ("Product", 180), "Category": ("Category", 120),
               "Supplier": ("Supplier", 120), "Price": ("Price", 90), "Stock": ("Stock", 70),
               "Reorder": ("Reorder", 70), "Status": ("Status", 110)}
        for c, (t, w) in cfg.items():
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")

        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview, style="Inv.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _stat(self, label, value, accent):
        box = ctk.CTkFrame(self.stats_row, fg_color=COLORS["bg_card"], corner_radius=12,
                           border_width=1, border_color=COLORS["border"], width=140, height=64)
        box.pack(side="left", padx=(0, 10))
        box.pack_propagate(False)
        inner = ctk.CTkFrame(box, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=12, pady=8)
        ctk.CTkLabel(inner, text=label, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w")
        val = ctk.CTkLabel(inner, text=value, font=("Segoe UI", 18, "bold"), text_color=accent)
        val.pack(anchor="w")
        return val

    def load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            products = Product.get_all() or []
            if self.show_low_stock.get():
                low_ids = {p[0] for p in (Product.get_low_stock() or [])}
                products = [p for p in products if p[0] in low_ids]

            term = self.search_var.get().strip().lower()
            total = in_stock = low_stock = out = 0

            for p in products:
                name = p[1] if len(p) > 1 else ""
                if term and term not in name.lower():
                    continue
                pid = p[0]
                category = p[3] if len(p) > 3 and p[3] else "—"
                supplier = p[4] if len(p) > 4 and p[4] else "—"
                price = p[5] if len(p) > 5 else 0
                reorder = p[6] if len(p) > 6 else 0
                stock = p[7] if len(p) > 7 else 0
                total += 1

                if stock == 0:
                    status, tag = "Out of Stock", "out"
                    out += 1
                elif stock <= reorder:
                    status, tag = "Low Stock", "low"
                    low_stock += 1
                else:
                    status, tag = "In Stock", "ok"
                    in_stock += 1

                self.tree.insert("", "end", values=(
                    pid, name, category, supplier, format_currency(price), stock, reorder, status
                ), tags=(tag,))

            self.tree.tag_configure("out", foreground=COLORS["danger"])
            self.tree.tag_configure("low", foreground=COLORS["warning"])
            self.tree.tag_configure("ok", foreground=COLORS["text_primary"])

            self.stat_total.configure(text=str(total))
            self.stat_in.configure(text=str(in_stock))
            self.stat_low.configure(text=str(low_stock))
            self.stat_out.configure(text=str(out))
        except Exception as e:
            print(f"Inventory error: {e}")
            messagebox.showerror("Error", f"Failed to load inventory:\n{e}")