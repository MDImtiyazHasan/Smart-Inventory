-- ==========================================
-- Smart Inventory Management System
-- Complete Seed Data with Proper Stock Levels
-- ==========================================

-- ==========================================
-- 1. CLEAN UP EXISTING DATA (Optional)
-- ==========================================
-- Uncomment these if you want to start fresh
-- DELETE FROM stock_movements;
-- DELETE FROM sales_details;
-- DELETE FROM sales;
-- DELETE FROM purchase_details;
-- DELETE FROM purchases;
-- DELETE FROM inventory;
-- DELETE FROM products;
-- DELETE FROM customers;
-- DELETE FROM suppliers;
-- DELETE FROM categories;
-- DELETE FROM users WHERE username NOT IN ('admin');
-- DELETE FROM roles;

-- ==========================================
-- 2. SEED ROLES
-- ==========================================
INSERT INTO roles (role_name) VALUES 
('Admin'),
('Inventory Manager'),
('Sales Staff')
ON CONFLICT (role_name) DO NOTHING;

-- ==========================================
-- 3. SEED USERS
-- ==========================================
INSERT INTO users (username, password_hash, full_name, email, role_id) VALUES 
('admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'System Administrator', 'admin@inventory.com', 1),
('john_doe', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'John Doe', 'john@inventory.com', 2),
('jane_smith', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Jane Smith', 'jane@inventory.com', 3),
('bob_wilson', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Bob Wilson', 'bob@inventory.com', 2),
('alice_brown', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Alice Brown', 'alice@inventory.com', 3)
ON CONFLICT (username) DO NOTHING;

-- ==========================================
-- 4. SEED CATEGORIES
-- ==========================================
INSERT INTO categories (category_name, description) VALUES 
('Electronics', 'Electronic devices, gadgets, and accessories'),
('Clothing', 'Apparel, fashion items, and accessories'),
('Food and Beverages', 'Food products, snacks, and drinks'),
('Books', 'Books, magazines, and publications'),
('Office Supplies', 'Office stationery, paper, and equipment'),
('Furniture', 'Home and office furniture'),
('Sports Equipment', 'Sports gear and fitness equipment'),
('Toys and Games', 'Children toys and games'),
('Automotive', 'Car parts and automotive accessories'),
('Health and Beauty', 'Health, personal care, and beauty products')
ON CONFLICT (category_name) DO NOTHING;

-- ==========================================
-- 5. SEED SUPPLIERS
-- ==========================================
INSERT INTO suppliers (name, contact_person, phone, email, address) VALUES 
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
ON CONFLICT DO NOTHING;

-- ==========================================
-- 6. SEED CUSTOMERS
-- ==========================================
INSERT INTO customers (name, phone, email, address) VALUES 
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
ON CONFLICT DO NOTHING;

-- ==========================================
-- 7. SEED PRODUCTS WITH PROPER STOCK LEVELS
-- ==========================================
-- Products are divided into:
-- 1/3 In Stock (High quantity)
-- 1/3 Low Stock (Below reorder level)  
-- 1/3 Out of Stock (0 quantity)

INSERT INTO products (product_name, description, category_id, supplier_id, unit_price, reorder_level) VALUES 
-- ==================== ELECTRONICS (Category 1) ====================
-- In Stock
('Smartphone X Pro', 'Latest 5G smartphone with 6.7 inch display', 1, 1, 799.99, 15),
('Laptop UltraBook', 'Thin and light laptop with 16GB RAM', 1, 1, 1299.99, 10),
-- Low Stock
('Wireless Headphones', 'Premium noise-canceling wireless headphones', 1, 1, 149.99, 20),
('Smart Watch', 'Fitness tracking smartwatch with heart monitor', 1, 1, 249.99, 25),
-- Out of Stock
('Tablet Pro', '10.5 inch tablet with stylus support', 1, 1, 599.99, 15),

-- ==================== CLOTHING (Category 2) ====================
-- In Stock
('Mens Cotton T-Shirt', 'Premium cotton t-shirt available in various colors', 2, 2, 24.99, 50),
('Sports Sneakers', 'Comfortable running shoes with cushioned sole', 2, 2, 89.99, 35),
-- Low Stock
('Womens Designer Jeans', 'Stylish skinny jeans with stretch fabric', 2, 2, 59.99, 40),
-- Out of Stock
('Leather Jacket', 'Genuine leather jacket with classic design', 2, 2, 199.99, 20),
('Winter Scarf', 'Warm wool scarf perfect for cold weather', 2, 2, 34.99, 45),

-- ==================== FOOD & BEVERAGES (Category 3) ====================
-- In Stock
('Premium Coffee Beans', '100 percent Arabica coffee beans medium roast', 3, 3, 15.99, 30),
('Sparkling Water', 'Natural sparkling mineral water 12-pack', 3, 3, 7.99, 50),
-- Low Stock
('Organic Green Tea', 'Premium organic green tea leaves', 3, 3, 12.99, 25),
-- Out of Stock
('Gourmet Chocolate Box', 'Assorted premium chocolates in gift box', 3, 3, 29.99, 20),
('Healthy Snack Mix', 'Mix of nuts dried fruits and seeds', 3, 3, 9.99, 40),

-- ==================== BOOKS (Category 4) ====================
-- In Stock
('Bestseller Novel', 'New York Times bestselling fiction novel', 4, 4, 24.99, 30),
('Business Strategy Book', 'Comprehensive guide to business strategy', 4, 4, 34.99, 25),
-- Low Stock
('Cookbook Deluxe', 'Collection of gourmet recipes with illustrations', 4, 4, 39.99, 20),
-- Out of Stock
('Self-Help Guide', 'Inspirational book for personal growth', 4, 4, 19.99, 35),
('Science Encyclopedia', 'Full-color illustrated science encyclopedia', 4, 4, 49.99, 15),

-- ==================== OFFICE SUPPLIES (Category 5) ====================
-- In Stock
('Premium Paper Pack', '500 sheets of premium 24lb paper', 5, 5, 12.99, 50),
('Executive Desk Set', 'Luxury desk organizer with accessories', 5, 5, 49.99, 20),
-- Low Stock
('Professional Pen Set', 'Set of 5 professional ballpoint pens', 5, 5, 19.99, 40),
-- Out of Stock
('Stapler Heavy Duty', 'Industrial-grade stapler with 1000 staples', 5, 5, 29.99, 30),
('Whiteboard Large', '48 x 36 inch magnetic whiteboard with markers', 5, 5, 89.99, 15),

-- ==================== FURNITURE (Category 6) ====================
-- In Stock
('Office Chair Ergonomic', 'Ergonomic office chair with lumbar support', 6, 6, 249.99, 10),
('Desk Modern', 'Modern desk with storage and cable management', 6, 6, 399.99, 8),
-- Low Stock
('Bookshelf Wooden', 'Solid wood bookshelf with 5 shelves', 6, 6, 199.99, 12),
-- Out of Stock
('Sofa Set', 'Premium leather sofa set with 3 seats', 6, 6, 899.99, 5),
('Coffee Table', 'Glass top coffee table with metal frame', 6, 6, 149.99, 15),

-- ==================== SPORTS EQUIPMENT (Category 7) ====================
-- In Stock
('Yoga Mat Premium', 'Non-slip yoga mat with carrying strap', 7, 7, 29.99, 30),
('Dumbbell Set', 'Adjustable dumbbell set from 5-25 lbs', 7, 7, 79.99, 20),
-- Low Stock
('Tennis Racket Pro', 'Professional tennis racket with grip', 7, 7, 149.99, 15),
-- Out of Stock
('Exercise Band Set', 'Set of 5 resistance bands for fitness', 7, 7, 24.99, 35),
('Jump Rope', 'Speed jump rope with ball bearings', 7, 7, 14.99, 40),

-- ==================== TOYS & GAMES (Category 8) ====================
-- In Stock
('Board Game Classic', 'Strategy board game for 2-4 players', 8, 8, 39.99, 25),
('Building Blocks Set', '1000-piece building blocks set', 8, 8, 49.99, 20),
-- Low Stock
('Remote Control Car', 'Racing RC car with rechargeable battery', 8, 8, 59.99, 15),
-- Out of Stock
('Puzzle 1000 Pieces', '1000-piece puzzle with scenic view', 8, 8, 24.99, 30),
('Teddy Bear Large', 'Soft teddy bear 24 inches tall', 8, 8, 34.99, 25),

-- ==================== AUTOMOTIVE (Category 9) ====================
-- In Stock
('Motor Oil Synthetic', '5W-30 synthetic motor oil 5 quart bottle', 9, 9, 29.99, 20),
('Car Battery Pro', 'Premium car battery with 3-year warranty', 9, 9, 149.99, 10),
-- Low Stock
('Windshield Wipers', 'Premium windshield wipers pair', 9, 9, 24.99, 30),
-- Out of Stock
('Car Air Freshener', 'Long-lasting car air freshener 6-pack', 9, 9, 9.99, 50),
('LED Headlight Kit', 'Bright LED headlight conversion kit', 9, 9, 49.99, 15),

-- ==================== HEALTH & BEAUTY (Category 10) ====================
-- In Stock
('Vitamin C Supplement', '1000mg Vitamin C tablets 100 count', 10, 10, 19.99, 30),
('Sunscreen SPF 50', 'High protection sunscreen 8oz', 10, 10, 14.99, 35),
-- Low Stock
('Organic Face Cream', 'Natural face cream with vitamin E', 10, 10, 34.99, 25),
-- Out of Stock
('Collagen Powder', 'Premium collagen peptides 30 servings', 10, 10, 39.99, 20),
('Essential Oil Set', 'Set of 6 therapeutic essential oils', 10, 10, 29.99, 25)
ON CONFLICT DO NOTHING;

-- ==========================================
-- 8. SEED INVENTORY WITH MIXED STOCK LEVELS
-- ==========================================
-- 
-- We'll set stock levels based on product_id:
-- In Stock: ~50-100 units (reorder_level * 3-5)
-- Low Stock: 1-5 units (below reorder_level)
-- Out of Stock: 0 units

INSERT INTO inventory (product_id, quantity, last_updated) 
SELECT 
    product_id,
    CASE 
        -- Out of Stock: product_id % 5 = 0
        WHEN product_id % 5 = 0 THEN 0
        
        -- Low Stock: product_id % 3 = 0 (1-5 units, below reorder_level)
        WHEN product_id % 3 = 0 THEN 
            CASE 
                WHEN product_id % 2 = 0 THEN 1
                ELSE 3
            END
        
        -- In Stock: everything else (50-100 units)
        ELSE 
            CASE 
                WHEN product_id % 2 = 0 THEN 50
                ELSE 75
            END
    END as quantity,
    CURRENT_TIMESTAMP
FROM products
ON CONFLICT (product_id) DO UPDATE SET 
    quantity = EXCLUDED.quantity,
    last_updated = CURRENT_TIMESTAMP;

-- ==========================================
-- 9. SEED PURCHASES (Last 3 months)
-- ==========================================
DO $$
DECLARE
    i integer;
    j integer;
    v_purchase_id integer;
    supplier_ids integer[];
    user_ids integer[];
    product_records record;
    num_items integer;
    v_total_amount numeric;
    purchase_date date;
    qty integer;
    unit_price numeric;
BEGIN
    SELECT ARRAY(SELECT supplier_id FROM suppliers) INTO supplier_ids;
    SELECT ARRAY(SELECT user_id FROM users WHERE role_id IN (1, 2)) INTO user_ids;
    
    FOR i IN 1..30 LOOP
        purchase_date := CURRENT_DATE - (floor(random() * 90)::int || ' days')::interval;
        
        INSERT INTO purchases (purchase_date, supplier_id, user_id, total_amount)
        VALUES (
            purchase_date,
            supplier_ids[1 + floor(random() * array_length(supplier_ids, 1))::int],
            user_ids[1 + floor(random() * array_length(user_ids, 1))::int],
            0
        )
        RETURNING purchase_id INTO v_purchase_id;
        
        num_items := 1 + floor(random() * 4)::int;
        v_total_amount := 0;
        
        FOR j IN 1..num_items LOOP
            SELECT * FROM products ORDER BY random() LIMIT 1 INTO product_records;
            qty := 5 + floor(random() * 20)::int;
            unit_price := product_records.unit_price;
            
            INSERT INTO purchase_details (purchase_id, product_id, quantity, unit_price, total_price)
            VALUES (v_purchase_id, product_records.product_id, qty, unit_price, qty * unit_price);
            
            v_total_amount := v_total_amount + (qty * unit_price);
        END LOOP;
        
        UPDATE purchases SET total_amount = v_total_amount WHERE purchase_id = v_purchase_id;
    END LOOP;
END $$;

-- ==========================================
-- 10. SEED SALES (Last 2 months)
-- ==========================================
DO $$
DECLARE
    i integer;
    j integer;
    v_sale_id integer;
    customer_ids integer[];
    user_ids integer[];
    product_records record;
    num_items integer;
    v_total_amount numeric;
    sale_date date;
    stock_count integer;
    qty integer;
    unit_price numeric;
    customer_id integer;
    user_id integer;
BEGIN
    SELECT ARRAY(SELECT customer_id FROM customers) INTO customer_ids;
    SELECT ARRAY(SELECT user_id FROM users WHERE role_id IN (1, 3)) INTO user_ids;
    
    FOR i IN 1..50 LOOP
        sale_date := CURRENT_DATE - (floor(random() * 60)::int || ' days')::interval;
        customer_id := customer_ids[1 + floor(random() * array_length(customer_ids, 1))::int];
        user_id := user_ids[1 + floor(random() * array_length(user_ids, 1))::int];
        
        INSERT INTO sales (sale_date, customer_id, user_id, total_amount)
        VALUES (sale_date, customer_id, user_id, 0)
        RETURNING sale_id INTO v_sale_id;
        
        num_items := 1 + floor(random() * 3)::int;
        v_total_amount := 0;
        
        FOR j IN 1..num_items LOOP
            SELECT p.* FROM products p
            JOIN inventory i ON p.product_id = i.product_id
            WHERE i.quantity > 0
            ORDER BY random() 
            LIMIT 1 
            INTO product_records;
            
            IF product_records IS NOT NULL THEN
                SELECT quantity FROM inventory WHERE product_id = product_records.product_id INTO stock_count;
                qty := 1 + floor(random() * LEAST(stock_count, 5))::int;
                unit_price := product_records.unit_price;
                
                INSERT INTO sales_details (sale_id, product_id, quantity, unit_price, total_price)
                VALUES (v_sale_id, product_records.product_id, qty, unit_price, qty * unit_price);
                
                v_total_amount := v_total_amount + (qty * unit_price);
                
                UPDATE inventory 
                SET quantity = quantity - qty, 
                    last_updated = CURRENT_TIMESTAMP 
                WHERE product_id = product_records.product_id;
                
                INSERT INTO stock_movements (product_id, movement_type, quantity, reference_id, user_id, movement_date)
                VALUES (product_records.product_id, 'OUT', qty, v_sale_id, user_id, sale_date);
            END IF;
        END LOOP;
        
        UPDATE sales SET total_amount = v_total_amount WHERE sale_id = v_sale_id;
    END LOOP;
END $$;

-- ==========================================
-- 11. VIEW DATA SUMMARY
-- ==========================================
SELECT '📊 Data Summary' as " ";
SELECT 
    (SELECT COUNT(*) FROM roles) as "Roles",
    (SELECT COUNT(*) FROM users) as "Users",
    (SELECT COUNT(*) FROM categories) as "Categories",
    (SELECT COUNT(*) FROM suppliers) as "Suppliers",
    (SELECT COUNT(*) FROM customers) as "Customers",
    (SELECT COUNT(*) FROM products) as "Products",
    (SELECT COUNT(*) FROM inventory) as "Inventory Items",
    (SELECT COUNT(*) FROM purchases) as "Purchases",
    (SELECT COUNT(*) FROM sales) as "Sales";

-- ==========================================
-- 12. INVENTORY STATUS SUMMARY
-- ==========================================
SELECT '📊 Inventory Status' as " ";
SELECT 
    COUNT(*) as "Total Products",
    SUM(CASE WHEN quantity = 0 THEN 1 ELSE 0 END) as "Out of Stock",
    SUM(CASE WHEN quantity > 0 AND quantity < reorder_level THEN 1 ELSE 0 END) as "Low Stock",
    SUM(CASE WHEN quantity >= reorder_level THEN 1 ELSE 0 END) as "In Stock"
FROM products p
JOIN inventory i ON p.product_id = i.product_id;

-- ==========================================
-- 13. SHOW SAMPLE PRODUCTS WITH STOCK
-- ==========================================
SELECT '📦 Sample Products' as " ";
SELECT 
    p.product_name,
    c.category_name,
    p.unit_price,
    i.quantity as stock,
    p.reorder_level,
    CASE 
        WHEN i.quantity = 0 THEN '❌ Out of Stock'
        WHEN i.quantity < p.reorder_level THEN '⚠️ Low Stock'
        ELSE '✅ In Stock'
    END as status
FROM products p
JOIN categories c ON p.category_id = c.category_id
JOIN inventory i ON p.product_id = i.product_id
ORDER BY random()
LIMIT 15;

-- ==========================================
-- 14. CREATE USEFUL VIEWS
-- ==========================================

-- Product Stock Status View
CREATE OR REPLACE VIEW vw_product_stock_status AS
SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    p.unit_price,
    COALESCE(i.quantity, 0) as current_stock,
    p.reorder_level,
    CASE 
        WHEN COALESCE(i.quantity, 0) = 0 THEN 'Out of Stock'
        WHEN COALESCE(i.quantity, 0) < p.reorder_level THEN 'Low Stock'
        ELSE 'In Stock'
    END as stock_status
FROM products p
LEFT JOIN categories c ON p.category_id = c.category_id
LEFT JOIN inventory i ON p.product_id = i.product_id
ORDER BY stock_status, p.product_name;

SELECT '✅ Seeding completed successfully!' as "Status";