# models/category.py
from database.db_connection import db
import hashlib

# Predefined color palette
CATEGORY_COLORS = [
    "#3B82F6",  # Blue
    "#10B981",  # Green
    "#F59E0B",  # Amber
    "#8B5CF6",  # Purple
    "#EF4444",  # Red
    "#14B8A6",  # Teal
    "#F97316",  # Orange
    "#EC4899",  # Pink
    "#6366F1",  # Indigo
    "#84CC16",  # Lime
    "#06B6D4",  # Cyan
    "#F472B6",  # Pink-400
    "#8B5CF6",  # Violet
    "#FBBF24",  # Golden
    "#34D399",  # Emerald
]

class Category:
    @staticmethod
    def get_next_color():
        """Get next color from palette for new category"""
        try:
            query = "SELECT color FROM categories WHERE color IS NOT NULL"
            existing = db.execute_query(query, fetch=True)
            used_colors = [c[0] for c in existing] if existing else []
            
            for color in CATEGORY_COLORS:
                if color not in used_colors:
                    return color
        except Exception as e:
            print(f"Error getting next color: {e}")
        
        # Fallback: generate from hash
        return Category._generate_hash_color(str(len(used_colors) if 'used_colors' in locals() else 0))
    
    @staticmethod
    def _generate_hash_color(text):
        """Generate color from hash"""
        hash_obj = hashlib.md5(text.encode())
        return f"#{hash_obj.hexdigest()[:6]}"
    
    @staticmethod
    def create(category_name, description):
        """Create a new category with auto-color"""
        color = Category.get_next_color()
        query = """
            INSERT INTO categories (category_name, description, color)
            VALUES (%s, %s, %s)
            RETURNING category_id
        """
        try:
            result = db.execute_query(query, (category_name, description, color), fetch=True)
            return result[0][0] if result else None
        except Exception as e:
            print(f"Error creating category: {e}")
            return None
    
    @staticmethod
    def get_all():
        """Get all categories with colors"""
        query = "SELECT category_id, category_name, description, color FROM categories ORDER BY category_name"
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting categories: {e}")
            return []
    
    @staticmethod
    def get_by_id(category_id):
        """Get category by ID"""
        query = "SELECT category_id, category_name, description, color FROM categories WHERE category_id = %s"
        try:
            return db.execute_query(query, (category_id,), fetch_one=True)
        except Exception as e:
            print(f"Error getting category by ID: {e}")
            return None
    
    @staticmethod
    def update(category_id, category_name, description):
        """Update category (keep existing color)"""
        query = """
            UPDATE categories 
            SET category_name = %s, description = %s
            WHERE category_id = %s
        """
        try:
            return db.execute_query(query, (category_name, description, category_id))
        except Exception as e:
            print(f"Error updating category: {e}")
            return None
    
    @staticmethod
    def delete(category_id):
        """Delete category"""
        query = "DELETE FROM categories WHERE category_id = %s"
        try:
            return db.execute_query(query, (category_id,))
        except Exception as e:
            print(f"Error deleting category: {e}")
            return None
    
    @staticmethod
    def get_product_count(category_id):
        """Get number of products in a category"""
        query = """
            SELECT COUNT(*) 
            FROM products 
            WHERE category_id = %s
        """
        try:
            result = db.execute_query(query, (category_id,), fetch_one=True)
            return result[0] if result else 0
        except Exception as e:
            print(f"Error getting product count: {e}")
            return 0
    
    @staticmethod
    def check_duplicate(category_name, exclude_id=None):
        """Check if category name already exists"""
        try:
            if exclude_id:
                query = """
                    SELECT category_id 
                    FROM categories 
                    WHERE LOWER(category_name) = LOWER(%s) 
                    AND category_id != %s
                """
                result = db.execute_query(query, (category_name, exclude_id), fetch=True)
            else:
                query = """
                    SELECT category_id 
                    FROM categories 
                    WHERE LOWER(category_name) = LOWER(%s)
                """
                result = db.execute_query(query, (category_name,), fetch=True)
            return result and len(result) > 0
        except Exception as e:
            print(f"Error checking duplicate: {e}")
            return False