"""
Modern Soft Light UI Theme for Smart Inventory Management System
Softer backgrounds to reduce eye strain.
"""

# ─────────────────────────────────────────────────────────────
# COLOR PALETTE  (Soft Light Theme)
# ─────────────────────────────────────────────────────────────
COLORS = {
    # Backgrounds — softer, less pure white
    "bg_main": "#eef1f6",          # Soft cool gray page
    "bg_sidebar": "#dce3ed",       # Very light gray sidebar
    "bg_card": "#f7f8fb",          # Soft card (not pure white)
    "bg_card_hover": "#eef1f6",
    "bg_input": "#eef1f6",         # Soft input bg
    "bg_dark": "#0f172a",
    "bg_hover": "#F1F5F9",

    # Accents
    "primary": "#2563eb",
    "primary_hover": "#1d4ed8",
    "primary_light": "#dbeafe",
    "primary_dark": "#1e40af",

    "success": "#16a34a",
    "success_hover": "#15803d",
    "success_light": "#dcfce7",

    "warning": "#d97706",
    "warning_hover": "#b45309",
    "warning_light": "#fef3c7",

    "danger": "#dc2626",
    "danger_hover": "#b91c1c",
    "danger_light": "#fee2e2",

    "info": "#0891b2",
    "info_light": "#cffafe",

    "purple": "#7c3aed",
    "purple_light": "#ede9fe",

    # Text
    "text_primary": "#1e293b",
    "text_secondary": "#475569",
    "text_muted": "#94a3b8",
    "text_inverse": "#ffffff",

    # Borders
    "border": "#d8dee9",
    "border_light": "#e8ecf3",
    "border_focus": "#2563eb",

    # Status
    "low_stock": "#ea580c",
    "in_stock": "#16a34a",

    "sidebar_active": "#3b6fd4",
    "sidebar_hover": "#c5d0e0",

    "readonly_bg": "#FEF3C7",  # Light yellow background
    "readonly_border": "#F59E0B",  # Amber border
    "readonly_text": "#92400E",  # Dark amber text
    "readonly_icon": "🔒",
}

# ─────────────────────────────────────────────────────────────
# FONTS
# ─────────────────────────────────────────────────────────────
FONTS = {
    "title": ("Segoe UI", 28, "bold"),
    "heading": ("Segoe UI", 22, "bold"),
    "subheading": ("Segoe UI", 16, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
    "stat_value": ("Segoe UI", 26, "bold"),
    "stat_label": ("Segoe UI", 12),
    "sidebar": ("Segoe UI", 13),
    "button": ("Segoe UI", 13, "bold"),
}

# ─────────────────────────────────────────────────────────────
# SIZES
# ─────────────────────────────────────────────────────────────
SIZES = {
    "sidebar_width": 240,
    "card_radius": 12,
    "button_radius": 8,
    "input_radius": 8,
    "padding": 16,
}


def apply_global_theme():
    """Apply global CustomTkinter theme settings (Light)"""
    import customtkinter as ctk
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    ctk.set_widget_scaling(1.0)


def get_stat_card_colors():
    return [
        ("#3b6fd4", "#d4e0f5"),
        ("#6b5bb5", "#e2ddf2"),
        ("#3d9b5f", "#d4edda"),
        ("#3a8fa0", "#d0eaf0"),
        ("#c47d1a", "#f5e6c8"),
        ("#c94c4c", "#f0d6d6"),
        ("#b55b8a", "#f0dce6"),
        ("#3d9b8a", "#d0ebe6"),
    ]