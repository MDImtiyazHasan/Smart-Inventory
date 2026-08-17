# views/settings_frame.py
"""
Email Settings Configuration UI
"""

import customtkinter as ctk
from tkinter import messagebox
from config import EMAIL_CONFIG
from utils.email_service import EmailService
from ui.theme import COLORS, FONTS
import json
import os


class SettingsFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_main"])
        self.pack(fill="both", expand=True)
        
        self.config_file = os.path.join(os.path.dirname(__file__), "..", "data", "email_config.json")
        
        self._build_ui()
        self.load_settings()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))
        
        ctk.CTkLabel(
            header, text="⚙️ Email Settings",
            font=("Inter", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header, text="Configure email notifications and templates",
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 0))
        
        # ── Form Card ────────────────────────────────────────────
        card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=32, pady=(0, 20))
        
        # Scrollable form
        form_scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        form_scroll.pack(fill="both", expand=True, padx=28, pady=24)
        
        # ── Email Settings Section ──────────────────────────────
        ctk.CTkLabel(
            form_scroll, text="📧 Email Configuration",
            font=("Inter", 18, "bold"),
            text_color=COLORS["text_primary"]
        ).pack(anchor="w", pady=(0, 16))
        
        # SMTP Server
        ctk.CTkLabel(form_scroll, text="SMTP Server", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.smtp_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"], 
                                       placeholder_text="smtp.gmail.com")
        self.smtp_entry.pack(fill="x", pady=(0, 12))
        
        # SMTP Port
        ctk.CTkLabel(form_scroll, text="SMTP Port", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.port_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"],
                                       placeholder_text="587")
        self.port_entry.pack(fill="x", pady=(0, 12))
        
        # Sender Email
        ctk.CTkLabel(form_scroll, text="Sender Email", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.email_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"],
                                       placeholder_text="your-email@gmail.com")
        self.email_entry.pack(fill="x", pady=(0, 12))
        
        # Sender Password
        ctk.CTkLabel(form_scroll, text="Sender Password (App Password)", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.password_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"], 
                                          show="*", placeholder_text="Enter App Password")
        self.password_entry.pack(fill="x", pady=(0, 12))
        
        # Sender Name
        ctk.CTkLabel(form_scroll, text="Sender Name", font=("Inter", 12, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.name_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"],
                                       placeholder_text="Smart Inventory System")
        self.name_entry.pack(fill="x", pady=(0, 12))
        
        # ── Separator ────────────────────────────────────────────
        ctk.CTkFrame(form_scroll, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(16, 16))
        
        # ── Email Templates Section ──────────────────────────────
        ctk.CTkLabel(
            form_scroll, text="📝 Email Templates",
            font=("Inter", 18, "bold"),
            text_color=COLORS["text_primary"]
        ).pack(anchor="w", pady=(0, 16))
        
        ctk.CTkLabel(form_scroll, text="Enable automatic emails for:", font=("Inter", 13, "normal"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 12))
        
        # Checkboxes for email types
        self.email_purchases_var = ctk.BooleanVar(value=True)
        self.email_sales_var = ctk.BooleanVar(value=True)
        self.email_low_stock_var = ctk.BooleanVar(value=True)
        
        ctk.CTkCheckBox(
            form_scroll, text="📦 Purchase Orders (sent to suppliers)",
            variable=self.email_purchases_var,
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_primary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        ).pack(anchor="w", pady=4)
        
        ctk.CTkCheckBox(
            form_scroll, text="🧾 Sales Invoices (sent to customers)",
            variable=self.email_sales_var,
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_primary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        ).pack(anchor="w", pady=4)
        
        ctk.CTkCheckBox(
            form_scroll, text="⚠️ Low Stock Alerts (sent to admins)",
            variable=self.email_low_stock_var,
            font=("Inter", 13, "normal"),
            text_color=COLORS["text_primary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        ).pack(anchor="w", pady=4)
        
        # ── Separator ────────────────────────────────────────────
        ctk.CTkFrame(form_scroll, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(16, 16))
        
        # ── Test Email Section ──────────────────────────────────
        ctk.CTkLabel(
            form_scroll, text="🧪 Test Email",
            font=("Inter", 18, "bold"),
            text_color=COLORS["text_primary"]
        ).pack(anchor="w", pady=(0, 16))
        
        ctk.CTkLabel(form_scroll, text="Send a test email to verify your configuration", font=("Inter", 12, "normal"), text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 12))
        
        test_row = ctk.CTkFrame(form_scroll, fg_color="transparent")
        test_row.pack(fill="x", pady=(0, 12))
        
        self.test_email_entry = ctk.CTkEntry(test_row, height=40, corner_radius=8, border_width=1, border_color=COLORS["border"],
                                             placeholder_text="recipient@example.com", width=350)
        self.test_email_entry.pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(
            test_row, text="📧 Send Test Email",
            command=self.test_email,
            width=160, height=40, corner_radius=8,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color="#ffffff"
        ).pack(side="left")
        
        # ── Status Label ─────────────────────────────────────────
        self.status_label = ctk.CTkLabel(
            form_scroll,
            text="",
            font=("Inter", 12, "normal"),
            text_color=COLORS["success"]
        )
        self.status_label.pack(anchor="w", pady=(8, 0))
        
        # ── Buttons ──────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(form_scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkButton(
            btn_frame, text="💾 Save Settings",
            command=self.save_settings,
            width=160, height=40, corner_radius=8,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["success"], hover_color="#059669",
            text_color="#ffffff"
        ).pack(side="right", padx=(0, 8))
        
        ctk.CTkButton(
            btn_frame, text="🔄 Reset Defaults",
            command=self.reset_settings,
            width=160, height=40, corner_radius=8,
            font=("Inter", 13, "bold"),
            fg_color=COLORS["warning"], hover_color="#D97706",
            text_color="#ffffff"
        ).pack(side="right")

    def load_settings(self):
        """Load current settings from EMAIL_CONFIG"""
        self.smtp_entry.insert(0, EMAIL_CONFIG.get('SMTP_SERVER', ''))
        self.port_entry.insert(0, str(EMAIL_CONFIG.get('SMTP_PORT', 587)))
        self.email_entry.insert(0, EMAIL_CONFIG.get('SENDER_EMAIL', ''))
        self.password_entry.insert(0, EMAIL_CONFIG.get('SENDER_PASSWORD', ''))
        self.name_entry.insert(0, EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System'))
        
        # Load from file if exists
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.email_purchases_var.set(config.get('email_purchases', True))
                    self.email_sales_var.set(config.get('email_sales', True))
                    self.email_low_stock_var.set(config.get('email_low_stock', True))
        except:
            pass
    
    def save_settings(self):
        """Save email settings"""
        try:
            # Update EMAIL_CONFIG dictionary
            EMAIL_CONFIG['SMTP_SERVER'] = self.smtp_entry.get().strip()
            EMAIL_CONFIG['SMTP_PORT'] = int(self.port_entry.get().strip() or 587)
            EMAIL_CONFIG['SENDER_EMAIL'] = self.email_entry.get().strip()
            EMAIL_CONFIG['SENDER_PASSWORD'] = self.password_entry.get().strip()
            EMAIL_CONFIG['SENDER_NAME'] = self.name_entry.get().strip() or 'Smart Inventory System'
            
            # Save to file
            config_data = {
                'SMTP_SERVER': EMAIL_CONFIG['SMTP_SERVER'],
                'SMTP_PORT': EMAIL_CONFIG['SMTP_PORT'],
                'SENDER_EMAIL': EMAIL_CONFIG['SENDER_EMAIL'],
                'SENDER_PASSWORD': EMAIL_CONFIG['SENDER_PASSWORD'],
                'SENDER_NAME': EMAIL_CONFIG['SENDER_NAME'],
                'email_purchases': self.email_purchases_var.get(),
                'email_sales': self.email_sales_var.get(),
                'email_low_stock': self.email_low_stock_var.get(),
            }
            
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=4)
            
            self.status_label.configure(text="✅ Settings saved successfully!", text_color=COLORS["success"])
            messagebox.showinfo("Success", "✅ Email settings saved successfully!")
            
        except ValueError:
            messagebox.showerror("Error", "❌ Please enter a valid port number")
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to save settings: {str(e)}")
    
    def test_email(self):
        """Send a test email"""
        test_email = self.test_email_entry.get().strip()
        if not test_email:
            messagebox.showerror("Error", "❌ Please enter a test email address")
            return
        
        # Save settings first
        self.save_settings()
        
        # Show sending status
        self.status_label.configure(text="⏳ Sending test email...", text_color=COLORS["info"])
        self.update()
        
        # Send test email
        email_service = EmailService()
        
        success = email_service.send_email(
            to_email=test_email,
            subject="✅ Test Email from Smart Inventory System",
            body=f"""Hello,

This is a test email from your Smart Inventory Management System.

✅ If you received this, your email configuration is working correctly!

Test Details:
- Sent from: {EMAIL_CONFIG.get('SENDER_EMAIL', 'N/A')}
- SMTP Server: {EMAIL_CONFIG.get('SMTP_SERVER', 'N/A')}
- Time: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Regards,
Smart Inventory System
"""
        )
        
        if success:
            self.status_label.configure(text="✅ Test email sent successfully!", text_color=COLORS["success"])
            messagebox.showinfo("Success", "✅ Test email sent successfully!\n\nPlease check your inbox (and spam folder).")
        else:
            self.status_label.configure(text="❌ Failed to send test email", text_color=COLORS["danger"])
            messagebox.showerror("Error", "❌ Failed to send test email.\n\nPlease check your email credentials and try again.")
    
    def reset_settings(self):
        """Reset to default settings"""
        if messagebox.askyesno("Confirm Reset", "⚠️ Are you sure you want to reset to default settings?"):
            self.smtp_entry.delete(0, 'end')
            self.smtp_entry.insert(0, 'smtp.gmail.com')
            self.port_entry.delete(0, 'end')
            self.port_entry.insert(0, '587')
            self.email_entry.delete(0, 'end')
            self.password_entry.delete(0, 'end')
            self.name_entry.delete(0, 'end')
            self.name_entry.insert(0, 'Smart Inventory System')
            self.email_purchases_var.set(True)
            self.email_sales_var.set(True)
            self.email_low_stock_var.set(True)
            self.status_label.configure(text="✅ Settings reset to default", text_color=COLORS["success"])
            messagebox.showinfo("Reset", "✅ Settings reset to default")