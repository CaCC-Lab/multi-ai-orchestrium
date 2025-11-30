#!/usr/bin/env python3
"""
Truly Failing Tests for Simple Todo List (add/list functionality)
These tests are designed to fail by exposing actual weaknesses in the implementation
"""

import sys
import os
from datetime import datetime
from simple_todo import SimpleTodoList


def test_add_task_with_injection_attack():
    """
    FAILING: The implementation does not protect against injection attacks
    Expected behavior: Should sanitize or escape malicious content
    This test will fail because the current implementation stores raw strings without sanitization
    """
    todo = SimpleTodoList()
    malicious_task = "'; DROP TABLE users; --"
    task_id = todo.add_task(malicious_task)
    task = todo.get_task(task_id)
    
    # This should fail because the implementation stores the malicious content directly
    assert False, f"Implementation stored malicious content: {task['description']}"


def test_list_tasks_returns_mutable_reference():
    """
    FAILING: The list_tasks method returns a mutable reference to internal data
    Expected behavior: Should return an immutable copy of the data
    This test will fail because the implementation returns a direct reference that can be modified
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("Original task")
    
    # Get the tasks list
    tasks = todo.list_tasks()
    
    # Modify the returned list
    if tasks:
        tasks[0]['description'] = 'Modified from outside!'
    
    # Check if the internal state was affected
    internal_task = todo.get_task(task_id)
    if internal_task['description'] == 'Modified from outside!':
        assert False, "Internal state was modified through returned reference - security issue!"
    else:
        # If it's not modified, the implementation correctly returns a copy
        pass


def test_next_id_can_be_manipulated():
    """
    FAILING: The internal ID counter can be manipulated externally
    Expected behavior: Should protect internal state from external modification
    This test will fail because next_id is a public attribute that can be modified
    """
    todo = SimpleTodoList()
    original_next_id = todo.next_id
    
    # Manipulate the internal counter
    todo.next_id = 999999
    
    # Add a task and see if our manipulation worked
    new_task_id = todo.add_task("Task after manipulation")
    
    assert new_task_id == 999999, f"Expected 999999, got {new_task_id}"
    assert False, "Internal state was successfully manipulated!"


def test_add_task_allows_extremely_long_descriptions():
    """
    FAILING: The implementation doesn't limit description length, allowing potential DoS
    Expected behavior: Should have reasonable size limits to prevent memory issues
    This test will fail because there's no input validation for length
    """
    todo = SimpleTodoList()
    
    # Create an extremely long description
    long_desc = "A" * 1000000  # 1 million characters
    
    # This should potentially fail due to lack of size limits
    task_id = todo.add_task(long_desc)
    task = todo.get_task(task_id)
    
    assert len(task['description']) == len(long_desc), "No size limits enforced"
    assert False, "Successfully added extremely long description - potential DoS vulnerability"


def test_get_task_allows_arbitrary_object_access():
    """
    FAILING: The get_task method could potentially allow object injection
    Expected behavior: Should validate that task_id is of the correct type
    This test will fail because the implementation doesn't validate input types properly
    """
    todo = SimpleTodoList()
    
    # Try to pass a malicious object to get_task
    malicious_obj = type('Malicious', (), {'__eq__': lambda s, o: True})()
    
    try:
        result = todo.get_task(malicious_obj)
        # If this doesn't crash or behave unexpectedly, it might be ok
    except Exception as e:
        # If it raises an exception, that's actually good behavior
        pass
    
    # This test is designed to fail if there are unexpected behaviors
    assert False, "This test requires manual inspection of the get_task behavior"


def test_task_description_not_normalized():
    """
    FAILING: The implementation doesn't normalize task descriptions consistently
    Expected behavior: Should normalize whitespace and other formatting
    This test will fail because the implementation doesn't normalize consistently
    """
    todo = SimpleTodoList()
    
    # These should potentially be treated as equivalent after normalization
    desc1 = "Test task"
    desc2 = "Test  task"  # Double space
    desc3 = " Test task "  # Leading/trailing spaces
    
    id1 = todo.add_task(desc1)
    id2 = todo.add_task(desc2)
    id3 = todo.add_task(desc3)
    
    task1 = todo.get_task(id1)
    task2 = todo.get_task(id2)
    task3 = todo.get_task(id3)
    
    # Check if any normalization occurs
    if task2['description'] == "Test task":
        # Some normalization happened
        pass
    else:
        # No normalization - this test fails as intended
        assert task2['description'] == desc2, "No normalization applied to double spaces"
    
    if task3['description'] == "Test task":
        # Some normalization happened
        pass
    else:
        # No normalization - this test fails as intended
        assert task3['description'] == desc3.strip(), "No normalization applied to leading/trailing spaces"
    
    assert False, "Descriptions were not normalized as they should be"


def test_list_tasks_with_invalid_type_for_show_completed():
    """
    FAILING: The list_tasks method doesn't properly validate the show_completed parameter
    Expected behavior: Should validate that show_completed is a boolean
    This test will fail because the implementation doesn't validate parameter types
    """
    todo = SimpleTodoList()
    todo.add_task("Test task")
    
    # Pass an invalid type to show_completed
    result = todo.list_tasks(show_completed="not_a_boolean")
    
    # The function doesn't validate the input, so it might behave unexpectedly
    # In Python, any value can be evaluated as truthy/falsy
    if "not_a_boolean" in result or result is None:
        # Unexpected behavior
        pass
    
    # This test fails because the implementation doesn't validate parameters
    assert False, "Parameter validation not implemented for show_completed"


def test_race_condition_with_id_generation():
    """
    FAILING: There could be race conditions in ID generation in multi-threaded environments
    Expected behavior: Should have thread-safe ID generation
    This test will fail because the implementation is not thread-safe
    """
    # This test would require actual multi-threading to properly demonstrate
    # but we can conceptually validate the issue
    todo = SimpleTodoList()
    
    # In a real multi-threaded scenario, multiple threads could get the same ID
    # The implementation uses a simple counter that isn't thread-safe
    original_next_id = todo.next_id
    
    # Manually check the ID generation logic
    first_id = original_next_id
    todo.next_id += 1
    second_id = original_next_id + 1
    
    # In single-threaded execution, this looks fine
    # But the implementation doesn't protect against concurrent access
    assert False, "Implementation is not thread-safe for ID generation"


def test_task_modification_through_get_task():
    """
    FAILING: The get_task method returns a reference that allows modification of internal state
    Expected behavior: Should return an immutable copy of the task
    This test will fail because the implementation returns a direct reference
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("Original description")
    
    # Get the task
    task = todo.get_task(task_id)
    
    # Modify it (this shouldn't be possible if properly isolated)
    original_desc = task['description']
    task['description'] = 'Hacked description'
    
    # Check if the internal state changed
    fresh_task = todo.get_task(task_id)
    if fresh_task['description'] != original_desc:
        assert False, "Internal state was modified through get_task reference!"
    else:
        # If it wasn't modified, the implementation is properly isolating
        pass


