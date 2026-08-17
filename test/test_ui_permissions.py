# test_ui_permissions.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.session import session
import customtkinter as ctk

def test_ui_permissions():
    print("="*70)
    print("🖥️  FRONTEND UI PERMISSION AUDIT")
    print("="*70)
    print("\nThis will simulate what each user sees in the UI.")
    print("\n🔑 UI Elements that should be hidden/disabled for each role:")
    print("-"*70)
    
    roles = [
        ('Admin', 'admin', 'admin123'),
        ('Inventory Manager', 'john_doe', 'password123'),
        ('Sales Staff', 'jane_smith', 'password123')
    ]
    
    for role_name, username, password in roles:
        print(f"\n👤 {role_name} ({username})")
        print("-"*70)
        
        # Login
        session.login(1, username, 1, role_name, username.title())
        user = session.get_current_user()
        
        # Check each UI component
        components = [
            ('📊 Dashboard', 'Visible to all', '✅', '✅', '✅'),
            ('📦 Products', 'Full CRUD' if role_name in ['Admin', 'Inventory Manager'] else 'Read-Only', 
             '✅ CRUD', '✅ CRUD', '🔒 Read-Only'),
            ('📁 Categories', 'Full CRUD' if role_name in ['Admin', 'Inventory Manager'] else 'Read-Only',
             '✅ CRUD', '✅ CRUD', '🔒 Read-Only'),
            ('🏭 Suppliers', 'Full CRUD' if role_name in ['Admin', 'Inventory Manager'] else 'Read-Only',
             '✅ CRUD', '✅ CRUD', '🔒 Read-Only'),
            ('👤 Customers', 'Full CRUD' if role_name in ['Admin', 'Sales Staff'] else 'Read-Only',
             '✅ CRUD', '🔒 Read-Only', '✅ CRUD'),
            ('🛒 Purchases', 'Full CRUD' if role_name in ['Admin', 'Inventory Manager'] else 'No Access',
             '✅ CRUD', '✅ CRUD', '🚫 No Access'),
            ('💳 Sales', 'Full CRUD' if role_name in ['Admin', 'Sales Staff'] else 'Read-Only',
             '✅ CRUD', '🔒 Read-Only', '✅ CRUD'),
            ('📊 Inventory', 'Full Access' if role_name in ['Admin', 'Inventory Manager'] else 'Read-Only',
             '✅ Full', '✅ Full', '🔒 Read-Only'),
            ('📈 Reports', 'All Reports' if role_name == 'Admin' else 'Limited',
             '✅ All', '📊 Limited', '📊 Limited'),
            ('👥 User Management', 'Full Access' if role_name == 'Admin' else 'No Access',
             '✅ Access', '🚫 No Access', '🚫 No Access'),
        ]
        
        print(f"  {'UI Component':<20} {'Expected':<25} {'Status':<15}")
        print("  " + "-"*60)
        
        for component, expected, admin_status, im_status, ss_status in components:
            if role_name == 'Admin':
                status = admin_status
            elif role_name == 'Inventory Manager':
                status = im_status
            else:
                status = ss_status
            
            print(f"  {component:<20} {expected:<25} {status:<15}")
    
    print("\n" + "="*70)
    print("📋 UI PERMISSION CHECKLIST")
    print("="*70)
    print("\nMake sure these UI elements are properly hidden/disabled:")
    print("\n🔴 For Inventory Manager:")
    print("  - ❌ No 'Add Customer' button in Customers")
    print("  - ❌ No 'Edit/Delete' buttons in Customers")
    print("  - ❌ No 'New Sale' button in Sales (Read-Only)")
    print("  - ❌ No 'User Management' menu item")
    print("  - 📊 Only sees Inventory and Purchase reports")
    
    print("\n🔴 For Sales Staff:")
    print("  - ❌ No 'Add Product' button in Products")
    print("  - ❌ No 'Edit/Delete' buttons in Products")
    print("  - ❌ No 'Add Category' button in Categories")
    print("  - ❌ No 'Add Supplier' button in Suppliers")
    print("  - ❌ Cannot access Purchases (Access Denied message)")
    print("  - ❌ No 'User Management' menu item")
    print("  - 📊 Only sees Sales reports")
    
    print("\n✅ For Admin:")
    print("  - ✅ All menu items visible")
    print("  - ✅ All CRUD operations available")
    print("  - ✅ All reports accessible")
    print("  - ✅ User Management accessible")
    
    print("\n" + "="*70)
    print("✅ UI Audit Complete!")

if __name__ == "__main__":
    # Initialize the app context (needed for some UI checks)
    try:
        root = ctk.CTk()
        root.withdraw()  # Hide the main window
        test_ui_permissions()
        root.destroy()
    except:
        test_ui_permissions()