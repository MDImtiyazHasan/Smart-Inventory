# database/db_connection.py
import psycopg2
from psycopg2 import sql, extras
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        self.connection = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        try:
            self.connection = psycopg2.connect(
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
            # Enable autocommit to automatically save changes
            self.connection.autocommit = True
            self.cursor = self.connection.cursor()
            print("Database connected successfully!")
        except Exception as e:
            print(f"Database connection error: {e}")
            raise e
    
    def execute_query(self, query, params=None, fetch=False, fetch_one=False):
        try:
            self.cursor.execute(query, params or ())
            
            if fetch:
                result = self.cursor.fetchall()
                return result
            elif fetch_one:
                result = self.cursor.fetchone()
                return result
            else:
                # For INSERT, UPDATE, DELETE - commit the transaction
                self.connection.commit()
                return self.cursor.rowcount
                
        except Exception as e:
            print(f"Query execution error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            self.connection.rollback()
            raise e
    
    def insert_and_get_id(self, query, params=None):
        try:
            self.cursor.execute(query, params or ())
            self.connection.commit()
            return self.cursor.fetchone()[0] if hasattr(self.cursor, 'fetchone') else None
        except Exception as e:
            print(f"Insert error: {e}")
            self.connection.rollback()
            raise e
    
    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def __del__(self):
        self.close()

# Singleton instance
db = Database()