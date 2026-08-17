# views/reports_frame.py - Complete working version
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from datetime import datetime, timedelta
from models.purchase import Purchase
from models.sale import Sale
from models.product import Product
from utils.session import session
from utils.helpers import format_currency
from ui.theme import COLORS, FONTS


class ReportsFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        user = session.get_current_user()
        self.role = user["role_name"] if user else "Sales Staff"
        self.is_limited = self.role in ["Inventory Manager", "Sales Staff"]

        self._build_ui()
        self.load_default_reports()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left")
        
        ctk.CTkLabel(
            left_header, text="📊 Reports",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Analytics and exportable summaries",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        # ── Filters ─────────────────────────────────────────────
        filt = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        filt.pack(fill="x", padx=32, pady=(0, 16))
        
        inner = ctk.CTkFrame(filt, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=14)

        ctk.CTkLabel(inner, text="📅 Date Range", font=("Inter", 12, "bold"), text_color=COLORS["text_primary"]).pack(side="left", padx=(0, 16))

        ctk.CTkLabel(inner, text="From", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(side="left", padx=(0, 6))
        self.start_date = ctk.CTkEntry(
            inner, placeholder_text="YYYY-MM-DD", width=140, height=36, corner_radius=8,
            border_width=1, border_color=COLORS["border"], fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal")
        )
        self.start_date.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(inner, text="To", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(side="left", padx=(0, 6))
        self.end_date = ctk.CTkEntry(
            inner, placeholder_text="YYYY-MM-DD", width=140, height=36, corner_radius=8,
            border_width=1, border_color=COLORS["border"], fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal")
        )
        self.end_date.pack(side="left", padx=(0, 12))

        btn_style = dict(
            height=34, corner_radius=8, font=("Inter", 12, "bold"),
            border_width=1, border_color=COLORS["border"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], 
            text_color=COLORS["text_secondary"],
        )
        
        # Date buttons - now they just set dates, don't auto-generate
        ctk.CTkButton(inner, text="Today", command=self.set_today, width=70, **btn_style).pack(side="left", padx=3)
        ctk.CTkButton(inner, text="Week", command=self.set_this_week, width=70, **btn_style).pack(side="left", padx=3)
        ctk.CTkButton(inner, text="Month", command=self.set_this_month, width=70, **btn_style).pack(side="left", padx=3)
        
        ctk.CTkButton(
            inner, text="📊 Generate", command=self.generate_reports, 
            width=110, height=34, corner_radius=8,
            font=("Inter", 12, "bold"), 
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color="#ffffff"
        ).pack(side="left", padx=(12, 0))
        
        ctk.CTkButton(
            inner, text="📤 Export", command=self.export_report, 
            width=90, **btn_style
        ).pack(side="right")

        # ── Tab View ────────────────────────────────────────────
        self.tab_view = ctk.CTkTabview(
            self, 
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
            segmented_button_fg_color=COLORS["bg_input"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_input"],
            segmented_button_unselected_hover_color=COLORS["bg_card"],
            text_color=COLORS["text_primary"],
        )
        self.tab_view.pack(fill="both", expand=True, padx=32, pady=(0, 12))

        if self.role == "Admin":
            self.tab_view.add("📈 Sales")
            self.tab_view.add("📊 Purchases")
            self.tab_view.add("📦 Inventory")
            self.tab_view.add("⚠️ Low Stock")
            self._create_sales_tab(self.tab_view.tab("📈 Sales"))
            self._create_purchase_tab(self.tab_view.tab("📊 Purchases"))
            self._create_inventory_tab(self.tab_view.tab("📦 Inventory"))
            self._create_low_stock_tab(self.tab_view.tab("⚠️ Low Stock"))
        elif self.role == "Inventory Manager":
            self.tab_view.add("📊 Purchases")
            self.tab_view.add("📦 Inventory")
            self.tab_view.add("⚠️ Low Stock")
            self._create_purchase_tab(self.tab_view.tab("📊 Purchases"))
            self._create_inventory_tab(self.tab_view.tab("📦 Inventory"))
            self._create_low_stock_tab(self.tab_view.tab("⚠️ Low Stock"))
        else:
            self.tab_view.add("📈 Sales")
            self._create_sales_tab(self.tab_view.tab("📈 Sales"))

        if self.is_limited:
            badge = ctk.CTkFrame(
                header,
                fg_color=COLORS["readonly_bg"],
                corner_radius=8,
                border_width=1,
                border_color=COLORS["readonly_border"],
                height=30,
            )
            badge.pack(side="right", padx=(0, 20))
            badge.pack_propagate(False)
            
            if self.role == "Inventory Manager":
                badge_text = "📊 Limited: Inventory & Purchase Reports"
            else:  # Sales Staff
                badge_text = "📊 Limited: Sales Reports Only"
            
            ctk.CTkLabel(
                badge,
                text=badge_text,
                font=("Inter", 12, "bold"),
                text_color=COLORS["readonly_text"],
                padx=12,
                pady=4,
            ).pack()

    def _style_tree(self, name):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            f"{name}.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            font=("Inter", 12),
            rowheight=38,
        )
        style.configure(
            f"{name}.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(10, 12),
        )
        style.map(
            f"{name}.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        style.layout(f"{name}.Treeview", [(f"{name}.Treeview.treearea", {"sticky": "nswe"})])
        return f"{name}.Treeview"

    def _create_sales_tab(self, parent):
        stats = ctk.CTkFrame(parent, fg_color="transparent")
        stats.pack(fill="x", padx=12, pady=(12, 8))
        
        self.sales_total_label = ctk.CTkLabel(
            stats, text="💰 Total Sales: $0.00", 
            font=("Inter", 16, "bold"), text_color=COLORS["primary"]
        )
        self.sales_total_label.pack(side="left", padx=(0, 20))
        
        self.sales_count_label = ctk.CTkLabel(
            stats, text="📋 Transactions: 0", 
            font=("Inter", 13, "normal"), text_color=COLORS["text_secondary"]
        )
        self.sales_count_label.pack(side="left", padx=(0, 20))
        
        self.sales_avg_label = ctk.CTkLabel(
            stats, text="📊 Average: $0.00", 
            font=("Inter", 13, "normal"), text_color=COLORS["text_secondary"]
        )
        self.sales_avg_label.pack(side="left")

        st = self._style_tree("RSale")
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        self.sales_tree = ttk.Treeview(
            wrap, 
            columns=("ID", "Date", "Customer", "By", "Total"), 
            show="headings", 
            style=st, 
            height=12
        )
        for c, (t, w) in {"ID": ("#", 50), "Date": ("Date", 140), "Customer": ("Customer", 170), "By": ("By", 120), "Total": ("Total", 120)}.items():
            self.sales_tree.heading(c, text=t)
            self.sales_tree.column(c, width=w, anchor="w" if c != "Total" else "e")
        self.sales_tree.pack(fill="both", expand=True)

    def _create_purchase_tab(self, parent):
        stats = ctk.CTkFrame(parent, fg_color="transparent")
        stats.pack(fill="x", padx=12, pady=(12, 8))
        
        self.purchase_total_label = ctk.CTkLabel(
            stats, text="💰 Total Purchases: $0.00", 
            font=("Inter", 16, "bold"), text_color=COLORS["primary"]
        )
        self.purchase_total_label.pack(side="left", padx=(0, 20))
        
        self.purchase_count_label = ctk.CTkLabel(
            stats, text="📋 Transactions: 0", 
            font=("Inter", 13, "normal"), text_color=COLORS["text_secondary"]
        )
        self.purchase_count_label.pack(side="left", padx=(0, 20))
        
        self.purchase_avg_label = ctk.CTkLabel(
            stats, text="📊 Average: $0.00", 
            font=("Inter", 13, "normal"), text_color=COLORS["text_secondary"]
        )
        self.purchase_avg_label.pack(side="left")

        st = self._style_tree("RPur")
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        self.purchase_tree = ttk.Treeview(
            wrap, 
            columns=("ID", "Date", "Supplier", "By", "Total"), 
            show="headings", 
            style=st, 
            height=12
        )
        for c, (t, w) in {"ID": ("#", 50), "Date": ("Date", 140), "Supplier": ("Supplier", 170), "By": ("By", 120), "Total": ("Total", 120)}.items():
            self.purchase_tree.heading(c, text=t)
            self.purchase_tree.column(c, width=w, anchor="w" if c != "Total" else "e")
        self.purchase_tree.pack(fill="both", expand=True)

    def _create_inventory_tab(self, parent):
        stats = ctk.CTkFrame(parent, fg_color="transparent")
        stats.pack(fill="x", padx=12, pady=(12, 8))
        
        self.inventory_value_label = ctk.CTkLabel(
            stats, text="💰 Total Inventory Value: $0.00", 
            font=("Inter", 16, "bold"), text_color=COLORS["primary"]
        )
        self.inventory_value_label.pack(side="left", padx=(0, 20))
        
        self.inventory_count_label = ctk.CTkLabel(
            stats, text="📦 Total Items: 0", 
            font=("Inter", 13, "normal"), text_color=COLORS["text_secondary"]
        )
        self.inventory_count_label.pack(side="left")

        st = self._style_tree("RInv")
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        self.inventory_tree = ttk.Treeview(
            wrap, 
            columns=("ID", "Product", "Category", "Stock", "Price", "Value"), 
            show="headings", 
            style=st, 
            height=12
        )
        for c, (t, w) in {"ID": ("#", 50), "Product": ("Product", 180), "Category": ("Category", 130),
                          "Stock": ("Stock", 80), "Price": ("Price", 100), "Value": ("Value", 120)}.items():
            self.inventory_tree.heading(c, text=t)
            self.inventory_tree.column(c, width=w, anchor="w" if c not in ["Price", "Value"] else "e")
        self.inventory_tree.pack(fill="both", expand=True)

    def _create_low_stock_tab(self, parent):
        stats = ctk.CTkFrame(parent, fg_color="transparent")
        stats.pack(fill="x", padx=12, pady=(12, 8))
        
        self.low_stock_count_label = ctk.CTkLabel(
            stats, text="⚠️ Items Low on Stock: 0", 
            font=("Inter", 16, "bold"), text_color=COLORS["danger"]
        )
        self.low_stock_count_label.pack(side="left")

        st = self._style_tree("RLow")
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        self.low_stock_tree = ttk.Treeview(
            wrap, 
            columns=("ID", "Product", "Category", "Stock", "Reorder", "Status"), 
            show="headings", 
            style=st, 
            height=12
        )
        for c, (t, w) in {"ID": ("#", 50), "Product": ("Product", 180), "Category": ("Category", 130),
                          "Stock": ("Stock", 80), "Reorder": ("Reorder", 80), "Status": ("Status", 100)}.items():
            self.low_stock_tree.heading(c, text=t)
            self.low_stock_tree.column(c, width=w, anchor="w")
        self.low_stock_tree.pack(fill="both", expand=True)

    def set_today(self):
        """Set date range to today (does NOT auto-generate)"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.start_date.delete(0, "end")
        self.end_date.delete(0, "end")
        self.start_date.insert(0, today)
        self.end_date.insert(0, today)

    def set_this_week(self):
        """Set date range to this week (does NOT auto-generate)"""
        today = datetime.now()
        start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
        end = today.strftime("%Y-%m-%d")
        self.start_date.delete(0, "end")
        self.end_date.delete(0, "end")
        self.start_date.insert(0, start)
        self.end_date.insert(0, end)

    def set_this_month(self):
        """Set date range to this month (does NOT auto-generate)"""
        today = datetime.now()
        start = today.replace(day=1).strftime("%Y-%m-%d")
        end = today.strftime("%Y-%m-%d")
        self.start_date.delete(0, "end")
        self.end_date.delete(0, "end")
        self.start_date.insert(0, start)
        self.end_date.insert(0, end)

    def load_default_reports(self):
        """Load default reports - only called once on initial load"""
        self.set_today()
        self.generate_reports()

    def generate_reports(self):
        """Generate all reports based on date range - user clicks this"""
        start = self.start_date.get().strip()
        end = self.end_date.get().strip()
        
        if not start or not end:
            messagebox.showwarning("Dates", "Please enter start and end dates")
            return
        
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d")
            end_date = datetime.strptime(end, "%Y-%m-%d")
            end_date = end_date.replace(hour=23, minute=59, second=59)
        except ValueError:
            messagebox.showerror("Invalid", "Use YYYY-MM-DD format")
            return

        print(f"📊 Generating reports from {start} to {end}")

        if hasattr(self, 'sales_tree') and self.sales_tree is not None:
            self.generate_sales_report(start_date, end_date)
        
        if hasattr(self, 'purchase_tree') and self.purchase_tree is not None:
            self.generate_purchase_report(start_date, end_date)
        
        if hasattr(self, 'inventory_tree') and self.inventory_tree is not None:
            self.generate_inventory_report()
        
        if hasattr(self, 'low_stock_tree') and self.low_stock_tree is not None:
            self.generate_low_stock_report()
        
        messagebox.showinfo("Success", "Reports generated successfully!")

    def generate_sales_report(self, start_date, end_date):
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        
        try:
            print(f"📊 Fetching sales from {start_date} to {end_date}")
            sales = Sale.get_sales_by_date(start_date, end_date)
            print(f"📊 Found {len(sales) if sales else 0} sales")
            
            if not sales:
                self.sales_total_label.configure(text="💰 Total Sales: $0.00")
                self.sales_count_label.configure(text="📋 Transactions: 0")
                self.sales_avg_label.configure(text="📊 Average: $0.00")
                return
            
            total = 0
            for sale in sales:
                total += sale[4] or 0
                date = sale[1].strftime("%Y-%m-%d %H:%M") if hasattr(sale[1], "strftime") else str(sale[1] or "")
                customer = sale[2] or "Walk-in"
                created_by = sale[3] or "—"
                
                self.sales_tree.insert("", "end", values=(
                    sale[0],
                    date,
                    customer,
                    created_by,
                    format_currency(sale[4] or 0)
                ))
            
            avg = total / len(sales) if sales else 0
            
            self.sales_total_label.configure(text=f"💰 Total Sales: {format_currency(total)}")
            self.sales_count_label.configure(text=f"📋 Transactions: {len(sales)}")
            self.sales_avg_label.configure(text=f"📊 Average: {format_currency(avg)}")
            
            print(f"✅ Sales report generated: {len(sales)} records, total: {total}")
            
        except Exception as e:
            print(f"❌ Sales report error: {e}")

    def generate_purchase_report(self, start_date, end_date):
        for item in self.purchase_tree.get_children():
            self.purchase_tree.delete(item)
        
        try:
            print(f"📊 Fetching purchases from {start_date} to {end_date}")
            purchases = Purchase.get_purchases_by_date(start_date, end_date)
            print(f"📊 Found {len(purchases) if purchases else 0} purchases")
            
            if not purchases:
                self.purchase_total_label.configure(text="💰 Total Purchases: $0.00")
                self.purchase_count_label.configure(text="📋 Transactions: 0")
                self.purchase_avg_label.configure(text="📊 Average: $0.00")
                return
            
            total = 0
            for purchase in purchases:
                total += purchase[4] or 0
                date = purchase[1].strftime("%Y-%m-%d %H:%M") if hasattr(purchase[1], "strftime") else str(purchase[1] or "")
                supplier = purchase[2] or "—"
                created_by = purchase[3] or "—"
                
                self.purchase_tree.insert("", "end", values=(
                    purchase[0],
                    date,
                    supplier,
                    created_by,
                    format_currency(purchase[4] or 0)
                ))
            
            avg = total / len(purchases) if purchases else 0
            
            self.purchase_total_label.configure(text=f"💰 Total Purchases: {format_currency(total)}")
            self.purchase_count_label.configure(text=f"📋 Transactions: {len(purchases)}")
            self.purchase_avg_label.configure(text=f"📊 Average: {format_currency(avg)}")
            
            print(f"✅ Purchase report generated: {len(purchases)} records, total: {total}")
            
        except Exception as e:
            print(f"❌ Purchase report error: {e}")

    def generate_inventory_report(self):
        for item in self.inventory_tree.get_children():
            self.inventory_tree.delete(item)
        
        try:
            products = Product.get_all()
            print(f"📊 Found {len(products) if products else 0} products for inventory")
            
            if not products:
                self.inventory_value_label.configure(text="💰 Total Inventory Value: $0.00")
                self.inventory_count_label.configure(text="📦 Total Items: 0")
                return
            
            total_value = 0
            for product in products:
                stock = product[7] if len(product) > 7 else 0
                price = product[5] if len(product) > 5 else 0
                value = stock * price
                total_value += value
                
                self.inventory_tree.insert("", "end", values=(
                    product[0],
                    product[1],
                    product[3] or "—",
                    stock,
                    format_currency(price),
                    format_currency(value)
                ))
            
            self.inventory_value_label.configure(text=f"💰 Total Inventory Value: {format_currency(total_value)}")
            self.inventory_count_label.configure(text=f"📦 Total Items: {len(products)}")
            
            print(f"✅ Inventory report generated: {len(products)} items, total value: {total_value}")
            
        except Exception as e:
            print(f"❌ Inventory report error: {e}")

    def generate_low_stock_report(self):
        for item in self.low_stock_tree.get_children():
            self.low_stock_tree.delete(item)
        
        try:
            items = Product.get_low_stock()
            print(f"📊 Found {len(items) if items else 0} low stock items")
            
            if not items:
                self.low_stock_count_label.configure(text="⚠️ Items Low on Stock: 0")
                return
            
            for item in items:
                stock = item[2]
                reorder = item[3]
                status = "⚠️ Low Stock" if stock > 0 else "❌ Out of Stock"
                
                self.low_stock_tree.insert("", "end", values=(
                    item[0],
                    item[1],
                    "—",
                    stock,
                    reorder,
                    status
                ))
            
            self.low_stock_count_label.configure(text=f"⚠️ Items Low on Stock: {len(items)}")
            
            print(f"✅ Low stock report generated: {len(items)} items")
            
        except Exception as e:
            print(f"❌ Low stock report error: {e}")

    def export_report(self):
        try:
            active_tab = self.tab_view.get()
            
            if "Sales" in active_tab:
                tree = self.sales_tree
                filename = f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                title = "SALES REPORT"
            elif "Purchases" in active_tab:
                tree = self.purchase_tree
                filename = f"purchase_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                title = "PURCHASE REPORT"
            elif "Inventory" in active_tab:
                tree = self.inventory_tree
                filename = f"inventory_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                title = "INVENTORY REPORT"
            elif "Low Stock" in active_tab:
                tree = self.low_stock_tree
                filename = f"low_stock_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                title = "LOW STOCK REPORT"
            else:
                messagebox.showerror("Error", "No active report to export")
                return
            
            items = tree.get_children()
            if not items:
                messagebox.showwarning("No Data", "No data to export")
                return
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Report",
                initialfile=filename
            )
            
            if not file_path:
                return
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write(f"  {title}\n")
                f.write(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 80 + "\n\n")
                
                headers = [tree.heading(col)['text'] for col in tree['columns']]
                f.write(" | ".join(headers) + "\n")
                f.write("-" * 80 + "\n")
                
                for item in items:
                    values = tree.item(item)['values']
                    f.write(" | ".join(str(v) for v in values) + "\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("  End of Report\n")
                f.write("=" * 80 + "\n")
            
            messagebox.showinfo("Success", f"Report exported to:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")