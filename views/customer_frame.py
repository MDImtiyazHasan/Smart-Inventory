# views/customer_frame.py - Complete working version with cascade delete
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.customer import Customer
from utils.session import session
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime
from utils.helpers import validate_email, validate_phone 


class CustomerFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        user = session.get_current_user()
        # Only Admin and Sales Staff can manage customers
        self.can_manage = user and user["role_name"] in ["Admin", "Sales Staff"]
        self.role = user["role_name"] if user else "Inventory Manager"
        self.is_readonly = not self.can_manage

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

        ctk.CTkLabel(
            header, text="Customers",
            font=("Segoe UI", 26, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        # ── Search ──────────────────────────────────────────────
        search_box = ctk.CTkFrame(
            actions, fg_color="#ffffff", corner_radius=10,
            border_width=1, border_color="#e2e8f0", height=40,
        )
        search_box.pack(side="left", padx=(0, 10))
        search_box.pack_propagate(False)
        ctk.CTkLabel(
            search_box, text="🔍", font=("Segoe UI", 13), width=28, text_color="#94a3b8",
        ).pack(side="left", padx=(10, 0))
        self.search_entry = ctk.CTkEntry(
            search_box, placeholder_text="Search customers by name or phone...",
            width=220, height=36, border_width=0, fg_color="transparent",
            text_color="#0f172a", placeholder_text_color="#94a3b8", font=FONTS["body"],
        )
        self.search_entry.pack(side="left", padx=(0, 12), pady=2)
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        if self.can_manage:
            ctk.CTkButton(
                actions, text="+  Add Customer", command=self.show_add_dialog,
                width=140, height=40, corner_radius=10,
                font=("Segoe UI", 13, "bold"),
                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                text_color="#ffffff",
            ).pack(side="left")

        # ── Stats ───────────────────────────────────────────────
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(0, 14))
        self.stat_total = self._stat_card(stats, "Total Customers", "0", COLORS["primary"])
        self.stat_with_phone = self._stat_card(stats, "With Phone", "0", COLORS["success"])
        self.stat_with_email = self._stat_card(stats, "With Email", "0", COLORS["info"])

        # ── Table Card ──────────────────────────────────────────
        card = ctk.CTkFrame(
            self, fg_color="#ffffff", corner_radius=12,
            border_width=1, border_color="#e2e8f0",
        )
        card.pack(fill="both", expand=True, padx=32, pady=(0, 20))

        # ── Toolbar ─────────────────────────────────────────────
        toolbar = ctk.CTkFrame(card, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            toolbar, text="All customers",
            font=("Segoe UI", 14, "bold"), text_color="#0f172a",
        ).pack(side="left")
        self.count_label = ctk.CTkLabel(
            toolbar, text="", font=FONTS["tiny"], text_color="#94a3b8",
        )
        self.count_label.pack(side="left", padx=(8, 0))

        soft = dict(
            height=34, corner_radius=8, font=("Segoe UI", 12),
            border_width=1, border_color="#e2e8f0",
            fg_color="#ffffff", hover_color="#f8fafc", text_color="#475569",
        )
        ctk.CTkButton(toolbar, text="Refresh", command=self.load_data, width=88, **soft).pack(
            side="right", padx=(8, 0)
        )
        if self.can_manage:
            ctk.CTkButton(
                toolbar, text="Delete", command=self.delete_customer, width=88,
                height=34, corner_radius=8, font=("Segoe UI", 12),
                border_width=1, border_color="#fecaca",
                fg_color="#fff1f2", hover_color="#ffe4e6", text_color="#dc2626",
            ).pack(side="right", padx=(8, 0))
            ctk.CTkButton(toolbar, text="Edit", command=self.edit_customer, width=88, **soft).pack(
                side="right"
            )

        # ── Divider ─────────────────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color="#e2e8f0").pack(fill="x")

        # ── Treeview ────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Cust.Treeview",
            background="#ffffff",
            foreground="#0f172a",
            fieldbackground="#ffffff",
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 11),
            rowheight=44,
        )
        style.configure(
            "Cust.Treeview.Heading",
            background="#f8fafc",
            foreground="#6b7280",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(10, 12),
        )
        style.map(
            "Cust.Treeview.Heading",
            background=[("active", "#f1f5f9")],
        )
        style.map(
            "Cust.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#1e40af")],
        )
        style.layout("Cust.Treeview", [("Cust.Treeview.treearea", {"sticky": "nswe"})])
        style.configure(
            "Cust.Vertical.TScrollbar",
            background="#d1d5db", troughcolor="#ffffff",
            bordercolor="#e5e7eb", arrowcolor="#9ca3af",
            relief="flat", width=8,
        )

        # ── Treeview Container ──────────────────────────────────
        tree_wrap = ctk.CTkFrame(
            card, fg_color="#ffffff", corner_radius=8,
            border_width=1, border_color="#e2e8f0",
        )
        tree_wrap.pack(fill="both", expand=True, padx=4, pady=4)

        cols = ("ID", "Customer", "Phone", "Email", "Address")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Cust.Treeview", height=16, selectmode="browse",
        )

        col_cfg = {
            "ID": ("#", 50, False, "center"),
            "Customer": ("CUSTOMER", 200, True, "w"),
            "Phone": ("PHONE", 130, False, "w"),
            "Email": ("EMAIL", 200, True, "w"),
            "Address": ("ADDRESS", 250, True, "w"),
        }
        for col, (text, width, stretch, anchor) in col_cfg.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, minwidth=50, stretch=stretch, anchor=anchor)

        sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview, style="Cust.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self.edit_customer())

        self.empty_label = ctk.CTkLabel(
            card, text="No customers found", font=FONTS["body"], text_color="#94a3b8",
        )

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
        val = ctk.CTkLabel(inner, text=value, font=("Segoe UI", 20, "bold"), text_color=accent)
        val.pack(anchor="w")
        return val

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            term = self.search_entry.get().strip()
            if term:
                rows = Customer.search(term) or []
            else:
                rows = Customer.get_all() or []

            total = len(rows)
            with_phone = sum(1 for r in rows if r[2])
            with_email = sum(1 for r in rows if r[3])

            for r in rows:
                customer_id = r[0]
                name = r[1] if len(r) > 1 else "—"
                phone = r[2] if len(r) > 2 and r[2] else "—"
                email = r[3] if len(r) > 3 and r[3] else "—"
                address = r[4] if len(r) > 4 and r[4] else "—"

                self.tree.insert(
                    "", "end",
                    values=(
                        customer_id,
                        name,
                        phone,
                        email,
                        address,
                    ),
                )

            self.stat_total.configure(text=str(total))
            self.stat_with_phone.configure(text=str(with_phone))
            self.stat_with_email.configure(text=str(with_email))
            self.count_label.configure(text=f"·  {total} record{'s' if total != 1 else ''}")

            if total == 0:
                self.empty_label.place(relx=0.5, rely=0.55, anchor="center")
            else:
                self.empty_label.place_forget()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load customers:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0])["values"][0]

    def show_add_dialog(self):
        if self.can_manage:
            AddEditCustomerDialog(self, None, callback=self.load_data)

    def edit_customer(self):
        if not self.can_manage:
            return
        cust_id = self._selected_id()
        if not cust_id:
            messagebox.showwarning("Select", "Please select a customer first")
            return
        AddEditCustomerDialog(self, cust_id, callback=self.load_data)

    def delete_customer(self):
        if not self.can_manage:
            return
        cust_id = self._selected_id()
        if not cust_id:
            messagebox.showwarning("Select", "Please select a customer first")
            return
        
        # Get customer name
        sel = self.tree.selection()
        values = self.tree.item(sel[0])["values"]
        customer_name = values[1] if len(values) > 1 else "this customer"
        
        # Check if customer has sales records
        try:
            check_query = "SELECT COUNT(*) FROM sales WHERE customer_id = %s"
            result = db.execute_query(check_query, (cust_id,), fetch_one=True)
            sales_count = result[0] if result else 0
            
            if sales_count > 0:
                # Ask if user wants to delete the customer and their records
                confirm = messagebox.askyesno(
                    "Delete Customer and Records",
                    f"Customer '{customer_name}' has {sales_count} sales record(s).\n"
                    "Deleting this customer will also delete ALL their sales records.\n\n"
                    "This action CANNOT be undone!\n\n"
                    "Do you want to proceed?"
                )
                if not confirm:
                    return
                
                # Delete sales records first
                try:
                    delete_sales_query = "DELETE FROM sales WHERE customer_id = %s"
                    db.execute_query(delete_sales_query, (cust_id,))
                    print(f"✅ Deleted {sales_count} sales records for customer {customer_name}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete sales records: {str(e)}")
                    return
        except Exception as e:
            print(f"Error checking sales: {e}")
        
        # Delete the customer
        if messagebox.askyesno("Confirm Delete", f"Delete customer '{customer_name}' permanently?"):
            try:
                Customer.delete(cust_id)
                messagebox.showinfo("Deleted", f"Customer '{customer_name}' and their records removed successfully")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def export_csv(self):
        """Export customers to CSV"""
        try:
            rows = Customer.get_all() or []
            
            if not rows:
                messagebox.showwarning("No Data", "No customers to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Customers",
                initialfile=f"customers_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Customer Name", "Phone", "Email", "Address"])
                for r in rows:
                    writer.writerow([r[0], r[1], r[2] or "", r[3] or "", r[4] or ""])
            
            messagebox.showinfo("Success", f"Customers exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class AddEditCustomerDialog(ctk.CTkToplevel):
    def __init__(self, parent, customer_id, callback=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.callback = callback

        user = session.get_current_user()
        if not user or user["role_name"] not in ["Admin", "Inventory Manager", "Sales Staff"]:
            messagebox.showerror("Access Denied", "No permission")
            self.destroy()
            return

        self.title("Edit Customer" if customer_id else "Add Customer")
        self.geometry("540x560")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        if customer_id:
            self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (540 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (560 // 2)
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
        head.pack(fill="x", padx=28, pady=(20, 8))
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")

        icon_box = ctk.CTkFrame(
            top_row, width=44, height=44, corner_radius=12,
            fg_color=COLORS["primary_light"],
        )
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="👤", font=("Segoe UI", 18)).place(relx=0.5, rely=0.5, anchor="center")

        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(
            titles, text="Edit Customer" if self.customer_id else "Add Customer",
            font=("Segoe UI", 18, "bold"), text_color="#0f172a",
        ).pack(anchor="w")
        ctk.CTkLabel(
            titles, text="Enter customer details below",
            font=("Segoe UI", 12), text_color="#94a3b8",
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(shell, height=1, fg_color="#e2e8f0").pack(fill="x", padx=28, pady=(12, 0))

        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=14)

        # Customer Name
        ctk.CTkLabel(form, text="Customer Name", font=("Segoe UI", 12, "bold"), text_color="#64748b").pack(
            anchor="w", pady=(0, 4)
        )
        self.name_entry = ctk.CTkEntry(
            form, height=38, corner_radius=10, border_width=1, border_color="#e2e8f0",
            fg_color="#f8fafc", text_color="#0f172a", placeholder_text_color="#94a3b8",
            font=("Segoe UI", 13), placeholder_text="e.g. John Smith",
        )
        self.name_entry.pack(fill="x", pady=(0, 10))

        # Phone
        ctk.CTkLabel(form, text="Phone", font=("Segoe UI", 12, "bold"), text_color="#64748b").pack(
            anchor="w", pady=(0, 4)
        )
        self.phone_entry = ctk.CTkEntry(
            form, height=38, corner_radius=10, border_width=1, border_color="#e2e8f0",
            fg_color="#f8fafc", text_color="#0f172a", placeholder_text_color="#94a3b8",
            font=("Segoe UI", 13), placeholder_text="+1-555-1001",
        )
        self.phone_entry.pack(fill="x", pady=(0, 10))

        # Email
        ctk.CTkLabel(form, text="Email", font=("Segoe UI", 12, "bold"), text_color="#64748b").pack(
            anchor="w", pady=(0, 4)
        )
        self.email_entry = ctk.CTkEntry(
            form, height=38, corner_radius=10, border_width=1, border_color="#e2e8f0",
            fg_color="#f8fafc", text_color="#0f172a", placeholder_text_color="#94a3b8",
            font=("Segoe UI", 13), placeholder_text="customer@example.com",
        )
        self.email_entry.pack(fill="x", pady=(0, 10))

        # Address
        ctk.CTkLabel(form, text="Address", font=("Segoe UI", 12, "bold"), text_color="#64748b").pack(
            anchor="w", pady=(0, 4)
        )
        self.address_entry = ctk.CTkEntry(
            form, height=38, corner_radius=10, border_width=1, border_color="#e2e8f0",
            fg_color="#f8fafc", text_color="#0f172a", placeholder_text_color="#94a3b8",
            font=("Segoe UI", 13), placeholder_text="123 Main St, City, State",
        )
        self.address_entry.pack(fill="x", pady=(0, 10))

        ctk.CTkFrame(shell, height=1, fg_color="#e2e8f0").pack(fill="x", padx=28, pady=(4, 0))
        
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=28, pady=14)

        ctk.CTkButton(
            footer, text="Cancel", command=self.destroy,
            width=110, height=40, corner_radius=10, font=("Segoe UI", 13),
            border_width=1, border_color="#e2e8f0",
            fg_color="#ffffff", hover_color="#f1f5f9", text_color="#475569",
        ).pack(side="left")
        ctk.CTkButton(
            footer, text="Save Customer",
            command=self._save, width=150, height=40, corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color="#ffffff",
        ).pack(side="right")

    def _load(self):
        try:
            row = Customer.get_by_id(self.customer_id)
            if row:
                self.name_entry.insert(0, row[1] or "")
                self.phone_entry.insert(0, row[2] or "")
                self.email_entry.insert(0, row[3] or "")
                self.address_entry.insert(0, row[4] or "")
        except Exception as e:
            print(f"Load customer error: {e}")

# views/customer_frame.py - Fixed _save method with better validation

    def _save(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()

        print(f"📝 Saving customer: name='{name}', phone='{phone}', email='{email}'")

        if not name:
            messagebox.showerror("Missing field", "Customer name is required")
            return

        # ── Phone Validation ────────────────────────────────────
        # Only validate if phone is not empty
        if phone and phone.strip():
            if not validate_phone(phone):
                messagebox.showerror(
                    "Invalid Phone",
                    "Please enter a valid phone number.\n"
                    "Format: +1-555-1001 or 15551001 or (555) 100-1001\n"
                    "Phone must be 7-15 digits."
                )
                return

        # ── Email Validation ────────────────────────────────────
        # Only validate if email is not empty
        if email and email.strip():
            if not validate_email(email):
                messagebox.showerror(
                    "Invalid Email",
                    "Please enter a valid email address.\n"
                    "Example: customer@example.com"
                )
                return

        try:
            if self.customer_id:
                Customer.update(self.customer_id, name, phone, email, address)
                messagebox.showinfo("Saved", "Customer updated successfully")
            else:
                Customer.create(name, phone, email, address)
                messagebox.showinfo("Created", "Customer added successfully")
            self.destroy()
            if self.callback:
                self.callback()
        except Exception as e:
            messagebox.showerror("Error", f"Save failed:\n{e}")