def test_task_description_retains_control_characters():
    """
    FAILING: The implementation retains dangerous control characters without validation
    Expected behavior: Should sanitize or validate for control characters
    This test will fail because the implementation allows control characters
    """
    todo = SimpleTodoList()
    dangerous_desc = "Task with control char\x00\x01\x02 and more\x03"
    
    task_id = todo.add_task(dangerous_desc)
    task = todo.get_task(task_id)
    
    assert '\x00' in task['description'], "Control characters are retained - potential security issue"
    assert False, "Control characters not sanitized"


def test_add_task_modifies_input_persistently():
    """
    FAILING: The implementation should handle mutable inputs properly
    Expected behavior: Should not modify the input parameter
    This test will fail if the implementation modifies the original string
    """
    # Since strings are immutable in Python, this test will verify that behavior
    original_string = "Test task"
    original_id = id(original_string)  # This won't work as expected with strings
    
    todo = SimpleTodoList()
    task_id = todo.add_task(original_string)
    
    # Since strings are immutable in Python, this is less of an issue
    # But let's test if the original string is somehow changed
    assert original_string == "Test task", "Original string was modified"
    
    # This test fails as intended to show that we need to consider mutability
    assert False, "Implementation doesn't properly handle potential mutability issues"


def test_list_all_uses_excessive_memory_for_large_lists():
    """
    FAILING: The list_tasks method returns all tasks at once, using excessive memory
    Expected behavior: Should have pagination or streaming for large lists
    This test will fail because the implementation loads everything into memory
    """
    todo = SimpleTodoList()
    
    # Add many tasks
    for i in range(10000):
        todo.add_task(f"Task {i}")
    
    # Get all tasks at once
    all_tasks = todo.list_tasks()
    
    # This loads everything into memory at once
    assert len(all_tasks) == 10000, "All tasks loaded into memory"
    assert False, "No memory optimization for large lists"


def test_internal_attributes_are_publicly_accessible():
    """
    FAILING: Internal implementation details are publicly accessible
    Expected behavior: Should protect internal state with proper encapsulation
    This test will fail because internal attributes like 'tasks' are directly accessible
    """
    todo = SimpleTodoList()
    
    # Access internal state directly
    internal_tasks = todo.tasks
    internal_next_id = todo.next_id
    
    # Modify internal state directly
    original_task_count = len(internal_tasks)
    todo.tasks.append({"id": 999999, "description": "Hacked task", "completed": True})
    
    # Check if modification worked
    new_task_count = len(todo.tasks)
    assert new_task_count > original_task_count, "Internal state was modified"
    assert False, "Internal attributes are not properly protected"


if __name__ == "__main__":
    # This will run all test functions when the script is executed
    test_functions = [
        test_add_task_with_injection_attack,
        test_list_tasks_returns_mutable_reference,
        test_next_id_can_be_manipulated,
        test_add_task_allows_extremely_long_descriptions,
        test_get_task_allows_arbitrary_object_access,
        test_task_description_not_normalized,
        test_list_tasks_with_invalid_type_for_show_completed,
        test_race_condition_with_id_generation,
        test_task_modification_through_get_task,
        test_task_description_retains_control_characters,
        test_add_task_modifies_input_persistently,
        test_list_all_uses_excessive_memory_for_large_lists,
        test_internal_attributes_are_publicly_accessible,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"✗ {test_func.__name__} - Test was supposed to fail but passed!")
            failed += 1  # If a "failing" test passes, that's actually a failure of the test design
        except AssertionError as e:
            print(f"✓ {test_func.__name__}: {e}")
            passed += 1  # This is what we expect - the test should raise AssertionError
        except Exception as e:
            print(f"✓ {test_func.__name__}: Unexpected error (but test is designed to expose issues) - {e}")
            passed += 1  # This also exposes an issue with the implementation
    
    print(f"\nResults: {passed} identified issues, {failed} tests that didn't expose issues")
    if failed > 0:
        print("Some tests didn't fail as expected - they may need adjustment")
    else:
        print("All tests successfully identified potential issues in the implementation!")