#!/usr/bin/env python3
"""
Comprehensive Test Suite for Todo List Applications
Tests both SimpleTodoList and TodoList implementations

Role: QA Tester
AI: Cursor
"""

import pytest
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from simple_todo import SimpleTodoList
from todo_list import TodoList


# ============================================================================
# SimpleTodoList Tests
# ============================================================================

class TestSimpleTodoListBasicFunctionality:
    """Test basic CRUD operations for SimpleTodoList"""
    
    def test_add_single_task(self):
        """Test adding a single task"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Buy milk")
        
        assert task_id == 1
        assert len(todo.tasks) == 1
        assert todo.tasks[0]['description'] == "Buy milk"
        assert todo.tasks[0]['completed'] == False
    
    def test_add_multiple_tasks(self):
        """Test adding multiple tasks"""
        todo = SimpleTodoList()
        
        id1 = todo.add_task("Task 1")
        id2 = todo.add_task("Task 2")
        id3 = todo.add_task("Task 3")
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3
        assert len(todo.tasks) == 3
    
    def test_add_task_with_whitespace(self):
        """Test that whitespace is trimmed from task description"""
        todo = SimpleTodoList()
        task_id = todo.add_task("  Buy milk  ")
        
        task = todo.get_task(task_id)
        assert task['description'] == "Buy milk"
    
    def test_list_all_tasks(self):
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
    
    def test_list_empty_tasks(self):
        """Test listing tasks when list is empty"""
        todo = SimpleTodoList()
        tasks = todo.list_tasks()
        
        assert tasks == []
        assert len(tasks) == 0
    
    def test_delete_existing_task(self):
        """Test deleting an existing task"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Task to delete")
        
        result = todo.delete_task(task_id)
        
        assert result == True
        assert len(todo.tasks) == 0
        assert todo.get_task(task_id) is None
    
    def test_delete_nonexistent_task(self):
        """Test deleting a non-existent task"""
        todo = SimpleTodoList()
        result = todo.delete_task(999)
        
        assert result == False
    
    def test_delete_middle_task(self):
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


