# views/supplier_frame.py - Fixed AddEditSupplierDialog
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.supplier import Supplier
from utils.session import session
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime
from utils.helpers import validate_email, validate_phone 


class SupplierFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        user = session.get_current_user()
        self.can_manage = user and user["role_name"] in ["Admin", "Inventory Manager"]
        self.role = user["role_name"] if user else "Sales Staff"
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

        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left")
        
        ctk.CTkLabel(
            left_header, text="Suppliers",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Manage your product suppliers",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        # ── Search ──────────────────────────────────────────────
        search_box = ctk.CTkFrame(
            actions, fg_color=COLORS["bg_card"], corner_radius=10,
            border_width=1, border_color=COLORS["border"], height=40,
        )
        search_box.pack(side="left", padx=(0, 12))
        search_box.pack_propagate(False)
        
        ctk.CTkLabel(
            search_box, text="🔍", font=("Inter", 14), width=32, 
            text_color=COLORS["text_muted"],
        ).pack(side="left", padx=(12, 0))
        
        self.search_entry = ctk.CTkEntry(
            search_box, placeholder_text="Search suppliers...",
            width=220, height=36, border_width=0, fg_color="transparent",
            text_color=COLORS["text_primary"], 
            placeholder_text_color=COLORS["text_muted"], 
            font=("Inter", 13, "normal"),
        )
        self.search_entry.pack(side="left", padx=(0, 12), pady=2)
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        if self.can_manage:
            ctk.CTkButton(
                actions, text="+  New Supplier", 
                command=self.show_add_dialog,
                width=150, height=40, corner_radius=10,
                font=("Inter", 13, "bold"),
                fg_color=COLORS["primary"], 
                hover_color=COLORS["primary_hover"],
                text_color="#ffffff",
            ).pack(side="left")

        # ── Stats Bar ───────────────────────────────────────────
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(0, 16))
        
        stat_colors = [
            {"color": COLORS["primary"], "light": COLORS["primary_light"], "icon": "🏭"},
            {"color": COLORS["success"], "light": "#D1FAE5", "icon": "📞"},
            {"color": COLORS["info"], "light": "#CFFAFE", "icon": "📧"},
        ]
        
        stat_labels = ["Total Suppliers", "With Phone", "With Email"]
        stat_keys = ["total", "with_phone", "with_email"]
        
        self.stat_cards = {}
        for i, (label, key) in enumerate(zip(stat_labels, stat_keys)):
            card = ctk.CTkFrame(
                stats, 
                fg_color=COLORS["bg_card"], 
                corner_radius=12,
                border_width=1, 
                border_color=COLORS["border"],
                width=160, 
                height=80,
            )
            card.pack(side="left", padx=(0, 12))
            card.pack_propagate(False)
            
            icon_label = ctk.CTkLabel(
                card,
                text=stat_colors[i]["icon"],
                font=("Inter", 20),
                text_color=stat_colors[i]["color"]
            )
            icon_label.place(x=12, y=10)
            
            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Inter", 22, "bold"),
                text_color=COLORS["text_primary"]
            )
            value_label.place(x=12, y=38)
            
            label_widget = ctk.CTkLabel(
                card,
                text=label,
                font=("Inter", 11, "normal"),
                text_color=COLORS["text_muted"]
            )
            label_widget.place(x=12, y=62)
            
            self.stat_cards[key] = value_label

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
            left_toolbar, text="All Suppliers",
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
        
        if self.can_manage:
            ctk.CTkButton(
                right_toolbar, text="🗑️ Delete", 
                command=self.delete_supplier, width=80,
                height=34, corner_radius=8, font=("Inter", 12, "bold"),
                border_width=1, border_color="#fecaca",
                fg_color="#fff1f2", hover_color="#ffe4e6", 
                text_color=COLORS["danger"],
            ).pack(side="right", padx=(4, 0))
            
            ctk.CTkButton(
                right_toolbar, text="✏️ Edit", 
                command=self.edit_supplier, width=80, **btn_style
            ).pack(side="right", padx=(4, 0))

        # ── Divider ─────────────────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=20, pady=(0, 12))

        # ── Treeview ────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Supplier.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            relief="flat",
            font=("Inter", 13),
            rowheight=48,
        )
        
        style.configure(
            "Supplier.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(12, 14),
        )
        
        style.map(
            "Supplier.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        
        style.layout("Supplier.Treeview", [("Supplier.Treeview.treearea", {"sticky": "nswe"})])
        
        style.configure(
            "Supplier.Vertical.TScrollbar",
            background=COLORS["border"],
            troughcolor=COLORS["bg_card"],
            bordercolor=COLORS["bg_card"],
            arrowcolor=COLORS["text_muted"],
            relief="flat",
            width=10,
        )

        tree_wrap = ctk.CTkFrame(card, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        cols = ("#", "Supplier", "Contact", "Phone", "Email", "Address")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Supplier.Treeview", height=16, selectmode="browse",
        )

        col_config = {
            "#": {"width": 50, "anchor": "center", "stretch": False},
            "Supplier": {"width": 180, "anchor": "w", "stretch": True},
            "Contact": {"width": 140, "anchor": "w", "stretch": False},
            "Phone": {"width": 130, "anchor": "w", "stretch": False},
            "Email": {"width": 200, "anchor": "w", "stretch": True},
            "Address": {"width": 220, "anchor": "w", "stretch": True},
        }
        
        for col, config in col_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=config["width"], minwidth=50, stretch=config["stretch"], anchor=config["anchor"])

        sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview, style="Supplier.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self.edit_supplier())
        self.tree.tag_configure("even", background=COLORS["bg_card"])
        self.tree.tag_configure("odd", background="#FAFBFC")

        self.empty_label = ctk.CTkLabel(
            card, 
            text="No suppliers found\nClick 'New Supplier' to create one.",
            font=("Inter", 16),
            text_color=COLORS["text_muted"],
            justify="center"
        )

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            term = self.search_entry.get().strip().lower()
            rows = Supplier.get_all() or []
            
            if term:
                filtered = []
                for r in rows:
                    name = r[1] if len(r) > 1 else ""
                    contact = r[2] if len(r) > 2 else ""
                    if term in name.lower() or term in contact.lower():
                        filtered.append(r)
                rows = filtered

            total = len(rows)
            with_phone = sum(1 for r in rows if r[3])
            with_email = sum(1 for r in rows if r[4])

            for i, r in enumerate(rows):
                tag = "even" if i % 2 == 0 else "odd"
                self.tree.insert("", "end", values=(
                    i + 1,
                    r[1] or "—",
                    r[2] or "—",
                    r[3] or "—",
                    r[4] or "—",
                    r[5] or "—",
                ), tags=(tag,))

            self.stat_cards["total"].configure(text=str(total))
            self.stat_cards["with_phone"].configure(text=str(with_phone))
            self.stat_cards["with_email"].configure(text=str(with_email))
            self.count_label.configure(text=f"·  {total} record{'s' if total != 1 else ''}")

            if total == 0:
                self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
            else:
                self.empty_label.place_forget()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load suppliers:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        row_index = self.tree.item(sel[0])["values"][0] - 1
        rows = Supplier.get_all() or []
        if row_index < len(rows):
            return rows[row_index][0]
        return None

    def show_add_dialog(self):
        if self.can_manage:
            AddEditSupplierDialog(self, None, callback=self.load_data)

    def edit_supplier(self):
        if not self.can_manage:
            return
        sup_id = self._selected_id()
        if not sup_id:
            messagebox.showwarning("Select", "Please select a supplier first")
            return
        AddEditSupplierDialog(self, sup_id, callback=self.load_data)

