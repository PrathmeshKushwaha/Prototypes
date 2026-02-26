from pypika import Query, Table, Field, Order

class SQLTranslator:
    def __init__(self, dialect='mysql'):
        # Dialect can be 'mysql', 'postgresql', 'sqlite', 'oracle', etc.
        self.dialect = dialect.lower()

    def generate(self, data, schema):
        tbl_name = data['table']
        tbl = Table(tbl_name)
        q = Query.from_(tbl).select('*')

        if 'filter' in data:
            f = data['filter']
            col_name = f['col']
            val = f['val']
            
            # Get the type from our schema
            col_type = schema['tables'][tbl_name]['columns'][col_name]['type']

            # PyPika handles quoting automatically, but we must provide the right Python type
            if col_type == 'number':
                processed_val = float(val) if '.' in str(val) else int(val)
            else:
                processed_val = str(val) # PyPika will wrap this in 'quotes'

            # Build the condition
            field = Field(col_name)
            if f['op'] == '=': q = q.where(field == processed_val)
            elif f['op'] == '>': q = q.where(field > processed_val)
            
        return q.get_sql()