class CommandPalette:
    def __init__(self):
        pass

    def display_output(self, result):
        print("=== Result ===")
        print(result)
        print("==============")

    def get_input(self):
        return input("Enter command: ")
