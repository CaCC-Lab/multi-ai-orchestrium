# Simple Task Test Prototype

This prototype implements a basic task management system with comprehensive tests to demonstrate the concept of "simple task test".

## Files Included

1. `simple_task_system.py` - The main task management implementation
2. `test_simple_task_system.py` - Basic functionality tests
3. `test_simple_task_comprehensive.py` - Comprehensive tests including edge cases
4. `run_simple_task_tests.py` - Test runner script

## Features

The task management system supports:

- Creating tasks with descriptions
- Listing all tasks
- Completing tasks
- Deleting tasks
- Updating task descriptions
- Getting specific tasks by ID

## Running the Tests

To run all tests:

```bash
python run_simple_task_tests.py
```

To run individual tests:

```bash
python test_simple_task_system.py
python test_simple_task_comprehensive.py
```

## Example Usage

```python
from simple_task_system import TaskManager

tm = TaskManager()

# Create tasks
task_id1 = tm.create_task("Buy groceries")
task_id2 = tm.create_task("Walk the dog")

# List tasks
tasks = tm.list_tasks()
for task in tasks:
    print(task)

# Complete a task
tm.complete_task(task_id1)

# Update a task
tm.update_task(task_id2, "Walk the cat")

# Delete a task
tm.delete_task(task_id2)
```

## Test Coverage

The tests include:

- Basic functionality tests (creation, listing, completion, deletion, updates)
- Edge cases (non-existent tasks, error conditions)
- Complex scenarios (multiple operations in sequence)
- Comprehensive validation of system behavior

This prototype demonstrates how to implement and test a simple task management system with proper error handling and validation.