# views/supplier_frame.py - Replace the existing delete_supplier method

    def delete_supplier(self):
        if not self.can_manage:
            return
        
        sup_id = self._selected_id()
        if not sup_id:
            messagebox.showwarning("Select", "Please select a supplier first")
            return
        
        values = self.tree.item(self.tree.selection()[0])["values"]
        supplier_name = values[1]
        
        # Check how many products this supplier has
        from database.db_connection import db
        check_query = "SELECT COUNT(*) FROM products WHERE supplier_id = %s"
        result = db.execute_query(check_query, (sup_id,), fetch_one=True)
        product_count = result[0] if result else 0
        
        if product_count > 0:
            # Show warning with product count
            confirm = messagebox.askyesno(
                "⚠️ Delete Supplier with Products",
                f"Supplier '{supplier_name}' has {product_count} product(s) associated with it.\n\n"
                "Deleting this supplier will also permanently delete ALL of its products and their sales/purchase records.\n\n"
                "This action CANNOT be undone!\n\n"
                "Do you want to proceed?"
            )
            if not confirm:
                return
            
            # Delete supplier with all products (cascade)
            try:
                result = Supplier.delete_cascade(sup_id)
                if result is not None:
                    messagebox.showinfo("Success", f"✅ Supplier '{supplier_name}' and all {product_count} product(s) deleted successfully")
                    self.load_data()
                else:
                    messagebox.showerror("Error", f"Failed to delete supplier '{supplier_name}'")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                
        else:
            # No products - safe to delete
            if messagebox.askyesno("Confirm Delete", f"Delete supplier '{supplier_name}' permanently?"):
                try:
                    result = Supplier.delete_cascade(sup_id)
                    if result is not None:
                        messagebox.showinfo("Success", f"✅ Supplier '{supplier_name}' deleted successfully")
                        self.load_data()
                    else:
                        messagebox.showerror("Error", f"Failed to delete supplier '{supplier_name}'")
                except Exception as e:
                    messagebox.showerror("Error", str(e))

    def export_csv(self):
        try:
            rows = Supplier.get_all() or []
            if not rows:
                messagebox.showwarning("No Data", "No suppliers to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Suppliers",
                initialfile=f"suppliers_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Supplier Name", "Contact Person", "Phone", "Email", "Address"])
                for r in rows:
                    writer.writerow([r[0], r[1], r[2] or "", r[3] or "", r[4] or "", r[5] or ""])
            
            messagebox.showinfo("Success", f"Suppliers exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class AddEditSupplierDialog(ctk.CTkToplevel):
    def __init__(self, parent, supplier_id, callback=None):
        super().__init__(parent)
        self.supplier_id = supplier_id
        self.callback = callback

        user = session.get_current_user()
        if not user or user["role_name"] not in ["Admin", "Inventory Manager"]:
            messagebox.showerror("Access Denied", "No permission")
            self.destroy()
            return

        self.title("Edit Supplier" if supplier_id else "New Supplier")
        self.geometry("580x600")  # Increased height
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        if supplier_id:
            self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (580 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (600 // 2)
        if x < 0:
            x = 50
        if y < 0:
            y = 50
        self.geometry(f"+{x}+{y}")

    def _build(self):
        shell = ctk.CTkFrame(
            self, fg_color=COLORS["bg_card"], corner_radius=16,
            border_width=1, border_color=COLORS["border"],
        )
        shell.pack(fill="both", expand=True, padx=16, pady=16)

        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(20, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")

        icon_box = ctk.CTkFrame(
            top_row, width=48, height=48, corner_radius=14,
            fg_color=COLORS["primary_light"],
        )
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="🏭", font=("Inter", 20)).place(relx=0.5, rely=0.5, anchor="center")

        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(14, 0))
        
        ctk.CTkLabel(
            titles, 
            text="Edit Supplier" if self.supplier_id else "New Supplier",
            font=("Inter", 18, "bold"), 
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            titles, 
            text="Enter supplier details below",
            font=("Inter", 12, "normal"), 
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(12, 0))

        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=14)

        # Supplier Name
        ctk.CTkLabel(form, text="Supplier Name", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.name_entry = ctk.CTkEntry(form, height=38, corner_radius=10, border_width=1, border_color=COLORS["border"], 
                                       fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], 
                                       font=("Inter", 13, "normal"), placeholder_text="e.g. TechWorld Supplies")
        self.name_entry.pack(fill="x", pady=(0, 10))

        # Contact Person
        ctk.CTkLabel(form, text="Contact Person", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.contact_entry = ctk.CTkEntry(form, height=38, corner_radius=10, border_width=1, border_color=COLORS["border"],
                                          fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], 
                                          font=("Inter", 13, "normal"), placeholder_text="Contact name")
        self.contact_entry.pack(fill="x", pady=(0, 10))

        # Phone and Email in two columns
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        
        col_l = ctk.CTkFrame(row, fg_color="transparent")
        col_l.pack(side="left", fill="x", expand=True, padx=(0, 8))
        
        col_r = ctk.CTkFrame(row, fg_color="transparent")
        col_r.pack(side="left", fill="x", expand=True, padx=(8, 0))
        
        ctk.CTkLabel(col_l, text="Phone", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.phone_entry = ctk.CTkEntry(col_l, height=38, corner_radius=10, border_width=1, border_color=COLORS["border"],
                                        fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], 
                                        font=("Inter", 13, "normal"), placeholder_text="+1-555-0101")
        self.phone_entry.pack(fill="x")
        
        ctk.CTkLabel(col_r, text="Email", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.email_entry = ctk.CTkEntry(col_r, height=38, corner_radius=10, border_width=1, border_color=COLORS["border"],
                                        fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], 
                                        font=("Inter", 13, "normal"), placeholder_text="supplier@example.com")
        self.email_entry.pack(fill="x")

        # Address
        ctk.CTkLabel(form, text="Address", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.address_entry = ctk.CTkEntry(form, height=38, corner_radius=10, border_width=1, border_color=COLORS["border"],
                                          fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], 
                                          font=("Inter", 13, "normal"), placeholder_text="Street, City, State, ZIP")
        self.address_entry.pack(fill="x", pady=(0, 10))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(6, 0))
        
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=28, pady=14)

        ctk.CTkButton(footer, text="Cancel", command=self.destroy, width=110, height=40, corner_radius=10, 
                      font=("Inter", 13, "bold"), border_width=1, border_color=COLORS["border"], 
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        ctk.CTkButton(footer, text="💾 Save Supplier", command=self._save, width=160, height=40, corner_radius=10,
                      font=("Inter", 13, "bold"), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], 
                      text_color="#ffffff").pack(side="right")

    def _load(self):
        try:
            row = Supplier.get_by_id(self.supplier_id)
            if row:
                self.name_entry.insert(0, row[1] or "")
                self.contact_entry.insert(0, row[2] or "")
                self.phone_entry.insert(0, row[3] or "")
                self.email_entry.insert(0, row[4] or "")
                self.address_entry.insert(0, row[5] or "")
        except Exception as e:
            print(f"Load supplier error: {e}")

