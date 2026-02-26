from core.extractor import SchemaExtractor
from core.normalizer import Normalizer
from core.parser import DynamicParser
from core.translator import SQLTranslator

def run_app():
    # 1. Initialize (The 'Dynamic' part)
    db_uri = input("Enter Database Connection String: ")
    extractor = SchemaExtractor(db_uri)
    schema = extractor.generate_dynamic_schema()
    
    parser = DynamicParser(schema)
    db_choice = input("Select DB (mysql/postgres/sqlite): ")
    translator = SQLTranslator(dialect=db_choice)

    print("\nSystem Ready. Ask your question (e.g., 'show users where age is 30')")

    while True:
        user_input = input("\nQuery > ")
        if user_input.lower() in ['exit', 'quit']: break

        # 2. Layer 1: Grammar (High Accuracy)
        tree = parser.parse_text(user_input)
        
        if tree:
            # Extract data from Lark tree nodes
            # (Simplified logic for demonstration)
            query_data = {
                "table": tree.children[1].children[0].value,
                "columns": "*",
                "filter": {
                    "col": tree.children[2].children[1].children[0].value,
                    "op": tree.children[2].children[2].children[0].value,
                    "val": tree.children[2].children[3].children[0].value
                }
            }
        else:
            # 3. Layer 2: Hybrid Fallback (The 'Guess')
            print("Grammar failed. Attempting fallback...")
            query_data = parser.fallback_guess(user_input)

        # 4. Final Output
        if isinstance(query_data, dict):
            sql = translator.generate(query_data)
            print(f"Generated SQL: {sql}")
        else:
            print(query_data) # Error message

run_app()