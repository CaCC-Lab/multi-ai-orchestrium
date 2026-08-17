#!/usr/bin/env python3
"""
Simple Task Management System
Features: Create, list, complete, and delete tasks
"""

class Task:
    """Represents a single task"""
    def __init__(self, task_id, description, completed=False):
        self.id = task_id
        self.description = description
        self.completed = completed

    def __str__(self):
        status = "✓" if self.completed else "○"
        return f"[{status}] {self.id}: {self.description}"


class TaskManager:
    """Manages a collection of tasks"""
    def __init__(self):
        # Maintain tasks in a dict for O(1) lookups/deletes while preserving insertion order
        self._tasks = {}
        self.next_id = 1

    def create_task(self, description):
        """Create a new task and return its ID"""
        task = Task(self.next_id, description)
        task_id = self.next_id
        self._tasks[task_id] = task
        self.next_id += 1
        return task_id

    def list_tasks(self):
        """Return a list of all tasks"""
        return list(self._tasks.values())

    def get_task(self, task_id):
        """Get a specific task by ID"""
        return self._tasks.get(task_id)

    def complete_task(self, task_id):
        """Mark a task as completed"""
        task = self._tasks.get(task_id)
        if task:
            task.completed = True
            return True
        return False

    def delete_task(self, task_id):
        """Delete a task by ID"""
        return self._tasks.pop(task_id, None) is not None
    
    def update_task(self, task_id, new_description):
        """Update a task's description"""
        task = self._tasks.get(task_id)
        if task:
            task.description = new_description
            return True
        return False


def main():
    tm = TaskManager()

    print("Welcome to the Simple Task Management System!")
    print("Available commands: create, list, complete, delete, update, quit")

    while True:
        print("\nChoose an option:")
        print("1. Create a task")
        print("2. List all tasks")
        print("3. Complete a task")
        print("4. Delete a task")
        print("5. Update a task")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == '1':
            description = input("Enter task description: ").strip()
            if description:
                task_id = tm.create_task(description)
                print(f"Created task with ID: {task_id}")
            else:
                print("Task description cannot be empty!")

        elif choice == '2':
            tasks = tm.list_tasks()
            if tasks:
                print("\n--- Task List ---")
                for task in tasks:
                    print(task)
            else:
                print("\nNo tasks available.")

        elif choice == '3':
            try:
                task_id = int(input("Enter task ID to complete: "))
                if tm.complete_task(task_id):
                    print(f"Task {task_id} marked as completed!")
                else:
                    print(f"Task {task_id} not found!")
            except ValueError:
                print("Please enter a valid task ID (number)")

        elif choice == '4':
            try:
                task_id = int(input("Enter task ID to delete: "))
                if tm.delete_task(task_id):
                    print(f"Task {task_id} deleted!")
                else:
                    print(f"Task {task_id} not found!")
            except ValueError:
                print("Please enter a valid task ID (number)")

        elif choice == '5':
            try:
                task_id = int(input("Enter task ID to update: "))
                task = tm.get_task(task_id)
                if task:
                    new_description = input(f"Enter new description (current: {task.description}): ").strip()
                    if new_description:
                        if tm.update_task(task_id, new_description):
                            print(f"Task {task_id} updated!")
                        else:
                            print(f"Failed to update task {task_id}")
                    else:
                        print("Task description cannot be empty!")
                else:
                    print(f"Task {task_id} not found!")
            except ValueError:
                print("Please enter a valid task ID (number)")

        elif choice == '6':
            print("Thank you for using the Task Management System!")
            break

        else:
            print("Invalid choice. Please enter 1-6.")


if __name__ == "__main__":
    main()
