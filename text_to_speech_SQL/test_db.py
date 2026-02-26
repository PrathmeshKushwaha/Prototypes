import sqlite3

def create_mock_db():
    conn = sqlite3.connect('test_store.db')
    cursor = conn.cursor()
    
    # Create a table
    cursor.execute('''CREATE TABLE IF NOT EXISTS products 
                      (id INTEGER PRIMARY KEY, name TEXT, price REAL, stock INTEGER)''')
    
    # Insert dummy data
    cursor.execute("INSERT INTO products (name, price, stock) VALUES ('Laptop', 1200.50, 10)")
    cursor.execute("INSERT INTO products (name, price, stock) VALUES ('Mouse', 25.00, 50)")
    
    conn.commit()
    conn.close()
    print("Test database 'test_store.db' created successfully.")

if __name__ == "__main__":
    create_mock_db()