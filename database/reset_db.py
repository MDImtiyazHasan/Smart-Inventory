# reset_db.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db

def reset_database():
    print("=" * 60)
    print("🗑️  Resetting Database")
    print("=" * 60)
    
    tables = [
        'stock_movements',
        'sales_details',
        'sales',
        'purchase_details',
        'purchases',
        'inventory',
        'products',
        'customers',
        'suppliers',
        'categories'
    ]
    
    for table in tables:
        try:
            db.execute_query(f"TRUNCATE TABLE {table} CASCADE;")
            print(f"  ✅ Truncated: {table}")
        except Exception as e:
            print(f"  ⚠️ Could not truncate {table}: {e}")
    
    print("=" * 60)
    print("✅ Database reset complete!")
    print("=" * 60)

if __name__ == "__main__":
    confirm = input("⚠️  This will delete ALL data. Are you sure? (yes/no): ")
    if confirm.lower() == 'yes':
        reset_database()
    else:
        print("❌ Cancelled")