class TestSimpleTodoListAdvancedFeatures:
    """Test advanced features of SimpleTodoList"""
    
    def test_complete_task(self):
        """Test marking a task as completed"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Complete me")
        
        result = todo.complete_task(task_id)
        task = todo.get_task(task_id)
        
        assert result == True
        assert task['completed'] == True
    
    def test_uncomplete_task(self):
        """Test marking a completed task as not completed"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Toggle me")
        
        todo.complete_task(task_id)
        result = todo.uncomplete_task(task_id)
        task = todo.get_task(task_id)
        
        assert result == True
        assert task['completed'] == False
    
    def test_list_pending_tasks_only(self):
        """Test listing only pending (not completed) tasks"""
        todo = SimpleTodoList()
        id1 = todo.add_task("Pending task")
        id2 = todo.add_task("Completed task")
        
        todo.complete_task(id2)
        
        pending = todo.list_tasks(show_completed=False)
        
        assert len(pending) == 1
        assert pending[0]['id'] == id1
        assert pending[0]['completed'] == False
    
    def test_count_all_tasks(self):
        """Test counting all tasks"""
        todo = SimpleTodoList()
        todo.add_task("Task 1")
        todo.add_task("Task 2")
        todo.add_task("Task 3")
        
        count = todo.count_tasks()
        assert count == 3
    
    def test_count_completed_tasks(self):
        """Test counting completed tasks"""
        todo = SimpleTodoList()
        id1 = todo.add_task("Task 1")
        id2 = todo.add_task("Task 2")
        
        todo.complete_task(id1)
        
        completed_count = todo.count_tasks(completed=True)
        pending_count = todo.count_tasks(completed=False)
        
        assert completed_count == 1
        assert pending_count == 1
    
    def test_get_specific_task(self):
        """Test retrieving a specific task by ID"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Find me")
        
        task = todo.get_task(task_id)
        
        assert task is not None
        assert task['id'] == task_id
        assert task['description'] == "Find me"
    
    def test_task_has_created_at(self):
        """Test that tasks have a created_at timestamp"""
        todo = SimpleTodoList()
        task_id = todo.add_task("Timestamped task")
        
        task = todo.get_task(task_id)
        
        assert 'created_at' in task
        assert isinstance(task['created_at'], datetime)


class TestSimpleTodoListErrorHandling:
    """Test error handling for SimpleTodoList"""
    
    def test_add_empty_task(self):
        """Test that adding an empty task raises ValueError"""
        todo = SimpleTodoList()
        
        with pytest.raises(ValueError, match="Task description cannot be empty"):
            todo.add_task("")
    
    def test_add_whitespace_only_task(self):
        """Test that adding a whitespace-only task raises ValueError"""
        todo = SimpleTodoList()
        
        with pytest.raises(ValueError, match="Task description cannot be empty"):
            todo.add_task("   ")
    
    def test_complete_nonexistent_task(self):
        """Test completing a non-existent task returns False"""
        todo = SimpleTodoList()
        result = todo.complete_task(999)
        
        assert result == False
    
    def test_get_nonexistent_task(self):
        """Test getting a non-existent task returns None"""
        todo = SimpleTodoList()
        task = todo.get_task(999)
        
        assert task is None


class TestSimpleTodoListEdgeCases:
    """Test edge cases for SimpleTodoList"""
    
    def test_add_100_tasks(self):
        """Test adding a large number of tasks"""
        todo = SimpleTodoList()
        
        for i in range(100):
            todo.add_task(f"Task {i+1}")
        
        assert len(todo.tasks) == 100
        assert todo.count_tasks() == 100
    
    def test_delete_all_tasks_sequentially(self):
        """Test deleting all tasks one by one"""
        todo = SimpleTodoList()
        ids = [todo.add_task(f"Task {i+1}") for i in range(5)]
        
        for task_id in ids:
            todo.delete_task(task_id)
        
        assert len(todo.tasks) == 0
    
    def test_id_increments_after_deletion(self):
        """Test that IDs continue to increment after deletion"""
        todo = SimpleTodoList()
        
        id1 = todo.add_task("Task 1")
        id2 = todo.add_task("Task 2")
        todo.delete_task(id1)
        id3 = todo.add_task("Task 3")
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3  # ID continues incrementing
    
    def test_unicode_task_description(self):
        """Test adding tasks with Unicode characters"""
        todo = SimpleTodoList()
        task_id = todo.add_task("買い物 🛒")
        
        task = todo.get_task(task_id)
        assert task['description'] == "買い物 🛒"
    
    def test_very_long_task_description(self):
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

class TestTodoListBasicFunctionality:
    """Test basic CRUD operations for TodoList"""
    
    def test_add_single_task(self):
        """Test adding a single task"""
        todo = TodoList()
        todo.add("Buy milk")
        
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == "Buy milk"
        assert todo.todos[0]['id'] == 1
    
    def test_add_multiple_tasks(self):
        """Test adding multiple tasks"""
        todo = TodoList()
        todo.add("Task 1")
        todo.add("Task 2")
        todo.add("Task 3")
        
        assert len(todo.todos) == 3
        assert todo.todos[0]['id'] == 1
        assert todo.todos[1]['id'] == 2
        assert todo.todos[2]['id'] == 3
    
    def test_delete_existing_task(self):
        """Test deleting an existing task"""
        todo = TodoList()
        todo.add("Task to delete")
        
        result = todo.delete(1)
        
        assert result == True
        assert len(todo.todos) == 0
    
    def test_delete_nonexistent_task(self):
        """Test deleting a non-existent task"""
        todo = TodoList()
        result = todo.delete(999)
        
        assert result == False
    
    def test_list_tasks_with_items(self, capsys):
        """Test listing tasks when items exist"""
        todo = TodoList()
        todo.add("Task 1")
        todo.add("Task 2")
        
        todo.list_tasks()
        captured = capsys.readouterr()
        
        assert "=== Todo List ===" in captured.out
        assert "Task 1" in captured.out
        assert "Task 2" in captured.out
    
    def test_list_tasks_empty(self, capsys):
        """Test listing tasks when list is empty"""
        todo = TodoList()
        todo.list_tasks()
        
        captured = capsys.readouterr()
        assert "No tasks in the list." in captured.out
    
    def test_delete_middle_task(self):
        """Test deleting a task from the middle of the list"""
        todo = TodoList()
        todo.add("Task 1")
        todo.add("Task 2")
        todo.add("Task 3")
        
        todo.delete(2)
        
        assert len(todo.todos) == 2
        assert todo.todos[0]['id'] == 1
        assert todo.todos[1]['id'] == 3


class TestTodoListEdgeCases:
    """Test edge cases for TodoList"""
    
    def test_add_empty_task(self):
        """Test adding an empty task (should succeed but display empty)"""
        todo = TodoList()
        todo.add("")
        
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == ""
    
    def test_add_50_tasks(self):
        """Test adding multiple tasks"""
        todo = TodoList()
        
        for i in range(50):
            todo.add(f"Task {i+1}")
        
        assert len(todo.todos) == 50
    
    def test_id_increments_after_deletion(self):
        """Test that IDs continue to increment after deletion"""
        todo = TodoList()
        
        todo.add("Task 1")  # ID 1
        todo.add("Task 2")  # ID 2
        todo.delete(1)
        todo.add("Task 3")  # ID 3
        
        assert len(todo.todos) == 2
        assert todo.todos[0]['id'] == 2
        assert todo.todos[1]['id'] == 3
    
    def test_unicode_task(self):
        """Test adding tasks with Unicode characters"""
        todo = TodoList()
        todo.add("買い物 🛒")
        
        assert todo.todos[0]['task'] == "買い物 🛒"


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegrationScenarios:
    """Test realistic usage scenarios"""
    
    def test_simple_todo_workflow(self):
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
    
    def test_basic_todo_workflow(self):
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
# Performance Tests
# ============================================================================

class TestPerformance:
    """Test performance with larger datasets"""
    
    def test_simpletodo_add_1000_tasks_performance(self):
        """Test adding 1000 tasks to SimpleTodoList"""
        import time
        
        todo = SimpleTodoList()
        start = time.time()
        
        for i in range(1000):
            todo.add_task(f"Task {i+1}")
        
        elapsed = time.time() - start
        
        assert len(todo.tasks) == 1000
        assert elapsed < 1.0  # Should complete in less than 1 second
    
    def test_todolist_add_1000_tasks_performance(self):
        """Test adding 1000 tasks to TodoList"""
        import time
        
        todo = TodoList()
        start = time.time()
        
        for i in range(1000):
            todo.add(f"Task {i+1}")
        
        elapsed = time.time() - start
        
        assert len(todo.todos) == 1000
        assert elapsed < 1.0  # Should complete in less than 1 second


# ============================================================================
# Main Test Execution
# ============================================================================

if __name__ == "__main__":
    # Run pytest with verbose output
    pytest.main([__file__, "-v", "--tb=short"])
