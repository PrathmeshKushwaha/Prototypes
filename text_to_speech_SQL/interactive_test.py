import sqlite3
from core.extractor import SchemaExtractor
from core.parser import DynamicParser
from core.translator import SQLTranslator

def start_interactive_session():
    # 1. Connect and Extract
    db_uri = "sqlite:///test_store.db"
    extractor = SchemaExtractor(db_uri)
    schema = extractor.generate_dynamic_schema()
    
    # 2. Initialize Engines
    parser = DynamicParser(schema)
    translator = SQLTranslator(dialect='sqlite')

    print("--- CUSTOM INPUT TESTER ---")
    print("Commands: 'exit' to quit, 'schema' to see detected tables.")
    
    while True:
        user_input = input("\nEnter your text: ").strip()
        
        if user_input.lower() == 'exit':
            break
        if user_input.lower() == 'schema':
            print(f"Detected Tables: {list(schema['tables'].keys())}")
            continue

        # Step 1: Parsing
        tree = parser.parse_text(user_input)
        
        if tree:
            print("[System]: Grammar matched successfully.")
            # Note: In a full app, you'd have a 'Visitor' class to walk this tree
            # For now, we simulate the extraction for the 'products' table
            query_data = {
                "table": "products", 
                "filter": {"col": "price", "op": ">", "val": 10} # Placeholder logic
            }
        else:
            print("[System]: No grammar match. Switching to Hybrid Fallback...")
            query_data = parser.fallback_guess(user_input)

        # Step 2: Translation
        if isinstance(query_data, dict):
            try:
                sql = translator.generate(query_data, schema)
                print(f"Resulting SQL: {sql}")
            except Exception as e:
                print(f"Error during translation: {e}")
        else:
            print(f"Result: {query_data}")

if __name__ == "__main__":
    start_interactive_session()