# views/supplier_frame.py - Fixed _save method with proper validation

    def _save(self):
        name = self.name_entry.get().strip()
        contact = self.contact_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()

        print(f"📝 Saving supplier: name={name}, phone={phone}, email={email}")

        if not name:
            messagebox.showerror("Missing field", "Supplier name is required")
            return

        # ── Phone Validation ────────────────────────────────────
        if phone and phone != "":
            if not validate_phone(phone):
                messagebox.showerror(
                    "Invalid Phone",
                    "Please enter a valid phone number.\n"
                    "Format: +1-555-0101 or 15550101 or (555) 010-0101\n"
                    "Phone must be 7-15 digits."
                )
                return

        # ── Email Validation ────────────────────────────────────
        if email and email != "":
            if not validate_email(email):
                messagebox.showerror(
                    "Invalid Email",
                    "Please enter a valid email address.\n"
                    "Example: supplier@example.com"
                )
                return

        try:
            if self.supplier_id:
                Supplier.update(self.supplier_id, name, contact, phone, email, address)
                messagebox.showinfo("Success", "✅ Supplier updated successfully!")
            else:
                Supplier.create(name, contact, phone, email, address)
                messagebox.showinfo("Success", "✅ Supplier created successfully!")
            self.destroy()
            if self.callback:
                self.callback()
        except Exception as e:
            messagebox.showerror("Error", f"Save failed:\n{e}")