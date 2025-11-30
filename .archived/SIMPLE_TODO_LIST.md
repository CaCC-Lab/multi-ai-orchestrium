# Simple Todo List Application

A minimal, clean implementation of a todo list application with basic functionality.

## Features

- **Add tasks**: Create new todo items with descriptions
- **Complete tasks**: Mark tasks as completed
- **List tasks**: View all tasks or filter for pending tasks only
- **Delete tasks**: Remove tasks from the list
- **Task management**: Get specific tasks by ID, count tasks by status

## Usage

### As a CLI Application

Run the application directly:

```bash
python simple_todo.py
```

Then follow the interactive menu to manage your tasks.

### As a Module

Import and use the `SimpleTodoList` class in your own code:

```python
from simple_todo import SimpleTodoList

# Create a new todo list
todo = SimpleTodoList()

# Add tasks
task_id = todo.add_task("Buy groceries")

# List all tasks
all_tasks = todo.list_tasks()

# Complete a task
todo.complete_task(task_id)

# Delete a task
todo.delete_task(task_id)
```

## Class Methods

- `add_task(description)`: Add a new task to the list
- `complete_task(task_id)`: Mark a task as completed
- `uncomplete_task(task_id)`: Mark a task as not completed
- `delete_task(task_id)`: Delete a task from the list
- `list_tasks(show_completed=True)`: Get all tasks or filter by completion status
- `get_task(task_id)`: Get a specific task by ID
- `count_tasks(completed=None)`: Count tasks, optionally filtered by completion status

## Design Philosophy

This implementation focuses on:
- **Simplicity**: Clean, easy-to-understand code
- **Functionality**: All essential todo list features
- **Reliability**: Proper error handling and validation
- **Flexibility**: Usable both as a CLI app and as a module

## Example

```python
from simple_todo import SimpleTodoList

# Create a new todo list
todo = SimpleTodoList()

# Add some tasks
work_id = todo.add_task("Finish work report")
grocery_id = todo.add_task("Buy groceries")
gym_id = todo.add_task("Go to gym")

# List all tasks
print("All tasks:")
for task in todo.list_tasks():
    status = "✓" if task['completed'] else "○"
    print(f"  {task['id']}. [{status}] {task['description']}")

# Complete a task
todo.complete_task(grocery_id)

# Show only pending tasks
print("\nPending tasks:")
for task in todo.list_tasks(show_completed=False):
    print(f"  {task['id']}. {task['description']}")
```