# main.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from views.login_window import LoginWindow
from database.db_connection import db
from models.user import User

def initialize_database():
    try:
        query = "SELECT COUNT(*) FROM roles"
        result = db.execute_query(query, fetch=True)
        
        if not result or result[0][0] == 0:
            print("🌱 Initializing database...")
            roles = [
                ('Admin', 'Full system access'),
                ('Inventory Manager', 'Manage inventory'),
                ('Sales Staff', 'Process sales')
            ]
            for role_name, desc in roles:
                query = "INSERT INTO roles (role_name, description) VALUES (%s, %s)"
                db.execute_query(query, (role_name, desc))
            
            User.create_user('admin', 'admin123', 'System Administrator', 'admin@system.com', 1)
            print("✅ Default admin created: admin / admin123")
        print("✅ Database ready!")
    except Exception as e:
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    initialize_database()
    app = LoginWindow()
    app.mainloop()