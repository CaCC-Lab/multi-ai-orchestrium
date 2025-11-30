#!/usr/bin/env python3
"""
Simple Todo List Application
Features: Add, Delete, List
"""

class TodoList:
    def __init__(self):
        self.todos = []
        self.next_id = 1

    def add(self, task):
        """Add a new task to the todo list"""
        todo_item = {
            'id': self.next_id,
            'task': task,
            'completed': False
        }
        self.todos.append(todo_item)
        self.next_id += 1
        print(f"Added task: {task}")

    def delete(self, task_id):
        """Delete a task by ID"""
        for i, todo in enumerate(self.todos):
            if todo['id'] == task_id:
                deleted_task = self.todos.pop(i)
                print(f"Deleted task: {deleted_task['task']}")
                return True
        print(f"Task with ID {task_id} not found.")
        return False

    def list_tasks(self):
        """List all tasks"""
        if not self.todos:
            print("No tasks in the list.")
            return
        
        print("\n=== Todo List ===")
        for todo in self.todos:
            status = "✓" if todo['completed'] else "○"
            print(f"{todo['id']}. [{status}] {todo['task']}")
        print("=================")

def main():
    todo_list = TodoList()
    
    while True:
        print("\n--- Todo List Menu ---")
        print("1. Add task")
        print("2. Delete task")
        print("3. List tasks")
        print("4. Exit")
        
        choice = input("Enter your choice (1-4): ")
        
        if choice == '1':
            task = input("Enter the task: ")
            todo_list.add(task)
        elif choice == '2':
            try:
                task_id = int(input("Enter task ID to delete: "))
                todo_list.delete(task_id)
            except ValueError:
                print("Please enter a valid task ID (number).")
        elif choice == '3':
            todo_list.list_tasks()
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()