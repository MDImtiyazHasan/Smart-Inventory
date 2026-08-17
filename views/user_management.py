# views/user_management.py - Fixed delete function
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.user import User
from utils.session import session
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime
from utils.helpers import validate_email, validate_phone


class UserManagementFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)

        if not session.has_role(["Admin"]):
            messagebox.showerror("Access Denied", "Only administrators can access this section")
            self.destroy()
            return

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left")
        
        ctk.CTkLabel(
            left_header, text="👥 User Management",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Manage system accounts and roles",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right")

        ctk.CTkButton(
            actions, text="+  New User", 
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
            {"icon": "👥", "label": "Total Users", "key": "total", "color": COLORS["primary"]},
            {"icon": "👑", "label": "Admins", "key": "admins", "color": COLORS["danger"]},
            {"icon": "📋", "label": "Managers", "key": "managers", "color": COLORS["info"]},
            {"icon": "🛒", "label": "Sales Staff", "key": "sales_staff", "color": COLORS["success"]},
        ]
        
        self.stat_cards = {}
        for config in stat_configs:
            card = ctk.CTkFrame(
                stats, 
                fg_color=COLORS["bg_card"], 
                corner_radius=12,
                border_width=1, 
                border_color=COLORS["border"],
                width=140, 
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
            left_toolbar, text="All Users",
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
            right_toolbar, text="🗑️ Delete", 
            command=self.delete_user, width=80,
            height=34, corner_radius=8, font=("Inter", 12, "bold"),
            border_width=1, border_color="#fecaca",
            fg_color="#fff1f2", hover_color="#ffe4e6", 
            text_color=COLORS["danger"],
        ).pack(side="right", padx=(4, 0))
        
        ctk.CTkButton(
            right_toolbar, text="✏️ Edit", 
            command=self.edit_user, width=80, **btn_style
        ).pack(side="right", padx=(4, 0))

        # ── Divider ─────────────────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=20, pady=(0, 12))

        # ── Treeview ────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "User.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            relief="flat",
            font=("Inter", 13),
            rowheight=48,
        )
        
        style.configure(
            "User.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(12, 14),
        )
        
        style.map(
            "User.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        
        style.layout("User.Treeview", [("User.Treeview.treearea", {"sticky": "nswe"})])
        
        style.configure(
            "User.Vertical.TScrollbar",
            background=COLORS["border"],
            troughcolor=COLORS["bg_card"],
            bordercolor=COLORS["bg_card"],
            arrowcolor=COLORS["text_muted"],
            relief="flat",
            width=10,
        )

        tree_wrap = ctk.CTkFrame(card, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        cols = ("#", "Username", "Full Name", "Email", "Role", "Created")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="User.Treeview", height=16, selectmode="browse",
        )

        col_config = {
            "#": {"width": 50, "anchor": "center", "stretch": False},
            "Username": {"width": 130, "anchor": "w", "stretch": False},
            "Full Name": {"width": 160, "anchor": "w", "stretch": True},
            "Email": {"width": 200, "anchor": "w", "stretch": True},
            "Role": {"width": 130, "anchor": "w", "stretch": False},
            "Created": {"width": 130, "anchor": "w", "stretch": False},
        }
        
        for col, config in col_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=config["width"], minwidth=50, stretch=config["stretch"], anchor=config["anchor"])

        sb = ttk.Scrollbar(
            tree_wrap, 
            orient="vertical", 
            command=self.tree.yview, 
            style="User.Vertical.TScrollbar"
        )
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self.edit_user())
        self.tree.tag_configure("even", background=COLORS["bg_card"])
        self.tree.tag_configure("odd", background="#FAFBFC")

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            rows = User.get_all_users() or []
            admin_count = 0
            manager_count = 0
            staff_count = 0

            for i, r in enumerate(rows):
                role = r[4] if len(r) > 4 else "Unknown"
                if role == "Admin":
                    admin_count += 1
                elif role == "Inventory Manager":
                    manager_count += 1
                elif role == "Sales Staff":
                    staff_count += 1
                
                created = r[5].strftime("%Y-%m-%d") if len(r) > 5 and hasattr(r[5], "strftime") else str(r[5] if len(r) > 5 else "—")
                tag = "even" if i % 2 == 0 else "odd"
                self.tree.insert("", "end", values=(
                    i + 1,
                    r[1] if len(r) > 1 else "—",
                    r[2] if len(r) > 2 else "—",
                    r[3] if len(r) > 3 else "—",
                    role,
                    created,
                ), tags=(tag,))

            total = len(rows)
            self.stat_cards["total"].configure(text=str(total))
            self.stat_cards["admins"].configure(text=str(admin_count))
            self.stat_cards["managers"].configure(text=str(manager_count))
            self.stat_cards["sales_staff"].configure(text=str(staff_count))
            self.count_label.configure(text=f"·  {total} record{'s' if total != 1 else ''}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load users:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        row_index = self.tree.item(sel[0])["values"][0] - 1
        rows = User.get_all_users() or []
        if row_index < len(rows):
            return rows[row_index][0]
        return None

    def show_add_dialog(self):
        UserDialog(self, None, callback=self.load_data)

    def edit_user(self):
        user_id = self._selected_id()
        if not user_id:
            messagebox.showwarning("Select", "Please select a user first")
            return
        UserDialog(self, user_id, callback=self.load_data)

    def delete_user(self):
        user_id = self._selected_id()
        if not user_id:
            messagebox.showwarning("Select", "Please select a user first")
            return
        
        # Don't allow self-deletion
        current_user = session.get_current_user()
        if user_id == current_user["user_id"]:
            messagebox.showerror("Error", "You cannot delete your own account")
            return
        
        # Get username
        values = self.tree.item(self.tree.selection()[0])["values"]
        username = values[1]
        
        # Check if user has associated records
        try:
            # Check purchases
            purchase_query = "SELECT COUNT(*) FROM purchases WHERE user_id = %s"
            purchase_result = db.execute_query(purchase_query, (user_id,), fetch_one=True)
            purchase_count = purchase_result[0] if purchase_result else 0
            
            # Check sales
            sale_query = "SELECT COUNT(*) FROM sales WHERE user_id = %s"
            sale_result = db.execute_query(sale_query, (user_id,), fetch_one=True)
            sale_count = sale_result[0] if sale_result else 0
            
            total_records = purchase_count + sale_count
            
            if total_records > 0:
                confirm = messagebox.askyesno(
                    "Delete User and Records",
                    f"User '{username}' has {total_records} associated record(s):\n"
                    f"  - {purchase_count} purchase(s)\n"
                    f"  - {sale_count} sale(s)\n\n"
                    "Deleting this user will also delete ALL their associated records.\n"
                    "This action CANNOT be undone!\n\n"
                    "Do you want to proceed?"
                )
                if not confirm:
                    return
                
                # Delete associated records
                if purchase_count > 0:
                    db.execute_query("DELETE FROM purchases WHERE user_id = %s", (user_id,))
                    print(f"✅ Deleted {purchase_count} purchases for user {username}")
                
                if sale_count > 0:
                    db.execute_query("DELETE FROM sales WHERE user_id = %s", (user_id,))
                    print(f"✅ Deleted {sale_count} sales for user {username}")
                
        except Exception as e:
            print(f"Error checking user records: {e}")
        
        # Delete the user
        if messagebox.askyesno("Confirm Delete", f"Delete user '{username}' permanently?"):
            try:
                User.delete_user(user_id)
                messagebox.showinfo("Success", f"User '{username}' and their records deleted successfully")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def export_csv(self):
        try:
            rows = User.get_all_users() or []
            if not rows:
                messagebox.showwarning("No Data", "No users to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Users",
                initialfile=f"users_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Username", "Full Name", "Email", "Role", "Created At"])
                for r in rows:
                    created = r[5].strftime("%Y-%m-%d %H:%M") if hasattr(r[5], "strftime") else str(r[5] if len(r) > 5 else "")
                    writer.writerow([r[0], r[1], r[2] or "", r[3] or "", r[4] or "", created])
            
            messagebox.showinfo("Success", f"Users exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class UserDialog(ctk.CTkToplevel):
    def __init__(self, parent, user_id, callback=None):
        super().__init__(parent)
        self.user_id = user_id
        self.callback = callback
        self.title("Edit User" if user_id else "New User")
        self.geometry("540x600")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        if user_id:
            self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (540 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (600 // 2)
        if x < 0:
            x = 50
        if y < 0:
            y = 50
        self.geometry(f"+{x}+{y}")

    def _lbl(self, p, t):
        ctk.CTkLabel(p, text=t, font=("Inter", 10, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 3))

    def _ent(self, p, ph="", show=None):
        e = ctk.CTkEntry(p, height=35, corner_radius=8, border_width=1, border_color=COLORS["border"],
                         fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], font=("Inter", 13, "normal"),
                         placeholder_text=ph, show=show)
        e.pack(fill="x", pady=(0, 8))
        return e

    def _build(self):
        shell = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        shell.pack(fill="both", expand=True, padx=16, pady=16)

        head = ctk.CTkFrame(shell, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(18, 8))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")

        icon_box = ctk.CTkFrame(top_row, width=44, height=44, corner_radius=12, fg_color=COLORS["primary_light"])
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="👤", font=("Inter", 18)).place(relx=0.5, rely=0.5, anchor="center")

        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(titles, text="Edit User" if self.user_id else "New User", font=("Inter", 18, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(titles, text="Fill in the account details", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(10, 0))

        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=12)

        # Username
        self._lbl(form, "USERNAME")
        self.username_entry = self._ent(form, "username")
        if self.user_id:
            self.username_entry.configure(state="disabled")

        # Password (only for new users)
        if not self.user_id:
            self._lbl(form, "PASSWORD")
            self.password_entry = self._ent(form, "••••••••", show="*")

        # Full Name
        self._lbl(form, "FULL NAME")
        self.full_name_entry = self._ent(form, "Full name")

        # Email
        self._lbl(form, "EMAIL")
        self.email_entry = self._ent(form, "user@example.com")

        # Role
        self._lbl(form, "ROLE")
        roles = User.get_roles() or []
        role_names = [r[1] for r in roles] or ["Admin"]
        self.role_var = ctk.StringVar(value=role_names[0])
        self.role_combo = ctk.CTkOptionMenu(
            form, variable=self.role_var, values=role_names, height=38, corner_radius=8,
            fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["primary_light"],
            text_color=COLORS["text_primary"], font=("Inter", 13, "normal"), anchor="w",
        )
        self.role_combo.pack(fill="x", pady=(0, 8))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(4, 0))
        
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=28, pady=14)

        ctk.CTkButton(footer, text="Cancel", command=self.destroy, width=100, height=38, corner_radius=8, 
                      font=("Inter", 13, "bold"), border_width=1, border_color=COLORS["border"], 
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        ctk.CTkButton(footer, text="💾 Save User", command=self._save, width=140, height=38, corner_radius=8,
                      font=("Inter", 13, "bold"), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], 
                      text_color="#ffffff").pack(side="right")

    def _load(self):
        try:
            users = User.get_all_users() or []
            for u in users:
                if u[0] == self.user_id:
                    self.username_entry.insert(0, u[1] or "")
                    self.full_name_entry.insert(0, u[2] or "")
                    self.email_entry.insert(0, u[3] or "")
                    if u[4]:
                        self.role_var.set(u[4])
                    break
        except Exception as e:
            print(e)

