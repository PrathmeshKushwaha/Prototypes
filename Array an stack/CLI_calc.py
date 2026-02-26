class fun():
    def __init__(self, capacity):
        self.arr = [None] * capacity
        self.size = 0
        self.capacity = capacity
    
    def print_all(self):
        if self.size == 0:
            print("\n[!] The list is currently empty.")
            return
        print("\n--- Student List ---")
        for i in range(self.size):
            print(f"Index {i} : {self.arr[i]}")
    
    def insert(self, indx, val):
        if indx < 0 or indx > self.size:
            raise IndexError("Invalid Index")
        if self.size >= self.capacity:
            raise OverflowError("Array is full")
        
        for i in range(self.size, indx, -1):
            self.arr[i] = self.arr[i-1]
        self.arr[indx] = val
        self.size += 1
    
    def delete(self, indx):
        if indx < 0 or indx >= self.size:
            raise IndexError("Invalid index")
        
        val = self.arr[indx]

        for i in range(indx, self.size - 1):
            self.arr[i] = self.arr[i+1]
        
        self.arr[self.size - 1] = None
        self.size -= 1
        return val
    
    def get(self, indx):
        if indx < 0 or indx >= self.size:
            raise IndexError("Invalid index")
        return self.arr[indx]
    
    def set(self, indx, val):
        if indx < 0 or indx >= self.size:
            raise IndexError("Invalid index")
        self.arr[indx] = val

class Stack:
    def __init__(self, capacity):
        self.storage = [None] * capacity
        self.top = -1 
        self.capacity = capacity

    def push(self, data):
        if self.top == self.capacity - 1:
            print("Stack Overflow! Cannot add more actions.")
            return False
        self.top += 1
        self.storage[self.top] = data
        return True

    def pop(self):
        if self.is_empty():
            print("Stack Underflow! Nothing to undo/redo.")
            return None
        data = self.storage[self.top]
        self.storage[self.top] = None
        self.top -= 1
        return data

    def is_empty(self):
        return self.top == -1

    def peek(self):
        return self.storage[self.top] if not self.is_empty() else None

history = fun(10)
undo_stack = Stack(10)
redo_stack = Stack(10)
current_val = 0

print("--- Custom DS Calculator ---")

history = fun(20) 
undo_stack = Stack(20)
redo_stack = Stack(20)
current_val = None

while True:
    if current_val is None:
        print("\n[ System: Waiting for start ]")
        user_input = input("Enter start (e.g., '10' or '5 + 5') or 'exit': ").strip().lower()
    else:
        print(f"\n[ Current Total: {current_val} ]")
        print("Commands: +, -, *, /, undo, redo, history, reset, exit")
        user_input = input(">> ").strip().lower()

    if user_input == 'exit':
        break
    
    if user_input == 'history':
        print("\n--- SESSION HISTORY ---")
        history.print_all()
        continue

    if user_input == 'reset':
        current_val = None
        print("Calculator Reset.")
        continue

    if user_input == 'undo':
        prev = undo_stack.pop()
        if prev is not None:
            redo_stack.push(current_val)
            current_val = prev
        continue

    if user_input == 'redo':
        nxt = redo_stack.pop()
        if nxt is not None:
            undo_stack.push(current_val)
            current_val = nxt
        continue

    try:
        parts = user_input.split()
        
        if current_val is None:
            if len(parts) == 1:
                current_val = float(parts[0])
                history.insert(history.size, f"Started at {current_val}")
            elif len(parts) == 3:
                n1, op, n2 = float(parts[0]), parts[1], float(parts[2])
                if op == '+': current_val = n1 + n2
                elif op == '-': current_val = n1 - n2
                elif op == '*': current_val = n1 * n2
                elif op == '/': current_val = n1 / n2
                history.insert(history.size, f"Initial: {n1} {op} {n2} = {current_val}")
            else:
                print("Invalid start. Type a number or '5 + 5'.")

        else:
            if len(parts) == 2:
                op, num = parts[0], float(parts[1])
                
                undo_stack.push(current_val)
                while not redo_stack.is_empty(): redo_stack.pop()

                old_val = current_val
                if op == '+': current_val += num
                elif op == '-': current_val -= num
                elif op == '*': current_val *= num
                elif op == '/': current_val /= num
                
                history.insert(history.size, f"{old_val} {op} {num} = {current_val}")
            else:
                print("Format error. Use: <op> <num> (e.g. + 10)")

    except Exception as e:
        print(f"Error: {e}")