# views/dashboard.py - Complete working version
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from models.product import Product
from models.sale import Sale
from models.purchase import Purchase
from models.category import Category
from models.supplier import Supplier
from models.customer import Customer
from utils.session import session
from database.db_connection import db

# ─── Import all view frames ──────────────────────────────────
from views.product_frame import ProductFrame
from views.category_frame import CategoryFrame
from views.supplier_frame import SupplierFrame
from views.customer_frame import CustomerFrame
from views.purchase_frame import PurchaseFrame
from views.sales_frame import SalesFrame
from views.reports_frame import ReportsFrame
from views.user_management import UserManagementFrame

# ─── Try to import Settings ──────────────────────────────────
try:
    from views.settings_frame import SettingsFrame
except ImportError:
    SettingsFrame = None

# ─── Colors ──────────────────────────────────────────────────
COLORS = {
    "bg_main": "#F8FAFC",
    "bg_sidebar": "#FFFFFF",
    "bg_card": "#FFFFFF",
    "bg_hover": "#F1F5F9",
    "bg_input": "#F1F5F9",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_light": "#DBEAFE",
    "success": "#059669",
    "success_light": "#D1FAE5",
    "warning": "#D97706",
    "warning_light": "#FEF3C7",
    "danger": "#DC2626",
    "danger_light": "#FEE2E2",
    "info": "#0891B2",
    "info_light": "#CFFAFE",
    "purple": "#7C3AED",
    "purple_light": "#EDE9FE",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#94A3B8",
    "border": "#E2E8F0",
    "readonly_bg": "#FEF3C7",
    "readonly_border": "#F59E0B",
    "readonly_text": "#92400E",
}

FONTS = {
    "title": ("Inter", 28, "bold"),
    "heading": ("Inter", 22, "bold"),
    "subheading": ("Inter", 16, "bold"),
    "body": ("Inter", 14, "normal"),
    "body_bold": ("Inter", 14, "bold"),
    "small": ("Inter", 12, "normal"),
    "tiny": ("Inter", 11, "normal"),
    "stat_value": ("Inter", 26, "bold"),
    "stat_label": ("Inter", 12, "normal"),
}


class DashboardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("Smart Inventory")
        self.geometry("1360x780")
        self.minsize(1100, 650)
        self.configure(fg_color=COLORS["bg_main"])

        self.active_menu = None
        self.menu_buttons = {}

        self._build_layout()
        self.show_dashboard()
        self.check_low_stock()

    def _build_layout(self):
        # ── Sidebar ────────────────────────────────────────────
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=COLORS["bg_sidebar"],
            border_width=0,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # ── Brand ──────────────────────────────────────────────
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(20, 12))

        ctk.CTkLabel(
            brand,
            text="📦 Smart Inventory",
            font=("Inter", 16, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="Management System",
            font=("Inter", 11, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w")

        # ── Separator ──────────────────────────────────────────
        ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=12, pady=8)

        # ── User ──────────────────────────────────────────────
        user = session.get_current_user()
        if user:
            user_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
            user_frame.pack(fill="x", padx=12, pady=(4, 12))

            avatar = ctk.CTkFrame(
                user_frame, width=32, height=32,
                corner_radius=16, fg_color=COLORS["primary"]
            )
            avatar.pack(side="left")
            avatar.pack_propagate(False)

            initials = "".join([p[0] for p in (user.get("full_name") or "U").split()[:2]]).upper()
            ctk.CTkLabel(avatar, text=initials, font=("Inter", 12, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")

            info = ctk.CTkFrame(user_frame, fg_color="transparent")
            info.pack(side="left", padx=(10, 0))

            ctk.CTkLabel(info, text=user.get("full_name") or "User", font=("Inter", 13, "bold"), text_color=COLORS["text_primary"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=user.get("role_name") or "", font=("Inter", 11, "normal"), text_color=COLORS["text_muted"], anchor="w").pack(anchor="w")

        # ── Separator ──────────────────────────────────────────
        ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=12, pady=8)

        # ── Navigation ─────────────────────────────────────────
        nav = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav.pack(fill="both", expand=True, padx=8, pady=8)

        role = user["role_name"] if user else "Sales Staff"

        # ─── Menu items based on role ──────────────────────────
        menu_items = []
        
        # Dashboard - visible to all
        menu_items.append(("📊", "Dashboard", self.show_dashboard))
        
        # Products - visible to all, but read-only for Sales Staff
        menu_items.append(("📦", "Products", self.show_products))
        
        # Categories - visible to all, but read-only for Sales Staff
        menu_items.append(("📁", "Categories", self.show_categories))
        
        # Suppliers - visible to all, but read-only for Sales Staff
        menu_items.append(("🏭", "Suppliers", self.show_suppliers))
        
        # Customers - visible to all, but read-only for Inventory Manager
        menu_items.append(("👤", "Customers", self.show_customers))
        
        # Purchases - only for Admin and Inventory Manager
        if role in ["Admin", "Inventory Manager"]:
            menu_items.append(("🛒", "Purchases", self.show_purchases))
        
        # Sales - visible to all, but read-only for Inventory Manager
        menu_items.append(("💳", "Sales", self.show_sales))
        
        # Reports - visible to all, but limited for non-Admins
        menu_items.append(("📈", "Reports", self.show_reports))
        
        # Users - only for Admin
        if role == "Admin":
            menu_items.append(("👥", "Users", self.show_users))
        
        # Settings - only for Admin
        if role == "Admin" and SettingsFrame is not None:
            menu_items.append(("⚙️", "Settings", self.show_settings))

        self.menu_buttons = {}
        for icon, label, command in menu_items:
            btn = ctk.CTkButton(
                nav,
                text=f"{icon}  {label}",
                anchor="w",
                height=36,
                corner_radius=8,
                font=("Inter", 13, "normal"),
                fg_color="transparent",
                text_color=COLORS["text_secondary"],
                hover_color=COLORS["bg_hover"],
                command=lambda c=command, l=label: self._on_menu_click(l, c),
            )
            btn.pack(fill="x", pady=2)
            self.menu_buttons[label] = btn

        # ── Spacer ─────────────────────────────────────────────
        ctk.CTkFrame(nav, fg_color="transparent", height=1).pack(expand=True)

        # ── Logout ─────────────────────────────────────────────
        ctk.CTkButton(
            nav,
            text="🚪  Logout",
            anchor="w",
            height=36,
            corner_radius=8,
            font=("Inter", 13, "normal"),
            fg_color="transparent",
            text_color=COLORS["danger"],
            hover_color=COLORS["danger_light"],
            command=self.logout,
        ).pack(fill="x", pady=2)

        # ── Main Content ──────────────────────────────────────
        self.main_frame = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_main"],
            corner_radius=0,
        )
        self.main_frame.pack(side="right", fill="both", expand=True)

    def _on_menu_click(self, label, command):
        for key, btn in self.menu_buttons.items():
            btn.configure(fg_color="transparent", text_color=COLORS["text_secondary"])
        if label in self.menu_buttons:
            self.menu_buttons[label].configure(fg_color=COLORS["primary_light"], text_color=COLORS["primary"])
        command()

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self._on_menu_click("Dashboard", lambda: None)
        self.clear_main_frame()
        DashboardFrame(self.main_frame).pack(fill="both", expand=True)

    def show_products(self):
        self.clear_main_frame()
        ProductFrame(self.main_frame).pack(fill="both", expand=True)

    def show_categories(self):
        self.clear_main_frame()
        CategoryFrame(self.main_frame).pack(fill="both", expand=True)

    def show_suppliers(self):
        self.clear_main_frame()
        SupplierFrame(self.main_frame).pack(fill="both", expand=True)

    def show_customers(self):
        self.clear_main_frame()
        CustomerFrame(self.main_frame).pack(fill="both", expand=True)

    def show_purchases(self):
        self.clear_main_frame()
        PurchaseFrame(self.main_frame).pack(fill="both", expand=True)

    def show_sales(self):
        self.clear_main_frame()
        SalesFrame(self.main_frame).pack(fill="both", expand=True)

    def show_reports(self):
        self.clear_main_frame()
        ReportsFrame(self.main_frame).pack(fill="both", expand=True)

    def show_users(self):
        self.clear_main_frame()
        UserManagementFrame(self.main_frame).pack(fill="both", expand=True)

    def show_settings(self):
        """Show settings frame"""
        if SettingsFrame is None:
            messagebox.showerror("Error", "Settings module not available")
            return
        self.clear_main_frame()
        SettingsFrame(self.main_frame).pack(fill="both", expand=True)

    def check_low_stock(self):
        try:
            low_stock = Product.get_low_stock()
            if low_stock:
                messagebox.showwarning("Low Stock Alert", f"There are {len(low_stock)} products with low stock!")
        except:
            pass

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            session.logout()
            self.destroy()
            from views.login_window import LoginWindow
            login = LoginWindow()
            login.mainloop()


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        self.stats = {}
        self._build_ui()
        self.update_stats()
        self.update_activity()

    def _build_ui(self):
        # ── Header ─────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 8))

        ctk.CTkLabel(
            header,
            text="📊 Dashboard",
            font=FONTS["title"],
            text_color=COLORS["text_primary"]
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%A, %B %d, %Y"),
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(side="right")

        # ── Stats Grid ─────────────────────────────────────────
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=28, pady=(8, 16))

        for i in range(4):
            grid.columnconfigure(i, weight=1)
        for i in range(2):
            grid.rowconfigure(i, weight=0)

        stats_config = [
            {"icon": "📦", "label": "Total Products", "key": "product_count", "color": "#2563EB", "light": "#DBEAFE"},
            {"icon": "📁", "label": "Categories", "key": "category_count", "color": "#7C3AED", "light": "#EDE9FE"},
            {"icon": "🏭", "label": "Suppliers", "key": "supplier_count", "color": "#059669", "light": "#D1FAE5"},
            {"icon": "👤", "label": "Customers", "key": "customer_count", "color": "#D97706", "light": "#FEF3C7"},
            {"icon": "📋", "label": "In Stock Items", "key": "stock_count", "color": "#0891B2", "light": "#CFFAFE"},
            {"icon": "⚠️", "label": "Low Stock", "key": "low_stock", "color": "#DC2626", "light": "#FEE2E2"},
            {"icon": "💰", "label": "Today's Sales", "key": "today_sales", "color": "#059669", "light": "#D1FAE5"},
            {"icon": "📈", "label": "Monthly Sales", "key": "monthly_sales", "color": "#2563EB", "light": "#DBEAFE"},
        ]

        for i, config in enumerate(stats_config):
            row, col = divmod(i, 4)

            card = ctk.CTkFrame(
                grid,
                fg_color=COLORS["bg_card"],
                corner_radius=14,
                border_width=1,
                border_color=COLORS["border"],
                height=118,
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            ctk.CTkFrame(
                card,
                height=4,
                corner_radius=0,
                fg_color=config["color"]
            ).pack(fill="x")

            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=16, pady=12)

            top = ctk.CTkFrame(body, fg_color="transparent")
            top.pack(fill="x")

            icon_box = ctk.CTkFrame(
                top,
                width=38,
                height=38,
                corner_radius=10,
                fg_color=config["light"],
            )
            icon_box.pack(side="left")
            icon_box.pack_propagate(False)

            ctk.CTkLabel(
                icon_box,
                text=config["icon"],
                font=("Inter", 16, "bold")
            ).place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(
                top,
                text=config["label"],
                font=FONTS["stat_label"],
                text_color=COLORS["text_secondary"],
            ).pack(side="left", padx=(10, 0))

            value_label = ctk.CTkLabel(
                body,
                text="—",
                font=FONTS["stat_value"],
                text_color=COLORS["text_primary"],
                anchor="w",
            )
            value_label.pack(anchor="w", pady=(6, 0))

            self.stats[config["key"]] = value_label

        # ── Recent Activity ────────────────────────────────────
        self.activity_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.activity_card.pack(fill="x", padx=28, pady=(4, 8))

        activity_header = ctk.CTkFrame(self.activity_card, fg_color="transparent")
        activity_header.pack(fill="x", padx=20, pady=(16, 8))

        ctk.CTkLabel(
            activity_header,
            text="⏱️ Recent Activity",
            font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        refresh_btn = ctk.CTkButton(
            activity_header,
            text="🔄 Refresh",
            width=80,
            height=32,
            corner_radius=8,
            font=("Inter", 12, "bold"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#FFFFFF",
            command=self.update_activity,
        )
        refresh_btn.pack(side="right")

        ctk.CTkFrame(self.activity_card, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=20)

        self.activity_container = ctk.CTkFrame(self.activity_card, fg_color="transparent")
        self.activity_container.pack(fill="x", padx=20, pady=8)

    def update_stats(self):
        try:
            products = Product.get_all() or []
            categories = Category.get_all() or []
            suppliers = Supplier.get_all() or []
            customers = Customer.get_all() or []

            inventory_count = sum(1 for p in products if len(p) > 7 and p[7] and p[7] > 0)
            low_stock = Product.get_low_stock() or []
            today_sales = Sale.get_today_sales()
            monthly_sales = Sale.get_monthly_sales()

            self.stats["product_count"].configure(text=str(len(products)))
            self.stats["category_count"].configure(text=str(len(categories)))
            self.stats["supplier_count"].configure(text=str(len(suppliers)))
            self.stats["customer_count"].configure(text=str(len(customers)))
            self.stats["stock_count"].configure(text=str(inventory_count))
            self.stats["low_stock"].configure(text=str(len(low_stock)))

            if today_sales and today_sales[0]:
                self.stats["today_sales"].configure(text=f"${float(today_sales[0]):,.2f}")
            else:
                self.stats["today_sales"].configure(text="$0.00")

            if monthly_sales and monthly_sales[0]:
                val = monthly_sales[0][1] if len(monthly_sales[0]) > 1 else monthly_sales[0][0]
                self.stats["monthly_sales"].configure(text=f"${float(val or 0):,.2f}")
            else:
                self.stats["monthly_sales"].configure(text="$0.00")

        except Exception as e:
            print(f"Error updating dashboard: {e}")

    def update_activity(self):
        """Fetch and display recent activity"""
        try:
            for widget in self.activity_container.winfo_children():
                widget.destroy()

            activities = []

            # ── Recent sales ────────────────────────────────────
            sales = Sale.get_all() or []
            for sale in sales[:3]:
                customer = sale[2] if len(sale) > 2 else "Walk-in"
                amount = sale[4] if len(sale) > 4 else 0
                date = sale[1] if len(sale) > 1 else None
                time_ago = self._time_ago(date) if date else "recently"
                activities.append({
                    "text": f"💰 Sale: {customer} - ${float(amount):,.2f}",
                    "time": time_ago,
                    "color": COLORS["success"]
                })

            # ── Recent purchases ────────────────────────────────
            purchases = Purchase.get_all() or []
            for purchase in purchases[:3]:
                supplier = purchase[2] if len(purchase) > 2 else "Unknown"
                amount = purchase[4] if len(purchase) > 4 else 0
                date = purchase[1] if len(purchase) > 1 else None
                time_ago = self._time_ago(date) if date else "recently"
                activities.append({
                    "text": f"🛒 Purchase: {supplier} - ${float(amount):,.2f}",
                    "time": time_ago,
                    "color": COLORS["primary"]
                })

            # ── New customers ────────────────────────────────────
            customers = Customer.get_all() or []
            for customer in customers[:2]:
                name = customer[1] if len(customer) > 1 else "New customer"
                date = customer[4] if len(customer) > 4 else None
                time_ago = self._time_ago(date) if date else "recently"
                activities.append({
                    "text": f"👤 New customer: {name}",
                    "time": time_ago,
                    "color": COLORS["warning"]
                })

            # ── Low stock alerts ────────────────────────────────
            low_stock = Product.get_low_stock() or []
            for product in low_stock[:2]:
                name = product[1] if len(product) > 1 else "Product"
                stock = product[2] if len(product) > 2 else 0
                activities.append({
                    "text": f"⚠️ Low stock: {name} ({stock} left)",
                    "time": "needs attention",
                    "color": COLORS["danger"]
                })

            activities = activities[:8]

            if not activities:
                ctk.CTkLabel(
                    self.activity_container,
                    text="No recent activity",
                    font=FONTS["body"],
                    text_color=COLORS["text_muted"],
                ).pack(pady=16)
                return

            for i, activity in enumerate(activities):
                row = ctk.CTkFrame(self.activity_container, fg_color="transparent")
                row.pack(fill="x", pady=6)

                dot = ctk.CTkFrame(
                    row,
                    width=8,
                    height=8,
                    corner_radius=4,
                    fg_color=activity["color"],
                )
                dot.pack(side="left", padx=(0, 12))
                dot.pack_propagate(False)

                ctk.CTkLabel(
                    row,
                    text=activity["text"],
                    font=FONTS["body"],
                    text_color=COLORS["text_primary"],
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=activity["time"],
                    font=FONTS["tiny"],
                    text_color=COLORS["text_muted"],
                ).pack(side="right")

                if i < len(activities) - 1:
                    ctk.CTkFrame(self.activity_container, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=4)

        except Exception as e:
            print(f"Error updating activity: {e}")
            import traceback
            traceback.print_exc()

    def _time_ago(self, date_obj):
        """Convert datetime to 'X time ago' string"""
        if not date_obj:
            return "recently"

        try:
            now = datetime.now()
            diff = now - date_obj

            if diff.days > 30:
                return f"{diff.days // 30} months ago"
            elif diff.days > 0:
                return f"{diff.days} days ago"
            elif diff.seconds > 3600:
                return f"{diff.seconds // 3600} hours ago"
            elif diff.seconds > 60:
                return f"{diff.seconds // 60} minutes ago"
            else:
                return "Just now"
        except:
            return "recently"