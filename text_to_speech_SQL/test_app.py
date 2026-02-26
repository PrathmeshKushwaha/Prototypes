from core.extractor import SchemaExtractor
from core.parser import DynamicParser
from core.translator import SQLTranslator
import os

# 1. Setup paths
db_path = "sqlite:///test_store.db"

def run_test():
    if not os.path.exists("test_store.db"):
        print("Run setup_test_db.py first!")
        return

    # 2. Extract Schema
    print("--- 1. Extracting Schema ---")
    extractor = SchemaExtractor(db_path)
    schema = extractor.generate_dynamic_schema()
    print(f"Detected Tables: {list(schema['tables'].keys())}")

    # 3. Initialize Parser and Translator
    parser = DynamicParser(schema)
    translator = SQLTranslator(dialect='sqlite')

    # 4. Test Queries
    test_queries = [
        "show products where price > 100",
        "get products where name = Laptop",
        "I want to see the products table" # This should trigger the Hybrid Fallback
    ]

    print("\n--- 2. Running Tests ---")
    for q in test_queries:
        print(f"\nUser Input: '{q}'")
        
        # Try Grammar
        tree = parser.parse_text(q)
        
        if tree:
            print("Status: Grammar Match")
            # For testing, we simulate the tree extraction logic
            tbl = "products" 
            col = "price" if ">" in q else "name"
            op = ">" if ">" in q else "="
            val = "100" if ">" in q else "Laptop"
            
            query_data = {
                "table": tbl,
                "filter": {"col": col, "op": op, "val": val}
            }
        else:
            print("Status: Falling back to Keyword Guess...")
            query_data = parser.fallback_guess(q)

        # Generate SQL
        if isinstance(query_data, dict):
            sql = translator.generate(query_data, schema)
            print(f"Generated SQL: {sql}")
        else:
            print(query_data)

if __name__ == "__main__":
    run_test()