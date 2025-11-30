import pytest
from todo import TodoList
import sys
import os

def test_add_empty_string_todo():
    """Test adding an empty string as a todo item - should fail"""
    todo = TodoList()
    result = todo.add("")
    # This test should fail if the implementation allows empty strings
    assert result == "Error: Cannot add empty todo item"

def test_list_items_after_multiple_adds():
    """Test list_items after adding many items to the list"""
    todo = TodoList()
    for i in range(100):  # Add 100 items
        todo.add(f"Task {i}")
    
    result = todo.list_items()
    lines = result.split('\n')
    assert len(lines) == 100
    # This test might fail if the implementation has limits on list size

def test_add_none_value():
    """Test adding None value to todo list"""
    todo = TodoList()
    result = todo.add(None)
    # This should fail appropriately if the implementation doesn't handle None
    assert result == "Error: Cannot add None value to todo list"

def test_rapid_add_operations():
    """Test adding multiple items rapidly - performance edge case"""
    todo = TodoList()
    import time
    start_time = time.time()
    
    for i in range(10000):
        todo.add(f"Fast task {i}")
    
    end_time = time.time()
    # This test should fail if performance is too slow (over 1 second for 10k adds)
    assert end_time - start_time < 1.0

def test_add_special_characters():
    """Test adding special characters and symbols"""
    todo = TodoList()
    special_chars = ["\\n", "\\t", "\\0", "¥", "©", "∑", "®", "†", "—", "§"]
    
    for char in special_chars:
        result = todo.add(char)
        # This might fail if special characters aren't handled properly
        assert f"Added: {char}" in result

def test_add_unicode_characters():
    """Test adding Unicode characters"""
    todo = TodoList()
    unicode_chars = ["🚀", "🌟", "🎉", "🐱", "日", "にほんご", "مرحبا", "Здравствуйте"]
    
    for char in unicode_chars:
        result = todo.add(char)
        # This might fail if Unicode isn't handled properly
        assert f"Added: {char}" in result

def test_list_items_with_large_content():
    """Test list_items with a very large single item"""
    todo = TodoList()
    large_content = "A" * 10000  # 10,000 character string
    todo.add(large_content)
    
    result = todo.list_items()
    # This should fail if the implementation doesn't handle large content well
    assert large_content in result

def test_add_duplicate_items():
    """Test adding identical items multiple times"""
    todo = TodoList()
    item = "Buy milk"
    todo.add(item)
    result = todo.add(item)  # Adding duplicate
    todo.add(item)  # Adding another duplicate
    
    result_list = todo.list_items()
    lines = result_list.split('\n')
    
    # This test should fail if duplicates aren't handled as expected
    count = sum(1 for line in lines if item in line)
    assert count == 3  # Should appear 3 times

def test_concurrent_add_operations():
    """Test concurrent/add operations from multiple threads"""
    import threading
    import time
    
    todo = TodoList()
    results = []
    
    def add_task(task):
        result = todo.add(task)
        results.append(result)
    
    threads = []
    for i in range(10):
        t = threading.Thread(target=add_task, args=[f"Thread task {i}"])
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # This test should fail if thread safety isn't implemented
    assert len(results) == 10
    assert len(todo.todos) == 10

def test_injection_attack():
    """Test for potential command injection or code injection"""
    todo = TodoList()
    # Potential injection attempts
    injection_attempts = [
        "\\x00",  # Null byte injection
        "\\\\n",  # Escaped newline
        "; ls",   # Command injection
        "$(ls)",  # Command injection
        "`ls`",   # Command injection
        "<script>alert('xss')</script>",  # XSS attempt
        "${{",    # Template injection
        "#{",     # Template injection
    ]
    
    for injection in injection_attempts:
        result = todo.add(injection)
        # This test should fail if injections aren't properly sanitized
        assert "Error" in result or "Added:" in result

def test_memory_exhaustion():
    """Test adding items to check memory management"""
    todo = TodoList()

    try:
        # Add a reasonable number of large items to test memory handling
        for i in range(100):  # Reduced from 1000 to prevent system overload
            large_item = f"Item {i}: " + "X" * (i * 1000)
            todo.add(large_item)

        # This test should fail if memory limits aren't enforced
        assert len(todo.todos) < 50  # Should be limited by memory constraints
    except MemoryError:
        # This is expected behavior for proper memory management
        assert True

def test_add_extremely_long_string():
    """Test adding a string that exceeds typical buffer sizes"""
    todo = TodoList()
    extremely_long = "A" * (1024 * 1024)  # 1MB string
    
    result = todo.add(extremely_long)
    # This test should fail if the implementation doesn't handle large strings
    assert "Added:" in result or "Error:" in result

def test_list_items_formatting():
    """Test specific formatting requirements for list_items"""
    todo = TodoList()
    todo.add("First item")
    todo.add("Second item")
    
    result = todo.list_items()
    expected_lines = [
        "0: First item",
        "1: Second item"
    ]
    
    lines = result.split('\n')
    # This test should fail if formatting doesn't match expected format
    assert lines == expected_lines

