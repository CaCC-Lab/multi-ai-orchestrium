#!/usr/bin/env python3
"""
Simple Todo List Application
Features: Add, Delete, and Display tasks
"""

class TodoList:
    def __init__(self):
        self.tasks = []
        self.next_id = 1

    def add_task(self, task):
        """Add a new task to the todo list"""
        task_item = {
            'id': self.next_id,
            'task': task,
            'completed': False
        }
        self.tasks.append(task_item)
        self.next_id += 1
        return task_item['id']

    def delete_task(self, task_id):
        """Delete a task by its ID"""
        for i, task in enumerate(self.tasks):
            if task['id'] == task_id:
                del self.tasks[i]
                return True
        return False

    def display_tasks(self):
        """Display all tasks in the todo list"""
        if not self.tasks:
            print("No tasks in the list.")
            return

        print("\nYour Todo List:")
        print("-" * 40)
        for task in self.tasks:
            status = "✓" if task['completed'] else " "
            print(f"[{status}] {task['id']}. {task['task']}")
        print("-" * 40)


def main():
    """Main function to run the Todo list application"""
    todo = TodoList()

    print("Simple Todo List Application")
    print("Commands: add, delete, list, quit")
    print("Type 'help' for more information on commands")

    while True:
        command = input("\nEnter command: ").strip().lower()

        if command == 'quit' or command == 'q':
            print("Goodbye!")
            break
        elif command == 'help':
            print("\nAvailable commands:")
            print("  add <task>    - Add a new task")
            print("  delete <id>   - Delete a task by ID")
            print("  list          - Show all tasks")
            print("  quit/q        - Exit the application")
            print("  help          - Show this help message")
        elif command.startswith('add '):
            task = command[4:].strip()
            if task:
                task_id = todo.add_task(task)
                print(f"Added task with ID: {task_id}")
            else:
                print("Please provide a task description. Usage: add <task>")
        elif command.startswith('delete '):
            try:
                task_id = int(command[7:].strip())
                if todo.delete_task(task_id):
                    print(f"Deleted task with ID: {task_id}")
                else:
                    print(f"Task with ID {task_id} not found.")
            except ValueError:
                print("Please provide a valid task ID. Usage: delete <id>")
        elif command == 'list' or command == 'l':
            todo.display_tasks()
        else:
            print("Unknown command. Type 'help' for available commands.")


if __name__ == "__main__":
    main()