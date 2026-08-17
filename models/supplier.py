# models/supplier.py
from database.db_connection import db

class Supplier:
    @staticmethod
    def create(name, contact_person, phone, email, address):
        """Create a new supplier"""
        query = """
            INSERT INTO suppliers (name, contact_person, phone, email, address)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING supplier_id
        """
        try:
            result = db.execute_query(query, (name, contact_person, phone, email, address), fetch=True)
            return result[0][0] if result else None
        except Exception as e:
            print(f"Error creating supplier: {e}")
            return None
    
    @staticmethod
    def get_all():
        """Get all suppliers"""
        query = "SELECT supplier_id, name, contact_person, phone, email, address FROM suppliers ORDER BY name"
        return db.execute_query(query, fetch=True)
    
    @staticmethod
    def get_by_id(supplier_id):
        """Get supplier by ID"""
        query = "SELECT supplier_id, name, contact_person, phone, email, address FROM suppliers WHERE supplier_id = %s"
        return db.execute_query(query, (supplier_id,), fetch_one=True)
    
    @staticmethod
    def update(supplier_id, name, contact_person, phone, email, address):
        """Update supplier"""
        query = """
            UPDATE suppliers 
            SET name = %s, contact_person = %s, phone = %s, email = %s, address = %s
            WHERE supplier_id = %s
        """
        return db.execute_query(query, (name, contact_person, phone, email, address, supplier_id))
    
    @staticmethod
    def search(search_term):
        """Search suppliers by name"""
        query = """
            SELECT supplier_id, name, contact_person, phone, email, address 
            FROM suppliers 
            WHERE name ILIKE %s OR contact_person ILIKE %s
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        return db.execute_query(query, (search_pattern, search_pattern), fetch=True)

    # ─── FIXED CASCADE DELETE METHOD ─────────────────────────────
    @staticmethod
    def delete_cascade(supplier_id):
        """Delete supplier and ALL associated records (products, purchases, sales)"""
        try:
            print(f"🗑️ Starting cascade delete for supplier ID {supplier_id}")
            
            # Step 1: Get all product IDs for this supplier
            products = db.execute_query(
                "SELECT product_id FROM products WHERE supplier_id = %s", 
                (supplier_id,), 
                fetch=True
            )
            product_ids = [p[0] for p in products] if products else []
            print(f"📦 Found {len(product_ids)} product(s) for this supplier")
            
            # Step 2: For each product, delete ALL associated records
            for product_id in product_ids:
                # Delete sales_details for this product
                db.execute_query("DELETE FROM sales_details WHERE product_id = %s", (product_id,))
                
                # Delete purchase_details for this product
                db.execute_query("DELETE FROM purchase_details WHERE product_id = %s", (product_id,))
                
                # Delete stock_movements for this product
                db.execute_query("DELETE FROM stock_movements WHERE product_id = %s", (product_id,))
                
                # Delete from inventory
                db.execute_query("DELETE FROM inventory WHERE product_id = %s", (product_id,))
                
                # Finally delete the product
                db.execute_query("DELETE FROM products WHERE product_id = %s", (product_id,))
            
            print(f"✅ Deleted {len(product_ids)} product(s) and their records")
            
            # Step 3: Get all purchase IDs that reference this supplier directly
            purchases = db.execute_query(
                "SELECT purchase_id FROM purchases WHERE supplier_id = %s",
                (supplier_id,),
                fetch=True
            )
            purchase_ids = [p[0] for p in purchases] if purchases else []
            print(f"🛒 Found {len(purchase_ids)} purchase(s) for this supplier")
            
            # Step 4: Delete purchase records
            for purchase_id in purchase_ids:
                # Delete purchase_details first
                db.execute_query("DELETE FROM purchase_details WHERE purchase_id = %s", (purchase_id,))
                # Delete the purchase
                db.execute_query("DELETE FROM purchases WHERE purchase_id = %s", (purchase_id,))
            
            print(f"✅ Deleted {len(purchase_ids)} purchase(s) and their records")
            
            # Step 5: Finally delete the supplier
            db.execute_query("DELETE FROM suppliers WHERE supplier_id = %s", (supplier_id,))
            
            print(f"✅ Supplier ID {supplier_id} deleted successfully with all associated records")
            return True
            
        except Exception as e:
            print(f"❌ Error deleting supplier with cascade: {e}")
            import traceback
            traceback.print_exc()
            db.connection.rollback()
            return False

    # ─── ORIGINAL DELETE METHOD ─────────────────────────────────
    @staticmethod
    def delete(supplier_id):
        """Legacy delete - uses cascade delete"""
        return Supplier.delete_cascade(supplier_id)