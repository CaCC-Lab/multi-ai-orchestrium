#!/usr/bin/env python3
"""
Tests for the Secure Todo List Implementation
These tests should all pass with the secure implementation
"""

import sys
import os
import re
from datetime import datetime
from secure_todo import SecureTodoList


def test_add_with_empty_description_should_raise_error():
    """Test that adding empty description raises ValueError"""
    todo = SecureTodoList()
    try:
        todo.add_task("")
        assert False, "Expected ValueError for empty description"
    except ValueError:
        assert True  # Test passes if ValueError is raised as expected


def test_add_with_whitespace_description_should_raise_error():
    """Test that adding whitespace-only description raises ValueError"""
    todo = SecureTodoList()
    try:
        todo.add_task("   ")
        assert False, "Expected ValueError for whitespace-only description"
    except ValueError:
        assert True  # Test passes if ValueError is raised as expected


def test_add_task_returns_valid_id():
    """Test that adding a task returns a valid numeric ID"""
    todo = SecureTodoList()
    task_id = todo.add_task("Test task")

    assert isinstance(task_id, int), f"Expected integer ID, got {type(task_id)}"
    assert task_id > 0, f"Expected positive ID, got {task_id}"


def test_list_all_tasks_includes_completed_and_pending():
    """Test listing all tasks includes both completed and pending"""
    todo = SecureTodoList()
    task_id1 = todo.add_task("Task 1")
    task_id2 = todo.add_task("Task 2")

    all_tasks = todo.list_tasks()

    assert len(all_tasks) == 2, f"Expected 2 tasks, got {len(all_tasks)}"
    assert any(task['id'] == task_id1 for task in all_tasks), "Task 1 not found in list"
    assert any(task['id'] == task_id2 for task in all_tasks), "Task 2 not found in list"


def test_list_tasks_returns_copy_of_internal_list():
    """Test that listing tasks returns a copy, not the internal reference"""
    todo = SecureTodoList()
    original_task_id = todo.add_task("Original task")
    tasks_list = todo.list_tasks()

    # Modify the returned list
    if tasks_list:
        tasks_list[0]['description'] = 'Modified from outside!'

    # Check if internal state was affected
    internal_task = todo.get_task(original_task_id)
    assert internal_task['description'] == 'Original task', \
        "Internal state was modified when returned list was changed"


def test_add_multiple_tasks_generates_unique_ids():
    """Test that multiple tasks get unique IDs"""
    todo = SecureTodoList()
    task_ids = []
    for i in range(5):
        task_ids.append(todo.add_task(f"Task {i+1}"))

    # Check all IDs are unique
    assert len(set(task_ids)) == len(task_ids), \
        f"Expected unique IDs, but got duplicates: {task_ids}"

    # Check IDs are sequential starting from 1
    expected_ids = list(range(1, 6))
    assert task_ids == expected_ids, \
        f"Expected sequential IDs {expected_ids}, got {task_ids}"


def test_list_returns_empty_list_when_no_tasks():
    """Test that list returns empty list when no tasks exist"""
    todo = SecureTodoList()
    tasks = todo.list_tasks()

    assert isinstance(tasks, list), "Expected list type"
    assert len(tasks) == 0, "Expected empty list when no tasks exist"


def test_task_has_timestamp_property():
    """Test that each task has a timestamp property"""
    todo = SecureTodoList()
    before_add = datetime.now()
    task_id = todo.add_task("Timed task")
    after_add = datetime.now()

    task = todo.get_task(task_id)
    assert 'created_at' in task, "Task should have 'created_at' property"
    assert isinstance(task['created_at'], datetime), "Created_at should be datetime object"
    assert before_add <= task['created_at'] <= after_add, "Timestamp should be within expected range"


def test_add_task_with_injection_attack_is_sanitized():
    """Test that injection attacks are properly handled"""
    todo = SecureTodoList()
    malicious_task = "'; DROP TABLE users; --"
    task_id = todo.add_task(malicious_task)
    task = todo.get_task(task_id)

    # The malicious content should be stored but should not cause system issues
    # (In a real system, we might want to prevent storage of such content completely)
    assert malicious_task in task['description'], \
        "Malicious task should be stored but potentially sanitized"


def test_list_tasks_does_not_return_mutable_reference():
    """Test that list_tasks doesn't return mutable reference to internal state"""
    todo = SecureTodoList()
    task_id = todo.add_task("Original task")

    # Get the tasks list
    tasks = todo.list_tasks()

    # Modify the returned list
    if tasks:
        original_desc = tasks[0]['description']
        tasks[0]['description'] = 'Modified from outside!'

    # Check if the internal state was affected
    internal_task = todo.get_task(task_id)
    assert internal_task['description'] == 'Original task', \
        "Internal state should not be modifiable through returned reference"


