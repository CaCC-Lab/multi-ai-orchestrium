#!/usr/bin/env python3
"""
Test Runner for Todo List Applications
Executes all tests without pytest dependency

Role: QA Tester
AI: Cursor
"""

import sys
import os
import traceback
from datetime import datetime

# Add project root to path
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from simple_todo import SimpleTodoList
from todo_list import TodoList


class TestRunner:
    """Simple test runner that mimics pytest functionality"""
    
    def __init__(self):
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.results = []
    
    def run_test(self, test_func, test_name):
        """Run a single test function"""
        self.total_tests += 1
        try:
            test_func()
            self.passed_tests += 1
            self.results.append(f"✅ PASS: {test_name}")
            print(f"✅ {test_name}")
            return True
        except AssertionError as e:
            self.failed_tests += 1
            self.results.append(f"❌ FAIL: {test_name} - {str(e)}")
            print(f"❌ {test_name}")
            print(f"   Error: {str(e)}")
            return False
        except Exception as e:
            self.failed_tests += 1
            self.results.append(f"❌ ERROR: {test_name} - {str(e)}")
            print(f"❌ {test_name} (ERROR)")
            print(f"   Error: {str(e)}")
            traceback.print_exc()
            return False
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests} ({self.passed_tests/self.total_tests*100:.1f}%)")
        print(f"Failed: {self.failed_tests} ({self.failed_tests/self.total_tests*100:.1f}%)")
        print("=" * 70)
        
        if self.failed_tests > 0:
            print("\nFailed Tests:")
            for result in self.results:
                if "FAIL" in result or "ERROR" in result:
                    print(f"  {result}")


# ============================================================================
# SimpleTodoList Tests
# ============================================================================

def test_add_single_task():
    """Test adding a single task"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Buy milk")
    
    assert task_id == 1
    assert len(todo.tasks) == 1
    assert todo.tasks[0]['description'] == "Buy milk"
    assert todo.tasks[0]['completed'] == False


def test_add_multiple_tasks():
    """Test adding multiple tasks"""
    todo = SimpleTodoList()
    
    id1 = todo.add_task("Task 1")
    id2 = todo.add_task("Task 2")
    id3 = todo.add_task("Task 3")
    
    assert id1 == 1
    assert id2 == 2
    assert id3 == 3
    assert len(todo.tasks) == 3


def test_add_task_with_whitespace():
    """Test that whitespace is trimmed from task description"""
    todo = SimpleTodoList()
    task_id = todo.add_task("  Buy milk  ")
    
    task = todo.get_task(task_id)
    assert task['description'] == "Buy milk"


def test_list_all_tasks():
    """Test listing all tasks"""
    todo = SimpleTodoList()
    todo.add_task("Task 1")
    todo.add_task("Task 2")
    todo.add_task("Task 3")
    
    tasks = todo.list_tasks()
    assert len(tasks) == 3
    assert tasks[0]['description'] == "Task 1"
    assert tasks[1]['description'] == "Task 2"
    assert tasks[2]['description'] == "Task 3"


def test_list_empty_tasks():
    """Test listing tasks when list is empty"""
    todo = SimpleTodoList()
    tasks = todo.list_tasks()
    
    assert tasks == []
    assert len(tasks) == 0


def test_delete_existing_task():
    """Test deleting an existing task"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Task to delete")
    
    result = todo.delete_task(task_id)
    
    assert result == True
    assert len(todo.tasks) == 0
    assert todo.get_task(task_id) is None


def test_delete_nonexistent_task():
    """Test deleting a non-existent task"""
    todo = SimpleTodoList()
    result = todo.delete_task(999)
    
    assert result == False


def test_delete_middle_task():
    """Test deleting a task from the middle of the list"""
    todo = SimpleTodoList()
    id1 = todo.add_task("Task 1")
    id2 = todo.add_task("Task 2")
    id3 = todo.add_task("Task 3")
    
    todo.delete_task(id2)
    
    assert len(todo.tasks) == 2
    assert todo.get_task(id1) is not None
    assert todo.get_task(id2) is None
    assert todo.get_task(id3) is not None


