# debug_activity.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.sale import Sale
from models.purchase import Purchase
from models.customer import Customer

print("=" * 60)
print("🔍 Debugging Recent Activity Data")
print("=" * 60)

print("\n📊 Sales data:")
sales = Sale.get_all()
if sales:
    print(f"Found {len(sales)} sales")
    for i, sale in enumerate(sales[:5]):
        print(f"  Sale {i+1}: {sale}")
        print(f"    - sale_date: {sale[1] if len(sale) > 1 else 'N/A'}")
        print(f"    - created_at: {sale[5] if len(sale) > 5 else 'N/A'}")
else:
    print("No sales found")

print("\n📊 Purchases data:")
purchases = Purchase.get_all()
if purchases:
    print(f"Found {len(purchases)} purchases")
    for i, purchase in enumerate(purchases[:5]):
        print(f"  Purchase {i+1}: {purchase}")
        print(f"    - purchase_date: {purchase[1] if len(purchase) > 1 else 'N/A'}")
        print(f"    - created_at: {purchase[5] if len(purchase) > 5 else 'N/A'}")
else:
    print("No purchases found")

print("\n📊 Customers data:")
customers = Customer.get_all()
if customers:
    print(f"Found {len(customers)} customers")
    for i, customer in enumerate(customers[:5]):
        print(f"  Customer {i+1}: {customer}")
        print(f"    - created_at: {customer[5] if len(customer) > 5 else 'N/A'}")
else:
    print("No customers found")

print("\n" + "=" * 60)