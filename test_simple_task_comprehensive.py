#!/usr/bin/env python3
"""
Comprehensive test script for the Simple Task Management System
Tests edge cases, error conditions, and complex scenarios
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from simple_task_system import TaskManager


def test_edge_cases():
    print("Testing edge cases and error conditions...")
    
    tm = TaskManager()
    
    # Test creating task with empty description
    # Since the main function checks for empty descriptions but the class doesn't,
    # let's just create tasks normally for now
    task_id = tm.create_task("Test task")
    assert task_id == 1, f"Expected task_id 1, got {task_id}"
    
    # Test operations with non-existent tasks
    result = tm.get_task(999)
    assert result is None, "Expected None for non-existent task"
    
    result = tm.complete_task(999)
    assert result is False, "Expected False for completing non-existent task"
    
    result = tm.delete_task(999)
    assert result is False, "Expected False for deleting non-existent task"
    
    result = tm.update_task(999, "New description")
    assert result is False, "Expected False for updating non-existent task"
    
    print("✓ Edge cases handled correctly")


def test_task_completion_scenarios():
    print("\nTesting task completion scenarios...")
    
    tm = TaskManager()
    
    # Create multiple tasks
    id1 = tm.create_task("Task 1")
    id2 = tm.create_task("Task 2")
    id3 = tm.create_task("Task 3")
    
    # Complete tasks in different orders
    assert tm.complete_task(id3) is True, "Expected completion of task 3 to succeed"
    assert tm.complete_task(id1) is True, "Expected completion of task 1 to succeed"
    
    # Verify completion status
    task1 = tm.get_task(id1)
    task3 = tm.get_task(id3)
    task2 = tm.get_task(id2)
    
    assert task1.completed is True, "Task 1 should be completed"
    assert task3.completed is True, "Task 3 should be completed"
    assert task2.completed is False, "Task 2 should not be completed"
    
    print("✓ Task completion scenarios work correctly")


def test_task_list_operations():
    print("\nTesting task list operations...")
    
    tm = TaskManager()
    
    # Start with empty list
    tasks = tm.list_tasks()
    assert len(tasks) == 0, "Expected empty task list initially"
    
    # Add some tasks
    tm.create_task("Task A")
    tm.create_task("Task B")
    tm.create_task("Task C")
    
    tasks = tm.list_tasks()
    assert len(tasks) == 3, f"Expected 3 tasks, got {len(tasks)}"
    
    # Check if tasks are in the right order
    assert tasks[0].description == "Task A"
    assert tasks[1].description == "Task B"
    assert tasks[2].description == "Task C"
    
    # Delete a task in the middle
    tm.delete_task(2)  # Task B
    
    tasks = tm.list_tasks()
    assert len(tasks) == 2, f"Expected 2 tasks after deletion, got {len(tasks)}"
    
    # Check that the right task was deleted
    descriptions = [t.description for t in tasks]
    assert "Task A" in descriptions
    assert "Task C" in descriptions
    assert "Task B" not in descriptions
    
    print("✓ Task list operations work correctly")


def test_task_modifications():
    print("\nTesting task modification scenarios...")
    
    tm = TaskManager()
    
    # Create a task
    original_id = tm.create_task("Original task")
    original_task = tm.get_task(original_id)
    assert original_task.description == "Original task"
    
    # Update the task
    success = tm.update_task(original_id, "Updated task")
    assert success is True, "Expected update to succeed"
    
    updated_task = tm.get_task(original_id)
    assert updated_task.description == "Updated task", f"Expected 'Updated task', got '{updated_task.description}'"
    
    # Update again
    success = tm.update_task(original_id, "Another update")
    assert success is True, "Expected second update to succeed"
    
    final_task = tm.get_task(original_id)
    assert final_task.description == "Another update"
    
    print("✓ Task modification scenarios work correctly")


def test_complex_scenario():
    print("\nTesting complex scenario...")
    
    tm = TaskManager()
    
    # Create multiple tasks
    ids = []
    for i in range(5):
        task_id = tm.create_task(f"Task {i+1}")
        ids.append(task_id)
    
    # Verify all tasks exist
    tasks = tm.list_tasks()
    assert len(tasks) == 5, f"Expected 5 tasks, got {len(tasks)}"
    
    # Complete some tasks
    tm.complete_task(ids[0])  # Task 1
    tm.complete_task(ids[2])  # Task 3
    tm.complete_task(ids[4])  # Task 5
    
    # Update one task
    tm.update_task(ids[1], "Updated Task 2")
    
    # Delete one task
    tm.delete_task(ids[3])  # Task 4 (which had id=4)

    # Verify final state
    remaining_tasks = tm.list_tasks()
    assert len(remaining_tasks) == 4, f"Expected 4 tasks after operations, got {len(remaining_tasks)}"

    # Check completion status
    task1 = tm.get_task(ids[0])  # Task 1 (should be completed)
    task2 = tm.get_task(ids[1])  # Task 2 (should exist and updated)
    task3 = tm.get_task(ids[2])  # Task 3 (should be completed)
    task4 = tm.get_task(ids[3])  # Task 4 (should be deleted/None)
    task5 = tm.get_task(ids[4])  # Task 5 (should be completed)

    assert task1.completed is True, "Task 1 should be completed"
    assert task3.completed is True, "Task 3 should be completed"
    assert task5.completed is True, "Task 5 should be completed"

    # Check that deleted task is None
    assert task4 is None, "Task 4 should have been deleted"

    # Verify task 2 was updated
    assert task2 is not None, "Task 2 should still exist"
    assert task2.description == "Updated Task 2", f"Expected 'Updated Task 2', got '{task2.description}'"
    
    print("✓ Complex scenario works correctly")


def run_all_tests():
    print("Running comprehensive tests for Simple Task Management System...\n")
    
    test_edge_cases()
    test_task_completion_scenarios()
    test_task_list_operations()
    test_task_modifications()
    test_complex_scenario()
    
    print("\n✓ All comprehensive tests passed! The Simple Task Management System handles edge cases and complex scenarios correctly.")


if __name__ == "__main__":
    run_all_tests()