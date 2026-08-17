# fix_admin.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db
from utils.helpers import hash_password, verify_password

def fix_admin():
    print("🔧 Fixing admin user...")
    
    # Check if admin exists
    query = "SELECT user_id, username, password_hash FROM users WHERE username = 'admin'"
    result = db.execute_query(query, fetch=True)
    
    if result and len(result) > 0:
        print(f"✅ Admin user found: {result[0]}")
        user_id = result[0][0]
        stored_hash = result[0][2]
        
        # Check if password is correct
        test_password = "admin123"
        if verify_password(test_password, stored_hash):
            print("✅ Password is correct!")
        else:
            print("❌ Password is incorrect, resetting...")
            # Reset password
            new_hash = hash_password("admin123")
            update_query = "UPDATE users SET password_hash = %s WHERE user_id = %s"
            db.execute_query(update_query, (new_hash, user_id))
            print("✅ Password reset to 'admin123'")
    else:
        print("❌ Admin user not found, creating...")
        
        # Check if roles exist
        role_query = "SELECT role_id FROM roles WHERE role_name = 'Admin'"
        role_result = db.execute_query(role_query, fetch=True)
        
        if not role_result:
            print("Creating roles...")
            roles = [
                ('Admin', 'Full system access'),
                ('Inventory Manager', 'Manage inventory'),
                ('Sales Staff', 'Process sales')
            ]
            for role_name, desc in roles:
                query = "INSERT INTO roles (role_name, description) VALUES (%s, %s)"
                db.execute_query(query, (role_name, desc))
            role_result = db.execute_query(role_query, fetch=True)
        
        admin_role_id = role_result[0][0]
        
        # Create admin user
        password_hash = hash_password("admin123")
        insert_query = """
            INSERT INTO users (username, password_hash, full_name, email, role_id) 
            VALUES (%s, %s, %s, %s, %s)
        """
        db.execute_query(insert_query, ('admin', password_hash, 'System Administrator', 'admin@system.com', admin_role_id))
        print("✅ Admin user created with password 'admin123'")
    
    # Verify
    verify_query = "SELECT user_id, username FROM users WHERE username = 'admin'"
    verify_result = db.execute_query(verify_query, fetch=True)
    if verify_result:
        print(f"✅ Admin user verified: {verify_result[0]}")

if __name__ == "__main__":
    fix_admin()