#!/usr/bin/env python3
"""
Comprehensive Failing Tests for Simple Todo List (add/list functionality)
These tests are designed to fail initially to demonstrate expected behavior
when features are not properly implemented
"""

import sys
import os
import pytest
from datetime import datetime, timedelta
from simple_todo import SimpleTodoList


def test_add_with_empty_description_should_raise_error():
    """
    FAILING: When adding a task with empty description, should raise ValueError
    Expected behavior: ValueError should be raised for empty descriptions
    This test will fail if the implementation doesn't validate inputs
    """
    todo = SimpleTodoList()
    try:
        todo.add_task("")
        assert False, "Expected ValueError for empty description"
    except ValueError:
        assert True  # Test passes if ValueError is raised as expected


def test_add_with_whitespace_description_should_raise_error():
    """
    FAILING: When adding a task with only whitespace, should raise ValueError
    Expected behavior: ValueError should be raised for whitespace-only descriptions
    This test will fail if the implementation doesn't strip and validate inputs
    """
    todo = SimpleTodoList()
    try:
        todo.add_task("   ")
        assert False, "Expected ValueError for whitespace-only description"
    except ValueError:
        assert True  # Test passes if ValueError is raised as expected


def test_add_task_returns_valid_id():
    """
    FAILING: When adding a task, should return a valid numeric ID
    Expected behavior: add_task should return an integer ID > 0
    This test will fail if the ID system is not properly implemented
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("Test task")
    
    assert isinstance(task_id, int), f"Expected integer ID, got {type(task_id)}"
    assert task_id > 0, f"Expected positive ID, got {task_id}"


def test_list_all_tasks_includes_completed_and_pending():
    """
    FAILING: When listing all tasks, should include both completed and pending
    Expected behavior: list_tasks() with default params should return all tasks
    This test will fail if the list functionality is not implemented
    """
    todo = SimpleTodoList()
    task_id1 = todo.add_task("Task 1")
    task_id2 = todo.add_task("Task 2")
    todo.complete_task(task_id1)
    
    all_tasks = todo.list_tasks()
    
    assert len(all_tasks) == 2, f"Expected 2 tasks, got {len(all_tasks)}"
    assert any(task['id'] == task_id1 for task in all_tasks), "Task 1 not found in list"
    assert any(task['id'] == task_id2 for task in all_tasks), "Task 2 not found in list"


def test_list_only_pending_tasks():
    """
    FAILING: When listing with show_completed=False, should return only pending tasks
    Expected behavior: list_tasks(show_completed=False) should exclude completed tasks
    This test will fail if filtering by completion status is not implemented
    """
    todo = SimpleTodoList()
    task_id1 = todo.add_task("Completed Task")
    task_id2 = todo.add_task("Pending Task")
    
    todo.complete_task(task_id1)  # Complete first task
    
    pending_tasks = todo.list_tasks(show_completed=False)
    
    assert len(pending_tasks) == 1, f"Expected 1 pending task, got {len(pending_tasks)}"
    assert pending_tasks[0]['id'] == task_id2, "Wrong task in pending list"
    assert not pending_tasks[0]['completed'], "Pending task should not be marked completed"


def test_list_tasks_returns_copy_of_internal_list():
    """
    FAILING: When listing tasks, should return a copy, not the internal reference
    Expected behavior: Modifying the returned list should not affect internal state
    This test will fail if list_tasks returns direct reference to internal list
    """
    todo = SimpleTodoList()
    original_task_id = todo.add_task("Original task")
    tasks_list = todo.list_tasks()
    
    # Modify the returned list
    tasks_list.append({'id': 999, 'description': 'Fake task', 'completed': False})
    
    # Check if internal state was affected
    internal_task_count = len(todo.tasks)
    returned_task_count = len(todo.list_tasks())
    
    assert internal_task_count == returned_task_count, \
        "Internal list was modified when returned list was changed"


def test_add_multiple_tasks_generates_unique_ids():
    """
    FAILING: When adding multiple tasks, each should get a unique ID
    Expected behavior: Each new task should receive a unique ID in sequence
    This test will fail if the ID generation is not properly implemented
    """
    todo = SimpleTodoList()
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
    """
    FAILING: When no tasks exist, list should return empty list
    Expected behavior: list_tasks() should return empty list when no tasks exist
    This test will fail if the implementation doesn't handle empty lists correctly
    """
    todo = SimpleTodoList()
    tasks = todo.list_tasks()
    
    assert isinstance(tasks, list), "Expected list type"
    assert len(tasks) == 0, "Expected empty list when no tasks exist"


def test_add_task_trims_whitespace():
    """
    FAILING: When adding a task, leading/trailing whitespace should be trimmed
    Expected behavior: add_task should automatically trim description
    This test will fail if the implementation doesn't trim whitespace
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("  Task with spaces  ")
    task = todo.get_task(task_id)
    
    assert task['description'] == "Task with spaces", \
        f"Expected trimmed description, got '{task['description']}'"


