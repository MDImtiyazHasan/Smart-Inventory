# test_activity.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db
from datetime import datetime

print("=" * 60)
print("🔍 Testing Recent Activity Queries")
print("=" * 60)

# ── Test Sales Query ──────────────────────────────────────────
print("\n📊 Testing Sales Query:")
sales_query = """
    SELECT 
        s.sale_id, 
        s.sale_date, 
        COALESCE(c.name, 'Walk-in Customer') as customer_name,
        s.total_amount
    FROM sales s
    LEFT JOIN customers c ON s.customer_id = c.customer_id
    ORDER BY s.sale_date DESC
    LIMIT 2
"""
sales = db.execute_query(sales_query, fetch=True)
print(f"Found {len(sales) if sales else 0} recent sales:")
if sales:
    for sale in sales:
        print(f"  ID: {sale[0]}, Date: {sale[1]}, Customer: {sale[2]}, Amount: {sale[3]}")
else:
    print("  No sales found!")

# ── Test Purchases Query ──────────────────────────────────────
print("\n📊 Testing Purchases Query:")
purchases_query = """
    SELECT 
        p.purchase_id, 
        p.purchase_date, 
        s.name as supplier_name,
        p.total_amount
    FROM purchases p
    LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
    ORDER BY p.purchase_date DESC
    LIMIT 2
"""
purchases = db.execute_query(purchases_query, fetch=True)
print(f"Found {len(purchases) if purchases else 0} recent purchases:")
if purchases:
    for purchase in purchases:
        print(f"  ID: {purchase[0]}, Date: {purchase[1]}, Supplier: {purchase[2]}, Amount: {purchase[3]}")
else:
    print("  No purchases found!")

# ── Test Customers Query ──────────────────────────────────────
print("\n📊 Testing Customers Query:")
customers_query = """
    SELECT 
        customer_id, 
        name, 
        created_at
    FROM customers 
    ORDER BY created_at DESC, customer_id DESC
    LIMIT 2
"""
customers = db.execute_query(customers_query, fetch=True)
print(f"Found {len(customers) if customers else 0} recent customers:")
if customers:
    for customer in customers:
        print(f"  ID: {customer[0]}, Name: {customer[1]}, Created: {customer[2]}")
else:
    print("  No customers found!")

print("\n" + "=" * 60)