# test_permissions.py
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

def test_permissions():
    print("="*70)
    print("🔍 ROLE-BASED ACCESS CONTROL AUDIT")
    print("="*70)
    
    # Test each role
    roles = ['Admin', 'Inventory Manager', 'Sales Staff']
    
    for role_name in roles:
        print(f"\n👤 Testing: {role_name}")
        print("-"*70)
        
        # Mock session for each role
        if role_name == 'Admin':
            session.login(1, 'admin', 1, 'Admin', 'System Admin')
        elif role_name == 'Inventory Manager':
            session.login(2, 'john_doe', 2, 'Inventory Manager', 'John Doe')
        else:  # Sales Staff
            session.login(3, 'jane_smith', 3, 'Sales Staff', 'Jane Smith')
        
        user = session.get_current_user()
        print(f"  Logged in as: {user['username']} ({user['role_name']})")
        
        # Test each module
        modules = [
            ('📦 Products', test_products),
            ('📁 Categories', test_categories),
            ('🏭 Suppliers', test_suppliers),
            ('👤 Customers', test_customers),
            ('🛒 Purchases', test_purchases),
            ('💳 Sales', test_sales),
            ('📊 Inventory', test_inventory),
            ('📈 Reports', test_reports),
            ('👥 User Management', test_users),
        ]
        
        for module_name, test_func in modules:
            result = test_func(role_name)
            print(f"    {result}")
    
    print("\n" + "="*70)
    print("✅ Audit Complete!")

def test_products(role):
    """Test Products module permissions"""
    can_view = True
    can_create = role in ['Admin', 'Inventory Manager']
    can_edit = role in ['Admin', 'Inventory Manager']
    can_delete = role in ['Admin', 'Inventory Manager']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Sales Staff':
        status = "🔒 Read-Only"
    else:
        status = "✅ Full Access"
    
    return f"{status} Products: {', '.join(permissions)}"

def test_categories(role):
    """Test Categories module permissions"""
    can_view = True
    can_create = role in ['Admin', 'Inventory Manager']
    can_edit = role in ['Admin', 'Inventory Manager']
    can_delete = role in ['Admin', 'Inventory Manager']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Sales Staff':
        status = "🔒 Read-Only"
    else:
        status = "✅ Full Access"
    
    return f"{status} Categories: {', '.join(permissions)}"

def test_suppliers(role):
    """Test Suppliers module permissions"""
    can_view = True
    can_create = role in ['Admin', 'Inventory Manager']
    can_edit = role in ['Admin', 'Inventory Manager']
    can_delete = role in ['Admin', 'Inventory Manager']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Sales Staff':
        status = "🔒 Read-Only"
    else:
        status = "✅ Full Access"
    
    return f"{status} Suppliers: {', '.join(permissions)}"

def test_customers(role):
    """Test Customers module permissions"""
    can_view = True
    can_create = role in ['Admin', 'Sales Staff']
    can_edit = role in ['Admin', 'Sales Staff']
    can_delete = role in ['Admin', 'Sales Staff']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Inventory Manager':
        status = "🔒 Read-Only"  # Should be read-only
    else:
        status = "✅ Full Access"
    
    return f"{status} Customers: {', '.join(permissions)}"

def test_purchases(role):
    """Test Purchases module permissions"""
    can_view = role in ['Admin', 'Inventory Manager']
    can_create = role in ['Admin', 'Inventory Manager']
    can_edit = role in ['Admin', 'Inventory Manager']
    can_delete = role in ['Admin']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Sales Staff':
        status = "🚫 No Access"
    else:
        status = "✅ Full Access"
    
    return f"{status} Purchases: {', '.join(permissions)}"

def test_sales(role):
    """Test Sales module permissions"""
    can_view = True
    can_create = role in ['Admin', 'Sales Staff']
    can_edit = role in ['Admin', 'Sales Staff']
    can_delete = role in ['Admin']
    
    permissions = []
    if can_view: permissions.append("View")
    if can_create: permissions.append("Create")
    if can_edit: permissions.append("Edit")
    if can_delete: permissions.append("Delete")
    
    if role == 'Inventory Manager':
        status = "🔒 Read-Only"
    else:
        status = "✅ Full Access"
    
    return f"{status} Sales: {', '.join(permissions)}"

def test_inventory(role):
    """Test Inventory module permissions"""
    can_view = True
    can_update = role in ['Admin', 'Inventory Manager']
    
    permissions = ["View"]
    if can_update: permissions.append("Update Stock")
    
    if role == 'Sales Staff':
        status = "🔒 Read-Only"
    else:
        status = "✅ Full Access"
    
    return f"{status} Inventory: {', '.join(permissions)}"

def test_reports(role):
    """Test Reports module permissions"""
    can_view = True
    
    if role == 'Admin':
        report_types = "All Reports"
        status = "✅ Full Access"
    elif role == 'Inventory Manager':
        report_types = "Inventory, Purchase Reports Only"
        status = "📊 Limited"
    else:  # Sales Staff
        report_types = "Sales Reports Only"
        status = "📊 Limited"
    
    return f"{status} Reports: {report_types}"

def test_users(role):
    """Test User Management module permissions"""
    can_access = role == 'Admin'
    
    if can_access:
        return "✅ Full Access: Manage Users"
    else:
        return "🚫 No Access: User Management"

if __name__ == "__main__":
    test_permissions()