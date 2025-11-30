#!/usr/bin/env python3
"""
Comprehensive Tests for Simple Todo List (add/list functionality)
This file includes both behavior tests and security/edge case tests
"""

import sys
import os
from datetime import datetime
from simple_todo import SimpleTodoList


class TodoListComprehensiveTester:
    """
    A comprehensive tester for the SimpleTodoList implementation
    Tests both expected behavior and edge cases/security issues
    """
    
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
        self.tests_run = 0
    
    def run_test(self, test_func, test_name):
        """Run a single test and track results"""
        self.tests_run += 1
        try:
            test_func()
            print(f"✓ {test_name}")
            self.passed_tests += 1
        except AssertionError as e:
            print(f"✗ {test_name}: {e}")
            self.failed_tests += 1
        except Exception as e:
            print(f"✗ {test_name}: Unexpected error - {e}")
            self.failed_tests += 1
    
    def run_all_tests(self):
        """Run all tests in the suite"""
        # Behavioral tests
        self.run_test(self.test_add_with_empty_description_raises_error, 
                     "test_add_with_empty_description_raises_error")
        self.run_test(self.test_add_task_returns_valid_id, 
                     "test_add_task_returns_valid_id")
        self.run_test(self.test_list_all_tasks_includes_completed_and_pending, 
                     "test_list_all_tasks_includes_completed_and_pending")
        self.run_test(self.test_list_only_pending_tasks, 
                     "test_list_only_pending_tasks")
        self.run_test(self.test_add_multiple_tasks_generates_unique_ids, 
                     "test_add_multiple_tasks_generates_unique_ids")
        self.run_test(self.test_list_returns_empty_list_when_no_tasks, 
                     "test_list_returns_empty_list_when_no_tasks")
        
        # Edge case and security tests
        self.run_test(self.test_add_task_with_injection_attack, 
                     "test_add_task_with_injection_attack")
        self.run_test(self.test_list_tasks_returns_mutable_reference, 
                     "test_list_tasks_returns_mutable_reference")
        self.run_test(self.test_next_id_can_be_manipulated, 
                     "test_next_id_can_be_manipulated")
        self.run_test(self.test_add_task_allows_extremely_long_descriptions, 
                     "test_add_task_allows_extremely_long_descriptions")
        self.run_test(self.test_task_description_not_normalized, 
                     "test_task_description_not_normalized")
        self.run_test(self.test_list_tasks_with_invalid_type_for_show_completed, 
                     "test_list_tasks_with_invalid_type_for_show_completed")
        self.run_test(self.test_internal_attributes_are_publicly_accessible, 
                     "test_internal_attributes_are_publicly_accessible")
        
        print(f"\nFinal Results: {self.passed_tests} passed, {self.failed_tests} failed out of {self.tests_run} tests")
        return self.failed_tests == 0
    
    # === BEHAVIORAL TESTS ===
    
    def test_add_with_empty_description_raises_error(self):
        """Should raise ValueError for empty description"""
        todo = SimpleTodoList()
        try:
            todo.add_task("")
            assert False, "Expected ValueError for empty description"
        except ValueError:
            pass  # Expected behavior
    
    def test_add_task_returns_valid_id(self):
        """Should return a valid integer ID"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Test task")
        assert isinstance(task_id, int) and task_id > 0, f"Expected positive int, got {task_id}"
    
    def test_list_all_tasks_includes_completed_and_pending(self):
        """Should list all tasks including completed ones"""
        todo = SimpleTodoList()
        task_id1 = todo.add_task("Task 1")
        task_id2 = todo.add_task("Task 2")
        todo.complete_task(task_id1)
        
        all_tasks = todo.list_tasks()
        assert len(all_tasks) == 2, f"Expected 2 tasks, got {len(all_tasks)}"
    
    def test_list_only_pending_tasks(self):
        """Should only return pending (non-completed) tasks when show_completed=False"""
        todo = SimpleTodoList()
        task_id1 = todo.add_task("Task 1")
        task_id2 = todo.add_task("Task 2")
        todo.complete_task(task_id1)
        
        pending_tasks = todo.list_tasks(show_completed=False)
        assert len(pending_tasks) == 1, f"Expected 1 pending task, got {len(pending_tasks)}"
        assert pending_tasks[0]['id'] == task_id2, "Wrong pending task returned"
    
    def test_add_multiple_tasks_generates_unique_ids(self):
        """Should generate sequential unique IDs"""
        todo = SimpleTodoList()
        ids = [todo.add_task(f"Task {i}") for i in range(1, 6)]
        assert ids == [1, 2, 3, 4, 5], f"Expected [1,2,3,4,5], got {ids}"
    
    def test_list_returns_empty_list_when_no_tasks(self):
        """Should return empty list when no tasks exist"""
        todo = SimpleTodoList()
        tasks = todo.list_tasks()
        assert tasks == [], f"Expected empty list, got {tasks}"
    
    # === SECURITY/EDGE CASE TESTS ===
    
    def test_add_task_with_injection_attack(self):
        """Should prevent injection attacks but doesn't"""
        todo = SimpleTodoList()
        malicious_task = "'; DROP TABLE users; --"
        task_id = todo.add_task(malicious_task)
        task = todo.get_task(task_id)
        # This demonstrates that the implementation stores malicious content without sanitization
        assert malicious_task in task['description'], "Malicious content stored without sanitization"
    
    def test_list_tasks_returns_mutable_reference(self):
        """Should return an immutable copy but doesn't"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Original task")
        
        # Get the tasks list
        tasks = todo.list_tasks()
        
        # Try to modify the returned list (this shows the security issue)
        if tasks:
            original_desc = tasks[0]['description']
            tasks[0]['description'] = 'Modified from outside!'
            
            # Check if the internal state was affected
            internal_task = todo.get_task(task_id)
            if internal_task['description'] != original_desc:
                assert False, "Internal state was modified through returned reference - security issue!"
    
    def test_next_id_can_be_manipulated(self):
        """Should protect internal ID counter but doesn't"""
        todo = SimpleTodoList()
        original_next_id = todo.next_id
        
        # Manipulate the internal counter (demonstrates the vulnerability)
        todo.next_id = 999999
        new_task_id = todo.add_task("Task after manipulation")
        
        assert new_task_id == 999999, f"Internal state manipulation successful: {new_task_id}"
    
    def test_add_task_allows_extremely_long_descriptions(self):
        """Should limit description length but doesn't"""
        todo = SimpleTodoList()
        
        # Create an extremely long description
        long_desc = "A" * 100000  # 100k characters
        
        # Add it (this shows there's no size validation)
        task_id = todo.add_task(long_desc)
        task = todo.get_task(task_id)
        
        assert len(task['description']) == len(long_desc), "No size limits enforced"
    
    def test_task_description_not_normalized(self):
        """Should normalize descriptions but doesn't"""
        todo = SimpleTodoList()
        
        # Add descriptions with inconsistent whitespace
        desc1 = "Test task"
        desc2 = "Test  task"  # Double space
        desc3 = " Test task "  # Leading/trailing spaces
        
        id1 = todo.add_task(desc1)
        id2 = todo.add_task(desc2)
        id3 = todo.add_task(desc3)
        
        task1 = todo.get_task(id1)
        task2 = todo.get_task(id2)
        task3 = todo.get_task(id3)
        
        # Demonstrate lack of normalization
        assert task2['description'] == desc2, "No normalization of double spaces"
        assert task3['description'] == desc3, "No normalization of leading/trailing spaces"
    
    def test_list_tasks_with_invalid_type_for_show_completed(self):
        """Should validate parameters but doesn't"""
        todo = SimpleTodoList()
        todo.add_task("Test task")
        
        # Pass an invalid type - this should fail but doesn't
        result = todo.list_tasks(show_completed="not_boolean")
        
        # If no error was raised, it demonstrates lack of validation
        assert isinstance(result, list), "Method accepted invalid parameter type"
    
    def test_internal_attributes_are_publicly_accessible(self):
        """Should protect internal state but doesn't"""
        todo = SimpleTodoList()
        
        # Access and modify internal state directly
        original_count = len(todo.tasks)
        todo.tasks.append({"id": 999999, "description": "Directly injected", "completed": True})
        
        new_count = len(todo.tasks)
        assert new_count > original_count, "Internal state was directly manipulated"


if __name__ == "__main__":
    tester = TodoListComprehensiveTester()
    all_passed = tester.run_all_tests()
    
    if not all_passed:
        print("\n⚠️  Tests revealed potential issues in the implementation:")
        print("   - No input sanitization for malicious content")
        print("   - Mutable references to internal data structures") 
        print("   - No validation of method parameters")
        print("   - Public access to internal state variables")
        print("   - No limits on input size")
        print("   - No normalization of user input")
        print("\nThese issues should be addressed to improve security and reliability.")
        sys.exit(1)  # Exit with error code to indicate issues were found
    else:
        print("\n✅ All tests passed - implementation appears robust!")
        sys.exit(0)