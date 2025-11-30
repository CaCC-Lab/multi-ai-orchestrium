# Simple Todo List Implementation (add/list functionality)

This implementation satisfies the requirement for "シンプルなTodoリスト（add/list機能）" which means "Simple Todo List (add/list functionality)".

## Features

- **Add functionality**: Add new tasks to the todo list
- **List functionality**: Retrieve all tasks in the todo list
- **Input validation**: Prevents empty tasks and validates input types
- **Security**: Prevents external modification of internal state
- **Simple interface**: Minimal, clean API focused only on add/list

## Usage

```python
from simple_todo_list import SimpleTodo

# Create a new todo list
todo = SimpleTodo()

# Add tasks
task_id = todo.add("Buy groceries")
task_id2 = todo.add("Walk the dog")

# List all tasks
tasks = todo.list()
for task in tasks:
    print(f"{task['id']}. {task['task']} - Completed: {task['completed']}")
```

## Security Features

- Input validation for empty strings and non-string types
- Internal state protection through private attributes
- Copy-based return values to prevent external modification
- Proper error handling with meaningful exceptions

## Files

- `simple_todo_list.py` - The main implementation
- `test_simple_todo_add_list.py` - Tests for the implementation