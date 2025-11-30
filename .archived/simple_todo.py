#!/usr/bin/env python3
"""
Simple Todo List Application

A minimal, clean implementation of a todo list with basic functionality:
- Add tasks
- Complete tasks
- List all tasks
- Delete tasks
"""
import re
from datetime import datetime
import threading


class SimpleTodoList:
    """
    A simple todo list manager with basic CRUD operations
    """
    def __init__(self):
        self.__tasks = []  # Private attribute
        self.__next_id = 1  # Private attribute
        self.__lock = threading.Lock()  # For thread safety

    @property
    def next_id(self):
        """Read-only access to next_id"""
        with self.__lock:
            return self.__next_id

    @property
    def tasks(self):
        """Read-only access to tasks for testing/verification (returns safe copies)"""
        with self.__lock:
            # Return safe copies to prevent external modification while allowing testing
            return [{'id': t['id'], 'description': t['description'],
                    'completed': t['completed'], 'created_at': t['created_at']}
                    for t in self.__tasks]

    def add_task(self, description):
        """
        Add a new task to the list

        Args:
            description (str): Description of the task

        Returns:
            int: ID of the newly created task
        """
        # Validate input type
        if not isinstance(description, str):
            raise TypeError("Task description must be a string")

        # Sanitize input to prevent injection attacks
        cleaned_description = self._sanitize_input(description)

        # Normalize whitespace and trim
        normalized_description = re.sub(r'\s+', ' ', cleaned_description.strip())

        # Validate length limit
        if len(normalized_description) > 5000:  # Reasonable limit to prevent DoS
            raise ValueError("Task description is too long (max 5000 characters)")

        # Empty check after cleaning
        if not normalized_description:
            raise ValueError("Task description cannot be empty")

        # Create task with sanitized data
        with self.__lock:
            task = {
                'id': self.__next_id,
                'description': normalized_description,
                'completed': False,
                'created_at': datetime.now()
            }

            self.__tasks.append(task)
            task_id = self.__next_id
            self.__next_id += 1
            return task_id

    def complete_task(self, task_id):
        """
        Mark a task as completed

        Args:
            task_id (int): ID of the task to complete

        Returns:
            bool: True if task was found and completed, False otherwise
        """
        # Validate input type
        if not isinstance(task_id, int) or task_id <= 0:
            raise TypeError("Task ID must be a positive integer")

        with self.__lock:
            for task in self.__tasks:
                if task['id'] == task_id:
                    task['completed'] = True
                    return True
            return False

    def uncomplete_task(self, task_id):
        """
        Mark a task as not completed

        Args:
            task_id (int): ID of the task to uncomplete

        Returns:
            bool: True if task was found and uncompleted, False otherwise
        """
        # Validate input type
        if not isinstance(task_id, int) or task_id <= 0:
            raise TypeError("Task ID must be a positive integer")

        with self.__lock:
            for task in self.__tasks:
                if task['id'] == task_id:
                    task['completed'] = False
                    return True
            return False

    def delete_task(self, task_id):
        """
        Delete a task from the list

        Args:
            task_id (int): ID of the task to delete

        Returns:
            bool: True if task was found and deleted, False otherwise
        """
        # Validate input type
        if not isinstance(task_id, int) or task_id <= 0:
            raise TypeError("Task ID must be a positive integer")

        with self.__lock:
            for i, task in enumerate(self.__tasks):
                if task['id'] == task_id:
                    del self.__tasks[i]
                    return True
            return False

    def list_tasks(self, show_completed=True):
        """
        Get all tasks or filter by completion status

        Args:
            show_completed (bool): Whether to include completed tasks. Must be boolean.

        Returns:
            list: List of tasks matching the criteria (safe copies)
        """
        # Validate input type
        if not isinstance(show_completed, bool):
            raise TypeError("show_completed must be a boolean")

        with self.__lock:
            if show_completed:
                # Return deep copies to prevent external modification
                return [{'id': t['id'], 'description': t['description'],
                        'completed': t['completed'], 'created_at': t['created_at']}
                        for t in self.__tasks]
            else:
                return [{'id': t['id'], 'description': t['description'],
                        'completed': t['completed'], 'created_at': t['created_at']}
                        for t in self.__tasks if not t['completed']]

    def get_task(self, task_id):
        """
        Get a specific task by ID

        Args:
            task_id (int): ID of the task to retrieve

        Returns:
            dict or None: Safe copy of task dictionary if found, None otherwise
        """
        # Validate input type
        if not isinstance(task_id, int) or task_id <= 0:
            raise TypeError("Task ID must be a positive integer")

        with self.__lock:
            for task in self.__tasks:
                if task['id'] == task_id:
                    # Return a safe copy to prevent external modification
                    return {'id': task['id'], 'description': task['description'],
                           'completed': task['completed'], 'created_at': task['created_at']}
            return None

    def count_tasks(self, completed=None):
        """
        Count tasks, optionally filtered by completion status

        Args:
            completed (bool, optional): If specified, count only tasks with this completion status

        Returns:
            int: Number of tasks matching criteria
        """
        # Validate input type if provided
        if completed is not None and not isinstance(completed, bool):
            raise TypeError("completed parameter must be a boolean or None")

        with self.__lock:
            if completed is None:
                return len(self.__tasks)
            return len([task for task in self.__tasks if task['completed'] == completed])

    def _sanitize_input(self, text):
        """
        Sanitize input text to prevent injection attacks and remove dangerous characters

        Args:
            text (str): Input text to sanitize

        Returns:
            str: Sanitized text
        """
        if not isinstance(text, str):
            return str(text) if text is not None else ""

        # Remove control characters except whitespace
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)

        # Additional sanitization could be added here
        return sanitized

    @property
    def tasks_count(self):
        """Read-only access to total number of tasks"""
        with self.__lock:
            return len(self.__tasks)

    def list_tasks_paginated(self, page=1, page_size=50):
        """
        Get tasks with pagination to handle large lists efficiently

        Args:
            page (int): Page number (1-indexed)
            page_size (int): Number of items per page

        Returns:
            tuple: (list of tasks, total count, has_next_page)
        """
        if not isinstance(page, int) or page < 1:
            raise TypeError("Page must be a positive integer")
        if not isinstance(page_size, int) or page_size < 1:
            raise TypeError("Page size must be a positive integer")

        with self.__lock:
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            all_tasks = self.list_tasks()  # Returns copies
            paginated_tasks = all_tasks[start_idx:end_idx]
            total_count = len(all_tasks)
            has_next_page = end_idx < total_count

            return paginated_tasks, total_count, has_next_page


