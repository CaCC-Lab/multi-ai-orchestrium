#!/usr/bin/env python3
"""
Simple Todo List (add/list functionality)
A minimal implementation with only add and list functionality as requested
"""

class SimpleTodo:
    """Simple Todo class with add and list functionality"""
    
    def __init__(self):
        """Initialize an empty todo list"""
        self._tasks = []  # Private list to store tasks
        self._next_id = 1  # Counter for generating unique IDs
        
    def add(self, task):
        """
        Add a new task to the todo list
        
        Args:
            task (str): The task description to add
            
        Returns:
            int: The ID of the added task
        """
        if not isinstance(task, str):
            raise TypeError("Task must be a string")
        
        if not task.strip():
            raise ValueError("Task cannot be empty or whitespace only")
            
        task_item = {
            'id': self._next_id,
            'task': task.strip(),
            'completed': False
        }
        
        self._tasks.append(task_item)
        task_id = self._next_id
        self._next_id += 1
        
        return task_id
    
    def list(self):
        """
        List all tasks in the todo list
        
        Returns:
            list: A copy of all tasks in the list
        """
        # Return a copy to prevent external modification of internal state
        return [task.copy() for task in self._tasks]
    
    def get_task_count(self):
        """
        Get the total number of tasks
        
        Returns:
            int: Number of tasks in the list
        """
        return len(self._tasks)


def main():
    """Main function to demonstrate the simple todo list functionality"""
    todo = SimpleTodo()
    
    print("Simple Todo List - Add/List Functionality")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. Add task")
        print("2. List all tasks")
        print("3. Show task count")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            task = input("Enter task description: ").strip()
            try:
                task_id = todo.add(task)
                print(f"Task added with ID: {task_id}")
            except (ValueError, TypeError) as e:
                print(f"Error: {e}")
                
        elif choice == '2':
            tasks = todo.list()
            if tasks:
                print("\nAll Tasks:")
                for task in tasks:
                    status = "✓" if task['completed'] else "○"
                    print(f"  {task['id']}. [{status}] {task['task']}")
            else:
                print("\nNo tasks in the list.")
                
        elif choice == '3':
            count = todo.get_task_count()
            print(f"Total tasks: {count}")
            
        elif choice == '4':
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()