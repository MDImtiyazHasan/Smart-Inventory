# Database Configuration
DB_NAME = "inventory_db"
DB_USER = "postgres"  # Change to your PostgreSQL username
DB_PASSWORD = "admin"  # Change to your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"

# Application Settings
APP_NAME = "Smart Inventory Management System"
APP_VERSION = "1.0.0"

# config.py
# ... existing config ...

# ============================================================
# EMAIL CONFIGURATION
# ============================================================

# Email Settings (Update with your SMTP provider)
EMAIL_CONFIG = {
    'SMTP_SERVER': 'smtp.gmail.com',  # or 'smtp.office365.com' for Outlook
    'SMTP_PORT': 587,  # 587 for TLS, 465 for SSL
    'SMTP_USE_TLS': True,
    'SMTP_USE_SSL': False,
    'SENDER_EMAIL': 'emone0843@gmail.com',  # Update this
    'SENDER_PASSWORD': 'bbjx aeia lbjf izby',  # Use App Password for Gmail
    'SENDER_NAME': 'Smart Inventory System',
}


