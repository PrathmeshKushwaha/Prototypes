class TextEditor:
    def __init__(self):
        self.content = ""
        self.undo_stack = []
        self.redo_stack = []

    def type_text(self, new_text):
        self.undo_stack.append(self.content)
        self.redo_stack.clear()
        self.content += new_text
        print(f"Typed: '{new_text}'")

    def undo(self):
        if not self.undo_stack:
            print("Nothing to undo!")
            return

        self.redo_stack.append(self.content)
        self.content = self.undo_stack.pop()
        print("Undo performed.")

    def redo(self):
        if not self.redo_stack:
            print("Nothing to redo!")
            return
        self.undo_stack.append(self.content)
        self.content = self.redo_stack.pop()
        print("Redo performed.")

    def display(self):
        print("\n" + "-"*20)
        print(f"Current Document: {self.content}")
        print("-"*20)

editor = TextEditor()

while True:
    editor.display()
    print("Commands: [type] <text> | [undo] | [redo] | [exit]")
    cmd_input = input("Enter command: ").strip().split(' ', 1)
    
    action = cmd_input[0].lower()

    if action == 'type' and len(cmd_input) > 1:
        editor.type_text(cmd_input[1])
    elif action == 'undo':
        editor.undo()
    elif action == 'redo':
        editor.redo()
    elif action == 'exit':
        break
    else:
        print("Unknown command or missing text.")