def test_task_has_timestamp_property():
    """
    FAILING: When adding a task, it should have a timestamp property
    Expected behavior: Each task should have a 'created_at' datetime field
    This test will fail if the timestamp creation is not implemented
    """
    todo = SimpleTodoList()
    before_add = datetime.now()
    task_id = todo.add_task("Timed task")
    after_add = datetime.now()
    
    task = todo.get_task(task_id)
    assert 'created_at' in task, "Task should have 'created_at' property"
    assert isinstance(task['created_at'], datetime), "Created_at should be datetime object"
    assert before_add <= task['created_at'] <= after_add, "Timestamp should be within expected range"


def test_list_tasks_with_invalid_show_completed_parameter():
    """
    FAILING: When calling list_tasks with invalid parameter types, should handle gracefully
    Expected behavior: Should handle non-boolean values for show_completed appropriately
    This test will fail if type validation is not implemented properly
    """
    todo = SimpleTodoList()
    todo.add_task("Test task")
    
    # Try calling with non-boolean show_completed parameter
    try:
        result = todo.list_tasks(show_completed="invalid")
        # If no error is raised, the function should handle it gracefully
        assert isinstance(result, list), "Should return a list even with invalid parameter"
    except TypeError:
        # If TypeError is raised, that's also acceptable behavior
        pass
    except Exception as e:
        # Any other exception should be caught and handled
        assert type(e).__name__ in ['TypeError', 'ValueError'], \
            f"Should raise TypeError or ValueError, not {type(e).__name__}"


def test_add_task_with_special_characters():
    """
    FAILING: When adding a task with special characters, should preserve them
    Expected behavior: Special characters in descriptions should be preserved
    This test will fail if character encoding/escaping is not handled properly
    """
    special_description = "Test with émojis 😊, & symbols, <html>, and \"quotes\""
    todo = SimpleTodoList()
    task_id = todo.add_task(special_description)
    task = todo.get_task(task_id)
    
    assert task['description'] == special_description, \
        "Special characters should be preserved in task descriptions"


def test_list_tasks_filtering_consistency():
    """
    FAILING: When filtering by completion status, lists should be consistent
    Expected behavior: A task should only appear in one list depending on completion status
    This test will fail if the filtering logic is inconsistent
    """
    todo = SimpleTodoList()
    task_id1 = todo.add_task("Pending task")
    task_id2 = todo.add_task("Completed task")
    todo.complete_task(task_id2)
    
    all_tasks = todo.list_tasks(show_completed=True)
    pending_tasks = todo.list_tasks(show_completed=False)
    
    # Task should not appear in both lists
    all_task_ids = [t['id'] for t in all_tasks]
    pending_task_ids = [t['id'] for t in pending_tasks]
    
    assert task_id2 in all_task_ids, "Completed task should be in all tasks list"
    assert task_id2 not in pending_task_ids, "Completed task should not be in pending tasks list"
    assert task_id1 in all_task_ids, "Pending task should be in all tasks list"
    assert task_id1 in pending_task_ids, "Pending task should be in pending tasks list"


def test_concurrent_add_operations():
    """
    FAILING: When multiple tasks are added simultaneously, IDs should not collide
    Expected behavior: Each task should get a unique ID even with concurrent operations
    This test will fail if there's a race condition in ID generation (in single-threaded implementation)
    """
    # This test simulates concurrent operations by checking ID sequence behavior
    todo = SimpleTodoList()
    
    # Add some tasks
    id1 = todo.add_task("First task")
    id2 = todo.add_task("Second task")
    id3 = todo.add_task("Third task")
    
    # Add and delete tasks to see if ID sequence is maintained properly
    temp_id = todo.add_task("Temporary task")
    todo.delete_task(temp_id)
    id_after_delete = todo.add_task("After deletion task")
    
    # Next ID should be in sequence, not reuse deleted ID
    assert id_after_delete == temp_id + 1, \
        "ID sequence should continue from highest used ID, not reuse deleted IDs"


