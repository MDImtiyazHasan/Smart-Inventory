# check_data.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db

def check_data():
    print("="*60)
    print("📊 DATABASE STATUS CHECK")
    print("="*60)
    
    queries = [
        ("👥 Users", "SELECT COUNT(*) FROM users"),
        ("📁 Categories", "SELECT COUNT(*) FROM categories"),
        ("🏭 Suppliers", "SELECT COUNT(*) FROM suppliers"),
        ("👤 Customers", "SELECT COUNT(*) FROM customers"),
        ("📦 Products", "SELECT COUNT(*) FROM products"),
        ("📊 Inventory", "SELECT COUNT(*) FROM inventory"),
        ("🛒 Purchases", "SELECT COUNT(*) FROM purchases"),
        ("💳 Sales", "SELECT COUNT(*) FROM sales"),
    ]
    
    for label, query in queries:
        try:
            result = db.execute_query(query, fetch=True)
            count = result[0][0] if result else 0
            status = "✅" if count > 0 else "❌"
            print(f"  {status} {label}: {count}")
        except Exception as e:
            print(f"  ❌ {label}: Error - {e}")
    
    print("="*60)
    
    # Show sample data if exists
    print("\n📋 Sample Products (if any):")
    try:
        query = "SELECT product_id, product_name, unit_price FROM products LIMIT 5"
        products = db.execute_query(query, fetch=True)
        if products:
            for p in products:
                print(f"  {p[0]}. {p[1]} - ${p[2]}")
        else:
            print("  No products found!")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n📊 Sample Inventory (if any):")
    try:
        query = """
            SELECT p.product_name, i.quantity 
            FROM inventory i 
            JOIN products p ON i.product_id = p.product_id 
            LIMIT 5
        """
        inventory = db.execute_query(query, fetch=True)
        if inventory:
            for inv in inventory:
                print(f"  {inv[0]}: {inv[1]} units")
        else:
            print("  No inventory found!")
    except Exception as e:
        print(f"  Error: {e}")

if __name__ == "__main__":
    check_data()