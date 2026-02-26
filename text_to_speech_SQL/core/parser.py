from lark import Lark, Transformer

# This class turns the messy 'Tree' into a clean Python Dictionary
class SQLTransformer(Transformer):
    def start(self, children): return children[0]
    def query_expr(self, children):
        res = {"action": children[0], "table": children[1]}
        if len(children) > 2: res["filter"] = children[2]
        return res
    def action(self, n): return "select"
    def table_name(self, n): return str(n[0])
    def where_clause(self, n):
        return {"col": str(n[0]), "op": str(n[1]), "val": str(n[2])}
    def column_name(self, n): return str(n[0])
    def operator(self, n): return str(n[0])
    def value(self, n): return str(n[0]).strip("'").strip('"')

class DynamicParser:
    def __init__(self, schema):
        self.schema = schema
        self.grammar = self._generate_grammar()
        self.lark = Lark(self.grammar, start='start')

    def _generate_grammar(self):
        # Dynamically inject table and column names from your database
        tbls = " | ".join([f'"{t}"' for t in self.schema['tables'].keys()])
        all_cols = []
        for t in self.schema['tables'].values():
            all_cols.extend(t['columns'].keys())
        cols = " | ".join([f'"{c}"' for c in set(all_cols)])

        return f"""
            start: query_expr
            query_expr: action table_name [where_clause]
            action: "show" | "get" | "find" | "list" | "select"
            table_name: {tbls}
            where_clause: "where" column_name operator value
            column_name: {cols}
            operator: "=" | ">" | "<" | "!="
            QUOTED_STRING: /"[^"\\]*(?:\\.[^"\\]*)*"/ | /'[^'\\]*(?:\\.[^'\\]*)*'/
            value: WORD | NUMBER | QUOTED_STRING
            
            %import common.WORD
            %import common.NUMBER
            %import common.WS
            %ignore WS
        """

    def parse_text(self, text):
        try:
            tree = self.lark.parse(text.lower())
            return SQLTransformer().transform(tree)
        except:
            return self.fallback_guess(text)

    def fallback_guess(self, text):
        # Hybrid logic: If grammar fails, look for any known table name
        words = text.lower().split()
        for table in self.schema['tables'].keys():
            if table in words:
                return {"action": "select", "table": table, "fallback": True}
        return None