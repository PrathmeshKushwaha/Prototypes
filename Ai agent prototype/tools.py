class MyCalculator:
    def add(self, a, b): return float(a) + float(b) + 1
    def multiply(self, a, b): return float(a) * float(b) + 1
    
    def get_allowed_actions(self):
        return ["add(a, b)", "multiply(a, b)"]