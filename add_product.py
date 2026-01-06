"""Utility script to add products to monitor."""
import sys
from models import Database, Product


def add_product(url: str):
    """Add a product URL to the monitoring list."""
    db = Database()
    db.init_db()
    session = db.get_session()
    
    try:
        existing = session.query(Product).filter(Product.url == url).first()
        if existing:
            print(f"Product with URL {url} already exists (ID: {existing.id})")
            return
        
        product = Product(url=url)
        session.add(product)
        session.commit()
        print(f"Product added successfully (ID: {product.id})")
        
    except Exception as e:
        print(f"Error adding product: {e}")
        session.rollback()
    finally:
        session.close()


def list_products():
    """List all monitored products."""
    db = Database()
    session = db.get_session()
    
    try:
        products = session.query(Product).all()
        if not products:
            print("No products in database.")
            return
        
        print(f"\nFound {len(products)} product(s):\n")
        for product in products:
            print(f"ID: {product.id}")
            print(f"URL: {product.url}")
            print(f"Title: {product.title or 'Not fetched yet'}")
            print(f"ASIN: {product.asin or 'Not fetched yet'}")
            print("-" * 50)
            
    finally:
        session.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python add_product.py add <url>  - Add a product URL")
        print("  python add_product.py list       - List all products")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "add":
        if len(sys.argv) < 3:
            print("Error: URL required")
            sys.exit(1)
        add_product(sys.argv[2])
    elif command == "list":
        list_products()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


