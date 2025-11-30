# Simple Todo List Project

## Overview
This project aims to provide a robust, testable, and interactive Todo List application.
It consists of a core logic library (`todo.py`) and a Command Line Interface (`todo_list.py`).

## Architecture
- **Core Library (`todo.py`)**: Contains the `TodoList` class. Handles data management, validation, and business logic. Returns values (strings/data) rather than printing to stdout.
- **CLI (`todo_list.py`)**: Imports `TodoList` from `todo.py`. Handles user interaction, input parsing, and output formatting.
- **Tests**:
  - `test_todo.py`: Basic unit tests for the core library.
  - `test_todo_list_comprehensive.py`: Edge case, security, and performance tests.

## Roadmap
1.  **Refactor Core**: Unify the logic into `todo.py`. Support IDs and Completion Status.
2.  **CLI Integration**: Update `todo_list.py` to use the new core library.
3.  **Test Compliance**: Ensure all tests pass with the new architecture.
4.  **Persistence**: Add save/load functionality (JSON/SQLite).

## Current Status
- Audited existing files.
- Defined unification plan.
- Refactoring in progress.
