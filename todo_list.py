from collections import OrderedDict


class TodoList:
    def __init__(self):
        self.items = []  # For the simple interface
        # Preserve insertion order for display while enabling O(1) lookups/deletes
        self._todos = OrderedDict()
        self.next_id = 1  # For the complex interface

    @property
    def todos(self):
        """Expose tasks as a list for compatibility with existing callers"""
        return list(self._todos.values())

    def add(self, task):
        """Add task method that works for both interfaces"""
        # Check if task is a string
        if not isinstance(task, str):
            raise TypeError(f"Task must be a string, got {type(task).__name__}")

        # Add to simple list
        self.items.append(task)

        # Add to complex list with metadata
        task_entry = {
            'id': self.next_id,
            'task': task,
            'completed': False
        }
        task_id = self.next_id
        self._todos[task_id] = task_entry
        self.next_id += 1
        return task_id

    def list(self):
        """Simple list method for basic functionality"""
        return self.items

    def add_task(self, task):
        """Add task method that returns True on success (for compatibility with basic tests)"""
        # Handle None specially - return False to indicate failure
        if task is None:
            return False

        # Check if task is a string for validation
        if not isinstance(task, str):
            raise TypeError(f"Task must be a string, got {type(task).__name__}")

        try:
            self.add(task)
            return True
        except:
            return False

    def list_tasks(self):
        """Return list of tasks"""
        return self.items

    def delete(self, task_id):
        """Delete a task by ID"""
        task = self._todos.pop(task_id, None)
        if task:
            # Also remove from simple list if it exists there
            if task['task'] in self.items:
                self.items.remove(task['task'])
            return True
        return False

    def mark_completed(self, task_id):
        """Mark a task as completed by ID"""
        task = self._todos.get(task_id)
        if task:
            task['completed'] = True
            return True
        return False

    def display(self):
        """Display the todo list"""
        if not self._todos:
            print("Your todo list is empty!")
        else:
            print("--- Todo List ---")
            for task in self._todos.values():
                status = "[✓]" if task['completed'] else "[ ]"
                print(f"{status} ID: {task['id']} - {task['task']}")