def test_complete_task():
    """Test marking a task as completed"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Complete me")
    
    result = todo.complete_task(task_id)
    task = todo.get_task(task_id)
    
    assert result == True
    assert task['completed'] == True


def test_uncomplete_task():
    """Test marking a completed task as not completed"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Toggle me")
    
    todo.complete_task(task_id)
    result = todo.uncomplete_task(task_id)
    task = todo.get_task(task_id)
    
    assert result == True
    assert task['completed'] == False


def test_list_pending_tasks_only():
    """Test listing only pending (not completed) tasks"""
    todo = SimpleTodoList()
    id1 = todo.add_task("Pending task")
    id2 = todo.add_task("Completed task")
    
    todo.complete_task(id2)
    
    pending = todo.list_tasks(show_completed=False)
    
    assert len(pending) == 1
    assert pending[0]['id'] == id1
    assert pending[0]['completed'] == False


def test_count_all_tasks():
    """Test counting all tasks"""
    todo = SimpleTodoList()
    todo.add_task("Task 1")
    todo.add_task("Task 2")
    todo.add_task("Task 3")
    
    count = todo.count_tasks()
    assert count == 3


def test_count_completed_tasks():
    """Test counting completed tasks"""
    todo = SimpleTodoList()
    id1 = todo.add_task("Task 1")
    id2 = todo.add_task("Task 2")
    
    todo.complete_task(id1)
    
    completed_count = todo.count_tasks(completed=True)
    pending_count = todo.count_tasks(completed=False)
    
    assert completed_count == 1
    assert pending_count == 1


