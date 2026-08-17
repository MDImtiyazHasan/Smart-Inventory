# create_test_user.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db
from utils.helpers import hash_password

def create_test_user():
    print("=" * 60)
    print("🔧 Creating test user directly")
    print("=" * 60)
    
    username = "testuser_new"
    password = "test123"
    full_name = "Test User New"
    email = "test@new.com"
    role_id = 2  # Inventory Manager
    
    # Check if exists
    check = db.execute_query("SELECT user_id FROM users WHERE username = %s", (username,), fetch=True)
    if check and len(check) > 0:
        print(f"⚠️ User {username} already exists, deleting...")
        db.execute_query("DELETE FROM users WHERE username = %s", (username,))
    
    # Create user
    password_hash = hash_password(password)
    query = """
        INSERT INTO users (username, password_hash, full_name, email, role_id, created_at)
        VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        RETURNING user_id
    """
    
    try:
        result = db.execute_query(query, (username, password_hash, full_name, email, role_id), fetch=True)
        if result and len(result) > 0:
            user_id = result[0][0]
            print(f"✅ User created with ID: {user_id}")
            
            # Verify
            verify = db.execute_query("SELECT user_id, username, full_name, role_id FROM users WHERE user_id = %s", (user_id,), fetch=True)
            print(f"✅ Verification: {verify}")
            
            # Show all users
            all_users = db.execute_query("SELECT user_id, username, full_name FROM users ORDER BY user_id", fetch=True)
            print("\n📋 All users in database:")
            for u in all_users:
                print(f"  ID: {u[0]}, Username: {u[1]}, Name: {u[2]}")
            
            return user_id
        else:
            print("❌ Failed to create user")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    create_test_user()