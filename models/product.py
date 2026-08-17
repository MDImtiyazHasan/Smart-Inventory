# models/product.py
from database.db_connection import db

class Product:
    @staticmethod
    def create(product_name, description, category_id, supplier_id, unit_price, reorder_level):
        """Create a new product with duplicate check"""
        
        # Check if product with same name already exists
        check_query = "SELECT product_id, product_name FROM products WHERE LOWER(product_name) = LOWER(%s)"
        existing = db.execute_query(check_query, (product_name,), fetch=True)
        
        if existing and len(existing) > 0:
            print(f"⚠️ Product '{product_name}' already exists (ID: {existing[0][0]})")
            return None
        
        query = """
            INSERT INTO products (product_name, description, category_id, supplier_id, unit_price, reorder_level)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING product_id
        """
        try:
            result = db.execute_query(query, (product_name, description, category_id, supplier_id, unit_price, reorder_level), fetch=True)
            product_id = result[0][0] if result else None
            
            # Initialize inventory for this product
            if product_id:
                inv_query = """
                    INSERT INTO inventory (product_id, quantity)
                    VALUES (%s, 0)
                """
                db.execute_query(inv_query, (product_id,))
                print(f"✅ Product created with ID: {product_id}")
            
            return product_id
        except Exception as e:
            print(f"Error creating product: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def get_all():
        """Get all products with inventory info"""
        query = """
            SELECT p.product_id, p.product_name, p.description, 
                   c.category_name, s.name as supplier_name,
                   p.unit_price, p.reorder_level, 
                   COALESCE(i.quantity, 0) as stock_quantity
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN inventory i ON p.product_id = i.product_id
            ORDER BY p.product_name
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting products: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_by_id(product_id):
        """Get product by ID"""
        query = """
            SELECT p.*, c.category_name, s.name as supplier_name,
                   COALESCE(i.quantity, 0) as stock_quantity
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN inventory i ON p.product_id = i.product_id
            WHERE p.product_id = %s
        """
        try:
            result = db.execute_query(query, (product_id,), fetch_one=True)
            return result
        except Exception as e:
            print(f"Error getting product by ID: {e}")
            return None
    
    @staticmethod
    def update(product_id, product_name, description, category_id, supplier_id, unit_price, reorder_level):
        """Update product with duplicate check"""
        
        # Check if another product with the same name exists
        check_query = """
            SELECT product_id, product_name 
            FROM products 
            WHERE LOWER(product_name) = LOWER(%s) 
            AND product_id != %s
        """
        existing = db.execute_query(check_query, (product_name, product_id), fetch=True)
        
        if existing and len(existing) > 0:
            print(f"⚠️ Product '{product_name}' already exists (ID: {existing[0][0]})")
            return None
        
        query = """
            UPDATE products 
            SET product_name = %s, description = %s, category_id = %s, 
                supplier_id = %s, unit_price = %s, reorder_level = %s
            WHERE product_id = %s
        """
        try:
            result = db.execute_query(query, (product_name, description, category_id, supplier_id, unit_price, reorder_level, product_id))
            print(f"✅ Product ID {product_id} updated successfully")
            return result
        except Exception as e:
            print(f"Error updating product: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def delete(product_id):
        """Delete product (only if no references exist)"""
        try:
            # Check if product has references
            check_query = "SELECT COUNT(*) FROM purchase_details WHERE product_id = %s"
            result = db.execute_query(check_query, (product_id,), fetch_one=True)
            purchase_count = result[0] if result else 0
            
            check_query = "SELECT COUNT(*) FROM sales_details WHERE product_id = %s"
            result = db.execute_query(check_query, (product_id,), fetch_one=True)
            sales_count = result[0] if result else 0
            
            if purchase_count > 0 or sales_count > 0:
                print(f"⚠️ Product has {purchase_count} purchase and {sales_count} sale references")
                return None
            
            # Delete inventory first
            query = "DELETE FROM inventory WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # Delete stock movements
            query = "DELETE FROM stock_movements WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # Finally delete the product
            query = "DELETE FROM products WHERE product_id = %s"
            return db.execute_query(query, (product_id,))
            
        except Exception as e:
            print(f"Error deleting product: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def delete_cascade(product_id):
        """Delete product and all associated records (cascade)"""
        try:
            # 1. Delete from stock_movements
            query = "DELETE FROM stock_movements WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # 2. Delete from inventory
            query = "DELETE FROM inventory WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # 3. Delete from purchase_details
            query = "DELETE FROM purchase_details WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # 4. Delete from sales_details
            query = "DELETE FROM sales_details WHERE product_id = %s"
            db.execute_query(query, (product_id,))
            
            # 5. Finally delete the product
            query = "DELETE FROM products WHERE product_id = %s"
            result = db.execute_query(query, (product_id,))
            print(f"✅ Product ID {product_id} and all associated records deleted")
            return result
            
        except Exception as e:
            print(f"Error deleting product with cascade: {e}")
            import traceback
            traceback.print_exc()
            db.connection.rollback()
            return None
    
    @staticmethod
    def search(search_term):
        """Search products by name or description"""
        query = """
            SELECT p.product_id, p.product_name, p.description, 
                   c.category_name, s.name as supplier_name,
                   p.unit_price, p.reorder_level, 
                   COALESCE(i.quantity, 0) as stock_quantity
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            LEFT JOIN inventory i ON p.product_id = i.product_id
            WHERE p.product_name ILIKE %s OR p.description ILIKE %s
            ORDER BY p.product_name
        """
        try:
            search_pattern = f"%{search_term}%"
            result = db.execute_query(query, (search_pattern, search_pattern), fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error searching products: {e}")
            return []
    
    @staticmethod
    def get_low_stock():
        """Get products with low stock"""
        query = """
            SELECT p.product_id, p.product_name, 
                   COALESCE(i.quantity, 0) as stock_quantity,
                   p.reorder_level
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
            WHERE COALESCE(i.quantity, 0) < p.reorder_level
            ORDER BY stock_quantity ASC
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting low stock: {e}")
            return []

    @staticmethod
    def check_duplicate(product_name, exclude_id=None):
        """Check if a product with the same name exists"""
        if exclude_id:
            query = """
                SELECT product_id, product_name 
                FROM products 
                WHERE LOWER(product_name) = LOWER(%s) 
                AND product_id != %s
            """
            result = db.execute_query(query, (product_name, exclude_id), fetch=True)
        else:
            query = """
                SELECT product_id, product_name 
                FROM products 
                WHERE LOWER(product_name) = LOWER(%s)
            """
            result = db.execute_query(query, (product_name,), fetch=True)
        
        return result if result else None