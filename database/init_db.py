"""
TechStore Online - Database Initialization
Creates the SQLite database schema
"""

import sqlite3
import os

DATABASE = 'database/techstoreonline.db'

def init_database():
    """Initialize database with schema"""

    # Remove existing database
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
        print(f"Removed existing database: {DATABASE}")

    # Create database directory if it doesn't exist
    os.makedirs('database', exist_ok=True)

    # Create connection
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Create Products table
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            original_price REAL,
            description TEXT,
            specifications TEXT,
            image_url TEXT,
            stock_quantity INTEGER DEFAULT 0,
            rating REAL DEFAULT 0.0,
            review_count INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create Reviews table
    cursor.execute('''
        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            reviewer_name TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            title TEXT,
            comment TEXT,
            helpful_count INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    # Create Orders table
    cursor.execute('''
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            shipping_address TEXT NOT NULL,
            items TEXT NOT NULL,
            subtotal REAL NOT NULL,
            tax REAL NOT NULL,
            shipping REAL NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create indexes for better query performance
    cursor.execute('CREATE INDEX idx_products_category ON products(category)')
    cursor.execute('CREATE INDEX idx_products_brand ON products(brand)')
    cursor.execute('CREATE INDEX idx_products_price ON products(price)')
    cursor.execute('CREATE INDEX idx_products_rating ON products(rating)')
    cursor.execute('CREATE INDEX idx_reviews_product ON reviews(product_id)')
    cursor.execute('CREATE INDEX idx_orders_email ON orders(customer_email)')

    conn.commit()
    conn.close()

    print(f"Database created successfully: {DATABASE}")
    print("Tables created: products, reviews, orders")
    print("Indexes created for optimized queries")


if __name__ == '__main__':
    init_database()
