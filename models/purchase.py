# models/purchase.py
from database.db_connection import db
from datetime import datetime

class Purchase:
    @staticmethod
    def create(supplier_id, user_id, items):
        """Create a new purchase with email notification"""
        try:
            total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
            
            # Insert purchase header
            query = """
                INSERT INTO purchases (supplier_id, user_id, total_amount)
                VALUES (%s, %s, %s)
                RETURNING purchase_id
            """
            result = db.execute_query(query, (supplier_id, user_id, total_amount), fetch=True)
            purchase_id = result[0][0] if result else None
            
            if not purchase_id:
                return None
            
            # Insert purchase details and update inventory
            for item in items:
                query = """
                    INSERT INTO purchase_details (purchase_id, product_id, quantity, unit_price, total_price)
                    VALUES (%s, %s, %s, %s, %s)
                """
                total_price = item['quantity'] * item['unit_price']
                db.execute_query(query, (purchase_id, item['product_id'], item['quantity'], item['unit_price'], total_price))
                
                query = """
                    UPDATE inventory 
                    SET quantity = quantity + %s, last_updated = CURRENT_TIMESTAMP
                    WHERE product_id = %s
                """
                db.execute_query(query, (item['quantity'], item['product_id']))
                
                query = """
                    INSERT INTO stock_movements (product_id, movement_type, quantity, reference_id, user_id)
                    VALUES (%s, 'IN', %s, %s, %s)
                """
                db.execute_query(query, (item['product_id'], item['quantity'], purchase_id, user_id))
            
            # ── Send email notification to supplier ──────────────
            try:
                from utils.email_service import EmailService, EmailTemplates
                
                # Get supplier email and name
                supplier_query = "SELECT email, name FROM suppliers WHERE supplier_id = %s"
                supplier_data = db.execute_query(supplier_query, (supplier_id,), fetch_one=True)
                
                if supplier_data and supplier_data[0]:  # If supplier has email
                    supplier_email = supplier_data[0]
                    supplier_name = supplier_data[1] or 'Supplier'
                    
                    # Prepare purchase data
                    purchase_data = {
                        'purchase_id': purchase_id,
                        'supplier': supplier_name,
                        'purchase_date': datetime.now(),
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
                    text_body, html_body = EmailTemplates.purchase_order_email(purchase_data, email_items)
                    
                    email_service = EmailService()
                    email_service.send_email(
                        to_email=supplier_email,
                        subject=f"📦 Purchase Order #{purchase_id} - Confirmation",
                        body=text_body,
                        html_body=html_body
                    )
                    print(f"✅ Purchase email sent to {supplier_email}")
                    
            except Exception as e:
                print(f"⚠️ Failed to send purchase email: {e}")
                # Don't fail the purchase if email fails
            
            return purchase_id
            
        except Exception as e:
            print(f"Error creating purchase: {e}")
            db.connection.rollback()
            return None
    
    @staticmethod
    def get_all():
        query = """
            SELECT 
                p.purchase_id, 
                p.purchase_date, 
                s.name as supplier_name,
                u.username as created_by, 
                p.total_amount
            FROM purchases p
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN users u ON p.user_id = u.user_id
            ORDER BY p.purchase_date DESC
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting purchases: {e}")
            return []
    
    @staticmethod
    def get_by_id(purchase_id):
        query = """
            SELECT 
                p.purchase_id,
                p.purchase_date,
                p.supplier_id,
                p.user_id,
                p.total_amount,
                s.name as supplier_name,
                u.username as created_by
            FROM purchases p
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN users u ON p.user_id = u.user_id
            WHERE p.purchase_id = %s
        """
        try:
            purchase = db.execute_query(query, (purchase_id,), fetch_one=True)
            
            if purchase:
                query = """
                    SELECT 
                        pd.detail_id,
                        pd.purchase_id,
                        pd.product_id,
                        pd.quantity,
                        pd.unit_price,
                        pd.total_price,
                        pr.product_name
                    FROM purchase_details pd
                    JOIN products pr ON pd.product_id = pr.product_id
                    WHERE pd.purchase_id = %s
                """
                details = db.execute_query(query, (purchase_id,), fetch=True)
                return {'header': purchase, 'details': details}
            return None
        except Exception as e:
            print(f"Error getting purchase by ID: {e}")
            return None
    
    @staticmethod
    def get_purchases_by_date(start_date, end_date):
        query = """
            SELECT p.purchase_id, p.purchase_date, s.name as supplier_name,
                   u.username as created_by, p.total_amount
            FROM purchases p
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN users u ON p.user_id = u.user_id
            WHERE p.purchase_date BETWEEN %s AND %s
            ORDER BY p.purchase_date DESC
        """
        try:
            result = db.execute_query(query, (start_date, end_date), fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting purchases by date: {e}")
            return []