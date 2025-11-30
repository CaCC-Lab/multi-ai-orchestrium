#!/usr/bin/env python3
"""
Test for Simple Todo List (add/list functionality)
Tests the minimal implementation with only add and list functionality
"""

from simple_todo_list import SimpleTodo

def test_simple_add_functionality():
    """Test that add functionality works correctly"""
    todo = SimpleTodo()
    
    # Test adding a single task
    task_id = todo.add("Buy groceries")
    assert task_id == 1, f"Expected ID 1, got {task_id}"
    
    # Test adding multiple tasks
    task_id2 = todo.add("Walk the dog")
    assert task_id2 == 2, f"Expected ID 2, got {task_id2}"
    
    print("✓ Add functionality works correctly")


def test_simple_list_functionality():
    """Test that list functionality works correctly"""
    todo = SimpleTodo()
    
    # Add some tasks
    todo.add("Task 1")
    todo.add("Task 2")
    todo.add("Task 3")
    
    # Test listing tasks
    tasks = todo.list()
    
    assert len(tasks) == 3, f"Expected 3 tasks, got {len(tasks)}"
    assert tasks[0]['task'] == "Task 1", "First task should be 'Task 1'"
    assert tasks[1]['task'] == "Task 2", "Second task should be 'Task 2'"
    assert tasks[2]['task'] == "Task 3", "Third task should be 'Task 3'"
    
    print("✓ List functionality works correctly")


def test_empty_list():
    """Test that list returns empty list when no tasks exist"""
    todo = SimpleTodo()
    
    tasks = todo.list()
    assert len(tasks) == 0, "List should be empty when no tasks exist"
    
    print("✓ Empty list functionality works correctly")


def test_add_empty_task_raises_error():
    """Test that adding empty task raises an error"""
    todo = SimpleTodo()
    
    try:
        todo.add("")
        assert False, "Should raise ValueError for empty task"
    except ValueError:
        pass  # Expected behavior
    
    try:
        todo.add("   ")
        assert False, "Should raise ValueError for whitespace-only task"
    except ValueError:
        pass  # Expected behavior
    
    print("✓ Empty task validation works correctly")


def test_add_non_string_raises_error():
    """Test that adding non-string task raises an error"""
    todo = SimpleTodo()
    
    try:
        todo.add(123)
        assert False, "Should raise TypeError for non-string task"
    except TypeError:
        pass  # Expected behavior
    
    print("✓ Non-string validation works correctly")


def test_list_returns_copy():
    """Test that list returns a copy to prevent external modification"""
    todo = SimpleTodo()
    todo.add("Original task")
    
    tasks = todo.list()
    tasks[0]['task'] = "Modified task"
    
    # Original list should not be affected
    original_tasks = todo.list()
    assert original_tasks[0]['task'] == "Original task", \
        "External modification should not affect internal state"
    
    print("✓ List returns copy functionality works correctly")


def test_task_count():
    """Test that task counting works correctly"""
    todo = SimpleTodo()
    assert todo.get_task_count() == 0, "Initial count should be 0"
    
    todo.add("Task 1")
    assert todo.get_task_count() == 1, "Count should be 1 after adding one task"
    
    todo.add("Task 2")
    assert todo.get_task_count() == 2, "Count should be 2 after adding two tasks"
    
    print("✓ Task count functionality works correctly")


def test_task_structure():
    """Test that tasks have the expected structure"""
    todo = SimpleTodo()
    task_id = todo.add("Test task")
    
    tasks = todo.list()
    task = tasks[0]
    
    assert 'id' in task, "Task should have 'id' field"
    assert 'task' in task, "Task should have 'task' field"
    assert 'completed' in task, "Task should have 'completed' field"
    
    assert task['id'] == task_id, f"Task ID should be {task_id}"
    assert task['task'] == "Test task", "Task description should match"
    assert task['completed'] == False, "Task should default to not completed"
    
    print("✓ Task structure is correct")


if __name__ == "__main__":
    # Run all tests
    test_functions = [
        test_simple_add_functionality,
        test_simple_list_functionality,
        test_empty_list,
        test_add_empty_task_raises_error,
        test_add_non_string_raises_error,
        test_list_returns_copy,
        test_task_count,
        test_task_structure,
    ]

    passed = 0
    failed = 0

    for test_func in test_functions:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__}: {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    if failed == 0:
        print("All simple todo tests passed!")
    else:
        print(f"Tests failed: {failed} out of {passed + failed} tests")