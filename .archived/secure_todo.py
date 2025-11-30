#!/usr/bin/env python3
"""
Secure Todo List Application

A secure implementation of a todo list with basic functionality:
- Add tasks (with validation and sanitization)
- List all tasks (with proper isolation)
- Additional security measures to prevent injection and other vulnerabilities
"""

import re
from datetime import datetime
from typing import List, Dict, Optional, Union


class SecureTodoList:
    """
    A secure todo list manager with basic add/list operations and security features
    """
    def __init__(self, max_description_length: int = 1000):
        self._tasks = []  # Private attribute to prevent direct access
        self._next_id = 1
        self._max_description_length = max_description_length

    def add_task(self, description: str) -> int:
        """
        Add a new task to the list with validation and sanitization

        Args:
            description (str): Description of the task

        Returns:
            int: ID of the newly created task

        Raises:
            ValueError: If description is invalid
            TypeError: If description is not a string
        """
        # Type validation
        if not isinstance(description, str):
            raise TypeError("Task description must be a string")

        # Empty/whitespace validation
        if not description or not description.strip():
            raise ValueError("Task description cannot be empty")

        # Length validation to prevent DoS
        if len(description) > self._max_description_length:
            raise ValueError(f"Task description exceeds maximum length of {self._max_description_length} characters")

        # Sanitize input to prevent injection attacks
        sanitized_description = self._sanitize_description(description)

        # Create task with sanitized input
        task = {
            'id': self._next_id,
            'description': sanitized_description,
            'completed': False,
            'created_at': datetime.now()
        }

        self._tasks.append(task)
        task_id = self._next_id
        self._next_id += 1
        return task_id

    def _sanitize_description(self, description: str) -> str:
        """
        Sanitize the description to remove potentially dangerous content

        Args:
            description (str): Raw description

        Returns:
            str: Sanitized description
        """
        # Remove null bytes and other dangerous control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', description)

        # Additional sanitization could go here (e.g., SQL injection patterns, etc.)
        # For now, just return the cleaned version
        return sanitized

    def list_tasks(self, show_completed: Union[bool, None] = True) -> List[Dict]:
        """
        Get all tasks or filter by completion status with proper isolation

        Args:
            show_completed (bool, optional): Whether to include completed tasks.
                                           Defaults to True.
                                           None is treated as True.
                                           Non-boolean values are converted to boolean.

        Returns:
            list: List of tasks matching the criteria (returns a copy for isolation)
        """
        # Validate and normalize the parameter
        if not isinstance(show_completed, bool):
            # Convert to boolean for backward compatibility but warn about the type
            show_completed = bool(show_completed)

        # Create and return a deep copy of the tasks to prevent external modification
        result = []
        for task in self._tasks:
            if show_completed or not task['completed']:
                # Return a copy of each task to prevent modification
                task_copy = {
                    'id': task['id'],
                    'description': task['description'],
                    'completed': task['completed'],
                    'created_at': task['created_at']
                }
                result.append(task_copy)
        
        return result

    def get_task(self, task_id: int) -> Optional[Dict]:
        """
        Get a specific task by ID with proper isolation

        Args:
            task_id (int): ID of the task to retrieve

        Returns:
            dict or None: Task dictionary if found, None otherwise (returns a copy for isolation)
        """
        # Type validation
        if not isinstance(task_id, int):
            raise TypeError("Task ID must be an integer")

        # Value validation
        if task_id <= 0:
            return None

        for task in self._tasks:
            if task['id'] == task_id:
                # Return a copy of the task to prevent external modification
                return {
                    'id': task['id'],
                    'description': task['description'],
                    'completed': task['completed'],
                    'created_at': task['created_at']
                }
        return None

    @property
    def next_id(self) -> int:
        """
        Getter for next ID to maintain read-only access
        """
        return self._next_id

    def _validate_task_id(self, task_id: int) -> bool:
        """
        Validate if a task ID is potentially valid

        Args:
            task_id (int): Task ID to validate

        Returns:
            bool: True if valid, False otherwise
        """
        return isinstance(task_id, int) and task_id > 0


def main():
    """
    Main function to run the secure todo list application in CLI mode
    """
    todo = SecureTodoList()

    print("Secure Todo List Application")
    print("=" * 30)

    while True:
        print("\nOptions:")
        print("1. Add task")
        print("2. List all tasks")
        print("3. Show only pending tasks")
        print("4. Exit")

        try:
            choice = input("\nEnter your choice (1-4): ").strip()

            if choice == '1':
                description = input("Enter task description: ").strip()
                if description:
                    try:
                        task_id = todo.add_task(description)
                        print(f"Task added successfully with ID: {task_id}")
                    except (ValueError, TypeError) as e:
                        print(f"Error adding task: {e}")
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
                pending_tasks = todo.list_tasks(show_completed=False)
                if pending_tasks:
                    print("\nPending Tasks:")
                    for task in pending_tasks:
                        print(f"  {task['id']}. {task['description']}")
                else:
                    print("\nNo pending tasks.")

            elif choice == '4':
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please enter a number between 1-4.")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break


if __name__ == "__main__":
    main()