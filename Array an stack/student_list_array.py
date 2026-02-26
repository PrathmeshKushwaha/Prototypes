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

system = fun(10)

while True:
    print("\n" + "="*40)
    print("--- Welcome to Student Management System ---")
    print("1- See all Students")
    print("2- Insert a student")
    print("3- Delete a student")
    print("4- Update a student (Set)")
    print("5- Get student by index")
    print("6- Exit")
    
    choice = input("\nChoose an action (1-6): ")

    try:
        if choice == '1':
            system.print_all()

        elif choice == '2':
            name = input("Enter Student Name: ")
            idx = int(input(f"Enter index to insert at (0 to {system.size}): "))
            system.insert(idx, name)
            print(f"Successfully added {name}!")

        elif choice == '3':
            idx = int(input(f"Enter index to delete: "))
            removed = system.delete(idx)
            print(f"Removed: {removed}")

        elif choice == '4':
            idx = int(input("Enter index to update: "))
            name = input("Enter new Student Name: ")
            system.set(idx, name)
            print("Update successful.")

        elif choice == '5':
            idx = int(input("Enter index to fetch: "))
            print(f"Student at {idx}: {system.get(idx)}")

        elif choice == '6':
            print("Exiting system. Goodbye!")
            break
        
        else:
            print("Invalid choice, please try again.")

    except (IndexError, OverflowError, ValueError) as e:
        print(f"Error: {e}")