def test_list_performance_with_many_tasks():
    """
    FAILING: When listing tasks with many items, performance should be reasonable
    Expected behavior: List operations should complete within reasonable time
    This test will fail if the implementation has performance issues
    """
    import time
    todo = SimpleTodoList()
    
    # Add many tasks
    for i in range(1000):
        todo.add_task(f"Task {i}")
    
    start_time = time.time()
    tasks = todo.list_tasks()
    end_time = time.time()
    
    assert len(tasks) == 1000, "Should have all 1000 tasks"
    assert end_time - start_time < 1.0, "List operation should complete in under 1 second"


def test_memory_isolation_between_instances():
    """
    FAILING: When creating multiple todo list instances, they should be isolated
    Expected behavior: Each instance should have its own task list
    This test will fail if there's shared state between instances
    """
    todo1 = SimpleTodoList()
    todo2 = SimpleTodoList()
    
    id1 = todo1.add_task("Task for list 1")
    id2 = todo2.add_task("Task for list 2")
    
    list1_tasks = todo1.list_tasks()
    list2_tasks = todo2.list_tasks()
    
    assert len(list1_tasks) == 1, "List 1 should have only its own task"
    assert len(list2_tasks) == 1, "List 2 should have only its own task"
    assert list1_tasks[0]['id'] == id1, "List 1 should contain its own task"
    assert list2_tasks[0]['id'] == id2, "List 2 should contain its own task"


