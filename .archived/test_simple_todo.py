#!/usr/bin/env python3
"""
Simple test script for the Simple Todo List application
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from simple_todo import SimpleTodoList

def test_simple_todo_list():
    print("Testing Simple Todo List application...")

    # Create a new todo list instance
    todo = SimpleTodoList()

    # Test 1: Adding tasks
    print("\n1. Testing ADD functionality:")
    task1_id = todo.add_task("Buy groceries")
    print(f"Added task with ID: {task1_id}")
    
    task2_id = todo.add_task("Walk the dog")
    print(f"Added task with ID: {task2_id}")
    
    task3_id = todo.add_task("Finish report")
    print(f"Added task with ID: {task3_id}")

    # Test 2: Count tasks
    print(f"\n2. Total tasks: {todo.count_tasks()}")
    print(f"   Pending tasks: {todo.count_tasks(completed=False)}")
    print(f"   Completed tasks: {todo.count_tasks(completed=True)}")

    # Test 3: List all tasks
    print("\n3. Testing LIST functionality:")
    tasks = todo.list_tasks()
    for task in tasks:
        status = "✓" if task['completed'] else "○"
        print(f"  {task['id']}. [{status}] {task['description']}")

    # Test 4: Complete a task
    print("\n4. Testing COMPLETE functionality:")
    success = todo.complete_task(task2_id)  # Complete "Walk the dog"
    print(f"Task {task2_id} completion status: {success}")

    # List tasks again to confirm completion
    print("\n5. Listing tasks after completion:")
    tasks = todo.list_tasks()
    for task in tasks:
        status = "✓" if task['completed'] else "○"
        print(f"  {task['id']}. [{status}] {task['description']}")

    # Test 6: Get a specific task
    print("\n6. Testing GET specific task:")
    task = todo.get_task(task1_id)
    if task:
        print(f"  Task {task1_id}: {task['description']} (Completed: {task['completed']})")
    else:
        print(f"  Task {task1_id} not found")

    # Test 7: Delete a task
    print("\n7. Testing DELETE functionality:")
    success = todo.delete_task(task1_id)  # Delete "Buy groceries"
    print(f"Task {task1_id} deletion status: {success}")

    # List tasks again to confirm deletion
    print("\n8. Listing tasks after deletion:")
    tasks = todo.list_tasks()
    for task in tasks:
        status = "✓" if task['completed'] else "○"
        print(f"  {task['id']}. [{status}] {task['description']}")

    # Test 8: Show pending tasks only
    print("\n9. Testing PENDING tasks filter:")
    pending_tasks = todo.list_tasks(show_completed=False)
    if pending_tasks:
        print("  Pending tasks:")
        for task in pending_tasks:
            print(f"    {task['id']}. {task['description']}")
    else:
        print("  No pending tasks")

    print("\nAll tests completed successfully!")

def test_error_conditions():
    print("\nTesting error conditions...")
    
    todo = SimpleTodoList()
    
    # Test empty task
    try:
        todo.add_task("")
        print("ERROR: Empty task was added!")
    except ValueError as e:
        print(f"✓ Correctly caught error for empty task: {e}")
    
    # Test invalid task ID
    result = todo.complete_task(999)
    print(f"✓ Attempt to complete non-existent task: {result}")
    
    result = todo.delete_task(999)
    print(f"✓ Attempt to delete non-existent task: {result}")
    
    print("Error condition tests completed!")

if __name__ == "__main__":
    test_simple_todo_list()
    test_error_conditions()