# utils/email_service.py
"""
Email Service for Smart Inventory Management System
Sends automated emails for purchases, sales, alerts, etc.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from config import EMAIL_CONFIG
from utils.helpers import format_currency

class EmailService:
    """Handles all email sending functionality"""
    
    def __init__(self):
        self.smtp_server = EMAIL_CONFIG.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = EMAIL_CONFIG.get('SMTP_PORT', 587)
        self.use_tls = EMAIL_CONFIG.get('SMTP_USE_TLS', True)
        self.use_ssl = EMAIL_CONFIG.get('SMTP_USE_SSL', False)
        self.sender_email = EMAIL_CONFIG.get('SENDER_EMAIL', '')
        self.sender_password = EMAIL_CONFIG.get('SENDER_PASSWORD', '')
        self.sender_name = EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')
    
    def send_email(self, to_email, subject, body, html_body=None, attachments=None):
        """
        Send an email with optional HTML content and attachments
        
        Args:
            to_email: Recipient email address(es) - string or list
            subject: Email subject
            body: Plain text body
            html_body: Optional HTML body for rich formatting
            attachments: Optional list of file paths to attach
        """
        if not to_email:
            print("❌ No recipient email provided")
            return False
        
        if not self.sender_email or not self.sender_password:
            print("❌ Email credentials not configured. Please update config.py")
            return False
        
        if isinstance(to_email, str):
            to_email = [to_email]
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.sender_name} <{self.sender_email}>"
            msg['To'] = ', '.join(to_email)
            msg['Subject'] = subject
            msg['Date'] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000")
            
            # Add plain text body
            msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML body if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Add attachments
            if attachments:
                for file_path in attachments:
                    self._attach_file(msg, file_path)
            
            # Connect and send
            if self.use_ssl:
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                if self.use_tls:
                    server.starttls()
            
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email sent to {', '.join(to_email)}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _attach_file(self, msg, file_path):
        """Attach a file to the email"""
        try:
            with open(file_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                filename = file_path.split('/')[-1]
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{filename}"'
                )
                msg.attach(part)
        except Exception as e:
            print(f"⚠️ Failed to attach file {file_path}: {e}")


# ============================================================
# EMAIL TEMPLATES
# ============================================================

class EmailTemplates:
    """Email templates for different use cases"""
    
    @staticmethod
    def purchase_order_email(purchase_data, items):
        """Generate purchase order email content"""
        supplier = purchase_data.get('supplier', 'Unknown')
        purchase_id = purchase_data.get('purchase_id', 'N/A')
        purchase_date = purchase_data.get('purchase_date', datetime.now())
        total_amount = purchase_data.get('total_amount', 0)
        
        # Plain text version
        text_body = f"""
        Dear {supplier},
        
        Thank you for your order. Please find the purchase order details below:
        
        Purchase Order: #{purchase_id}
        Date: {purchase_date.strftime('%Y-%m-%d %H:%M')}
        
        Items Ordered:
        {EmailTemplates._format_items_text(items)}
        
        Total Amount: {format_currency(total_amount)}
        
        Please confirm receipt of this order and provide an estimated delivery date.
        
        Thank you for your business!
        
        Regards,
        {EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')}
        """
        
        # HTML version
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #2563EB; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f8fafc; }}
                .footer {{ text-align: center; padding: 10px; color: #666; font-size: 12px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
                th {{ background-color: #e2e8f0; padding: 8px; text-align: left; }}
                td {{ padding: 8px; border-bottom: 1px solid #e2e8f0; }}
                .total {{ font-size: 18px; font-weight: bold; color: #2563EB; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📦 Purchase Order #{purchase_id}</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{supplier}</strong>,</p>
                    <p>Thank you for your order. Please find the purchase order details below:</p>
                    
                    <p><strong>Date:</strong> {purchase_date.strftime('%Y-%m-%d %H:%M')}</p>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>Product</th>
                                <th>Quantity</th>
                                <th>Unit Price</th>
                                <th>Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            {EmailTemplates._format_items_html(items)}
                        </tbody>
                    </table>
                    
                    <p class="total">Total Amount: {format_currency(total_amount)}</p>
                    
                    <p>Please confirm receipt of this order and provide an estimated delivery date.</p>
                    <p>Thank you for your business!</p>
                </div>
                <div class="footer">
                    <p>{EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')} - Smart Inventory Management</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return text_body, html_body
    
    @staticmethod
    def sales_invoice_email(sale_data, items):
        """Generate sales invoice email content"""
        customer = sale_data.get('customer', 'Valued Customer')
        sale_id = sale_data.get('sale_id', 'N/A')
        sale_date = sale_data.get('sale_date', datetime.now())
        total_amount = sale_data.get('total_amount', 0)
        
        text_body = f"""
        Dear {customer},
        
        Thank you for your purchase! Here is your invoice:
        
        Invoice: #{sale_id}
        Date: {sale_date.strftime('%Y-%m-%d %H:%M')}
        
        Items Purchased:
        {EmailTemplates._format_items_text(items)}
        
        Total Amount: {format_currency(total_amount)}
        
        Thank you for your business!
        
        Regards,
        {EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')}
        """
        
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #10B981; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f8fafc; }}
                .footer {{ text-align: center; padding: 10px; color: #666; font-size: 12px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
                th {{ background-color: #e2e8f0; padding: 8px; text-align: left; }}
                td {{ padding: 8px; border-bottom: 1px solid #e2e8f0; }}
                .total {{ font-size: 18px; font-weight: bold; color: #10B981; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🧾 Invoice #{sale_id}</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{customer}</strong>,</p>
                    <p>Thank you for your purchase! Here is your invoice:</p>
                    
                    <p><strong>Date:</strong> {sale_date.strftime('%Y-%m-%d %H:%M')}</p>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>Product</th>
                                <th>Quantity</th>
                                <th>Unit Price</th>
                                <th>Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            {EmailTemplates._format_items_html(items)}
                        </tbody>
                    </table>
                    
                    <p class="total">Total Amount: {format_currency(total_amount)}</p>
                    
                    <p>Thank you for your business!</p>
                </div>
                <div class="footer">
                    <p>{EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')} - Smart Inventory Management</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return text_body, html_body
    
    @staticmethod
    def low_stock_alert_email(product_data):
        """Generate low stock alert email"""
        product_name = product_data.get('name', 'Unknown Product')
        current_stock = product_data.get('stock', 0)
        reorder_level = product_data.get('reorder_level', 0)
        category = product_data.get('category', 'N/A')
        
        text_body = f"""
        ⚠️ LOW STOCK ALERT
        
        Product: {product_name}
        Category: {category}
        Current Stock: {current_stock} units
        Reorder Level: {reorder_level} units
        Units Needed: {reorder_level - current_stock}
        
        Please reorder this product immediately to avoid stockout.
        """
        
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #EF4444; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #fef2f2; }}
                .footer {{ text-align: center; padding: 10px; color: #666; font-size: 12px; }}
                .alert {{ color: #EF4444; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>⚠️ LOW STOCK ALERT</h1>
                </div>
                <div class="content">
                    <h2>{product_name}</h2>
                    <p><strong>Category:</strong> {category}</p>
                    <p><strong>Current Stock:</strong> {current_stock} units</p>
                    <p><strong>Reorder Level:</strong> {reorder_level} units</p>
                    <p class="alert"><strong>Units Needed:</strong> {reorder_level - current_stock}</p>
                    <p>Please reorder this product immediately to avoid stockout.</p>
                </div>
                <div class="footer">
                    <p>{EMAIL_CONFIG.get('SENDER_NAME', 'Smart Inventory System')} - Smart Inventory Management</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return text_body, html_body
    
    @staticmethod
    def _format_items_text(items):
        """Format items as plain text"""
        if not items:
            return "  No items"
        
        lines = []
        for item in items:
            name = item.get('name', 'Unknown')
            qty = item.get('quantity', 0)
            price = item.get('unit_price', 0)
            total = qty * price
            lines.append(f"  - {name}: {qty} x {format_currency(price)} = {format_currency(total)}")
        
        return '\n'.join(lines)
    
    @staticmethod
    def _format_items_html(items):
        """Format items as HTML table rows"""
        if not items:
            return "<tr><td colspan='4'>No items</td></tr>"
        
        rows = []
        for item in items:
            name = item.get('name', 'Unknown')
            qty = item.get('quantity', 0)
            price = item.get('unit_price', 0)
            total = qty * price
            rows.append(f"""
                <tr>
                    <td>{name}</td>
                    <td>{qty}</td>
                    <td>{format_currency(price)}</td>
                    <td>{format_currency(total)}</td>
                </tr>
            """)
        
        return '\n'.join(rows)