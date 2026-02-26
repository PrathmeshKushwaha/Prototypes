from sqlalchemy import create_engine, inspect

class SchemaExtractor:
    def __init__(self, connection_string):
        # Example: 'mysql+pymysql://user:pass@host/dbname'
        self.engine = create_engine(connection_string)
        self.inspector = inspect(self.engine)

    def generate_dynamic_schema(self):
        dynamic_schema = {"tables": {}}
        table_names = self.inspector.get_table_names()
        
        for table in table_names:
            columns = self.inspector.get_columns(table)
            col_map = {}
            for col in columns:
                # col['type'] is a SQLAlchemy object like INTEGER() or VARCHAR()
                # We convert it to a simple string: 'string' or 'number'
                col_type = 'number' if str(col['type']).lower() in ['integer', 'int', 'float', 'decimal'] else 'string'
                
                col_map[col['name']] = {
                    "synonyms": [col['name'].replace("_", " ")],
                    "type": col_type
                }
            
            dynamic_schema["tables"][table] = {
                "synonyms": [table.replace("_", " ")],
                "columns": col_map
            }
        return dynamic_schema