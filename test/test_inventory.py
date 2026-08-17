# test_inventory.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.product import Product

def test_inventory():
    print("="*60)
    print("🔍 Testing Inventory Data")
    print("="*60)
    
    # Test get_all
    print("\n📦 Testing Product.get_all():")
    products = Product.get_all()
    print(f"  Found {len(products)} products")
    
    if products:
        print("\n  First 5 products:")
        for p in products[:5]:
            print(f"    ID: {p[0]}, Name: {p[1]}, Stock: {p[7] if len(p) > 7 else 0}")
    
    # Test low stock
    print("\n⚠️ Testing Product.get_low_stock():")
    low_stock = Product.get_low_stock()
    print(f"  Found {len(low_stock)} low stock products")
    
    if low_stock:
        for p in low_stock[:5]:
            print(f"    {p[1]}: {p[2]} units (reorder: {p[3]})")
    
    print("\n" + "="*60)
    print("✅ Test complete!")

if __name__ == "__main__":
    test_inventory()