def test_get_specific_task():
    """Test retrieving a specific task by ID"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Find me")
    
    task = todo.get_task(task_id)
    
    assert task is not None
    assert task['id'] == task_id
    assert task['description'] == "Find me"


def test_task_has_created_at():
    """Test that tasks have a created_at timestamp"""
    todo = SimpleTodoList()
    task_id = todo.add_task("Timestamped task")
    
    task = todo.get_task(task_id)
    
    assert 'created_at' in task
    assert isinstance(task['created_at'], datetime)


def test_add_empty_task():
    """Test that adding an empty task raises ValueError"""
    todo = SimpleTodoList()
    
    try:
        todo.add_task("")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Task description cannot be empty" in str(e)


def test_add_whitespace_only_task():
    """Test that adding a whitespace-only task raises ValueError"""
    todo = SimpleTodoList()
    
    try:
        todo.add_task("   ")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Task description cannot be empty" in str(e)


def test_complete_nonexistent_task():
    """Test completing a non-existent task returns False"""
    todo = SimpleTodoList()
    result = todo.complete_task(999)
    
    assert result == False


def test_get_nonexistent_task():
    """Test getting a non-existent task returns None"""
    todo = SimpleTodoList()
    task = todo.get_task(999)
    
    assert task is None


def test_add_100_tasks():
    """Test adding a large number of tasks"""
    todo = SimpleTodoList()
    
    for i in range(100):
        todo.add_task(f"Task {i+1}")
    
    assert len(todo.tasks) == 100
    assert todo.count_tasks() == 100


def test_delete_all_tasks_sequentially():
    """Test deleting all tasks one by one"""
    todo = SimpleTodoList()
    ids = [todo.add_task(f"Task {i+1}") for i in range(5)]
    
    for task_id in ids:
        todo.delete_task(task_id)
    
    assert len(todo.tasks) == 0


def test_id_increments_after_deletion():
    """Test that IDs continue to increment after deletion"""
    todo = SimpleTodoList()
    
    id1 = todo.add_task("Task 1")
    id2 = todo.add_task("Task 2")
    todo.delete_task(id1)
    id3 = todo.add_task("Task 3")
    
    assert id1 == 1
    assert id2 == 2
    assert id3 == 3  # ID continues incrementing


def test_unicode_task_description():
    """Test adding tasks with Unicode characters"""
    todo = SimpleTodoList()
    task_id = todo.add_task("買い物 🛒")
    
    task = todo.get_task(task_id)
    assert task['description'] == "買い物 🛒"


def test_very_long_task_description():
    """Test adding a task with a very long description"""
    todo = SimpleTodoList()
    long_desc = "A" * 1000
    task_id = todo.add_task(long_desc)
    
    task = todo.get_task(task_id)
    assert task['description'] == long_desc
    assert len(task['description']) == 1000


# ============================================================================
# TodoList Tests (Simpler Implementation)
# ============================================================================

def test_todolist_add_single_task():
    """Test adding a single task to TodoList"""
    todo = TodoList()
    todo.add("Buy milk")
    
    assert len(todo.todos) == 1
    assert todo.todos[0]['task'] == "Buy milk"
    assert todo.todos[0]['id'] == 1


def test_todolist_add_multiple_tasks():
    """Test adding multiple tasks to TodoList"""
    todo = TodoList()
    todo.add("Task 1")
    todo.add("Task 2")
    todo.add("Task 3")
    
    assert len(todo.todos) == 3
    assert todo.todos[0]['id'] == 1
    assert todo.todos[1]['id'] == 2
    assert todo.todos[2]['id'] == 3


def test_todolist_delete_existing_task():
    """Test deleting an existing task from TodoList"""
    todo = TodoList()
    todo.add("Task to delete")
    
    result = todo.delete(1)
    
    assert result == True
    assert len(todo.todos) == 0


def test_todolist_delete_nonexistent_task():
    """Test deleting a non-existent task from TodoList"""
    todo = TodoList()
    result = todo.delete(999)
    
    assert result == False


def test_todolist_delete_middle_task():
    """Test deleting a task from the middle of TodoList"""
    todo = TodoList()
    todo.add("Task 1")
    todo.add("Task 2")
    todo.add("Task 3")
    
    todo.delete(2)
    
    assert len(todo.todos) == 2
    assert todo.todos[0]['id'] == 1
    assert todo.todos[1]['id'] == 3


def test_todolist_add_empty_task():
    """Test adding an empty task to TodoList (should succeed)"""
    todo = TodoList()
    todo.add("")
    
    assert len(todo.todos) == 1
    assert todo.todos[0]['task'] == ""


def test_todolist_add_50_tasks():
    """Test adding 50 tasks to TodoList"""
    todo = TodoList()
    
    for i in range(50):
        todo.add(f"Task {i+1}")
    
    assert len(todo.todos) == 50


def test_todolist_id_increments_after_deletion():
    """Test that IDs continue to increment after deletion in TodoList"""
    todo = TodoList()
    
    todo.add("Task 1")  # ID 1
    todo.add("Task 2")  # ID 2
    todo.delete(1)
    todo.add("Task 3")  # ID 3
    
    assert len(todo.todos) == 2
    assert todo.todos[0]['id'] == 2
    assert todo.todos[1]['id'] == 3


def test_todolist_unicode_task():
    """Test adding tasks with Unicode characters to TodoList"""
    todo = TodoList()
    todo.add("買い物 🛒")
    
    assert todo.todos[0]['task'] == "買い物 🛒"


# ============================================================================
# Integration Tests
# ============================================================================

def test_simple_todo_workflow():
    """Test a typical user workflow with SimpleTodoList"""
    todo = SimpleTodoList()
    
    # Add tasks
    id1 = todo.add_task("Buy groceries")
    id2 = todo.add_task("Clean house")
    id3 = todo.add_task("Pay bills")
    
    # Complete one task
    todo.complete_task(id1)
    
    # Check counts
    assert todo.count_tasks() == 3
    assert todo.count_tasks(completed=True) == 1
    assert todo.count_tasks(completed=False) == 2
    
    # Delete completed task
    todo.delete_task(id1)
    
    # Verify final state
    assert todo.count_tasks() == 2
    pending = todo.list_tasks(show_completed=False)
    assert len(pending) == 2


def test_basic_todo_workflow():
    """Test a typical user workflow with TodoList"""
    todo = TodoList()
    
    # Add tasks
    todo.add("Buy groceries")
    todo.add("Clean house")
    todo.add("Pay bills")
    
    # Delete middle task
    todo.delete(2)
    
    # Verify final state
    assert len(todo.todos) == 2
    assert todo.todos[0]['task'] == "Buy groceries"
    assert todo.todos[1]['task'] == "Pay bills"


# ============================================================================
# Main Test Execution
# ============================================================================

def main():
    """Main test execution"""
    runner = TestRunner()
    
    print("=" * 70)
    print("TODO LIST COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    print()
    
    # SimpleTodoList Tests
    print("\n📋 SimpleTodoList - Basic Functionality Tests")
    print("-" * 70)
    runner.run_test(test_add_single_task, "test_add_single_task")
    runner.run_test(test_add_multiple_tasks, "test_add_multiple_tasks")
    runner.run_test(test_add_task_with_whitespace, "test_add_task_with_whitespace")
    runner.run_test(test_list_all_tasks, "test_list_all_tasks")
    runner.run_test(test_list_empty_tasks, "test_list_empty_tasks")
    runner.run_test(test_delete_existing_task, "test_delete_existing_task")
    runner.run_test(test_delete_nonexistent_task, "test_delete_nonexistent_task")
    runner.run_test(test_delete_middle_task, "test_delete_middle_task")
    
    print("\n📋 SimpleTodoList - Advanced Features Tests")
    print("-" * 70)
    runner.run_test(test_complete_task, "test_complete_task")
    runner.run_test(test_uncomplete_task, "test_uncomplete_task")
    runner.run_test(test_list_pending_tasks_only, "test_list_pending_tasks_only")
    runner.run_test(test_count_all_tasks, "test_count_all_tasks")
    runner.run_test(test_count_completed_tasks, "test_count_completed_tasks")
    runner.run_test(test_get_specific_task, "test_get_specific_task")
    runner.run_test(test_task_has_created_at, "test_task_has_created_at")
    
    print("\n📋 SimpleTodoList - Error Handling Tests")
    print("-" * 70)
    runner.run_test(test_add_empty_task, "test_add_empty_task")
    runner.run_test(test_add_whitespace_only_task, "test_add_whitespace_only_task")
    runner.run_test(test_complete_nonexistent_task, "test_complete_nonexistent_task")
    runner.run_test(test_get_nonexistent_task, "test_get_nonexistent_task")
    
    print("\n📋 SimpleTodoList - Edge Cases Tests")
    print("-" * 70)
    runner.run_test(test_add_100_tasks, "test_add_100_tasks")
    runner.run_test(test_delete_all_tasks_sequentially, "test_delete_all_tasks_sequentially")
    runner.run_test(test_id_increments_after_deletion, "test_id_increments_after_deletion")
    runner.run_test(test_unicode_task_description, "test_unicode_task_description")
    runner.run_test(test_very_long_task_description, "test_very_long_task_description")
    
    print("\n📋 TodoList - Basic Functionality Tests")
    print("-" * 70)
    runner.run_test(test_todolist_add_single_task, "test_todolist_add_single_task")
    runner.run_test(test_todolist_add_multiple_tasks, "test_todolist_add_multiple_tasks")
    runner.run_test(test_todolist_delete_existing_task, "test_todolist_delete_existing_task")
    runner.run_test(test_todolist_delete_nonexistent_task, "test_todolist_delete_nonexistent_task")
    runner.run_test(test_todolist_delete_middle_task, "test_todolist_delete_middle_task")
    
    print("\n📋 TodoList - Edge Cases Tests")
    print("-" * 70)
    runner.run_test(test_todolist_add_empty_task, "test_todolist_add_empty_task")
    runner.run_test(test_todolist_add_50_tasks, "test_todolist_add_50_tasks")
    runner.run_test(test_todolist_id_increments_after_deletion, "test_todolist_id_increments_after_deletion")
    runner.run_test(test_todolist_unicode_task, "test_todolist_unicode_task")
    
    print("\n📋 Integration Tests")
    print("-" * 70)
    runner.run_test(test_simple_todo_workflow, "test_simple_todo_workflow")
    runner.run_test(test_basic_todo_workflow, "test_basic_todo_workflow")
    
    # Print summary
    runner.print_summary()
    
    # Return exit code
    return 0 if runner.failed_tests == 0 else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
