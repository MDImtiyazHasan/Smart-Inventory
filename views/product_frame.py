# views/product_frame.py
import customtkinter as ctk
from tkinter import messagebox, ttk, PhotoImage
from pathlib import Path
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from utils.session import session
from utils.helpers import format_currency
from ui.theme import COLORS, FONTS

_ICONS_DIR = Path(__file__).resolve().parent.parent / "ui" / "icons"


class ProductFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)
        
        user = session.get_current_user()
        self.can_manage = user and user["role_name"] in ["Admin", "Inventory Manager"]
        self.role = user["role_name"] if user else "Sales Staff"
        self.is_readonly = not self.can_manage

        self.icon_red = None
        self.icon_yellow = None
        self.icon_blank = PhotoImage(width=1, height=1)
        try:
            red_path = _ICONS_DIR / "warn_red.png"
            yel_path = _ICONS_DIR / "warn_yellow.png"
            if red_path.exists():
                img = PhotoImage(file=str(red_path))
                self.icon_red = img.subsample(2, 2) if img.width() > 20 else img
            if yel_path.exists():
                img = PhotoImage(file=str(yel_path))
                self.icon_yellow = img.subsample(2, 2) if img.width() > 20 else img
        except Exception as e:
            print(f"Icon load error: {e}")

        # sorting state
        self.sort_col = None
        self.sort_reverse = False
        self._sort_index = {
            "ID": 0, "Product": 1, "Category": 3, "Supplier": 4,
            "Price": 5, "Reorder": 6, "Stock": 7,
        }
        self._sortable_cols = set(self._sort_index.keys())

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
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        ctk.CTkLabel(
            header, text="Products",
            font=("Inter", 26, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        if self.is_readonly:
            self._add_readonly_badge(header)

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        search_box = ctk.CTkFrame(
            actions, fg_color="#ffffff", corner_radius=10,
            border_width=1, border_color="#e2e8f0", height=40,
        )
        search_box.pack(side="left", padx=(0, 10))
        search_box.pack_propagate(False)
        ctk.CTkLabel(
            search_box, text="🔍", font=("Inter", 13), width=28, text_color="#94a3b8",
        ).pack(side="left", padx=(10, 0))
        self.search_entry = ctk.CTkEntry(
            search_box, placeholder_text="Search products by name...",
            width=220, height=36, border_width=0, fg_color="transparent",
            text_color="#0f172a", placeholder_text_color="#94a3b8", font=FONTS["body"],
        )
        self.search_entry.pack(side="left", padx=(0, 12), pady=2)
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        self.show_low_stock = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            actions, text="Low stock only", variable=self.show_low_stock,
            command=self.load_data, font=FONTS["small"],
            text_color="#64748b", fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        ).pack(side="left", padx=(4, 12))

        if self.can_manage:
            ctk.CTkButton(
                actions, text="+  Add product", command=self.show_add_dialog,
                width=140, height=40, corner_radius=10,
                font=("Inter", 13, "bold"),
                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                text_color="#ffffff",
            ).pack(side="left")

        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(0, 14))
        self.stat_total = self._stat_card(stats, "Total", "0", COLORS["primary"])
        self.stat_ok = self._stat_card(stats, "In Stock", "0", COLORS["success"])
        self.stat_low = self._stat_card(stats, "Low Stock", "0", COLORS["warning"])
        self.stat_out = self._stat_card(stats, "Out of Stock", "0", COLORS["danger"])

        card = ctk.CTkFrame(
            self, fg_color="#ffffff", corner_radius=12,
            border_width=1, border_color="#e2e8f0",
        )
        card.pack(fill="both", expand=True, padx=32, pady=(0, 20))

        toolbar = ctk.CTkFrame(card, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            toolbar, text="All products",
            font=("Inter", 14, "bold"), text_color="#0f172a",
        ).pack(side="left")
        self.count_label = ctk.CTkLabel(
            toolbar, text="", font=FONTS["tiny"], text_color="#94a3b8",
        )
        self.count_label.pack(side="left", padx=(8, 0))

        soft = dict(
            height=34, corner_radius=8, font=("Inter", 12),
            border_width=1, border_color="#e2e8f0",
            fg_color="#ffffff", hover_color="#f8fafc", text_color="#475569",
        )
        ctk.CTkButton(toolbar, text="Refresh", command=self.load_data, width=88, **soft).pack(
            side="right", padx=(8, 0)
        )
        if self.can_manage:
            ctk.CTkButton(
                toolbar, text="Delete", command=self.delete_product, width=88,
                height=34, corner_radius=8, font=("Inter", 12),
                border_width=1, border_color="#fecaca",
                fg_color="#fff1f2", hover_color="#ffe4e6", text_color="#dc2626",
            ).pack(side="right", padx=(8, 0))
            ctk.CTkButton(toolbar, text="Edit", command=self.edit_product, width=88, **soft).pack(
                side="right"
            )

        ctk.CTkFrame(card, height=1, fg_color="#e2e8f0").pack(fill="x")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Prod.Treeview",
            background="#ffffff",
            foreground="#0f172a",
            fieldbackground="#ffffff",
            borderwidth=0,
            relief="flat",
            font=("Inter", 11),
            rowheight=44,
        )
        style.configure(
            "Prod.Treeview.Heading",
            background="#f8fafc",
            foreground="#6b7280",
            font=("Inter", 10, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(10, 12),
        )
        style.map(
            "Prod.Treeview.Heading",
            background=[("active", "#f1f5f9")],
        )
        style.map(
            "Prod.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#1e40af")],
        )
        style.layout("Prod.Treeview", [("Prod.Treeview.treearea", {"sticky": "nswe"})])
        style.configure(
            "Prod.Vertical.TScrollbar",
            background="#d1d5db", troughcolor="#ffffff",
            bordercolor="#e5e7eb", arrowcolor="#9ca3af",
            relief="flat", width=8,
        )

        tree_wrap = ctk.CTkFrame(
            card, fg_color="#ffffff", corner_radius=8,
            border_width=1, border_color="#e2e8f0",
        )
        tree_wrap.pack(fill="both", expand=True, padx=4, pady=4)

        cols = ("ID", "Product", "Category", "Supplier", "Price", "Stock", "Reorder", "Status")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="tree headings",
            style="Prod.Treeview", height=16, selectmode="browse",
        )

        self.tree.heading("#0", text="")
        self.tree.column("#0", width=36, minwidth=36, stretch=False, anchor="center")

        col_cfg = {
            "ID": ("#", 56, False, "center"),
            "Product": ("PRODUCT", 200, True, "w"),
            "Category": ("CATEGORY", 130, True, "w"),
            "Supplier": ("SUPPLIER", 150, True, "w"),
            "Price": ("PRICE", 90, False, "e"),
            "Stock": ("STOCK", 80, False, "center"),
            "Reorder": ("REORDER", 70, False, "center"),
            "Status": ("STATUS", 110, False, "w"),
        }
        for col, (text, width, stretch, anchor) in col_cfg.items():
            self.tree.column(col, width=width, minwidth=50, stretch=stretch, anchor=anchor)
        self._refresh_headings()
        for col in cols:
            if col in self._sortable_cols:
                self.tree.heading(col, command=lambda c=col: self._sort_by(c))

        sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview, style="Prod.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self.edit_product())
        self.tree.bind("<<TreeviewSelect>>", lambda e: None)

        self.empty_label = ctk.CTkLabel(
            card, text="No products found", font=FONTS["body"], text_color="#94a3b8",
        )

        self.tree.tag_configure("row", background="#ffffff")

    def _refresh_headings(self):
        """Set heading text, appending a sort arrow to sortable columns."""
        col_cfg_text = {
            "ID": "#", "Product": "PRODUCT", "Category": "CATEGORY",
            "Supplier": "SUPPLIER", "Price": "PRICE", "Stock": "STOCK",
            "Reorder": "REORDER", "Status": "STATUS",
        }
        for col, base_text in col_cfg_text.items():
            if col in self._sortable_cols:
                if self.sort_col == col:
                    arrow = " ▲" if not self.sort_reverse else " ▼"
                else:
                    arrow = " ⇅"
                self.tree.heading(col, text=base_text + arrow)
            else:
                self.tree.heading(col, text=base_text)

    def _sort_by(self, col):
        if self.sort_col == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_col = col
            self.sort_reverse = False
        self._refresh_headings()
        self.load_data()

    def _apply_sort(self, products):
        if not self.sort_col:
            return products
        idx = self._sort_index[self.sort_col]
        numeric_cols = {"ID", "Price", "Stock", "Reorder"}

        def key(p):
            val = p[idx] if len(p) > idx else None
            if self.sort_col in numeric_cols:
                try:
                    return float(val or 0)
                except (TypeError, ValueError):
                    return 0.0
            return str(val or "").lower()

        return sorted(products, key=key, reverse=self.sort_reverse)

    def _stat_card(self, parent, label, value, accent):
        box = ctk.CTkFrame(
            parent, fg_color="#ffffff", corner_radius=12,
            border_width=1, border_color="#e2e8f0", width=140, height=70,
        )
        box.pack(side="left", padx=(0, 10))
        box.pack_propagate(False)
        inner = ctk.CTkFrame(box, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=14, pady=10)
        ctk.CTkLabel(inner, text=label, font=FONTS["tiny"], text_color="#94a3b8").pack(anchor="w")
        val = ctk.CTkLabel(inner, text=value, font=("Inter", 20, "bold"), text_color=accent)
        val.pack(anchor="w")
        return val

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            term = self.search_entry.get().strip()
            products = list(Product.search(term) if term else (Product.get_all() or []) or [])

            if self.show_low_stock.get():
                filtered = []
                for p in products:
                    try:
                        stock_i = int((p[7] if len(p) > 7 else 0) or 0)
                        reorder_i = int((p[6] if len(p) > 6 else 0) or 0)
                    except (TypeError, ValueError):
                        stock_i, reorder_i = 0, 0
                    if stock_i <= reorder_i:
                        filtered.append(p)
                products = filtered

            products = self._apply_sort(products)

            total = ok = low = out = 0
            for p in products:
                try:
                    stock_i = int((p[7] if len(p) > 7 else 0) or 0)
                    reorder_i = int((p[6] if len(p) > 6 else 0) or 0)
                except (TypeError, ValueError):
                    stock_i, reorder_i = 0, 0

                total += 1
                if stock_i == 0:
                    icon = self.icon_red or self.icon_blank
                    status = "Out of stock"
                    out += 1
                elif stock_i <= reorder_i:
                    icon = self.icon_yellow or self.icon_blank
                    status = "Low stock"
                    low += 1
                else:
                    icon = self.icon_blank
                    status = "In stock"
                    ok += 1

                self.tree.insert(
                    "", "end",
                    text="",
                    image=icon,
                    values=(
                        p[0],
                        p[1] or "—",
                        p[3] if len(p) > 3 and p[3] else "—",
                        p[4] if len(p) > 4 and p[4] else "—",
                        format_currency(p[5]) if len(p) > 5 else "$0.00",
                        stock_i,
                        reorder_i,
                        status,
                    ),
                    tags=("row",),
                )

            self.stat_total.configure(text=str(total))
            self.stat_ok.configure(text=str(ok))
            self.stat_low.configure(text=str(low))
            self.stat_out.configure(text=str(out))
            self.count_label.configure(text=f"·  {total} record{'s' if total != 1 else ''}")

            if total == 0:
                self.empty_label.place(relx=0.5, rely=0.55, anchor="center")
            else:
                self.empty_label.place_forget()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load products:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0])["values"][0]

    def show_add_dialog(self):
        if self.can_manage:
            AddEditProductDialog(self, None, callback=self.load_data)

    def edit_product(self):
        if not self.can_manage:
            return
        pid = self._selected_id()
        if not pid:
            messagebox.showwarning("Select", "Please select a product first")
            return
        AddEditProductDialog(self, pid, callback=self.load_data)

    def delete_product(self):
        """Delete selected product with reference checking"""
        if not self.can_manage:
            messagebox.showerror("Access Denied", "You don't have permission to delete products")
            return
        
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a product first")
            return
        
        # Get product details
        values = self.tree.item(sel[0])["values"]
        product_id = values[0]
        product_name = values[1]
        
        # Check if product has references
        from database.db_connection import db
        
        # Check purchase_details
        check_query = "SELECT COUNT(*) FROM purchase_details WHERE product_id = %s"
        result = db.execute_query(check_query, (product_id,), fetch_one=True)
        purchase_count = result[0] if result else 0
        
        # Check sales_details
        check_query = "SELECT COUNT(*) FROM sales_details WHERE product_id = %s"
        result = db.execute_query(check_query, (product_id,), fetch_one=True)
        sales_count = result[0] if result else 0
        
        total_refs = purchase_count + sales_count
        
        if total_refs == 0:
            # No references - safe to delete
            if messagebox.askyesno("Confirm Delete", f"Delete product '{product_name}' permanently?"):
                try:
                    if Product.delete(product_id) is not None:
                        messagebox.showinfo("Success", f"Product '{product_name}' deleted successfully")
                        self.load_data()
                    else:
                        messagebox.showerror("Error", f"Failed to delete product '{product_name}'")
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        else:
            # Has references - ask for confirmation with details
            confirm = messagebox.askyesno(
                "Delete Product with References",
                f"Product '{product_name}' has:\n"
                f"  📊 {purchase_count} purchase record(s)\n"
                f"  📊 {sales_count} sale record(s)\n\n"
                "Deleting this product will also delete ALL associated records.\n"
                "This action CANNOT be undone!\n\n"
                "Do you want to proceed?"
            )
            
            if confirm:
                try:
                    if Product.delete_cascade(product_id) is not None:
                        messagebox.showinfo("Success", f"Product '{product_name}' and all associated records deleted successfully")
                        self.load_data()
                    else:
                        messagebox.showerror("Error", f"Failed to delete product '{product_name}'")
                except Exception as e:
                    messagebox.showerror("Error", str(e))


