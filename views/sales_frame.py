# views/sales_frame.py - Enhanced UI
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.sale import Sale
from models.customer import Customer
from models.product import Product
from utils.session import session
from utils.helpers import format_currency
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime


class SalesFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        user = session.get_current_user()
        # Only Admin and Sales Staff can manage sales
        self.can_edit = user and user["role_name"] in ["Admin", "Sales Staff"]
        self.role = user["role_name"] if user else "Inventory Manager"
        self.is_readonly = not self.can_edit

        self._build_ui()
        self.load_data()

    def _add_readonly_badge(self, parent):
        """Add a read-only badge to the header"""
        badge = ctk.CTkFrame(
            parent,
            fg_color=COLORS["readonly_bg"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["readonly_border"],
            height=30,
        )
        badge.pack(side="right", padx=(0, 20))
        badge.pack_propagate(False)
        
        ctk.CTkLabel(
            badge,
            text="🔒 Read-Only Mode",
            font=("Inter", 12, "bold"),
            text_color=COLORS["readonly_text"],
            padx=12,
            pady=4,
        ).pack()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left")
        
        ctk.CTkLabel(
            left_header, text="Sales",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Process and review sales transactions",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        if self.can_edit:
            ctk.CTkButton(
                actions, text="+  New Sale", 
                command=self.show_add_dialog,
                width=140, height=40, corner_radius=10,
                font=("Inter", 13, "bold"),
                fg_color=COLORS["primary"], 
                hover_color=COLORS["primary_hover"],
                text_color="#ffffff",
            ).pack(side="left")

        # ── Stats Bar ───────────────────────────────────────────
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(0, 16))
        
        stat_configs = [
            {"icon": "💳", "label": "Total Sales", "key": "total", "color": COLORS["primary"]},
            {"icon": "💰", "label": "Total Revenue", "key": "total_revenue", "color": COLORS["success"]},
            {"icon": "📊", "label": "Avg Sale", "key": "avg", "color": COLORS["info"]},
        ]
        
        self.stat_cards = {}
        for config in stat_configs:
            card = ctk.CTkFrame(
                stats, 
                fg_color=COLORS["bg_card"], 
                corner_radius=12,
                border_width=1, 
                border_color=COLORS["border"],
                width=180, 
                height=80,
            )
            card.pack(side="left", padx=(0, 12))
            card.pack_propagate(False)
            
            ctk.CTkLabel(
                card, text=config["icon"], 
                font=("Inter", 20), 
                text_color=config["color"]
            ).place(x=12, y=10)
            
            value_label = ctk.CTkLabel(
                card, text="0", 
                font=("Inter", 22, "bold"), 
                text_color=COLORS["text_primary"]
            )
            value_label.place(x=12, y=38)
            
            ctk.CTkLabel(
                card, text=config["label"], 
                font=("Inter", 11, "normal"), 
                text_color=COLORS["text_muted"]
            ).place(x=12, y=62)
            
            self.stat_cards[config["key"]] = value_label

        # ── Table Card ──────────────────────────────────────────
        card = ctk.CTkFrame(
            self, fg_color=COLORS["bg_card"], corner_radius=14,
            border_width=1, border_color=COLORS["border"],
        )
        card.pack(fill="both", expand=True, padx=32, pady=(0, 20))

        # ── Toolbar ─────────────────────────────────────────────
        toolbar = ctk.CTkFrame(card, fg_color="transparent")
        toolbar.pack(fill="x", padx=20, pady=(16, 10))

        left_toolbar = ctk.CTkFrame(toolbar, fg_color="transparent")
        left_toolbar.pack(side="left")
        
        ctk.CTkLabel(
            left_toolbar, text="All Sales",
            font=("Inter", 14, "bold"), 
            text_color=COLORS["text_primary"],
        ).pack(side="left")
        
        self.count_label = ctk.CTkLabel(
            left_toolbar, text="", 
            font=("Inter", 12, "normal"), 
            text_color=COLORS["text_muted"],
        )
        self.count_label.pack(side="left", padx=(10, 0))

        right_toolbar = ctk.CTkFrame(toolbar, fg_color="transparent")
        right_toolbar.pack(side="right")

        btn_style = dict(
            height=34, corner_radius=8, font=("Inter", 12, "bold"),
            border_width=1, border_color=COLORS["border"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], 
            text_color=COLORS["text_secondary"],
        )
        
        ctk.CTkButton(
            right_toolbar, text="📤 Export", 
            command=self.export_csv, width=80, **btn_style
        ).pack(side="right", padx=(4, 0))
        
        ctk.CTkButton(
            right_toolbar, text="🔄 Refresh", 
            command=self.load_data, width=90, **btn_style
        ).pack(side="right", padx=(4, 0))
        
        ctk.CTkButton(
            right_toolbar, text="📄 Details", 
            command=self.view_details, width=90, **btn_style
        ).pack(side="right", padx=(4, 0))

        # ── Divider ─────────────────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=20, pady=(0, 12))

        # ── Treeview ────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Sales.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            relief="flat",
            font=("Inter", 13),
            rowheight=48,
        )
        
        style.configure(
            "Sales.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(12, 14),
        )
        
        style.map(
            "Sales.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        
        style.layout("Sales.Treeview", [("Sales.Treeview.treearea", {"sticky": "nswe"})])
        
        style.configure(
            "Sales.Vertical.TScrollbar",
            background=COLORS["border"],
            troughcolor=COLORS["bg_card"],
            bordercolor=COLORS["bg_card"],
            arrowcolor=COLORS["text_muted"],
            relief="flat",
            width=10,
        )

        tree_wrap = ctk.CTkFrame(card, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        cols = ("#", "Date", "Customer", "Created By", "Total")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Sales.Treeview", height=16, selectmode="browse",
        )

        col_config = {
            "#": {"width": 50, "anchor": "center", "stretch": False},
            "Date": {"width": 160, "anchor": "w", "stretch": False},
            "Customer": {"width": 200, "anchor": "w", "stretch": True},
            "Created By": {"width": 140, "anchor": "w", "stretch": False},
            "Total": {"width": 130, "anchor": "e", "stretch": False},
        }
        
        for col, config in col_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=config["width"], minwidth=50, stretch=config["stretch"], anchor=config["anchor"])

        sb = ttk.Scrollbar(
            tree_wrap, 
            orient="vertical", 
            command=self.tree.yview, 
            style="Sales.Vertical.TScrollbar"
        )
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self.view_details())
        self.tree.tag_configure("even", background=COLORS["bg_card"])
        self.tree.tag_configure("odd", background="#FAFBFC")

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            rows = Sale.get_all() or []
            total_revenue = 0

            for i, r in enumerate(rows):
                date = r[1].strftime("%Y-%m-%d %H:%M") if hasattr(r[1], "strftime") else str(r[1] or "—")
                amount = r[4] or 0
                total_revenue += amount
                tag = "even" if i % 2 == 0 else "odd"
                self.tree.insert("", "end", values=(
                    i + 1,
                    date,
                    r[2] or "Walk-in",
                    r[3] or "—",
                    format_currency(amount),
                ), tags=(tag,))

            self.stat_cards["total"].configure(text=str(len(rows)))
            self.stat_cards["total_revenue"].configure(text=format_currency(total_revenue))
            avg = total_revenue / len(rows) if rows else 0
            self.stat_cards["avg"].configure(text=format_currency(avg))
            self.count_label.configure(text=f"·  {len(rows)} record{'s' if len(rows) != 1 else ''}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load sales:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        row_index = self.tree.item(sel[0])["values"][0] - 1
        rows = Sale.get_all() or []
        if row_index < len(rows):
            return rows[row_index][0]
        return None

    def show_add_dialog(self):
        if self.can_edit:
            AddSaleDialog(self, callback=self.load_data)

    def view_details(self):
        sale_id = self._selected_id()
        if not sale_id:
            messagebox.showwarning("Select", "Please select a sale first")
            return
        ViewSaleDialog(self, sale_id)

    def export_csv(self):
        try:
            rows = Sale.get_all() or []
            if not rows:
                messagebox.showwarning("No Data", "No sales to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Sales",
                initialfile=f"sales_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Date", "Customer", "Created By", "Total Amount"])
                for r in rows:
                    date = r[1].strftime("%Y-%m-%d %H:%M") if hasattr(r[1], "strftime") else str(r[1] or "")
                    writer.writerow([r[0], date, r[2] or "Walk-in", r[3] or "", format_currency(r[4] or 0)])
            
            messagebox.showinfo("Success", f"Sales exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class AddSaleDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.items = []
        self.title("New Sale")
        self.geometry("750x680")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (750 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (680 // 2)
        if x < 0:
            x = 50
        if y < 0:
            y = 50
        self.geometry(f"+{x}+{y}")

    def _lbl(self, p, t):
        ctk.CTkLabel(p, text=t, font=("Inter", 10, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))

    def _build(self):
        shell = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        shell.pack(fill="both", expand=True, padx=16, pady=16)
        
        # Header
        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")
        
        icon_box = ctk.CTkFrame(top_row, width=44, height=44, corner_radius=12, fg_color=COLORS["primary_light"])
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="💳", font=("Inter", 18)).place(relx=0.5, rely=0.5, anchor="center")
        
        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(titles, text="New Sale", font=("Inter", 18, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(titles, text="Add products and complete the transaction", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=24, pady=(12, 0))

        # ── Form ──────────────────────────────────────────────
        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=14)

        # Customer
        self._lbl(form, "CUSTOMER")
        self.customer_var = ctk.StringVar(value="Walk-in Customer")
        customers = ["Walk-in Customer"] + [f"{c[1]} (ID: {c[0]})" for c in (Customer.get_all() or [])]
        self.customer_combo = ctk.CTkOptionMenu(
            form, variable=self.customer_var, values=customers,
            height=40, corner_radius=8,
            fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["primary_light"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal"), anchor="w",
        )
        self.customer_combo.pack(fill="x", pady=(0, 14))

        # Add Product Row
        self._lbl(form, "ADD PRODUCT")
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        
        products = [f"{p[1]} (ID: {p[0]}) - Stock: {p[7] if len(p)>7 else 0}" for p in (Product.get_all() or [])]
        self.product_var = ctk.StringVar(value=products[0] if products else "")
        self.product_combo = ctk.CTkOptionMenu(
            row, variable=self.product_var, values=products or ["No products"],
            width=280, height=38, corner_radius=8,
            fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["primary_light"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal"), anchor="w",
        )
        self.product_combo.pack(side="left", padx=(0, 10))
        
        self.qty_entry = ctk.CTkEntry(
            row, placeholder_text="Qty", width=80, height=38, corner_radius=8,
            border_width=1, border_color=COLORS["border"], fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal")
        )
        self.qty_entry.pack(side="left", padx=(0, 10))
        
        self.price_entry = ctk.CTkEntry(
            row, placeholder_text="Price", width=100, height=38, corner_radius=8,
            border_width=1, border_color=COLORS["border"], fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal")
        )
        self.price_entry.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            row, text="Add", command=self.add_item, width=80, height=38, corner_radius=8,
            font=("Inter", 13, "bold"), fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"], text_color="#ffffff"
        ).pack(side="left")

        # Items List
        self._lbl(form, "ITEMS")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Items.Treeview",
            background=COLORS["bg_input"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_input"],
            borderwidth=0,
            font=("Inter", 11),
            rowheight=34,
        )
        style.configure(
            "Items.Treeview.Heading",
            background=COLORS["bg_input"],
            foreground=COLORS["text_muted"],
            font=("Inter", 10, "bold"),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "Items.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )

        tree_wrap = ctk.CTkFrame(form, fg_color=COLORS["bg_input"], corner_radius=8)
        tree_wrap.pack(fill="both", expand=True, pady=(0, 10))
        
        self.items_tree = ttk.Treeview(
            tree_wrap,
            columns=("Product", "Qty", "Price", "Total"),
            show="headings",
            style="Items.Treeview",
            height=5,
        )
        for c, w in [("Product", 240), ("Qty", 70), ("Price", 100), ("Total", 120)]:
            self.items_tree.heading(c, text=c)
            self.items_tree.column(c, width=w, anchor="w")
        self.items_tree.pack(fill="both", expand=True, padx=6, pady=6)

        # ── Bottom Bar ────────────────────────────────────────
        bar = ctk.CTkFrame(form, fg_color="transparent")
        bar.pack(fill="x", pady=(6, 0))
        
        ctk.CTkButton(
            bar, text="🗑️ Remove", command=self.remove_item,
            width=100, height=34, corner_radius=8,
            font=("Inter", 12, "bold"), fg_color=COLORS["danger_light"],
            hover_color="#e8c8c8", text_color=COLORS["danger"]
        ).pack(side="left")
        
        ctk.CTkButton(
            bar, text="✖️ Clear", command=self.clear_items,
            width=90, height=34, corner_radius=8,
            font=("Inter", 12, "bold"), fg_color=COLORS["bg_input"],
            hover_color=COLORS["border"], text_color=COLORS["text_secondary"]
        ).pack(side="left", padx=10)
        
        self.total_label = ctk.CTkLabel(
            bar, text="$0.00",
            font=("Inter", 20, "bold"),
            text_color=COLORS["primary"]
        )
        self.total_label.pack(side="right")

        # ── Footer ─────────────────────────────────────────────
        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=24, pady=(10, 0))
        
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=24, pady=18)
        
        ctk.CTkButton(
            footer, text="✖ Cancel", command=self.destroy,
            width=140, height=44, corner_radius=8,
            font=("Inter", 14, "bold"), 
            fg_color=COLORS["bg_input"],
            hover_color=COLORS["border"], 
            text_color=COLORS["text_secondary"],
            border_width=1,
            border_color=COLORS["border"]
        ).pack(side="left")
        
        ctk.CTkButton(
            footer, text="✅ Complete Sale", command=self.save_sale,
            width=200, height=44, corner_radius=8,
            font=("Inter", 14, "bold"), 
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"], 
            text_color="#ffffff"
        ).pack(side="right")

    def add_item(self):
        product_str = self.product_var.get()
        qty_str = self.qty_entry.get().strip()
        price_str = self.price_entry.get().strip()
        
        if not product_str or product_str == "No products" or not qty_str or not price_str:
            messagebox.showerror("Error", "Please fill all product fields")
            return
        
        try:
            product_id = int(product_str.split("(ID: ")[1].split(")")[0])
            qty = int(qty_str)
            price = float(price_str)
            
            if qty <= 0 or price <= 0:
                messagebox.showerror("Error", "Quantity and price must be positive")
                return
            
            product_name = product_str.split(" (ID:")[0]
            
            for p in (Product.get_all() or []):
                if p[0] == product_id:
                    stock = p[7] if len(p) > 7 else 0
                    if stock < qty:
                        messagebox.showerror("Error", f"Insufficient stock! Available: {stock}")
                        return
                    break
            
            self.items.append({
                "product_id": product_id,
                "product_name": product_name,
                "quantity": qty,
                "unit_price": price
            })
            self.update_items_list()
            self.qty_entry.delete(0, "end")
            self.price_entry.delete(0, "end")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")

    def remove_item(self):
        sel = self.items_tree.selection()
        if not sel:
            messagebox.showwarning("Warning", "Select an item to remove")
            return
        del self.items[self.items_tree.index(sel[0])]
        self.update_items_list()

    def clear_items(self):
        if self.items and messagebox.askyesno("Confirm", "Clear all items?"):
            self.items = []
            self.update_items_list()

    def update_items_list(self):
        for i in self.items_tree.get_children():
            self.items_tree.delete(i)
        total = 0
        for item in self.items:
            line = item["quantity"] * item["unit_price"]
            total += line
            self.items_tree.insert("", "end", values=(
                item["product_name"],
                item["quantity"],
                format_currency(item["unit_price"]),
                format_currency(line),
            ))
        self.total_label.configure(text=format_currency(total))

    def save_sale(self):
        if not self.items:
            messagebox.showerror("Error", "Please add at least one item")
            return
        
        customer_str = self.customer_var.get()
        customer_id = None
        if customer_str != "Walk-in Customer":
            try:
                customer_id = int(customer_str.split("(ID: ")[1].rstrip(")"))
            except Exception:
                pass
        
        try:
            user_id = session.get_current_user()["user_id"]
            sale_id = Sale.create(customer_id, user_id, self.items)
            if sale_id:
                messagebox.showinfo("Success", f"Sale created! ID: {sale_id}")
                self.destroy()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to create sale")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create sale: {e}")


class ViewSaleDialog(ctk.CTkToplevel):
    def __init__(self, parent, sale_id):
        super().__init__(parent)
        self.parent = parent
        self.sale_id = sale_id
        
        self.title(f"Sale #{sale_id}")
        self.geometry("600x500")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        
        self._build()
        self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (600 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (500 // 2)
        if x < 0:
            x = 50
        if y < 0:
            y = 50
        self.geometry(f"+{x}+{y}")

    def _build(self):
        shell = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        shell.pack(fill="both", expand=True, padx=16, pady=16)
        
        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")
        
        icon_box = ctk.CTkFrame(top_row, width=36, height=36, corner_radius=10, fg_color=COLORS["primary_light"])
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="💳", font=("Inter", 16)).place(relx=0.5, rely=0.5, anchor="center")
        
        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(titles, text=f"Sale #{self.sale_id}", font=("Inter", 18, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")
        self.info_label = ctk.CTkLabel(titles, text="Loading...", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"])
        self.info_label.pack(anchor="w", pady=(2, 0))
        
        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=24, pady=(12, 0))

        # Items table
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "View.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            font=("Inter", 11),
            rowheight=34,
        )
        style.configure(
            "View.Treeview.Heading",
            background=COLORS["bg_card"],
            foreground=COLORS["text_muted"],
            font=("Inter", 10, "bold"),
            borderwidth=0,
            relief="flat",
        )

        wrap = ctk.CTkFrame(shell, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=16, pady=12)
        
        self.tree = ttk.Treeview(
            wrap,
            columns=("Product", "Qty", "Price", "Total"),
            show="headings",
            style="View.Treeview",
            height=10,
        )
        for c, w in [("Product", 200), ("Qty", 60), ("Price", 90), ("Total", 90)]:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=24, pady=14)
        
        self.total_label = ctk.CTkLabel(footer, text="Total: $0.00", font=("Inter", 14, "bold"), text_color=COLORS["primary"])
        self.total_label.pack(side="left")
        
        ctk.CTkButton(
            footer, text="Close", command=self.destroy,
            width=100, height=36, corner_radius=8,
            font=("Inter", 12, "bold"), fg_color=COLORS["bg_input"],
            hover_color=COLORS["border"], text_color=COLORS["text_secondary"]
        ).pack(side="right")

    def _load(self):
        try:
            data = Sale.get_by_id(self.sale_id)
            if not data:
                self.info_label.configure(text="No data found")
                return
            
            header, details = data["header"], data["details"]
            customer = header[5] if len(header) > 5 and header[5] else "Walk-in Customer"
            created = header[6] if len(header) > 6 and header[6] else "Unknown"
            date = header[1].strftime("%Y-%m-%d %H:%M") if len(header) > 1 and hasattr(header[1], "strftime") else str(header[1] if len(header) > 1 else "—")
            self.info_label.configure(text=f"Customer: {customer}  ·  Date: {date}  ·  By: {created}")
            
            total = 0
            for d in details:
                name = d[6] if len(d) > 6 else "Unknown"
                qty = d[3] if len(d) > 3 else 0
                unit = d[4] if len(d) > 4 else 0
                line = d[5] if len(d) > 5 else 0
                total += line or 0
                self.tree.insert("", "end", values=(name, qty, format_currency(unit), format_currency(line)))
            self.total_label.configure(text=f"Total: {format_currency(total)}")
        except Exception as e:
            print(f"View sale error: {e}")
            self.info_label.configure(text=f"Error loading data: {str(e)}")