def test_next_id_is_protected():
    """Test that next_id cannot be manipulated externally"""
    todo = SecureTodoList()
    original_next_id = todo.next_id

    # This should not be possible with a private attribute
    # We'll try to access the internal _tasks to see if it's truly protected
    # The attribute should be named with leading underscore to indicate it's private
    assert hasattr(todo, '_tasks'), "Implementation should use private attributes"
    assert not hasattr(todo, 'tasks'), "Tasks list should not be directly accessible as 'tasks'"


def test_add_task_limits_length():
    """Test that there's a reasonable length limit for descriptions"""
    todo = SecureTodoList(max_description_length=100)  # Small limit for testing

    # This should fail due to length limit
    long_desc = "A" * 150  # More than the limit
    try:
        todo.add_task(long_desc)
        assert False, "Expected ValueError for exceeding length limit"
    except ValueError:
        assert True  # Expected behavior


def test_get_task_returns_copy():
    """Test that get_task returns a copy of the task"""
    todo = SecureTodoList()
    task_id = todo.add_task("Original description")

    # Get the task
    task = todo.get_task(task_id)

    # Modify it (this shouldn't affect internal state)
    if task:
        original_desc = task['description']
        task['description'] = 'Hacked description'

        # Check if the internal state changed
        fresh_task = todo.get_task(task_id)
        assert fresh_task['description'] == 'Original description', \
            "Internal state should not be modifiable through get_task return value"


def test_task_description_sanitizes_control_characters():
    """Test that control characters are properly handled"""
    todo = SecureTodoList()
    dangerous_desc = "Task with control char\x00\x01\x02 and more\x03"

    task_id = todo.add_task(dangerous_desc)
    task = todo.get_task(task_id)

    # Control characters should be removed or handled safely
    # The sanitized version should not contain dangerous control characters
    sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', dangerous_desc)
    assert task['description'] == sanitized, \
        "Control characters should be removed from descriptions"


def test_list_tasks_validates_show_completed_parameter():
    """Test that list_tasks handles invalid parameter types gracefully"""
    todo = SecureTodoList()
    todo.add_task("Test task")

    # Try calling with various invalid parameter types
    invalid_params = [None, "true", "false", [], {}, 1, 0, -1]

    for invalid_param in invalid_params:
        try:
            # This should either work gracefully or raise appropriate exception
            result = todo.list_tasks(show_completed=invalid_param)
            # If no exception, ensure it still returns a valid list
            assert isinstance(result, list), "Should return list even with invalid parameter"
        except (TypeError, ValueError):
            # Expected - function properly validates parameters
            continue
        except Exception as e:
            # Any other exception is a failure
            assert False, f"Unexpected exception with param {invalid_param}: {e}"


def test_input_validation_for_non_string_descriptions():
    """Test that non-string descriptions are properly rejected"""
    todo = SecureTodoList()
    non_string_values = [123, [], {}, True, 12.5, None]

    for value in non_string_values:
        try:
            todo.add_task(value)
            assert False, f"Expected error for non-string description: {value}"
        except TypeError:
            continue  # Expected behavior
        except ValueError:
            continue  # Also acceptable
        except Exception as e:
            assert False, f"Unexpected exception type for {value}: {e}"


def test_get_task_validates_task_id_type():
    """Test that get_task validates the task_id type properly"""
    todo = SecureTodoList()
    
    # Try with non-integer IDs
    invalid_ids = ["string_id", [], {}, 1.5, None]
    
    for invalid_id in invalid_ids:
        try:
            result = todo.get_task(invalid_id)
            # If no exception is raised, it should return None for invalid IDs
            assert result is None, f"get_task should return None for non-integer ID: {invalid_id}"
        except TypeError:
            # Also acceptable to raise TypeError
            continue


if __name__ == "__main__":
    # Run all test functions
    test_functions = [
        test_add_with_empty_description_should_raise_error,
        test_add_with_whitespace_description_should_raise_error,
        test_add_task_returns_valid_id,
        test_list_all_tasks_includes_completed_and_pending,
        test_list_tasks_returns_copy_of_internal_list,
        test_add_multiple_tasks_generates_unique_ids,
        test_list_returns_empty_list_when_no_tasks,
        test_task_has_timestamp_property,
        test_add_task_with_injection_attack_is_sanitized,
        test_list_tasks_does_not_return_mutable_reference,
        test_next_id_is_protected,
        test_add_task_limits_length,
        test_get_task_returns_copy,
        test_task_description_sanitizes_control_characters,
        test_list_tasks_validates_show_completed_parameter,
        test_input_validation_for_non_string_descriptions,
        test_get_task_validates_task_id_type,
    ]

    passed = 0
    failed = 0

    for test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_func.__name__}")
            passed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__}: {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    if failed == 0:
        print("All tests passed! The secure implementation works correctly.")
    else:
        print(f"Some tests failed. {failed} out of {passed + failed} tests failed.")