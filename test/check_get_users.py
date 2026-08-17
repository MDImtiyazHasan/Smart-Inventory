# check_get_users.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.user import User

print("=" * 60)
print("🔍 Checking User.get_all_users()")
print("=" * 60)

users = User.get_all_users()
print(f"Found {len(users) if users else 0} users:")
if users:
    for user in users:
        print(f"  ID: {user[0]}, Username: {user[1]}, Name: {user[2]}, Role: {user[4]}")
else:
    print("  No users found!")