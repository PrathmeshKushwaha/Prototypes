import sqlite3

def init_db():
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    # Create Doctors Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS doctors 
                      (id INTEGER PRIMARY KEY, name TEXT, specialty TEXT)''')
    # Create Patients Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS patients 
                      (id INTEGER PRIMARY KEY, name TEXT, age INTEGER, insurance TEXT)''')
    
    # Insert Sample Data
    cursor.execute("INSERT OR IGNORE INTO doctors VALUES (1, 'Dr. Smith', 'Surgery')")
    cursor.execute("INSERT OR IGNORE INTO doctors VALUES (2, 'Dr. Adams', 'Radiology')")
    cursor.execute("INSERT OR IGNORE INTO patients VALUES (101, 'John Doe', 45, 'Aetna')")
    
    conn.commit()
    conn.close()
    print("Database 'hospital.db' is ready.")

if __name__ == "__main__":
    init_db()