# models/sale.py
from database.db_connection import db
from datetime import datetime

class Sale:
    @staticmethod
    def create(customer_id, user_id, items):
        try:
            total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
            
            query = """
                INSERT INTO sales (customer_id, user_id, total_amount)
                VALUES (%s, %s, %s)
                RETURNING sale_id
            """
            result = db.execute_query(query, (customer_id, user_id, total_amount), fetch=True)
            sale_id = result[0][0] if result else None
            
            if not sale_id:
                return None
            
            for item in items:
                check_query = "SELECT quantity FROM inventory WHERE product_id = %s"
                stock = db.execute_query(check_query, (item['product_id'],), fetch_one=True)
                
                if not stock or stock[0] < item['quantity']:
                    raise Exception(f"Insufficient stock for product ID {item['product_id']}")
                
                query = """
                    INSERT INTO sales_details (sale_id, product_id, quantity, unit_price, total_price)
                    VALUES (%s, %s, %s, %s, %s)
                """
                total_price = item['quantity'] * item['unit_price']
                db.execute_query(query, (sale_id, item['product_id'], item['quantity'], item['unit_price'], total_price))
                
                query = """
                    UPDATE inventory 
                    SET quantity = quantity - %s, last_updated = CURRENT_TIMESTAMP
                    WHERE product_id = %s
                """
                db.execute_query(query, (item['quantity'], item['product_id']))
                
                query = """
                    INSERT INTO stock_movements (product_id, movement_type, quantity, reference_id, user_id)
                    VALUES (%s, 'OUT', %s, %s, %s)
                """
                db.execute_query(query, (item['product_id'], item['quantity'], sale_id, user_id))
            
            # ── Send email notification to customer ──────────────
            try:
                from utils.email_service import EmailService, EmailTemplates
                
                # Get customer email and name
                customer_query = "SELECT email, name FROM customers WHERE customer_id = %s"
                customer_data = db.execute_query(customer_query, (customer_id,), fetch_one=True)
                
                if customer_data and customer_data[0]:  # If customer has email
                    customer_email = customer_data[0]
                    customer_name = customer_data[1] or 'Valued Customer'
                    
                    # Prepare sale data
                    sale_data = {
                        'sale_id': sale_id,
                        'customer': customer_name,
                        'sale_date': datetime.now(),
                        'total_amount': total_amount,
                    }
                    
                    # Format items for email
                    email_items = []
                    for item in items:
                        product_query = "SELECT product_name FROM products WHERE product_id = %s"
                        product_result = db.execute_query(product_query, (item['product_id'],), fetch_one=True)
                        product_name = product_result[0] if product_result else 'Unknown Product'
                        
                        email_items.append({
                            'name': product_name,
                            'quantity': item['quantity'],
                            'unit_price': item['unit_price'],
                        })
                    
                    # Generate and send email
                    text_body, html_body = EmailTemplates.sales_invoice_email(sale_data, email_items)
                    
                    email_service = EmailService()
                    email_service.send_email(
                        to_email=customer_email,
                        subject=f"🧾 Invoice #{sale_id} - Thank you for your purchase",
                        body=text_body,
                        html_body=html_body
                    )
                    print(f"✅ Sales email sent to {customer_email}")
                    
            except Exception as e:
                print(f"⚠️ Failed to send sales email: {e}")
                # Don't fail the sale if email fails
            
            return sale_id
            
        except Exception as e:
            print(f"Error creating sale: {e}")
            db.connection.rollback()
            return None
    
    @staticmethod
    def get_all():
        query = """
            SELECT 
                s.sale_id, 
                s.sale_date, 
                COALESCE(c.name, 'Walk-in Customer') as customer_name,
                u.username as created_by, 
                s.total_amount
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.customer_id
            LEFT JOIN users u ON s.user_id = u.user_id
            ORDER BY s.sale_date DESC
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting sales: {e}")
            return []
    
    @staticmethod
    def get_by_id(sale_id):
        query = """
            SELECT 
                s.sale_id,
                s.sale_date,
                s.customer_id,
                s.user_id,
                s.total_amount,
                COALESCE(c.name, 'Walk-in Customer') as customer_name,
                u.username as created_by
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.customer_id
            LEFT JOIN users u ON s.user_id = u.user_id
            WHERE s.sale_id = %s
        """
        try:
            sale = db.execute_query(query, (sale_id,), fetch_one=True)
            
            if sale:
                query = """
                    SELECT 
                        sd.detail_id,
                        sd.sale_id,
                        sd.product_id,
                        sd.quantity,
                        sd.unit_price,
                        sd.total_price,
                        pr.product_name
                    FROM sales_details sd
                    JOIN products pr ON sd.product_id = pr.product_id
                    WHERE sd.sale_id = %s
                """
                details = db.execute_query(query, (sale_id,), fetch=True)
                return {'header': sale, 'details': details}
            return None
        except Exception as e:
            print(f"Error getting sale by ID: {e}")
            return None
    
    @staticmethod
    def get_sales_by_date(start_date, end_date):
        query = """
            SELECT 
                s.sale_id, 
                s.sale_date, 
                COALESCE(c.name, 'Walk-in Customer') as customer_name,
                u.username as created_by, 
                s.total_amount
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.customer_id
            LEFT JOIN users u ON s.user_id = u.user_id
            WHERE s.sale_date BETWEEN %s AND %s
            ORDER BY s.sale_date DESC
        """
        try:
            result = db.execute_query(query, (start_date, end_date), fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting sales by date: {e}")
            return []
    
    @staticmethod
    def get_today_sales():
        today = datetime.now().date()
        query = """
            SELECT COALESCE(SUM(total_amount), 0) as total_sales, COUNT(*) as sale_count
            FROM sales
            WHERE DATE(sale_date) = %s
        """
        try:
            result = db.execute_query(query, (today,), fetch_one=True)
            return result if result else (0, 0)
        except Exception as e:
            print(f"Error getting today's sales: {e}")
            return (0, 0)
    
    @staticmethod
    def get_monthly_sales():
        query = """
            SELECT DATE_TRUNC('month', sale_date) as month,
                   COALESCE(SUM(total_amount), 0) as total_sales
            FROM sales
            WHERE DATE_TRUNC('month', sale_date) = DATE_TRUNC('month', CURRENT_DATE)
            GROUP BY DATE_TRUNC('month', sale_date)
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else [(datetime.now().replace(day=1), 0)]
        except Exception as e:
            print(f"Error getting monthly sales: {e}")
            return [(datetime.now().replace(day=1), 0)]