# models/customer.py
from database.db_connection import db
from datetime import datetime

class Customer:
    @staticmethod
    def create(name, phone, email, address):
        """Create a new customer with timestamp"""
        query = """
            INSERT INTO customers (name, phone, email, address, created_at)
            VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
            RETURNING customer_id
        """
        try:
            result = db.execute_query(query, (name, phone, email, address), fetch=True)
            return result[0][0] if result else None
        except Exception as e:
            print(f"Error creating customer: {e}")
            return None
    
    @staticmethod
    def get_all():
        """Get all customers with created_at"""
        query = """
            SELECT customer_id, name, phone, email, address, created_at 
            FROM customers 
            ORDER BY created_at DESC, customer_id DESC
        """
        try:
            return db.execute_query(query, fetch=True) or []
        except Exception as e:
            print(f"Error getting customers: {e}")
            return []
    
    @staticmethod
    def get_by_id(customer_id):
        """Get customer by ID"""
        query = "SELECT customer_id, name, phone, email, address, created_at FROM customers WHERE customer_id = %s"
        return db.execute_query(query, (customer_id,), fetch_one=True)
    
    @staticmethod
    def update(customer_id, name, phone, email, address):
        """Update customer"""
        query = """
            UPDATE customers 
            SET name = %s, phone = %s, email = %s, address = %s
            WHERE customer_id = %s
        """
        return db.execute_query(query, (name, phone, email, address, customer_id))
    
    @staticmethod
    def delete(customer_id):
        """Delete customer"""
        query = "DELETE FROM customers WHERE customer_id = %s"
        return db.execute_query(query, (customer_id,))
    
    @staticmethod
    def search(search_term):
        """Search customers by name"""
        query = """
            SELECT customer_id, name, phone, email, address, created_at 
            FROM customers 
            WHERE name ILIKE %s OR phone ILIKE %s
            ORDER BY created_at DESC, name
        """
        search_pattern = f"%{search_term}%"
        try:
            return db.execute_query(query, (search_pattern, search_pattern), fetch=True) or []
        except Exception as e:
            print(f"Error searching customers: {e}")
            return []