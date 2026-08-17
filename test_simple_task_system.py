#!/usr/bin/env python3
"""
Test script for the Simple Task Management System
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from simple_task_system import TaskManager


def test_task_management():
    # Create a new task manager instance
    tm = TaskManager()

    print("Testing task creation functionality...")
    
    # Test creating tasks
    task_id1 = tm.create_task("Buy groceries")
    task_id2 = tm.create_task("Walk the dog")
    assert task_id1 == 1, f"Expected task_id 1, got {task_id1}"
    assert task_id2 == 2, f"Expected task_id 2, got {task_id2}"
    
    # Verify tasks were created
    tasks = tm.list_tasks()
    assert len(tasks) == 2, f"Expected 2 tasks, got {len(tasks)}"
    assert tasks[0].description == "Buy groceries"
    assert tasks[1].description == "Walk the dog"
    assert tasks[0].id == 1
    assert tasks[1].id == 2
    assert tasks[0].completed == False
    assert tasks[1].completed == False
    print("✓ Task creation functionality works correctly")

    # Test getting a specific task
    print("\nTesting get task functionality...")
    task = tm.get_task(1)
    assert task is not None, "Expected to find task with ID 1"
    assert task.id == 1, f"Expected task ID 1, got {task.id}"
    assert task.description == "Buy groceries", f"Expected 'Buy groceries', got '{task.description}'"
    
    # Test getting a non-existent task
    missing_task = tm.get_task(999)
    assert missing_task is None, "Expected None for non-existent task"
    print("✓ Get task functionality works correctly")

    # Test completing a task
    print("\nTesting task completion functionality...")
    success = tm.complete_task(1)
    assert success == True, "Expected completion to succeed"
    
    task = tm.get_task(1)
    assert task.completed == True, f"Expected task to be completed, but completed is {task.completed}"
    
    # Try completing a non-existent task
    success = tm.complete_task(999)
    assert success == False, "Expected completion to fail for non-existent task"
    print("✓ Task completion functionality works correctly")

    # Test updating a task
    print("\nTesting task update functionality...")
    success = tm.update_task(2, "Walk the cat")
    assert success == True, "Expected update to succeed"
    
    task = tm.get_task(2)
    assert task.description == "Walk the cat", f"Expected 'Walk the cat', got '{task.description}'"
    
    # Try updating a non-existent task
    success = tm.update_task(999, "Non-existent task")
    assert success == False, "Expected update to fail for non-existent task"
    print("✓ Task update functionality works correctly")

    # Test deleting a task
    print("\nTesting task deletion functionality...")
    success = tm.delete_task(2)
    assert success == True, "Expected deletion to succeed"
    
    tasks = tm.list_tasks()
    assert len(tasks) == 1, f"Expected 1 task after deletion, got {len(tasks)}"
    assert tasks[0].id == 1, f"Expected remaining task ID 1, got {tasks[0].id}"
    
    # Try deleting a non-existent task
    success = tm.delete_task(999)
    assert success == False, "Expected deletion to fail for non-existent task"
    print("✓ Task deletion functionality works correctly")

    # Test creating another task after deletion
    task_id3 = tm.create_task("Do laundry")
    assert task_id3 == 3, f"Expected task_id 3, got {task_id3}"
    
    tasks = tm.list_tasks()
    assert len(tasks) == 2, f"Expected 2 tasks after creating new one, got {len(tasks)}"
    assert any(t.id == 3 for t in tasks), "Expected task with ID 3 in list"
    print("✓ Task creation after deletion works correctly")

    print("\n✓ All tests passed! The Simple Task Management System works correctly.")


if __name__ == "__main__":
    test_task_management()