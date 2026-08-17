# models/user.py
from database.db_connection import db
from utils.helpers import hash_password, verify_password

class User:
    @staticmethod
    def authenticate(username, password):
        """Authenticate user by username and password"""
        query = """
            SELECT u.user_id, u.username, u.full_name, u.email, 
                   r.role_id, r.role_name, u.password_hash
            FROM users u
            LEFT JOIN roles r ON u.role_id = r.role_id
            WHERE u.username = %s
        """
        try:
            result = db.execute_query(query, (username,), fetch=True)
            
            if result and len(result) > 0:
                user = result[0]
                stored_hash = user[6] if len(user) > 6 else None
                
                if stored_hash and verify_password(password, stored_hash):
                    return user[:6]
            return None
        except Exception as e:
            print(f"Error authenticating user: {e}")
            return None
    
    @staticmethod
    def create_user(username, password, full_name, email, role_id):
        """Create a new user"""
        try:
            # Check if username already exists
            check_query = "SELECT user_id FROM users WHERE username = %s"
            existing = db.execute_query(check_query, (username,), fetch=True)
            if existing and len(existing) > 0:
                print(f"⚠️ Username '{username}' already exists")
                return None
            
            password_hash = hash_password(password)
            query = """
                INSERT INTO users (username, password_hash, full_name, email, role_id, created_at)
                VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                RETURNING user_id
            """
            
            print(f"📝 Creating user: {username}")
            result = db.execute_query(query, (username, password_hash, full_name, email, role_id), fetch=True)
            
            if result and len(result) > 0:
                user_id = result[0][0]
                print(f"✅ User '{username}' created with ID: {user_id}")
                
                # Verify the user was created
                verify_query = "SELECT user_id, username FROM users WHERE user_id = %s"
                verify_result = db.execute_query(verify_query, (user_id,), fetch=True)
                if verify_result:
                    print(f"✅ Verification successful: {verify_result[0]}")
                else:
                    print(f"⚠️ Verification failed - user might not be saved!")
                
                return user_id
            else:
                print("❌ No user_id returned")
                return None
                
        except Exception as e:
            print(f"❌ Error creating user: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def get_all_users():
        """Get all users with role information"""
        query = """
            SELECT 
                u.user_id, 
                u.username, 
                u.full_name, 
                u.email, 
                COALESCE(r.role_name, 'No Role') as role_name, 
                u.created_at
            FROM users u
            LEFT JOIN roles r ON u.role_id = r.role_id
            ORDER BY u.user_id
        """
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting users: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID with role information"""
        query = """
            SELECT u.user_id, u.username, u.full_name, u.email, 
                   r.role_id, r.role_name, u.created_at
            FROM users u
            LEFT JOIN roles r ON u.role_id = r.role_id
            WHERE u.user_id = %s
        """
        try:
            result = db.execute_query(query, (user_id,), fetch_one=True)
            return result
        except Exception as e:
            print(f"Error getting user by ID: {e}")
            return None
    
    @staticmethod
    def update_user(user_id, full_name, email, role_id):
        """Update user information"""
        query = """
            UPDATE users 
            SET full_name = %s, email = %s, role_id = %s
            WHERE user_id = %s
            RETURNING user_id
        """
        try:
            result = db.execute_query(query, (full_name, email, role_id, user_id), fetch=True)
            if result and len(result) > 0:
                print(f"✅ User ID {user_id} updated")
                return result[0][0]
            return None
        except Exception as e:
            print(f"Error updating user: {e}")
            return None
    
    @staticmethod
    def delete_user(user_id):
        """Delete user by ID"""
        query = "DELETE FROM users WHERE user_id = %s"
        try:
            result = db.execute_query(query, (user_id,))
            print(f"✅ User ID {user_id} deleted")
            return result
        except Exception as e:
            print(f"Error deleting user: {e}")
            return None
    
    @staticmethod
    def get_roles():
        """Get all roles"""
        query = "SELECT role_id, role_name FROM roles ORDER BY role_id"
        try:
            result = db.execute_query(query, fetch=True)
            return result if result else []
        except Exception as e:
            print(f"Error getting roles: {e}")
            return []