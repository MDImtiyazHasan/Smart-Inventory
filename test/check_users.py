# check_users.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db
from models.user import User

def check_users():
    print("=" * 50)
    print("🔍 Checking users in database")
    print("=" * 50)
    
    # Direct SQL check
    query = "SELECT user_id, username, full_name, email, role_id FROM users"
    result = db.execute_query(query, fetch=True)
    
    if result:
        print(f"\n✅ Found {len(result)} users in database:")
        for user in result:
            print(f"  ID: {user[0]}, Username: {user[1]}, Name: {user[2]}, Email: {user[3]}, Role: {user[4]}")
    else:
        print("\n❌ No users found in database!")
    
    # Check roles
    role_query = "SELECT role_id, role_name FROM roles"
    roles = db.execute_query(role_query, fetch=True)
    print(f"\n📋 Roles in database: {roles if roles else 'None'}")

if __name__ == "__main__":
    check_users()