# Simple Todo List (CLI Example)

A simple command-line interface (CLI) for managing tasks.
This example demonstrates a basic tool implementation within the Multi-AI Orchestrium project.

## Features

- **Add**: Create new tasks.
- **List**: View all tasks with their status.
- **Delete**: Remove tasks by ID.

## Usage

Make sure you are in the project root.

### 1. Add a Task

```bash
python examples/simple_todo.py add "Buy milk"
python examples/simple_todo.py add "Finish report"
```

Output:
```
✅ Added task #1: Buy milk
✅ Added task #2: Finish report
```

### 2. List Tasks

```bash
python examples/simple_todo.py list
```

Output:
```
📋 Todo List:
--------------------
1: Buy milk
2: Finish report
--------------------
```

### 3. Delete a Task

```bash
python examples/simple_todo.py delete 1
```

Output:
```
🗑️  Deleted task #1: Buy milk
```

## Data Storage

Tasks are stored in `examples/todo.json`.
