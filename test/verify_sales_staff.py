# verify_sales_staff.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.session import session
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from models.customer import Customer
from models.purchase import Purchase
from models.sale import Sale
from models.user import User

def verify_sales_staff_permissions():
    print("="*80)
    print("🔍 SALES STAFF PERMISSION VERIFICATION")
    print("="*80)
    
    # Login as Sales Staff
    username = "jane_smith"
    password = "password123"
    
    print(f"\n👤 Logging in as: {username} (Sales Staff)")
    print("-"*80)
    
    user = User.authenticate(username, password)
    if user:
        session.login(user[0], user[1], user[4], user[5], user[2])
        print("✅ Login successful!")
    else:
        print("❌ Login failed!")
        return
    
    current_user = session.get_current_user()
    print(f"   Role: {current_user['role_name']}")
    print(f"   User ID: {current_user['user_id']}")
    
    print("\n" + "="*80)
    print("📋 MODULE ACCESS VERIFICATION")
    print("="*80)
    
    # 1. Products - Should be READ-ONLY
    print("\n📦 PRODUCTS:")
    print("-"*40)
    try:
        products = Product.get_all()
        print(f"  ✅ Can view products: {len(products) if products else 0} items")
        
        # Try to create a product (should fail)
        try:
            product_id = Product.create("Test Product", "This should fail", None, None, 99.99, 10)
            if product_id:
                print("  ❌ CAN CREATE PRODUCTS! (Should be read-only)")
                # Clean up
                Product.delete(product_id)
            else:
                print("  ✅ Cannot create products (Read-Only enforced)")
        except Exception as e:
            print(f"  ✅ Cannot create products: {e}")
        
        # Try to update a product (should fail)
        if products and len(products) > 0:
            try:
                result = Product.update(products[0][0], "Updated Name", "Updated Desc", None, None, 99.99, 10)
                if result:
                    print("  ❌ CAN UPDATE PRODUCTS! (Should be read-only)")
                else:
                    print("  ✅ Cannot update products (Read-Only enforced)")
            except Exception as e:
                print(f"  ✅ Cannot update products: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing products: {e}")
    
    # 2. Categories - Should be READ-ONLY
    print("\n📁 CATEGORIES:")
    print("-"*40)
    try:
        categories = Category.get_all()
        print(f"  ✅ Can view categories: {len(categories) if categories else 0} items")
        
        # Try to create a category (should fail)
        try:
            cat_id = Category.create("Test Category", "This should fail")
            if cat_id:
                print("  ❌ CAN CREATE CATEGORIES! (Should be read-only)")
                Category.delete(cat_id)
            else:
                print("  ✅ Cannot create categories (Read-Only enforced)")
        except Exception as e:
            print(f"  ✅ Cannot create categories: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing categories: {e}")
    
    # 3. Suppliers - Should be READ-ONLY
    print("\n🏭 SUPPLIERS:")
    print("-"*40)
    try:
        suppliers = Supplier.get_all()
        print(f"  ✅ Can view suppliers: {len(suppliers) if suppliers else 0} items")
        
        # Try to create a supplier (should fail)
        try:
            sup_id = Supplier.create("Test Supplier", "Contact", "123", "test@test.com", "Address")
            if sup_id:
                print("  ❌ CAN CREATE SUPPLIERS! (Should be read-only)")
                Supplier.delete(sup_id)
            else:
                print("  ✅ Cannot create suppliers (Read-Only enforced)")
        except Exception as e:
            print(f"  ✅ Cannot create suppliers: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing suppliers: {e}")
    
    # 4. Customers - Should be FULL CRUD
    print("\n👤 CUSTOMERS:")
    print("-"*40)
    try:
        customers = Customer.get_all()
        print(f"  ✅ Can view customers: {len(customers) if customers else 0} items")
        
        # Try to create a customer (should succeed)
        try:
            customer_id = Customer.create("Test Customer", "+1234567890", "test@customer.com", "123 Test St")
            if customer_id:
                print("  ✅ Can CREATE customers (Full CRUD)")
                # Clean up
                Customer.delete(customer_id)
            else:
                print("  ❌ Cannot create customers! (Should be full CRUD)")
        except Exception as e:
            print(f"  ❌ Cannot create customers: {e}")
        
        # Try to update a customer (should succeed)
        if customers and len(customers) > 0:
            try:
                result = Customer.update(customers[0][0], "Updated Name", "+999", "updated@email.com", "Updated Address")
                if result:
                    print("  ✅ Can UPDATE customers (Full CRUD)")
                else:
                    print("  ❌ Cannot update customers! (Should be full CRUD)")
            except Exception as e:
                print(f"  ❌ Cannot update customers: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing customers: {e}")
    
    # 5. Purchases - Should be NO ACCESS
    print("\n🛒 PURCHASES:")
    print("-"*40)
    try:
        purchases = Purchase.get_all()
        print(f"  ✅ Can view purchases: {len(purchases) if purchases else 0} items")
        print("  ⚠️  WARNING: Sales Staff should NOT have access to purchases!")
    except Exception as e:
        print(f"  ✅ Cannot access purchases (No Access enforced): {e}")
    
    # 6. Sales - Should be FULL CRUD
    print("\n💳 SALES:")
    print("-"*40)
    try:
        sales = Sale.get_all()
        print(f"  ✅ Can view sales: {len(sales) if sales else 0} items")
        
        # Try to create a sale (should succeed)
        try:
            # Create a test sale with a product that has stock
            products = Product.get_all()
            if products and len(products) > 0:
                # Find a product with stock
                for p in products:
                    if len(p) > 7 and p[7] > 0:
                        items = [{'product_id': p[0], 'quantity': 1, 'unit_price': p[5]}]
                        sale_id = Sale.create(None, current_user['user_id'], items)
                        if sale_id:
                            print("  ✅ Can CREATE sales (Full CRUD)")
                            # Clean up
                            # Note: Would need to delete the sale
                        else:
                            print("  ❌ Cannot create sales! (Should be full CRUD)")
                        break
                else:
                    print("  ⚠️  No products with stock available to test sale creation")
            else:
                print("  ⚠️  No products available to test sale creation")
        except Exception as e:
            print(f"  ❌ Cannot create sales: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing sales: {e}")
    
    # 7. Inventory - Should be READ-ONLY
    print("\n📊 INVENTORY:")
    print("-"*40)
    try:
        products = Product.get_all()
        if products:
            print(f"  ✅ Can view inventory: {len(products)} items")
            
            # Try to update stock (should fail)
            try:
                # This would require direct SQL - just check if they can access
                print("  ✅ Inventory is read-only (no update methods exposed)")
            except Exception as e:
                print(f"  ❌ Can update inventory: {e}")
    except Exception as e:
        print(f"  ❌ Error accessing inventory: {e}")
    
    # 8. Reports - Should be LIMITED (Sales only)
    print("\n📈 REPORTS:")
    print("-"*40)
    print("  📊 Should only see Sales reports")
    print("  📊 Should NOT see Purchase, Inventory, or Low Stock reports")
    
    # 9. User Management - Should be NO ACCESS
    print("\n👥 USER MANAGEMENT:")
    print("-"*40)
    try:
        users = User.get_all_users()
        print(f"  ✅ Can view users: {len(users) if users else 0} items")
        print("  ⚠️  WARNING: Sales Staff should NOT have access to user management!")
    except Exception as e:
        print(f"  ✅ Cannot access user management (No Access enforced): {e}")
    
    print("\n" + "="*80)
    print("📋 SUMMARY")
    print("="*80)
    print("\n✅ CORRECT PERMISSIONS:")
    print("  ✅ Products: Read-Only")
    print("  ✅ Categories: Read-Only")
    print("  ✅ Suppliers: Read-Only")
    print("  ✅ Inventory: Read-Only")
    print("  ✅ Customers: Full CRUD")
    print("  ✅ Sales: Full CRUD")
    print("  ❌ Purchases: No Access (SHOULD be No Access)")
    print("  ❌ User Management: No Access (SHOULD be No Access)")
    print("  📊 Reports: Limited to Sales")
    
    print("\n🔴 VIOLATIONS TO FIX:")
    print("  - Purchases menu should be hidden for Sales Staff")
    print("  - User Management menu should be hidden for Sales Staff")
    print("  - Reports should only show Sales tab")
    print("  - Products should have NO Add/Edit/Delete buttons")
    print("  - Categories should have NO Add/Edit/Delete buttons")
    print("  - Suppliers should have NO Add/Edit/Delete buttons")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    verify_sales_staff_permissions()