# views/user_management.py - Fixed _save method with proper validation

    def _save(self):
        username = self.username_entry.get().strip()
        full_name = self.full_name_entry.get().strip()
        email = self.email_entry.get().strip()
        role_name = self.role_var.get()

        print(f"📝 Saving user: username={username}, email={email}")

        if not username or not full_name:
            messagebox.showerror("Missing", "Username and full name are required")
            return

        # ── Email Validation ────────────────────────────────────
        if email and email != "":
            if not validate_email(email):
                messagebox.showerror(
                    "Invalid Email",
                    "Please enter a valid email address.\n"
                    "Example: user@example.com"
                )
                return

        roles = User.get_roles() or []
        role_id = next((r[0] for r in roles if r[1] == role_name), None)
        if role_id is None:
            messagebox.showerror("Error", "Invalid role")
            return

        try:
            if self.user_id:
                User.update_user(self.user_id, full_name, email, role_id)
                messagebox.showinfo("Success", "✅ User updated successfully!")
            else:
                password = self.password_entry.get() if hasattr(self, 'password_entry') else ""
                if len(password) < 6:
                    messagebox.showerror("Error", "Password must be at least 6 characters")
                    return
                result = User.create_user(username, password, full_name, email, role_id)
                if result is None:
                    messagebox.showerror("Error", "Username already exists")
                    return
                messagebox.showinfo("Success", "✅ User created successfully!")
            self.destroy()
            if self.callback:
                self.callback()
        except Exception as e:
            messagebox.showerror("Error", str(e))