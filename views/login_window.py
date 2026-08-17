# views/login_window.py - Fixed version with proper hover colors
import customtkinter as ctk
from tkinter import messagebox
from models.user import User
from utils.session import session
from ui.theme import COLORS, FONTS, apply_global_theme
import os
import json


class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        apply_global_theme()

        self.title("Smart Inventory — Login")
        self.geometry("980x620")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_main"])

        self._password_visible = False

        self.center_window()
        self.create_widgets()
        self.play_entrance_animation()

        # Load saved username
        self.saved_username = self._load_saved_username()
        if self.saved_username:
            self.username_entry.insert(0, self.saved_username)
            self.remember_var.set(True)

        self.after(480, lambda: self.username_entry.focus())

    def center_window(self):
        self.update_idletasks()
        width, height = 980, 620
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        # ── LEFT: Branding panel ──────────────────────────────
        self.left = ctk.CTkFrame(
            self.container,
            width=430,
            corner_radius=0,
            fg_color=COLORS["primary"],
        )
        self.left.pack(side="left", fill="y")
        self.left.pack_propagate(False)

        ctk.CTkFrame(
            self.left, height=3, corner_radius=0, fg_color="#60a5fa"
        ).pack(fill="x")

        brand = ctk.CTkFrame(self.left, fg_color="transparent")
        brand.place(relx=0.5, rely=0.40, anchor="center")

        # ── Logo ────────────────────────────────────────────────
        logo_outer = ctk.CTkFrame(
            brand,
            width=96,
            height=96,
            corner_radius=24,
            fg_color="#1d4ed8",
        )
        logo_outer.pack(pady=(0, 24))
        logo_outer.pack_propagate(False)

        logo_inner = ctk.CTkFrame(
            logo_outer,
            width=56,
            height=56,
            corner_radius=14,
            fg_color="#3b82f6",
            border_width=2,
            border_color="#93c5fd",
        )
        logo_inner.place(relx=0.5, rely=0.5, anchor="center")
        logo_inner.pack_propagate(False)

        ctk.CTkLabel(
            logo_inner,
            text="📦",
            font=("Segoe UI", 26),
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            brand,
            text="Smart Inventory",
            font=("Segoe UI", 28, "bold"),
            text_color="#ffffff",
        ).pack(pady=(0, 32))

        # ── Features ────────────────────────────────────────────
        features = [
            ("📦", "Real-time stock tracking"),
            ("🛒", "Sales & purchase control"),
            ("📊", "Clear business reports"),
        ]
        for icon, text in features:
            row = ctk.CTkFrame(brand, fg_color="transparent")
            row.pack(anchor="w", pady=5, padx=8)

            ctk.CTkLabel(
                row,
                text=icon,
                font=("Segoe UI", 14),
                width=28,
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=text,
                font=("Segoe UI", 13),
                text_color="#dbeafe",
            ).pack(side="left")

        ctk.CTkLabel(
            self.left,
            text="v1.0.0  ·  Secure Access",
            font=FONTS["tiny"],
            text_color="#93c5fd",
        ).pack(side="bottom", pady=26)

        # ── RIGHT: Login form ──────────────────────────────────
        self.right = ctk.CTkFrame(
            self.container, fg_color=COLORS["bg_main"], corner_radius=0
        )
        self.right.pack(side="right", fill="both", expand=True)

        self.card_wrapper = ctk.CTkFrame(self.right, fg_color="transparent")
        self.card_wrapper.place(relx=0.5, rely=0.52, anchor="center")

        shadow = ctk.CTkFrame(
            self.card_wrapper,
            width=410,
            height=500,
            corner_radius=20,
            fg_color="#e2e8f0",
        )
        shadow.pack()

        self.card = ctk.CTkFrame(
            shadow,
            width=406,
            height=496,
            corner_radius=18,
            fg_color=COLORS["bg_card"],
            border_width=1,
            border_color=COLORS["border"],
        )
        self.card.place(x=2, y=1)
        self.card.pack_propagate(False)

        inner = ctk.CTkFrame(self.card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40, pady=32)

        # ── Welcome ─────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="Welcome back",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner,
            text="Sign in to access your inventory dashboard",
            font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(6, 24))

        # ── Username ────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="USERNAME",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 6))

        self.username_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your username",
            height=46,
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            font=FONTS["body"],
        )
        self.username_entry.pack(fill="x", pady=(0, 16))

        # ── Password ────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="PASSWORD",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 6))

        pw_row = ctk.CTkFrame(inner, fg_color="transparent")
        pw_row.pack(fill="x", pady=(0, 4))

        self.password_entry = ctk.CTkEntry(
            pw_row,
            placeholder_text="Enter your password",
            show="•",
            height=46,
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            font=FONTS["body"],
        )
        self.password_entry.pack(side="left", fill="x", expand=True)

        self.toggle_btn = ctk.CTkButton(
            pw_row,
            text="👁️",
            width=40,
            height=46,
            corner_radius=10,
            fg_color=COLORS["bg_input"],
            hover_color=COLORS["border"],
            text_color=COLORS["text_muted"],
            font=("Segoe UI", 14),
            border_width=1,
            border_color=COLORS["border"],
            command=self.toggle_password,
        )
        self.toggle_btn.pack(side="left", padx=(4, 8))

        # ── Remember Me & Forgot Password ──────────────────────
        remember_row = ctk.CTkFrame(inner, fg_color="transparent")
        remember_row.pack(fill="x", pady=(6, 8))

        self.remember_var = ctk.BooleanVar(value=False)
        self.remember_check = ctk.CTkCheckBox(
            remember_row,
            text="Remember me",
            variable=self.remember_var,
            font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        )
        self.remember_check.pack(side="left")

        # Forgot Password button - using proper colors
        self.forgot_btn = ctk.CTkButton(
            remember_row,
            text="Forgot Password?",
            font=("Segoe UI", 12),
            fg_color="transparent",
            hover_color=COLORS["bg_input"],
            text_color=COLORS["primary"],
            border_width=0,
            command=self.forgot_password,
            width=100,
            height=30,
        )
        self.forgot_btn.pack(side="right")

        # ── Error Label ─────────────────────────────────────────
        self.error_label = ctk.CTkLabel(
            inner,
            text="",
            font=("Segoe UI", 12),
            text_color=COLORS["danger"],
            height=22,
        )
        self.error_label.pack(anchor="w", pady=(4, 8))

        # ── Sign In Button ──────────────────────────────────────
        self.login_btn = ctk.CTkButton(
            inner,
            text="Sign In",
            command=self.login,
            height=48,
            corner_radius=10,
            font=FONTS["button"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#ffffff",
        )
        self.login_btn.pack(fill="x")

        # ── Bindings ────────────────────────────────────────────
        self.bind("<Return>", lambda e: self.login())
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self.login())

        self.username_entry.bind("<FocusIn>", lambda e: self._set_focus(self.username_entry, True))
        self.username_entry.bind("<FocusOut>", lambda e: self._set_focus(self.username_entry, False))
        self.password_entry.bind("<FocusIn>", lambda e: self._set_focus(self.password_entry, True))
        self.password_entry.bind("<FocusOut>", lambda e: self._set_focus(self.password_entry, False))

    def toggle_password(self):
        self._password_visible = not self._password_visible
        if self._password_visible:
            self.password_entry.configure(show="")
            self.toggle_btn.configure(text="🙈")
        else:
            self.password_entry.configure(show="•")
            self.toggle_btn.configure(text="👁️")

    def _set_focus(self, widget, focused: bool):
        color = COLORS["primary"] if focused else COLORS["border"]
        widget.configure(border_color=color)

    def _highlight_field(self, widget):
        widget.configure(border_color=COLORS["danger"], border_width=2)

    def _reset_field_styles(self):
        self.username_entry.configure(border_color=COLORS["border"], border_width=1)
        self.password_entry.configure(border_color=COLORS["border"], border_width=1)

    def play_entrance_animation(self):
        self.card_wrapper.place_configure(relx=0.5, rely=0.64, anchor="center")
        self._animate_card(start=0.64, end=0.50, step=-0.014)

    def _animate_card(self, start: float, end: float, step: float):
        next_pos = start + step
        if (step < 0 and next_pos <= end) or (step > 0 and next_pos >= end):
            self.card_wrapper.place_configure(relx=0.5, rely=end, anchor="center")
            return
        self.card_wrapper.place_configure(relx=0.5, rely=next_pos, anchor="center")
        self.after(11, lambda: self._animate_card(next_pos, end, step))

    def _shake_card(self):
        original_x = 0.5
        offsets = [0.012, -0.012, 0.008, -0.008, 0.004, -0.004, 0]

        def shake(i=0):
            if i >= len(offsets):
                self.card_wrapper.place_configure(relx=original_x, anchor="center")
                return
            self.card_wrapper.place_configure(relx=original_x + offsets[i], anchor="center")
            self.after(32, lambda: shake(i + 1))

        shake()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        self.error_label.configure(text="")
        self._reset_field_styles()

        if not username and not password:
            self.error_label.configure(text="Please enter both username and password")
            self._highlight_field(self.username_entry)
            self._highlight_field(self.password_entry)
            self._shake_card()
            return

        if not username:
            self.error_label.configure(text="Please enter your username")
            self._highlight_field(self.username_entry)
            self.username_entry.focus()
            self._shake_card()
            return

        if not password:
            self.error_label.configure(text="Please enter your password")
            self._highlight_field(self.password_entry)
            self.password_entry.focus()
            self._shake_card()
            return

        self.login_btn.configure(state="disabled", text="⏳ Signing in...")
        self.update()

        user = User.authenticate(username, password)

        if user:
            if self.remember_var.get():
                self._save_username(username)
            else:
                self._save_username("")
            
            session.login(user[0], user[1], user[4], user[5], user[2])
            self.destroy()
            try:
                from views.dashboard import DashboardApp
                app = DashboardApp()
                app.mainloop()
            except Exception as e:
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to start dashboard:\n{str(e)}")
        else:
            self.error_label.configure(text="Invalid username or password")
            self._highlight_field(self.username_entry)
            self._highlight_field(self.password_entry)
            self.password_entry.delete(0, "end")
            self.login_btn.configure(state="normal", text="Sign In")
            self.password_entry.focus()
            self._shake_card()

    def _load_saved_username(self):
        try:
            config_file = os.path.join(os.path.dirname(__file__), "..", "config.json")
            if os.path.exists(config_file):
                with open(config_file, "r") as f:
                    config = json.load(f)
                    return config.get("saved_username", "")
        except:
            pass
        return ""

    def _save_username(self, username):
        try:
            config_file = os.path.join(os.path.dirname(__file__), "..", "config.json")
            config = {}
            if os.path.exists(config_file):
                with open(config_file, "r") as f:
                    config = json.load(f)
            config["saved_username"] = username
            with open(config_file, "w") as f:
                json.dump(config, f)
        except:
            pass

    def forgot_password(self):
        messagebox.showinfo(
            "Forgot Password",
            "Please contact your system administrator to reset your password.\n\n"
            "For demo purposes, use:\n"
            "Username: admin\n"
            "Password: admin123"
        )