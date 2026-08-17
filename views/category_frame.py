# views/category_frame.py - Enhanced Table UI
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from models.category import Category
from utils.session import session
from ui.theme import COLORS, FONTS
from database.db_connection import db
import csv
from datetime import datetime


class CategoryFrame(ctk.CTkFrame):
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
            left_header, text="Categories",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            left_header, text="Organize products into categories",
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
            search_box, placeholder_text="Search categories...",
            width=220, height=36, border_width=0, fg_color="transparent",
            text_color=COLORS["text_primary"], 
            placeholder_text_color=COLORS["text_muted"], 
            font=("Inter", 13, "normal"),
        )
        self.search_entry.pack(side="left", padx=(0, 12), pady=2)
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        if self.can_manage:
            ctk.CTkButton(
                actions, text="+  New Category", 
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
        
        # Stats cards with better styling
        stat_colors = [
            {"color": COLORS["primary"], "light": COLORS["primary_light"], "icon": "📊"},
            {"color": COLORS["success"], "light": "#D1FAE5", "icon": "📦"},
            {"color": COLORS["warning"], "light": "#FEF3C7", "icon": "📈"},
            {"color": COLORS["info"], "light": "#CFFAFE", "icon": "📋"},
        ]
        
        stat_labels = ["Total Categories", "Total Products", "Avg per Category", "Empty Categories"]
        stat_keys = ["total", "products", "avg", "empty"]
        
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
            
            # Icon
            icon_label = ctk.CTkLabel(
                card,
                text=stat_colors[i]["icon"],
                font=("Inter", 20),
                text_color=stat_colors[i]["color"]
            )
            icon_label.place(x=12, y=10)
            
            # Value
            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Inter", 22, "bold"),
                text_color=COLORS["text_primary"]
            )
            value_label.place(x=12, y=38)
            
            # Label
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
            left_toolbar, text="All Categories",
            font=("Inter", 14, "bold"), 
            text_color=COLORS["text_primary"],
        ).pack(side="left")
        
        self.count_label = ctk.CTkLabel(
            left_toolbar, text="", 
            font=("Inter", 12, "normal"), 
            text_color=COLORS["text_muted"],
        )
        self.count_label.pack(side="left", padx=(10, 0))

        # Toolbar buttons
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
                command=self.delete_category, width=80,
                height=34, corner_radius=8, font=("Inter", 12, "bold"),
                border_width=1, border_color="#fecaca",
                fg_color="#fff1f2", hover_color="#ffe4e6", 
                text_color=COLORS["danger"],
            ).pack(side="right", padx=(4, 0))
            
            ctk.CTkButton(
                right_toolbar, text="✏️ Edit", 
                command=self.edit_category, width=80, **btn_style
            ).pack(side="right", padx=(4, 0))

        # ── Divider ─────────────────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=20, pady=(0, 12))

        # ── Treeview ────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        # Modern table styling
        style.configure(
            "Category.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            relief="flat",
            font=("Inter", 13),
            rowheight=48,
        )
        
        style.configure(
            "Category.Treeview.Heading",
            background="#F8FAFC",
            foreground=COLORS["text_muted"],
            font=("Inter", 11, "bold"),
            borderwidth=0,
            relief="flat",
            padding=(12, 14),
        )
        
        style.map(
            "Category.Treeview.Heading",
            background=[("active", "#F1F5F9")],
        )
        
        style.map(
            "Category.Treeview",
            background=[("selected", COLORS["primary_light"])],
            foreground=[("selected", COLORS["primary"])],
        )
        
        style.layout("Category.Treeview", [("Category.Treeview.treearea", {"sticky": "nswe"})])
        
        style.configure(
            "Category.Vertical.TScrollbar",
            background=COLORS["border"],
            troughcolor=COLORS["bg_card"],
            bordercolor=COLORS["bg_card"],
            arrowcolor=COLORS["text_muted"],
            relief="flat",
            width=10,
        )

        # ── Treeview Container ──────────────────────────────────
        tree_wrap = ctk.CTkFrame(
            card, fg_color="transparent",
        )
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Columns with better spacing
        cols = ("#", "Category", "Description", "Products")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Category.Treeview", height=16, selectmode="browse",
        )

        col_config = {
            "#": {"width": 50, "anchor": "center", "stretch": False},
            "Category": {"width": 200, "anchor": "w", "stretch": True},
            "Description": {"width": 350, "anchor": "w", "stretch": True},
            "Products": {"width": 100, "anchor": "center", "stretch": False},
        }
        
        for col, config in col_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(
                col, 
                width=config["width"], 
                minwidth=50, 
                stretch=config["stretch"], 
                anchor=config["anchor"]
            )

        # ── Scrollbar ────────────────────────────────────────────
        sb = ttk.Scrollbar(
            tree_wrap, 
            orient="vertical", 
            command=self.tree.yview, 
            style="Category.Vertical.TScrollbar"
        )
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # ── Bindings ────────────────────────────────────────────
        self.tree.bind("<Double-1>", lambda e: self.edit_category())
        self.tree.bind("<Control-a>", lambda e: self.select_all())

        # ── Row Tags for Alternating Colors ─────────────────────
        self.tree.tag_configure("even", background=COLORS["bg_card"])
        self.tree.tag_configure("odd", background="#FAFBFC")

        # ── Empty State ─────────────────────────────────────────
        self.empty_label = ctk.CTkLabel(
            card, 
            text="No categories found\nClick 'New Category' to create one.",
            font=("Inter", 16),
            text_color=COLORS["text_muted"],
            justify="center"
        )

    def select_all(self):
        """Select all items in the tree"""
        for item in self.tree.get_children():
            self.tree.selection_add(item)

    def load_data(self):
        """Load categories into the table"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            term = self.search_entry.get().strip().lower()
            rows = Category.get_all() or []
            
            # Filter by search term
            if term:
                filtered = []
                for r in rows:
                    name = r[1] if len(r) > 1 else ""
                    desc = r[2] if len(r) > 2 else ""
                    if term in name.lower() or term in desc.lower():
                        filtered.append(r)
                rows = filtered

            total_categories = len(rows)
            total_products = 0
            empty_categories = 0

            for i, r in enumerate(rows):
                cat_id = r[0]
                name = r[1] if len(r) > 1 else "—"
                desc = r[2] if len(r) > 2 else "—"
                
                product_count = Category.get_product_count(cat_id)
                total_products += product_count
                if product_count == 0:
                    empty_categories += 1

                # Alternate row colors
                tag = "even" if i % 2 == 0 else "odd"

                self.tree.insert(
                    "", "end",
                    values=(
                        i + 1,  # Row number
                        name,
                        desc,
                        product_count,
                    ),
                    tags=(tag,)
                )

            # Update stats
            self.stat_cards["total"].configure(text=str(total_categories))
            self.stat_cards["products"].configure(text=str(total_products))
            
            avg_products = round(total_products / total_categories, 1) if total_categories > 0 else 0
            self.stat_cards["avg"].configure(text=str(avg_products))
            self.stat_cards["empty"].configure(text=str(empty_categories))
            
            self.count_label.configure(
                text=f"·  {total_categories} record{'s' if total_categories != 1 else ''}"
            )

            if total_categories == 0:
                self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
            else:
                self.empty_label.place_forget()
                
        except Exception as e:
            print(f"Error loading categories: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to load categories:\n{e}")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        # Get the actual category ID from the database
        row_index = self.tree.item(sel[0])["values"][0] - 1
        rows = Category.get_all() or []
        if row_index < len(rows):
            return rows[row_index][0]
        return None

    def show_add_dialog(self):
        if self.can_manage:
            AddEditCategoryDialog(self, None, callback=self.load_data)

    def edit_category(self):
        if not self.can_manage:
            return
        cat_id = self._selected_id()
        if not cat_id:
            messagebox.showwarning("Select", "Please select a category first")
            return
        AddEditCategoryDialog(self, cat_id, callback=self.load_data)

    def delete_category(self):
        if not self.can_manage:
            return
        
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a category first")
            return
        
        # Get category details
        values = self.tree.item(sel[0])["values"]
        category_name = values[1]
        product_count = values[3]
        
        if product_count > 0:
            messagebox.showerror(
                "Cannot Delete",
                f"Category '{category_name}' has {product_count} products.\n"
                "Please reassign or delete products first."
            )
            return
        
        if messagebox.askyesno("Confirm Delete", f"Delete category '{category_name}' permanently?"):
            try:
                cat_id = self._selected_id()
                if cat_id:
                    Category.delete(cat_id)
                    messagebox.showinfo("Success", f"Category '{category_name}' deleted successfully")
                    self.load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def export_csv(self):
        """Export categories to CSV"""
        try:
            rows = Category.get_all() or []
            
            if not rows:
                messagebox.showwarning("No Data", "No categories to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Export Categories",
                initialfile=f"categories_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Category Name", "Description", "Product Count"])
                for r in rows:
                    cat_id = r[0]
                    product_count = Category.get_product_count(cat_id)
                    writer.writerow([cat_id, r[1], r[2] or "", product_count])
            
            messagebox.showinfo("Success", f"Categories exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")


class AddEditCategoryDialog(ctk.CTkToplevel):
    def __init__(self, parent, category_id, callback=None):
        super().__init__(parent)
        self.category_id = category_id
        self.callback = callback

        user = session.get_current_user()
        if not user or user["role_name"] not in ["Admin", "Inventory Manager"]:
            messagebox.showerror("Access Denied", "No permission")
            self.destroy()
            return

        self.title("Edit Category" if category_id else "New Category")
        self.geometry("540x480")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        self._build()
        if category_id:
            self._load()
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (540 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (480 // 2)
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
        head.pack(fill="x", padx=28, pady=(24, 10))
        
        top_row = ctk.CTkFrame(head, fg_color="transparent")
        top_row.pack(fill="x")

        icon_box = ctk.CTkFrame(
            top_row, width=48, height=48, corner_radius=14,
            fg_color=COLORS["primary_light"],
        )
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="📁", font=("Inter", 20)).place(relx=0.5, rely=0.5, anchor="center")

        titles = ctk.CTkFrame(top_row, fg_color="transparent")
        titles.pack(side="left", padx=(14, 0))
        
        ctk.CTkLabel(
            titles, 
            text="Edit Category" if self.category_id else "New Category",
            font=("Inter", 18, "bold"), 
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            titles, 
            text="Enter category details below",
            font=("Inter", 12, "normal"), 
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(14, 0))

        form = ctk.CTkFrame(shell, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=18)

        # Category Name
        ctk.CTkLabel(
            form, 
            text="Category Name",
            font=("Inter", 12, "bold"), 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(0, 6))
        
        self.name_entry = ctk.CTkEntry(
            form, height=42, corner_radius=10, 
            border_width=1, border_color=COLORS["border"],
            fg_color=COLORS["bg_input"], 
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            font=("Inter", 13, "normal"), 
            placeholder_text="e.g. Electronics",
        )
        self.name_entry.pack(fill="x", pady=(0, 16))

        # Description
        ctk.CTkLabel(
            form, 
            text="Description",
            font=("Inter", 12, "bold"), 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(0, 6))
        
        self.desc_entry = ctk.CTkEntry(
            form, height=42, corner_radius=10, 
            border_width=1, border_color=COLORS["border"],
            fg_color=COLORS["bg_input"], 
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            font=("Inter", 13, "normal"), 
            placeholder_text="Optional description",
        )
        self.desc_entry.pack(fill="x", pady=(0, 16))

        ctk.CTkFrame(shell, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=28, pady=(8, 0))
        
        footer = ctk.CTkFrame(shell, fg_color="transparent")
        footer.pack(fill="x", padx=28, pady=16)

        ctk.CTkButton(
            footer, text="Cancel", command=self.destroy,
            width=110, height=42, corner_radius=10, 
            font=("Inter", 13, "bold"),
            border_width=1, border_color=COLORS["border"],
            fg_color=COLORS["bg_card"], 
            hover_color=COLORS["bg_hover"], 
            text_color=COLORS["text_secondary"],
        ).pack(side="left")
        
        ctk.CTkButton(
            footer, text="💾 Save Category",
            command=self._save, width=160, height=42, corner_radius=10,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["primary"], 
            hover_color=COLORS["primary_hover"],
            text_color="#ffffff",
        ).pack(side="right")

    def _load(self):
        try:
            row = Category.get_by_id(self.category_id)
            if row:
                self.name_entry.insert(0, row[1] or "")
                self.desc_entry.insert(0, row[2] or "")
        except Exception as e:
            print(f"Load category error: {e}")

    def _save(self):
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()

        if not name:
            messagebox.showerror("Missing field", "Category name is required")
            return
        
        # Check for duplicates
        if self.category_id:
            if Category.check_duplicate(name, self.category_id):
                messagebox.showerror("Duplicate", f"A category named '{name}' already exists.")
                return
        else:
            if Category.check_duplicate(name):
                messagebox.showerror("Duplicate", f"A category named '{name}' already exists.")
                return

        try:
            if self.category_id:
                if Category.update(self.category_id, name, description) is None:
                    messagebox.showerror("Error", "Could not update category")
                    return
                messagebox.showinfo("Success", "✅ Category updated successfully!")
            else:
                if Category.create(name, description) is None:
                    messagebox.showerror("Error", "Could not create category")
                    return
                messagebox.showinfo("Success", "✅ Category created successfully!")
            
            self.destroy()
            if self.callback:
                self.callback()
        except Exception as e:
            messagebox.showerror("Error", f"Save failed:\n{e}")