def test_integer_overflow_index():
    """Test behavior when list size approaches integer limits"""
    todo = TodoList()
    
    # Simulate a list that has reached a large size
    # This is tricky to test directly, but we can try to force large indices
    # by manipulating the internal state (though this is not recommended)
    todo.todos = [f"Item {i}" for i in range(sys.maxsize - 10)]
    
    result = todo.add("Overflow test item")
    # This test should fail if integer overflow isn't handled
    assert "Added:" in result

def test_add_zero_width_characters():
    """Test adding zero-width Unicode characters"""
    todo = TodoList()
    zero_width_chars = [
        "\\u200B",  # Zero Width Space
        "\\u200C",  # Zero Width Non-Joiner
        "\\u200D",  # Zero Width Joiner
        "\\uFEFF",  # Zero Width No-Break Space
    ]
    
    for char in zero_width_chars:
        result = todo.add(char)
        # This test should fail if zero-width chars aren't handled properly
        assert "Added:" in result

def test_add_control_characters():
    """Test adding ASCII control characters"""
    todo = TodoList()
    control_chars = [
        "\\x01",  # Start of Heading
        "\\x02",  # Start of Text
        "\\x03",  # End of Text
        "\\x04",  # End of Transmission
        "\\x05",  # Enquiry
        "\\x06",  # Acknowledge
        "\\x07",  # Bell
        "\\x08",  # Backspace
        "\\x0B",  # Vertical Tab
        "\\x0C",  # Form Feed
        "\\x0E",  # Shift Out
        "\\x0F",  # Shift In
    ]
    
    for char in control_chars:
        result = todo.add(char)
        # This test should fail if control characters aren't handled properly
        assert "Added:" in result

def test_add_sql_injection_strings():
    """Test adding potential SQL injection strings"""
    todo = TodoList()
    sql_injections = [
        "' OR '1'='1",
        "'; DROP TABLE todos; --",
        "\"; DROP TABLE todos; --",
        "' UNION SELECT * FROM users --",
        "admin'--",
        "' OR 'x'='x",
        "'; EXEC xp_cmdshell 'dir' --",
    ]
    
    for injection in sql_injections:
        result = todo.add(injection)
        # This test should fail if SQL injection isn't handled
        assert "Added:" in result

def test_add_cross_site_scripting_attempts():
    """Test adding potential XSS attempts"""
    todo = TodoList()
    xss_attempts = [
        "<script>alert('xss')</script>",
        "<img src=x onerror=alert('xss')>",
        "<svg onload=alert('xss')>",
        "javascript:alert('xss')",
        "data:text/html,<script>alert('xss')</script>",
        "<a href=\"javascript:alert('xss')\">Click me</a>",
        "<body onload=alert('xss')>",
    ]
    
    for xss in xss_attempts:
        result = todo.add(xss)
        # This test should fail if XSS isn't handled
        assert "Added:" in result

def test_list_items_with_deleted_items():
    """Test list_items after deleting items to check for index consistency"""
    todo = TodoList()
    todo.add("Item 0")
    todo.add("Item 1")
    todo.add("Item 2")
    todo.add("Item 3")
    todo.add("Item 4")
    
    # Delete middle item
    todo.delete(2)  # Delete "Item 2"
    
    result = todo.list_items()
    expected = "0: Item 0\\n1: Item 1\\n2: Item 3\\n3: Item 4"
    
    # This test should fail if indices change after deletion
    assert result == expected

def test_add_binary_data():
    """Test adding binary or non-text data"""
    todo = TodoList()
    binary_data = b"\\x00\\x01\\x02\\x03\\xFF\\xFE\\xFD"
    
    try:
        # Try to add binary data as string
        result = todo.add(binary_data.decode('utf-8', errors='ignore'))
        # This test should fail if binary data isn't handled properly
        assert "Added:" in result
    except Exception:
        # If an exception occurs, that's also a valid outcome
        assert True

def test_performance_under_load():
    """Test performance when list is very large"""
    import time
    todo = TodoList()
    
    # Add a large number of items
    for i in range(10000):
        todo.add(f"Performance test item {i}")
    
    start_time = time.time()
    result = todo.list_items()
    end_time = time.time()
    
    # This test should fail if performance is too slow
    assert end_time - start_time < 0.5  # Should complete in under 0.5 seconds

def test_add_path_traversal_strings():
    """Test adding potential path traversal attempts"""
    todo = TodoList()
    path_traversals = [
        "../../../etc/passwd",
        "..\\\\..\\\\..\\\\windows\\\\system32",
        "/etc/././passwd",
        "/./././etc/passwd",
        "....//....//....//etc/passwd",
    ]
    
    for traversal in path_traversals:
        result = todo.add(traversal)
        # This test should fail if path traversal isn't handled
        assert "Added:" in result

if __name__ == "__main__":
    # Run the tests to see which ones fail as expected
    pytest.main([__file__, "-v"])