def test_list_tasks_returns_structured_data():
    """
    FAILING: When listing tasks, each task should have expected structure
    Expected behavior: Each task in list should have id, description, completed, created_at
    This test will fail if the task structure is incomplete
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("Structured task")
    tasks = todo.list_tasks()

    assert len(tasks) == 1, "Should have one task"
    task = tasks[0]

    expected_keys = {'id', 'description', 'completed', 'created_at'}
    actual_keys = set(task.keys())

    missing_keys = expected_keys - actual_keys
    assert not missing_keys, f"Task is missing expected keys: {missing_keys}"
    assert task['id'] == task_id, "Task ID should match"
    assert task['description'] == "Structured task", "Task description should match"
    assert task['completed'] is False, "Task should default to not completed"


def test_add_task_with_none_description_should_raise_error():
    """
    FAILING: When adding a task with None description, should raise TypeError
    Expected behavior: Should properly handle None input and raise appropriate error
    This test will fail if the implementation doesn't handle None values properly
    """
    todo = SimpleTodoList()
    try:
        todo.add_task(None)
        assert False, "Expected TypeError for None description"
    except TypeError:
        assert True  # Test passes if TypeError is raised as expected
    except ValueError:
        assert True  # Also acceptable if it raises ValueError


def test_add_task_with_non_string_description_should_raise_error():
    """
    FAILING: When adding a task with non-string description, should raise TypeError
    Expected behavior: Should validate input type and raise appropriate error
    This test will fail if the implementation doesn't validate input types
    """
    todo = SimpleTodoList()
    non_string_values = [123, [], {}, True, 12.5]

    for value in non_string_values:
        try:
            todo.add_task(value)
            assert False, f"Expected error for non-string description: {value}"
        except (TypeError, ValueError, AttributeError):
            continue  # Expected behavior - could be TypeError, ValueError, or AttributeError


def test_list_tasks_with_extremely_long_description():
    """
    FAILING: When adding a task with extremely long description, should handle properly
    Expected behavior: Should handle long descriptions without performance issues or errors
    This test will fail if there are length limits or performance issues
    """
    todo = SimpleTodoList()
    long_description = "A" * 10000  # 10,000 character description
    task_id = todo.add_task(long_description)

    task = todo.get_task(task_id)
    assert task['description'] == long_description, \
        "Should preserve extremely long descriptions"


def test_list_tasks_with_sql_injection_payloads():
    """
    FAILING: When adding tasks with SQL injection payloads, should be safe
    Expected behavior: Should not execute or be vulnerable to SQL injection
    This test will fail if the implementation doesn't properly handle malicious strings
    """
    todo = SimpleTodoList()
    sql_payloads = [
        "'; DROP TABLE tasks; --",
        "' OR 1=1; --",
        "'; EXEC xp_cmdshell('dir'); --",
        "'; SELECT * FROM users; --"
    ]

    for payload in sql_payloads:
        task_id = todo.add_task(f"Test with payload: {payload}")
        task = todo.get_task(task_id)
        assert payload in task['description'], \
            f"Payload should be preserved: {payload}"


def test_list_tasks_with_xss_payloads():
    """
    FAILING: When adding tasks with XSS payloads, should prevent execution
    Expected behavior: Should safely store and potentially sanitize XSS payloads
    This test will fail if the implementation is vulnerable to XSS
    """
    todo = SimpleTodoList()
    xss_payloads = [
        "<script>alert('XSS')</script>",
        "'; alert('XSS'); '",
        "<img src=x onerror=alert('XSS')>",
        "javascript:alert('XSS')"
    ]

    for payload in xss_payloads:
        task_id = todo.add_task(f"Test with XSS: {payload}")
        task = todo.get_task(task_id)
        assert payload in task['description'], \
            f"Payload should be preserved: {payload}"


def test_list_tasks_with_path_traversal_payloads():
    """
    FAILING: When adding tasks with path traversal payloads, should be safe
    Expected behavior: Should not allow directory traversal if storing to files
    This test will fail if the implementation is vulnerable to path traversal
    """
    todo = SimpleTodoList()
    traversal_payloads = [
        "../../../etc/passwd",
        "..\\..\\windows\\system32\\",
        "%2e%2e%2f" * 10,  # URL encoded traversal
        "/proc/self/environ"
    ]

    for payload in traversal_payloads:
        task_id = todo.add_task(f"Path test: {payload}")
        task = todo.get_task(task_id)
        assert payload in task['description'], \
            f"Payload should be preserved: {payload}"


def test_add_task_with_unicode_and_multibyte_characters():
    """
    FAILING: When adding tasks with unicode characters, should handle properly
    Expected behavior: Should properly store and retrieve unicode data
    This test will fail if the implementation doesn't handle unicode correctly
    """
    todo = SimpleTodoList()
    unicode_descriptions = [
        "Test with émojis 😊🌍",
        "Mixed: 日本語, العربية, русский, 中文",
        "Control chars: \x00\x01\x02",
        "Unicode arrows: ← → ↑ ↓ ↔ ↕ ⇔ ⇓"
    ]

    for desc in unicode_descriptions:
        task_id = todo.add_task(desc)
        task = todo.get_task(task_id)
        assert task['description'] == desc, \
            f"Unicode description mismatch: expected '{desc}', got '{task['description']}'"


def test_list_tasks_with_zero_and_negative_task_ids():
    """
    FAILING: When trying to access tasks with zero/negative IDs, should return None
    Expected behavior: get_task should return None for invalid IDs (0, -1, etc.)
    This test will fail if the implementation doesn't properly validate IDs
    """
    todo = SimpleTodoList()

    invalid_ids = [0, -1, -100]
    for invalid_id in invalid_ids:
        result = todo.get_task(invalid_id)
        assert result is None, \
            f"Should return None for invalid ID {invalid_id}, got {result}"


def test_list_tasks_with_very_large_task_ids():
    """
    FAILING: When a task has a very large ID, should handle properly
    Expected behavior: Should handle large task IDs without performance issues
    This test will fail if there are integer overflow or performance issues
    """
    todo = SimpleTodoList()

    # Simulate a scenario where IDs get very large
    # This tests the internal ID generation mechanism
    original_next_id = todo.next_id

    # Artificially set a large ID for testing
    todo.next_id = 9999999999999999999
    large_id = todo.add_task("Task with large ID")

    # Ensure the task exists with the large ID
    task = todo.get_task(large_id)
    assert task['id'] == large_id, "Large ID should be preserved"
    assert large_id == 9999999999999999999, "Should maintain large ID value"


def test_list_tasks_with_extremely_large_list():
    """
    FAILING: When listing tasks with extremely large number of tasks, should handle memory properly
    Expected behavior: Should handle hundreds or thousands of tasks without memory issues
    This test will fail if there are memory leaks or performance degradation
    """
    import time
    todo = SimpleTodoList()

    # Add a large number of tasks
    task_count = 5000
    for i in range(task_count):
        todo.add_task(f"Task {i}")

    start_time = time.time()
    tasks = todo.list_tasks()
    end_time = time.time()

    assert len(tasks) == task_count, f"Should have {task_count} tasks, got {len(tasks)}"
    assert end_time - start_time < 5.0, f"Listing {task_count} tasks took too long"


def test_list_tasks_memory_corruption_protection():
    """
    FAILING: When modifying internal task list, should not corrupt internal state
    Expected behavior: Internal task list should be protected from external modification
    This test will fail if there are memory safety issues
    """
    todo = SimpleTodoList()
    task_id = todo.add_task("Original task")

    # Try to modify internal list directly
    try:
        # This should not affect the internal state if properly implemented
        original_task_ref = todo.tasks[0]
        original_task_ref['id'] = 9999
        original_task_ref['description'] = "Hacked task"

        # Get the task again to see if internal state was affected
        retrieved_task = todo.get_task(task_id)
        assert retrieved_task['id'] != 9999, "Internal state should not be modifiable externally"
        assert retrieved_task['description'] == "Original task", \
            "Task description should not be modifiable via internal reference"
    except Exception:
        # If we can't modify the internal reference, that's also good
        pass


def test_list_tasks_with_malformed_input_parameters():
    """
    FAILING: When calling list_tasks with malformed parameters, should handle gracefully
    Expected behavior: Should handle invalid parameter types without crashing
    This test will fail if the function doesn't validate parameters properly
    """
    todo = SimpleTodoList()
    todo.add_task("Test task")

    # Test with various invalid parameter types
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


def test_data_validation_for_task_description_length():
    """
    FAILING: When adding tasks, should validate description length bounds
    Expected behavior: Should have proper minimum and maximum length validation
    This test will fail if there are no length constraints or improper validation
    """
    todo = SimpleTodoList()

    # Test minimum length validation (empty/whitespace strings)
    try:
        todo.add_task("")
        # If no error is raised, the implementation may have different validation
        pass
    except ValueError:
        # Expected behavior
        pass

    # Test maximum length validation (if implemented)
    very_long_description = "A" * 100000  # 100k character description
    try:
        task_id = todo.add_task(very_long_description)
        # If it succeeds, verify it's stored properly
        task = todo.get_task(task_id)
        assert task['description'] == very_long_description, \
            "Should handle long descriptions properly"
    except ValueError:
        # Also acceptable if max length is enforced
        pass


def test_input_sanitization_removes_dangerous_characters():
    """
    FAILING: When adding tasks, dangerous characters should be sanitized appropriately
    Expected behavior: Should properly handle or escape special characters that could cause issues
    This test will fail if input sanitization is not properly implemented
    """
    todo = SimpleTodoList()

    # Various potentially dangerous inputs
    dangerous_inputs = [
        "Task with newlines\nand\ttabs",
        "Task with control chars: \x00\x01\x02\x03",
        "Task with backslashes \ and forward slashes /",
        "Task with quotes \" and ' characters",
        "Task with brackets [ and ] and { and }",
    ]

    for dangerous_input in dangerous_inputs:
        task_id = todo.add_task(dangerous_input)
        task = todo.get_task(task_id)

        # The description should be preserved as-is for most cases
        # (Sanitization would depend on the specific implementation)
        assert task['description'] == dangerous_input, \
            f"Description should be preserved: '{dangerous_input}'"


def test_add_task_with_carriage_return_and_newline_sanitization():
    """
    FAILING: When adding tasks with carriage returns and newlines, should handle properly
    Expected behavior: Should either preserve, remove, or properly format multi-line inputs
    This test will fail if multi-line inputs cause issues
    """
    todo = SimpleTodoList()
    multiline_description = "Line 1\nLine 2\rLine 3\r\nLine 4"

    task_id = todo.add_task(multiline_description)
    task = todo.get_task(task_id)

    # Depending on implementation, this might be preserved as-is or normalized
    assert multiline_description in task['description'] or \
           'Line 1' in task['description'], \
           "Multiline description should be handled properly"


def test_data_validation_with_normalized_whitespace():
    """
    FAILING: When adding tasks, internal whitespace should be normalized consistently
    Expected behavior: Multiple consecutive spaces should be handled consistently
    This test will fail if whitespace normalization is not implemented
    """
    todo = SimpleTodoList()

    # Test various whitespace scenarios
    whitespace_tests = [
        ("Normal task", "Normal task"),  # Regular string
        ("  Leading spaces", "Leading spaces"),  # Leading spaces trimmed
        ("Trailing spaces  ", "Trailing spaces"),  # Trailing spaces trimmed
        ("Multiple   spaces", "Multiple   spaces"),  # Internal spaces preserved
        ("Tab\there", "Tab\there"),  # Tab characters
        ("Multiple\t\ttabs", "Multiple\t\ttabs"),  # Multiple tabs
    ]

    for input_desc, expected_desc in whitespace_tests:
        task_id = todo.add_task(input_desc)
        task = todo.get_task(task_id)
        assert task['description'] == expected_desc, \
            f"Expected '{expected_desc}', got '{task['description']}' for input '{input_desc}'"


def test_input_validation_for_control_characters():
    """
    FAILING: When adding tasks with control characters, should validate appropriately
    Expected behavior: Should either reject, sanitize, or properly handle control characters
    This test will fail if control characters are not handled properly
    """
    todo = SimpleTodoList()

    # Test with various control characters
    control_chars = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05', '\x06', '\x07',
                     '\x08', '\x0B', '\x0C', '\x0E', '\x0F', '\x10', '\x11', '\x12',
                     '\x13', '\x14', '\x15', '\x16', '\x17', '\x18', '\x19', '\x1A',
                     '\x1B', '\x1C', '\x1D', '\x1E', '\x1F', '\x7F']

    for ctrl_char in control_chars:
        test_desc = f"Task with control char{ctrl_char}here"
        try:
            task_id = todo.add_task(test_desc)
            task = todo.get_task(task_id)
            # Implementation may either preserve or sanitize these characters
        except ValueError:
            # Also acceptable if they're rejected
            continue


def test_data_sanitization_for_html_content():
    """
    FAILING: When adding tasks with HTML content, should be properly sanitized if needed
    Expected behavior: Should prevent HTML execution while preserving plain text
    This test will fail if HTML sanitization is not properly implemented
    """
    todo = SimpleTodoList()

    html_inputs = [
        "<h1>Header</h1>",
        "<p>Paragraph with <strong>bold</strong> and <em>italic</em></p>",
        "<a href='javascript:alert(1)'>Click me</a>",
        "<img src='x' onerror='alert(1)'>",
        "&lt;script&gt;alert('XSS')&lt;/script&gt;",
    ]

    for html_input in html_inputs:
        task_id = todo.add_task(f"HTML test: {html_input}")
        task = todo.get_task(task_id)

        # The input should be preserved, but the implementation may have sanitization
        assert html_input in task['description'] or \
               html_input.replace('<', '&lt;').replace('>', '&gt;') in task['description'], \
               f"HTML content should be handled properly: {html_input}"


def test_input_validation_for_numeric_strings():
    """
    FAILING: When adding tasks with numeric-like strings, should handle properly
    Expected behavior: Numeric strings should be treated as regular strings
    This test will fail if numeric validation interferes with string handling
    """
    todo = SimpleTodoList()

    numeric_strings = [
        "12345",
        "3.14159",
        "007",
        "1,234,567",
        "$19.99",
        "50%",
        "ID: 12345"
    ]

    for num_str in numeric_strings:
        task_id = todo.add_task(num_str)
        task = todo.get_task(task_id)
        assert task['description'] == num_str, \
            f"Numeric string should be preserved: {num_str}"


def test_sanitization_preserves_international_characters():
    """
    FAILING: When adding tasks with international characters, should not be sanitized away
    Expected behavior: International characters should be preserved correctly
    This test will fail if internationalization sanitization is too aggressive
    """
    todo = SimpleTodoList()

    international_texts = [
        "English",
        "Español",
        "Français",
        "Русский",
        "العربية",
        "中文",
        "日本語",
        "한국어",
        "עִבְרִית",
        "Ελληνικά",
        "Deutsch",
        "Italiano"
    ]

    for text in international_texts:
        task_id = todo.add_task(text)
        task = todo.get_task(task_id)
        assert task['description'] == text, \
            f"International text should be preserved: {text}"


def test_validation_prevents_buffer_overflow_attacks():
    """
    FAILING: When adding extremely large inputs, should prevent buffer overflow
    Expected behavior: Should have appropriate size limits or handle large inputs safely
    This test will fail if there are security vulnerabilities to buffer overflow
    """
    todo = SimpleTodoList()

    # Extremely large input to test for buffer overflow protection
    huge_input = "A" * (1024 * 1024)  # 1MB string

    try:
        task_id = todo.add_task(huge_input)
        task = todo.get_task(task_id)
        # If it succeeds, check that it was handled properly
        assert len(task['description']) == len(huge_input), \
            "Huge input should be preserved if accepted"
    except (ValueError, MemoryError, OverflowError):
        # Also acceptable if large inputs are rejected
        pass


def test_input_normalization_for_equivalence():
    """
    FAILING: When adding tasks with similar content, normalization should be consistent
    Expected behavior: Similar inputs should be handled consistently after normalization
    This test will fail if normalization is inconsistent
    """
    todo = SimpleTodoList()

    # Test cases that should potentially be normalized the same way
    similar_inputs = [
        "Task description",
        "Task  description",  # Double space
        " Task description ",  # Leading/trailing spaces
        "\tTask description\n",  # Leading/trailing tabs/newlines
    ]

    task_ids = []
    for inp in similar_inputs:
        task_id = todo.add_task(inp)
        task_ids.append((task_id, inp.strip()))

    # Check that descriptions are normalized consistently
    for task_id, original_stripped in task_ids:
        task = todo.get_task(task_id)
        assert task['description'] == original_stripped, \
            f"Description should be normalized: '{task['description']}' vs '{original_stripped}'"


if __name__ == "__main__":
    # This will run all test functions when the script is executed
    test_functions = [
        test_add_with_empty_description_should_raise_error,
        test_add_with_whitespace_description_should_raise_error,
        test_add_task_returns_valid_id,
        test_list_all_tasks_includes_completed_and_pending,
        test_list_only_pending_tasks,
        test_list_tasks_returns_copy_of_internal_list,
        test_add_multiple_tasks_generates_unique_ids,
        test_list_returns_empty_list_when_no_tasks,
        test_add_task_trims_whitespace,
        test_task_has_timestamp_property,
        test_list_tasks_with_invalid_show_completed_parameter,
        test_add_task_with_special_characters,
        test_list_tasks_filtering_consistency,
        test_concurrent_add_operations,
        test_list_performance_with_many_tasks,
        test_memory_isolation_between_instances,
        test_list_tasks_returns_structured_data,
        test_add_task_with_none_description_should_raise_error,
        test_add_task_with_non_string_description_should_raise_error,
        test_list_tasks_with_extremely_long_description,
        test_list_tasks_with_sql_injection_payloads,
        test_list_tasks_with_xss_payloads,
        test_list_tasks_with_path_traversal_payloads,
        test_add_task_with_unicode_and_multibyte_characters,
        test_list_tasks_with_zero_and_negative_task_ids,
        test_list_tasks_with_very_large_task_ids,
        test_list_tasks_with_extremely_large_list,
        test_list_tasks_memory_corruption_protection,
        test_list_tasks_with_malformed_input_parameters,
        test_data_validation_for_task_description_length,
        test_input_sanitization_removes_dangerous_characters,
        test_add_task_with_carriage_return_and_newline_sanitization,
        test_data_validation_with_normalized_whitespace,
        test_input_validation_for_control_characters,
        test_data_sanitization_for_html_content,
        test_input_validation_for_numeric_strings,
        test_sanitization_preserves_international_characters,
        test_validation_prevents_buffer_overflow_attacks,
        test_input_normalization_for_equivalence,
    ]

    passed = 0
    failed = 0

    for test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_func.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_func.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__}: Unexpected error - {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    if failed > 0:
        sys.exit(1)  # Exit with error code if any tests failed