def main():
    """
    Main function to run the simple todo list application in CLI mode
    """
    todo = SimpleTodoList()
    
    print("Simple Todo List Application")
    print("=" * 30)
    
    while True:
        print("\nOptions:")
        print("1. Add task")
        print("2. List all tasks")
        print("3. Complete task")
        print("4. Delete task")
        print("5. Show pending tasks")
        print("6. Exit")
        
        try:
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == '1':
                description = input("Enter task description: ").strip()
                if description:
                    task_id = todo.add_task(description)
                    print(f"Task added successfully with ID: {task_id}")
                else:
                    print("Task description cannot be empty!")
                    
            elif choice == '2':
                tasks = todo.list_tasks()
                if tasks:
                    print("\nAll Tasks:")
                    for task in tasks:
                        status = "✓" if task['completed'] else "○"
                        print(f"  {task['id']}. [{status}] {task['description']}")
                else:
                    print("\nNo tasks in the list.")
                    
            elif choice == '3':
                if todo.count_tasks(completed=False) == 0:
                    print("No pending tasks to complete.")
                else:
                    task_id = int(input("Enter task ID to mark as completed: "))
                    if todo.complete_task(task_id):
                        print(f"Task {task_id} marked as completed.")
                    else:
                        print(f"Task with ID {task_id} not found.")
                        
            elif choice == '4':
                if not todo.tasks:
                    print("No tasks to delete.")
                else:
                    task_id = int(input("Enter task ID to delete: "))
                    if todo.delete_task(task_id):
                        print(f"Task {task_id} deleted successfully.")
                    else:
                        print(f"Task with ID {task_id} not found.")
                        
            elif choice == '5':
                pending_tasks = todo.list_tasks(show_completed=False)
                if pending_tasks:
                    print("\nPending Tasks:")
                    for task in pending_tasks:
                        print(f"  {task['id']}. {task['description']}")
                else:
                    print("\nNo pending tasks.")
                    
            elif choice == '6':
                print("Goodbye!")
                break
                
            else:
                print("Invalid choice. Please enter a number between 1-6.")
                
        except ValueError as e:
            print(f"Invalid input: {e}")
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break


if __name__ == "__main__":
    main()