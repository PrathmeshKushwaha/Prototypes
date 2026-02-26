import sqlite3
from core.extractor import SchemaExtractor
from core.parser import DynamicParser
from core.translator import SQLTranslator

def run_terminal_test():
    # 1. Setup - Connect to the SQLite file
    db_uri = "sqlite:///hospital.db"
    print(f"Connecting to {db_uri}...")
    
    # 2. Dynamic Initialization
    extractor = SchemaExtractor(db_uri)
    schema = extractor.generate_dynamic_schema()
    parser = DynamicParser(schema)
    translator = SQLTranslator(dialect='sqlite')

    print("\n--- HOSPITAL DB SYSTEM READY ---")
    print("Try: 'show doctors where specialty = Surgery'")
    print("Try: 'get patients where age > 30'")
    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("Natural Language > ").strip()
        
        if user_input.lower() == 'exit': break

        # 3. Process Input
        query_data = parser.parse_text(user_input)

        if query_data and isinstance(query_data, dict):
            try:
                # Generate SQL
                sql = translator.generate(query_data, schema)
                print(f"Executing SQL: {sql}")

                # 4. Actual Execution in SQLite
                conn = sqlite3.connect('hospital.db')
                cursor = conn.cursor()
                cursor.execute(sql)
                results = cursor.fetchall()
                
                # Display Results
                if results:
                    for row in results:
                        print(f" -> {row}")
                else:
                    print(" -> No records found.")
                conn.close()
                
            except Exception as e:
                print(f"Execution Error: {e}")
        else:
            print("System Error: Could not understand the request.")

if __name__ == "__main__":
    run_terminal_test()