import sqlite3
import os

DB_NAME = "grocery.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    """Initialize the database tables."""
    conn = get_connection()
    c = conn.cursor()
    
    # Supermarkets
    c.execute('''CREATE TABLE IF NOT EXISTS supermarkets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                )''')
    
    # Receipts
    c.execute('''CREATE TABLE IF NOT EXISTS receipts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    supermarket_id INTEGER,
                    date TEXT,
                    raw_text TEXT,
                    image_hash TEXT UNIQUE,
                    FOREIGN KEY(supermarket_id) REFERENCES supermarkets(id)
                )''')
    
    # Prices
    c.execute('''CREATE TABLE IF NOT EXISTS prices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    receipt_id INTEGER,
                    product_raw_name TEXT NOT NULL,
                    price REAL NOT NULL,
                    product_normalized_name TEXT,
                    FOREIGN KEY(receipt_id) REFERENCES receipts(id)
                )''')
    
    conn.commit()
    conn.close()

def save_receipt(supermarket_name, date, raw_text, items, image_hash=None):
    """Saves a receipt and its items to the database."""
    conn = get_connection()
    c = conn.cursor()
    
    try:
        # 1. Get or Create Supermarket
        c.execute("SELECT id FROM supermarkets WHERE name = ?", (supermarket_name,))
        result = c.fetchone()
        if result:
            supermarket_id = result[0]
        else:
            c.execute("INSERT INTO supermarkets (name) VALUES (?)", (supermarket_name,))
            supermarket_id = c.lastrowid
            
        # 2. Create Receipt
        # Check for duplicate by hash if provided
        if image_hash:
            c.execute("SELECT id FROM receipts WHERE image_hash = ?", (image_hash,))
            if c.fetchone():
                return False, "Receipt already exists (duplicate image)."

        c.execute("INSERT INTO receipts (supermarket_id, date, raw_text, image_hash) VALUES (?, ?, ?, ?)",
                  (supermarket_id, date, raw_text, image_hash))
        receipt_id = c.lastrowid
        
        # 3. Insert Prices
        for item in items:
            c.execute("INSERT INTO prices (receipt_id, product_raw_name, price) VALUES (?, ?, ?)",
                      (receipt_id, item['name'], item['price']))
        
        conn.commit()
        return True, f"Receipt saved with {len(items)} items."
        
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def find_cheapest(product_query):
    """Finds the cheapest price for a product across supermarkets."""
    conn = get_connection()
    c = conn.cursor()
    
    # Simple case-insensitive containment search
    query = f"%{product_query}%"
    
    sql = '''
        SELECT 
            p.product_raw_name, 
            p.price, 
            s.name as supermarket, 
            r.date
        FROM prices p
        JOIN receipts r ON p.receipt_id = r.id
        JOIN supermarkets s ON r.supermarket_id = s.id
        WHERE p.product_raw_name LIKE ?
        ORDER BY p.price ASC
    '''
    
    c.execute(sql, (query,))
    results = c.fetchall()
    conn.close()
    
    return [{"product": r[0], "price": r[1], "supermarket": r[2], "date": r[3]} for r in results]

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
