# seed_simple.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db
from utils.helpers import hash_password
import random
from datetime import datetime, timedelta

def seed_database():
    print("=" * 60)
    print("🌱 Seeding Database with Python")
    print("=" * 60)
    
    try:
        # 1. Roles
        print("📋 Seeding roles...")
        roles = ['Admin', 'Inventory Manager', 'Sales Staff']
        for role in roles:
            db.execute_query("INSERT INTO roles (role_name) VALUES (%s) ON CONFLICT (role_name) DO NOTHING", (role,))
        
        # 2. Users
        print("👤 Seeding users...")
        users = [
            ('admin', 'admin123', 'System Administrator', 'admin@inventory.com', 'Admin'),
            ('john_doe', 'password123', 'John Doe', 'john@inventory.com', 'Inventory Manager'),
            ('jane_smith', 'password123', 'Jane Smith', 'jane@inventory.com', 'Sales Staff'),
            ('bob_wilson', 'password123', 'Bob Wilson', 'bob@inventory.com', 'Inventory Manager'),
            ('alice_brown', 'password123', 'Alice Brown', 'alice@inventory.com', 'Sales Staff')
        ]
        for username, password, full_name, email, role_name in users:
            role_result = db.execute_query("SELECT role_id FROM roles WHERE role_name = %s", (role_name,), fetch=True)
            if role_result:
                role_id = role_result[0][0]
                password_hash = hash_password(password)
                db.execute_query("""
                    INSERT INTO users (username, password_hash, full_name, email, role_id) 
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (username) DO NOTHING
                """, (username, password_hash, full_name, email, role_id))
        
        # 3. Categories
        print("📁 Seeding categories...")
        categories = [
            ('Electronics', 'Electronic devices and accessories'),
            ('Clothing', 'Apparel and fashion items'),
            ('Food and Beverages', 'Food products and drinks'),
            ('Books', 'Books and publications'),
            ('Office Supplies', 'Office stationery and equipment'),
            ('Furniture', 'Home and office furniture'),
            ('Sports Equipment', 'Sports and fitness equipment'),
            ('Toys and Games', 'Children toys and games'),
            ('Automotive', 'Car parts and accessories'),
            ('Health and Beauty', 'Health and beauty products')
        ]
        for name, desc in categories:
            db.execute_query("INSERT INTO categories (category_name, description) VALUES (%s, %s) ON CONFLICT (category_name) DO NOTHING", (name, desc))
        
        # 4. Suppliers
        print("🏭 Seeding suppliers...")
        suppliers = [
            ('TechWorld Supplies', 'Mike Johnson', '+1-555-0101', 'mike@techworld.com', '123 Tech Street, Silicon Valley, CA 94025'),
            ('Fashion Hub Inc.', 'Sarah Lee', '+1-555-0102', 'sarah@fashionhub.com', '456 Fashion Ave, New York, NY 10001'),
            ('Fresh Foods Co.', 'David Chen', '+1-555-0103', 'david@freshfoods.com', '789 Market Street, Chicago, IL 60601'),
            ('BookMaster Distributors', 'Emily Davis', '+1-555-0104', 'emily@bookmaster.com', '321 Library Blvd, Boston, MA 02101'),
            ('OfficePlus Solutions', 'Robert Kim', '+1-555-0105', 'robert@officeplus.com', '654 Corporate Drive, Dallas, TX 75201'),
            ('Furniture World', 'Lisa Wang', '+1-555-0106', 'lisa@furnitureworld.com', '987 Home Street, Los Angeles, CA 90001'),
            ('SportsPro Gear', 'Tom Brady', '+1-555-0107', 'tom@sportspro.com', '147 Arena Road, Miami, FL 33101'),
            ('Toy Universe', 'Emma Wilson', '+1-555-0108', 'emma@toyuniverse.com', '258 Play Street, Orlando, FL 32801'),
            ('AutoParts Direct', 'James Rodriguez', '+1-555-0109', 'james@autoparts.com', '369 Motor Blvd, Detroit, MI 48201'),
            ('BeautyCare Supplies', 'Maria Garcia', '+1-555-0110', 'maria@beautycare.com', '741 Spa Avenue, San Francisco, CA 94101')
        ]
        for name, contact, phone, email, address in suppliers:
            db.execute_query("""
                INSERT INTO suppliers (name, contact_person, phone, email, address) 
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (name, contact, phone, email, address))
        
        # 5. Customers
        print("👤 Seeding customers...")
        customers = [
            ('John Smith', '+1-555-1001', 'john.smith@email.com', '123 Main St, New York, NY 10001'),
            ('Emma Johnson', '+1-555-1002', 'emma.johnson@email.com', '456 Oak Ave, Los Angeles, CA 90001'),
            ('Michael Brown', '+1-555-1003', 'michael.brown@email.com', '789 Pine Rd, Chicago, IL 60601'),
            ('Sarah Wilson', '+1-555-1004', 'sarah.wilson@email.com', '321 Elm St, Houston, TX 77001'),
            ('James Davis', '+1-555-1005', 'james.davis@email.com', '654 Maple Dr, Phoenix, AZ 85001'),
            ('Emily Martinez', '+1-555-1006', 'emily.martinez@email.com', '987 Cedar Ln, Philadelphia, PA 19101'),
            ('David Taylor', '+1-555-1007', 'david.taylor@email.com', '147 Birch Blvd, San Antonio, TX 78201'),
            ('Jessica Anderson', '+1-555-1008', 'jessica.anderson@email.com', '258 Walnut St, San Diego, CA 92101'),
            ('Thomas Thomas', '+1-555-1009', 'thomas.thomas@email.com', '369 Spruce Ave, Dallas, TX 75201'),
            ('Jennifer Jackson', '+1-555-1010', 'jennifer.jackson@email.com', '741 Ash Ct, San Jose, CA 95101')
        ]
        for name, phone, email, address in customers:
            db.execute_query("""
                INSERT INTO customers (name, phone, email, address) 
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (name, phone, email, address))
        
        # 6. Products
        print("📦 Seeding products...")
        
        # Get category and supplier IDs
        categories_map = {}
        cat_result = db.execute_query("SELECT category_id, category_name FROM categories", fetch=True)
        for cat_id, cat_name in cat_result:
            categories_map[cat_name] = cat_id
        
        suppliers_map = {}
        sup_result = db.execute_query("SELECT supplier_id, name FROM suppliers", fetch=True)
        for sup_id, sup_name in sup_result:
            suppliers_map[sup_name] = sup_id
        
        products = [
            # Electronics - Category 1
            ('Smartphone X Pro', 'Latest 5G smartphone with 6.7 inch display', 'Electronics', 'TechWorld Supplies', 799.99, 15),
            ('Laptop UltraBook', 'Thin and light laptop with 16GB RAM', 'Electronics', 'TechWorld Supplies', 1299.99, 10),
            ('Wireless Headphones', 'Premium noise-canceling wireless headphones', 'Electronics', 'TechWorld Supplies', 149.99, 20),
            ('Smart Watch', 'Fitness tracking smartwatch with heart monitor', 'Electronics', 'TechWorld Supplies', 249.99, 25),
            ('Tablet Pro', '10.5 inch tablet with stylus support', 'Electronics', 'TechWorld Supplies', 599.99, 15),
            
            # Clothing - Category 2
            ('Mens Cotton T-Shirt', 'Premium cotton t-shirt available in various colors', 'Clothing', 'Fashion Hub Inc.', 24.99, 50),
            ('Sports Sneakers', 'Comfortable running shoes with cushioned sole', 'Clothing', 'Fashion Hub Inc.', 89.99, 35),
            ('Womens Designer Jeans', 'Stylish skinny jeans with stretch fabric', 'Clothing', 'Fashion Hub Inc.', 59.99, 40),
            ('Leather Jacket', 'Genuine leather jacket with classic design', 'Clothing', 'Fashion Hub Inc.', 199.99, 20),
            ('Winter Scarf', 'Warm wool scarf perfect for cold weather', 'Clothing', 'Fashion Hub Inc.', 34.99, 45),
            
            # Food - Category 3
            ('Premium Coffee Beans', '100 percent Arabica coffee beans medium roast', 'Food and Beverages', 'Fresh Foods Co.', 15.99, 30),
            ('Sparkling Water', 'Natural sparkling mineral water 12-pack', 'Food and Beverages', 'Fresh Foods Co.', 7.99, 50),
            ('Organic Green Tea', 'Premium organic green tea leaves', 'Food and Beverages', 'Fresh Foods Co.', 12.99, 25),
            ('Gourmet Chocolate Box', 'Assorted premium chocolates in gift box', 'Food and Beverages', 'Fresh Foods Co.', 29.99, 20),
            ('Healthy Snack Mix', 'Mix of nuts dried fruits and seeds', 'Food and Beverages', 'Fresh Foods Co.', 9.99, 40),
            
            # Books - Category 4
            ('Bestseller Novel', 'New York Times bestselling fiction novel', 'Books', 'BookMaster Distributors', 24.99, 30),
            ('Business Strategy Book', 'Comprehensive guide to business strategy', 'Books', 'BookMaster Distributors', 34.99, 25),
            ('Cookbook Deluxe', 'Collection of gourmet recipes with illustrations', 'Books', 'BookMaster Distributors', 39.99, 20),
            ('Self-Help Guide', 'Inspirational book for personal growth', 'Books', 'BookMaster Distributors', 19.99, 35),
            ('Science Encyclopedia', 'Full-color illustrated science encyclopedia', 'Books', 'BookMaster Distributors', 49.99, 15),
            
            # Office Supplies - Category 5
            ('Premium Paper Pack', '500 sheets of premium 24lb paper', 'Office Supplies', 'OfficePlus Solutions', 12.99, 50),
            ('Executive Desk Set', 'Luxury desk organizer with accessories', 'Office Supplies', 'OfficePlus Solutions', 49.99, 20),
            ('Professional Pen Set', 'Set of 5 professional ballpoint pens', 'Office Supplies', 'OfficePlus Solutions', 19.99, 40),
            ('Stapler Heavy Duty', 'Industrial-grade stapler with 1000 staples', 'Office Supplies', 'OfficePlus Solutions', 29.99, 30),
            ('Whiteboard Large', '48 x 36 inch magnetic whiteboard with markers', 'Office Supplies', 'OfficePlus Solutions', 89.99, 15),
            
            # Furniture - Category 6
            ('Office Chair Ergonomic', 'Ergonomic office chair with lumbar support', 'Furniture', 'Furniture World', 249.99, 10),
            ('Desk Modern', 'Modern desk with storage and cable management', 'Furniture', 'Furniture World', 399.99, 8),
            ('Bookshelf Wooden', 'Solid wood bookshelf with 5 shelves', 'Furniture', 'Furniture World', 199.99, 12),
            ('Sofa Set', 'Premium leather sofa set with 3 seats', 'Furniture', 'Furniture World', 899.99, 5),
            ('Coffee Table', 'Glass top coffee table with metal frame', 'Furniture', 'Furniture World', 149.99, 15),
            
            # Sports - Category 7
            ('Yoga Mat Premium', 'Non-slip yoga mat with carrying strap', 'Sports Equipment', 'SportsPro Gear', 29.99, 30),
            ('Dumbbell Set', 'Adjustable dumbbell set from 5-25 lbs', 'Sports Equipment', 'SportsPro Gear', 79.99, 20),
            ('Tennis Racket Pro', 'Professional tennis racket with grip', 'Sports Equipment', 'SportsPro Gear', 149.99, 15),
            ('Exercise Band Set', 'Set of 5 resistance bands for fitness', 'Sports Equipment', 'SportsPro Gear', 24.99, 35),
            ('Jump Rope', 'Speed jump rope with ball bearings', 'Sports Equipment', 'SportsPro Gear', 14.99, 40),
            
            # Toys - Category 8
            ('Board Game Classic', 'Strategy board game for 2-4 players', 'Toys and Games', 'Toy Universe', 39.99, 25),
            ('Building Blocks Set', '1000-piece building blocks set', 'Toys and Games', 'Toy Universe', 49.99, 20),
            ('Remote Control Car', 'Racing RC car with rechargeable battery', 'Toys and Games', 'Toy Universe', 59.99, 15),
            ('Puzzle 1000 Pieces', '1000-piece puzzle with scenic view', 'Toys and Games', 'Toy Universe', 24.99, 30),
            ('Teddy Bear Large', 'Soft teddy bear 24 inches tall', 'Toys and Games', 'Toy Universe', 34.99, 25),
            
            # Automotive - Category 9
            ('Motor Oil Synthetic', '5W-30 synthetic motor oil 5 quart bottle', 'Automotive', 'AutoParts Direct', 29.99, 20),
            ('Car Battery Pro', 'Premium car battery with 3-year warranty', 'Automotive', 'AutoParts Direct', 149.99, 10),
            ('Windshield Wipers', 'Premium windshield wipers pair', 'Automotive', 'AutoParts Direct', 24.99, 30),
            ('Car Air Freshener', 'Long-lasting car air freshener 6-pack', 'Automotive', 'AutoParts Direct', 9.99, 50),
            ('LED Headlight Kit', 'Bright LED headlight conversion kit', 'Automotive', 'AutoParts Direct', 49.99, 15),
            
            # Health - Category 10
            ('Vitamin C Supplement', '1000mg Vitamin C tablets 100 count', 'Health and Beauty', 'BeautyCare Supplies', 19.99, 30),
            ('Sunscreen SPF 50', 'High protection sunscreen 8oz', 'Health and Beauty', 'BeautyCare Supplies', 14.99, 35),
            ('Organic Face Cream', 'Natural face cream with vitamin E', 'Health and Beauty', 'BeautyCare Supplies', 34.99, 25),
            ('Collagen Powder', 'Premium collagen peptides 30 servings', 'Health and Beauty', 'BeautyCare Supplies', 39.99, 20),
            ('Essential Oil Set', 'Set of 6 therapeutic essential oils', 'Health and Beauty', 'BeautyCare Supplies', 29.99, 25)
        ]
        
        for name, desc, cat_name, sup_name, price, reorder in products:
            cat_id = categories_map.get(cat_name)
            sup_id = suppliers_map.get(sup_name)
            if cat_id and sup_id:
                db.execute_query("""
                    INSERT INTO products (product_name, description, category_id, supplier_id, unit_price, reorder_level) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (name, desc, cat_id, sup_id, price, reorder))
        
        # 7. Inventory with mixed stock levels
        print("📊 Seeding inventory...")
        product_result = db.execute_query("SELECT product_id FROM products", fetch=True)
        for i, product in enumerate(product_result):
            product_id = product[0]
            # Out of Stock: every 5th product
            if i % 5 == 0:
                quantity = 0
            # Low Stock: every 3rd product (1-5 units)
            elif i % 3 == 0:
                quantity = random.choice([1, 2, 3, 4, 5])
            # In Stock: 50-100 units
            else:
                quantity = random.choice([50, 60, 75, 80, 100])
            
            db.execute_query("""
                INSERT INTO inventory (product_id, quantity) 
                VALUES (%s, %s)
                ON CONFLICT (product_id) DO UPDATE SET quantity = EXCLUDED.quantity
            """, (product_id, quantity))
        
        # 8. Purchases
        print("🛒 Seeding purchases...")
        supplier_ids = [s[0] for s in db.execute_query("SELECT supplier_id FROM suppliers", fetch=True)]
        user_ids = [u[0] for u in db.execute_query("SELECT user_id FROM users WHERE role_id IN (1, 2)", fetch=True)]
        
        for i in range(30):
            purchase_date = datetime.now() - timedelta(days=random.randint(1, 90))
            supplier_id = random.choice(supplier_ids) if supplier_ids else None
            user_id = random.choice(user_ids) if user_ids else None
            
            if not supplier_id or not user_id:
                continue
            
            result = db.execute_query("""
                INSERT INTO purchases (purchase_date, supplier_id, user_id, total_amount)
                VALUES (%s, %s, %s, 0)
                RETURNING purchase_id
            """, (purchase_date, supplier_id, user_id), fetch=True)
            
            if not result:
                continue
            
            purchase_id = result[0][0]
            total_amount = 0
            num_items = random.randint(1, 4)
            
            for j in range(num_items):
                product = db.execute_query("SELECT product_id, unit_price FROM products ORDER BY random() LIMIT 1", fetch_one=True)
                if product:
                    product_id = product[0]
                    unit_price = product[1]
                    qty = random.randint(5, 20)
                    total_price = qty * unit_price
                    total_amount += total_price
                    
                    db.execute_query("""
                        INSERT INTO purchase_details (purchase_id, product_id, quantity, unit_price, total_price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (purchase_id, product_id, qty, unit_price, total_price))
            
            db.execute_query("UPDATE purchases SET total_amount = %s WHERE purchase_id = %s", (total_amount, purchase_id))
        
        # 9. Sales
        print("💳 Seeding sales...")
        customer_ids = [c[0] for c in db.execute_query("SELECT customer_id FROM customers", fetch=True)]
        user_ids_sales = [u[0] for u in db.execute_query("SELECT user_id FROM users WHERE role_id IN (1, 3)", fetch=True)]
        
        for i in range(50):
            sale_date = datetime.now() - timedelta(days=random.randint(1, 60))
            customer_id = random.choice(customer_ids) if customer_ids else None
            user_id = random.choice(user_ids_sales) if user_ids_sales else None
            
            if not user_id:
                continue
            
            result = db.execute_query("""
                INSERT INTO sales (sale_date, customer_id, user_id, total_amount)
                VALUES (%s, %s, %s, 0)
                RETURNING sale_id
            """, (sale_date, customer_id, user_id), fetch=True)
            
            if not result:
                continue
            
            sale_id = result[0][0]
            total_amount = 0
            num_items = random.randint(1, 3)
            
            for j in range(num_items):
                # Get product with stock
                product = db.execute_query("""
                    SELECT p.product_id, p.unit_price, i.quantity 
                    FROM products p
                    JOIN inventory i ON p.product_id = i.product_id
                    WHERE i.quantity > 0
                    ORDER BY random() 
                    LIMIT 1
                """, fetch_one=True)
                
                if product:
                    product_id = product[0]
                    unit_price = product[1]
                    stock = product[2]
                    qty = random.randint(1, min(stock, 5))
                    total_price = qty * unit_price
                    total_amount += total_price
                    
                    db.execute_query("""
                        INSERT INTO sales_details (sale_id, product_id, quantity, unit_price, total_price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (sale_id, product_id, qty, unit_price, total_price))
                    
                    # Update inventory
                    db.execute_query("""
                        UPDATE inventory 
                        SET quantity = quantity - %s, last_updated = CURRENT_TIMESTAMP 
                        WHERE product_id = %s
                    """, (qty, product_id))
                    
                    # Log stock movement
                    db.execute_query("""
                        INSERT INTO stock_movements (product_id, movement_type, quantity, reference_id, user_id, movement_date)
                        VALUES (%s, 'OUT', %s, %s, %s, %s)
                    """, (product_id, qty, sale_id, user_id, sale_date))
            
            if total_amount > 0:
                db.execute_query("UPDATE sales SET total_amount = %s WHERE sale_id = %s", (total_amount, sale_id))
        
        print("=" * 60)
        print("✅ Database seeded successfully!")
        print("=" * 60)
        print("\n🔑 Login Credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("  Role: Admin")
        
        # Summary
        result = db.execute_query("SELECT COUNT(*) FROM products", fetch=True)
        print(f"\n📦 Products: {result[0][0] if result else 0}")
        result = db.execute_query("SELECT COUNT(*) FROM inventory", fetch=True)
        print(f"📊 Inventory Items: {result[0][0] if result else 0}")
        
        # Inventory status
        result = db.execute_query("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN quantity = 0 THEN 1 ELSE 0 END) as out_of_stock,
                SUM(CASE WHEN quantity > 0 AND quantity < reorder_level THEN 1 ELSE 0 END) as low_stock,
                SUM(CASE WHEN quantity >= reorder_level THEN 1 ELSE 0 END) as in_stock
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
        """, fetch_one=True)
        
        if result:
            print(f"\n📊 Inventory Status:")
            print(f"  ✅ In Stock: {result[3] if len(result) > 3 else 0}")
            print(f"  ⚠️ Low Stock: {result[2] if len(result) > 2 else 0}")
            print(f"  ❌ Out of Stock: {result[1] if len(result) > 1 else 0}")
    
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    seed_database()