class AddEditProductDialog(ctk.CTkToplevel):
    def __init__(self, parent, product_id, callback=None):
        super().__init__(parent)
        self.product_id = product_id
        self.callback = callback

        user = session.get_current_user()
        if not user or user["role_name"] not in ["Admin", "Inventory Manager"]:
            messagebox.showerror("Access Denied", "No permission")
            self.destroy()
            return

        self.title("Edit Product" if product_id else "Add Product")
        self.geometry("540x620")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        if product_id:
            self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (540 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (620 // 2)
        if x < 0:
            x = 50
        if y < 0:
            y = 50
        self.geometry(f"+{x}+{y}")

    def _build(self):
        shell = ctk.CTkFrame(
            self, fg_color="#ffffff", corner_radius=16,
            border_width=1, border_color="#e2e8f0",
        )
        shell.pack(fill="both", expand=True, padx=16, pady=16)

        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(24, 8))
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")

        icon_box = ctk.CTkFrame(
            top_row, width=44, height=44, corner_radius=12,
            fg_color=COLORS["primary_light"],
        )
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="📦", font=("Inter", 18)).place(relx=0.5, rely=0.5, anchor="center")

        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(
            titles, text="Edit product" if self.product_id else "Add product",
            font=("Inter", 18, "bold"), text_color="#0f172a",
        ).pack(anchor="w")
        ctk.CTkLabel(
            titles, text="Enter details below and save to the catalog",
            font=("Inter", 12), text_color="#94a3b8",
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(shell, height=1, fg_color="#e2e8f0").pack(fill="x", padx=28, pady=(16, 0))

        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=18)

        self._label(form, "Product name")
        self.name_entry = self._entry(form, "e.g. Wireless Mouse")
        self._label(form, "Description")
        self.desc_entry = self._entry(form, "Optional short description")

        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x")
        col_l = ctk.CTkFrame(row, fg_color="transparent")
        col_l.pack(side="left", fill="x", expand=True, padx=(0, 8))
        col_r = ctk.CTkFrame(row, fg_color="transparent")
        col_r.pack(side="left", fill="x", expand=True, padx=(8, 0))

        self._label(col_l, "Category")
        cats = [c[1] for c in (Category.get_all() or [])] or ["None"]
        self.category_var = ctk.StringVar(value=cats[0])
        self._dropdown(col_l, self.category_var, cats)

        self._label(col_r, "Supplier")
        sups = [s[1] for s in (Supplier.get_all() or [])] or ["None"]
        self.supplier_var = ctk.StringVar(value=sups[0])
        self._dropdown(col_r, self.supplier_var, sups)

        row2 = ctk.CTkFrame(form, fg_color="transparent")
        row2.pack(fill="x")
        col_l2 = ctk.CTkFrame(row2, fg_color="transparent")
        col_l2.pack(side="left", fill="x", expand=True, padx=(0, 8))
        col_r2 = ctk.CTkFrame(row2, fg_color="transparent")
        col_r2.pack(side="left", fill="x", expand=True, padx=(8, 0))

        self._label(col_l2, "Unit price")
        self.price_entry = self._entry(col_l2, "0.00")
        self._label(col_r2, "Reorder level")
        self.reorder_entry = self._entry(col_r2, "10")

        ctk.CTkFrame(shell, height=1, fg_color="#e2e8f0").pack(fill="x", padx=28)
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=28, pady=18)

        ctk.CTkButton(
            footer, text="Cancel", command=self.destroy,
            width=110, height=42, corner_radius=10, font=("Inter", 13),
            border_width=1, border_color="#e2e8f0",
            fg_color="#ffffff", hover_color="#f1f5f9", text_color="#475569",
        ).pack(side="left")
        ctk.CTkButton(
            footer, text="Save changes" if self.product_id else "Create product",
            command=self._save, width=150, height=42, corner_radius=10,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color="#ffffff",
        ).pack(side="right")

    def _label(self, parent, text):
        ctk.CTkLabel(parent, text=text, font=("Inter", 12, "bold"), text_color="#64748b").pack(
            anchor="w", pady=(0, 6)
        )

    def _entry(self, parent, placeholder=""):
        e = ctk.CTkEntry(
            parent, height=42, corner_radius=10, border_width=1, border_color="#e2e8f0",
            fg_color="#f8fafc", text_color="#0f172a", placeholder_text_color="#94a3b8",
            font=("Inter", 13), placeholder_text=placeholder,
        )
        e.pack(fill="x", pady=(0, 14))
        return e

    def _dropdown(self, parent, variable, values):
        menu = ctk.CTkOptionMenu(
            parent, variable=variable, values=values, height=42, corner_radius=10,
            fg_color="#f8fafc", button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color="#ffffff", dropdown_hover_color=COLORS["primary_light"],
            dropdown_text_color="#0f172a", text_color="#0f172a",
            font=("Inter", 13), anchor="w",
        )
        menu.pack(fill="x", pady=(0, 14))
        return menu

    def _load(self):
        try:
            product = Product.get_by_id(self.product_id)
            if not product:
                return
            self.name_entry.insert(0, product[1] or "")
            self.desc_entry.insert(0, product[2] or "")
            self.price_entry.insert(0, str(product[5] if len(product) > 5 else ""))
            self.reorder_entry.insert(0, str(product[6] if len(product) > 6 else ""))
            for p in (Product.get_all() or []):
                if p[0] == self.product_id:
                    if len(p) > 3 and p[3]:
                        self.category_var.set(p[3])
                    if len(p) > 4 and p[4]:
                        self.supplier_var.set(p[4])
                    break
        except Exception as e:
            print(f"Load product error: {e}")

    def _save(self):
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()
        category = self.category_var.get()
        supplier = self.supplier_var.get()
        price_s = self.price_entry.get().strip()
        reorder_s = self.reorder_entry.get().strip()

        if not name:
            messagebox.showerror("Missing field", "Product name is required")
            return
        existing = Product.check_duplicate(name, self.product_id) if self.product_id else Product.check_duplicate(name)
        if existing:
            messagebox.showerror("Duplicate", f"A product named '{name}' already exists.")
            return
        try:
            price = float(price_s)
            reorder = int(reorder_s)
        except ValueError:
            messagebox.showerror("Invalid input", "Price must be a number and reorder an integer")
            return

        category_id = next((c[0] for c in (Category.get_all() or []) if c[1] == category), None)
        supplier_id = next((s[0] for s in (Supplier.get_all() or []) if s[1] == supplier), None)

        try:
            if self.product_id:
                if Product.update(self.product_id, name, description, category_id, supplier_id, price, reorder) is None:
                    messagebox.showerror("Error", "Could not update product")
                    return
                messagebox.showinfo("Saved", "Product updated successfully")
            else:
                if Product.create(name, description, category_id, supplier_id, price, reorder) is None:
                    messagebox.showerror("Error", "Could not create product")
                    return
                messagebox.showinfo("Created", "Product added successfully")
            self.destroy()
            if self.callback:
                self.callback()
        except Exception as e:
            messagebox.showerror("Error", f"Save failed:\n{e}")