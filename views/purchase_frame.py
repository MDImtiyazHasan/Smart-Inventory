# views/purchase_frame.py - Complete working version
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.purchase import Purchase
from models.supplier import Supplier
from models.product import Product
from utils.session import session
from utils.helpers import format_currency
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime


class PurchaseFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        user = session.get_current_user()
        # Only Admin and Inventory Manager can access purchases
        self.can_access = user and user["role_name"] in ["Admin", "Inventory Manager"]
        self.can_edit = self.can_access  # Same permission for create/edit
        self.role = user["role_name"] if user else "Sales Staff"

        if not self.can_access:
            self._show_access_denied()
            return

        self._build_ui()
        self.load_data()

    def _show_access_denied(self):
        """Show access denied message for Sales Staff"""
        # Clear any existing widgets
        for widget in self.winfo_children():
            widget.destroy()
        
        # Show access denied message
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True)
        
        # Icon
        ctk.CTkLabel(
            main_frame,
            text="🚫",
            font=("Inter", 64, "bold"),
            text_color=COLORS["danger"]
        ).pack(pady=(60, 20))
        
        ctk.CTkLabel(
            main_frame,
            text="Access Denied",
            font=("Inter", 28, "bold"),
            text_color=COLORS["danger"]
        ).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            main_frame,
            text="You don't have permission to view purchases.\n"
                 "This section is only available for Administrators and Inventory Managers.",
            font=("Inter", 14, "normal"),
            text_color=COLORS["text_muted"],
            justify="center"
        ).pack(pady=(0, 30))
        
        ctk.CTkButton(
            main_frame,
            text="Go to Dashboard",
            command=self._go_to_dashboard,
            width=200,
            height=40,
            corner_radius=8,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#ffffff"
        ).pack()
    
    def _go_to_dashboard(self):
        """Navigate to dashboard"""
        self.master.master.show_dashboard()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left")
        
        ctk.CTkLabel(
            left_header, text="Purchases",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Record stock purchases from suppliers",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        if self.can_edit:
            ctk.CTkButton(
                actions, text="+  New Purchase", 
                command=self.show_add_dialog,
                width=160, height=40, corner_radius=10,
                font=("Inter", 13, "bold"),
                fg_color=COLORS["primary"], 
                hover_color=COLORS["primary_hover"],
                text_color="#ffffff",
            ).pack(side="left")

        # ── Stats Bar ───────────────────────────────────────────
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(0, 16))
        
        stat_configs = [
            {"icon": "🛒", "label": "Total Purchases", "key": "total", "color": COLORS["primary"]},
            {"icon": "💰", "label": "Total Spent", "key": "total_spent", "color": COLORS["success"]},
            {"icon": "📊", "label": "Avg Purchase", "key": "avg", "color": COLORS["info"]},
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
            left_toolbar, text="All Purchases",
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
            "Purchase.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            relief="flat",
            font=("Inter", 13),
            rowheight=48,
        )
        style.configure(
            "Purchase.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(12, 14),
        )
        style.map(
            "Purchase.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        style.layout("Purchase.Treeview", [("Purchase.Treeview.treearea", {"sticky": "nswe"})])
        style.configure(
            "Purchase.Vertical.TScrollbar",
            background=COLORS["border"],
            troughcolor=COLORS["bg_card"],
            bordercolor=COLORS["bg_card"],
            arrowcolor=COLORS["text_muted"],
            relief="flat",
            width=10,
        )

        tree_wrap = ctk.CTkFrame(card, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        cols = ("#", "Date", "Supplier", "Created By", "Total")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Purchase.Treeview", height=16, selectmode="browse",
        )

        col_config = {
            "#": {"width": 50, "anchor": "center", "stretch": False},
            "Date": {"width": 160, "anchor": "w", "stretch": False},
            "Supplier": {"width": 200, "anchor": "w", "stretch": True},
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
            style="Purchase.Vertical.TScrollbar"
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
            rows = Purchase.get_all() or []
            total_amount = 0

            for i, r in enumerate(rows):
                date = r[1].strftime("%Y-%m-%d %H:%M") if hasattr(r[1], "strftime") else str(r[1] or "—")
                amount = r[4] or 0
                total_amount += amount
                tag = "even" if i % 2 == 0 else "odd"
                self.tree.insert("", "end", values=(
                    i + 1,
                    date,
                    r[2] or "—",
                    r[3] or "—",
                    format_currency(amount),
                ), tags=(tag,))

            self.stat_cards["total"].configure(text=str(len(rows)))
            self.stat_cards["total_spent"].configure(text=format_currency(total_amount))
            avg = total_amount / len(rows) if rows else 0
            self.stat_cards["avg"].configure(text=format_currency(avg))
            self.count_label.configure(text=f"·  {len(rows)} record{'s' if len(rows) != 1 else ''}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load purchases:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        row_index = self.tree.item(sel[0])["values"][0] - 1
        rows = Purchase.get_all() or []
        if row_index < len(rows):
            return rows[row_index][0]
        return None

    def show_add_dialog(self):
        if self.can_edit:
            AddPurchaseDialog(self, callback=self.load_data)
        else:
            messagebox.showerror("Access Denied", "You don't have permission to create purchases")

    def view_details(self):
        purchase_id = self._selected_id()
        if not purchase_id:
            messagebox.showwarning("Select", "Please select a purchase first")
            return
        ViewPurchaseDialog(self, purchase_id)

    def export_csv(self):
        try:
            rows = Purchase.get_all() or []
            if not rows:
                messagebox.showwarning("No Data", "No purchases to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Purchases",
                initialfile=f"purchases_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Date", "Supplier", "Created By", "Total Amount"])
                for r in rows:
                    date = r[1].strftime("%Y-%m-%d %H:%M") if hasattr(r[1], "strftime") else str(r[1] or "")
                    writer.writerow([r[0], date, r[2] or "", r[3] or "", format_currency(r[4] or 0)])
            
            messagebox.showinfo("Success", f"Purchases exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class AddPurchaseDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.items = []
        self.title("New Purchase")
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
        
        # ── Header ──────────────────────────────────────────────
        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")
        
        icon_box = ctk.CTkFrame(top_row, width=44, height=44, corner_radius=12, fg_color=COLORS["primary_light"])
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="🛒", font=("Inter", 18)).place(relx=0.5, rely=0.5, anchor="center")
        
        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(titles, text="New Purchase", font=("Inter", 18, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(titles, text="Add products received from a supplier", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))
        
        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=24, pady=(12, 0))

        # ── Form ──────────────────────────────────────────────
        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=14)

        # Supplier
        self._lbl(form, "SUPPLIER")
        suppliers = [f"{s[1]} (ID: {s[0]})" for s in (Supplier.get_all() or [])]
        self.supplier_var = ctk.StringVar(value=suppliers[0] if suppliers else "")
        self.supplier_combo = ctk.CTkOptionMenu(
            form, variable=self.supplier_var, values=suppliers or ["No suppliers"],
            height=40, corner_radius=8,
            fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["primary_light"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal"), anchor="w",
        )
        self.supplier_combo.pack(fill="x", pady=(0, 14))

        # Add Product Row
        self._lbl(form, "ADD PRODUCT")
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        
        products = [f"{p[1]} (ID: {p[0]})" for p in (Product.get_all() or [])]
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
            row, placeholder_text="Cost", width=100, height=38, corner_radius=8,
            border_width=1, border_color=COLORS["border"], fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal")
        )
        self.price_entry.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            row, text="Add", command=self.add_item, width=80, height=38, corner_radius=8,
            font=("Inter", 13, "bold"), fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"], text_color="#ffffff"
        ).pack(side="left")

        # ── Items List ──────────────────────────────────────────
        self._lbl(form, "ITEMS")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "PItems.Treeview",
            background=COLORS["bg_input"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_input"],
            borderwidth=0,
            font=("Inter", 11),
            rowheight=34,
        )
        style.configure(
            "PItems.Treeview.Heading",
            background=COLORS["bg_input"],
            foreground=COLORS["text_muted"],
            font=("Inter", 10, "bold"),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "PItems.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )

        tree_wrap = ctk.CTkFrame(form, fg_color=COLORS["bg_input"], corner_radius=8)
        tree_wrap.pack(fill="both", expand=True, pady=(0, 10))
        
        self.items_tree = ttk.Treeview(
            tree_wrap,
            columns=("Product", "Qty", "Price", "Total"),
            show="headings",
            style="PItems.Treeview",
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
            footer, text="✅ Complete Purchase", command=self.save_purchase,
            width=220, height=44, corner_radius=8,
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
            product_id = int(product_str.split("(ID: ")[1].rstrip(")"))
            qty = int(qty_str)
            price = float(price_str)
            
            if qty <= 0 or price <= 0:
                messagebox.showerror("Error", "Quantity and price must be positive")
                return
            
            product_name = product_str.split(" (ID:")[0]
            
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

    def save_purchase(self):
        if not self.items:
            messagebox.showerror("Error", "Please add at least one item")
            return
        
        supplier_str = self.supplier_var.get()
        if not supplier_str or supplier_str == "No suppliers":
            messagebox.showerror("Error", "Please select a supplier")
            return
        
        try:
            supplier_id = int(supplier_str.split("(ID: ")[1].rstrip(")"))
            user_id = session.get_current_user()["user_id"]
            purchase_id = Purchase.create(supplier_id, user_id, self.items)
            
            if purchase_id:
                messagebox.showinfo("Success", f"Purchase created! ID: {purchase_id}")
                self.destroy()
                if self.callback:
                    self.callback()
            else:
                messagebox.showerror("Error", "Failed to create purchase")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create purchase: {e}")


class ViewPurchaseDialog(ctk.CTkToplevel):
    def __init__(self, parent, purchase_id):
        super().__init__(parent)
        self.parent = parent
        self.purchase_id = purchase_id
        
        self.title(f"Purchase #{purchase_id}")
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
        
        # ── Header ──────────────────────────────────────────────
        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")
        
        icon_box = ctk.CTkFrame(top_row, width=36, height=36, corner_radius=10, fg_color=COLORS["primary_light"])
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="🛒", font=("Inter", 16)).place(relx=0.5, rely=0.5, anchor="center")
        
        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(titles, text=f"Purchase #{self.purchase_id}", font=("Inter", 18, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")
        self.info_label = ctk.CTkLabel(titles, text="Loading...", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"])
        self.info_label.pack(anchor="w", pady=(2, 0))
        
        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=24, pady=(12, 0))

        # ── Items Table ─────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "VPur.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            font=("Inter", 11),
            rowheight=34,
        )
        style.configure(
            "VPur.Treeview.Heading",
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
            style="VPur.Treeview",
            height=10,
        )
        for c, w in [("Product", 200), ("Qty", 60), ("Price", 90), ("Total", 90)]:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

        # ── Footer ─────────────────────────────────────────────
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
            data = Purchase.get_by_id(self.purchase_id)
            if not data:
                self.info_label.configure(text="No data found")
                return
            
            header, details = data["header"], data["details"]
            supplier = header[5] if len(header) > 5 and header[5] else "—"
            created = header[6] if len(header) > 6 and header[6] else "Unknown"
            date = header[1].strftime("%Y-%m-%d %H:%M") if len(header) > 1 and hasattr(header[1], "strftime") else str(header[1] if len(header) > 1 else "—")
            self.info_label.configure(text=f"Supplier: {supplier}  ·  Date: {date}  ·  By: {created}")
            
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
            print(f"View purchase error: {e}")
            self.info_label.configure(text=f"Error loading data: {str(e)}")