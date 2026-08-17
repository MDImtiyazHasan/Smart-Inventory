# utils/stock_alert.py
"""
Automated low stock alert system
"""

from models.product import Product
from utils.email_service import EmailService, EmailTemplates
from database.db_connection import db

def check_and_send_low_stock_alerts():
    """
    Check for low stock products and send alerts
    This can be run as a scheduled task
    """
    print("🔍 Checking for low stock products...")
    
    low_stock_products = Product.get_low_stock()
    
    if not low_stock_products:
        print("✅ No low stock products found")
        return
    
    print(f"⚠️ Found {len(low_stock_products)} low stock products")
    
    # Get admin emails
    admin_query = """
        SELECT email FROM users 
        WHERE role_id = (SELECT role_id FROM roles WHERE role_name = 'Admin')
        AND email IS NOT NULL AND email != ''
    """
    admin_emails = db.execute_query(admin_query, fetch=True)
    admin_email_list = [e[0] for e in admin_emails] if admin_emails else []
    
    if not admin_email_list:
        print("⚠️ No admin emails found to send alerts")
        return
    
    email_service = EmailService()
    
    for product in low_stock_products:
        product_data = {
            'name': product[1] if len(product) > 1 else 'Unknown',
            'stock': product[2] if len(product) > 2 else 0,
            'reorder_level': product[3] if len(product) > 3 else 0,
            'category': 'N/A',
        }
        
        text_body, html_body = EmailTemplates.low_stock_alert_email(product_data)
        
        email_service.send_email(
            to_email=admin_email_list,
            subject=f"⚠️ Low Stock Alert: {product_data['name']}",
            body=text_body,
            html_body=html_body
        )
    
    print(f"✅ Sent {len(low_stock_products)} low stock alerts")