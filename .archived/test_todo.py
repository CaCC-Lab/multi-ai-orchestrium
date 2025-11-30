#!/usr/bin/env python3
"""
Test script for Todo list functionality
"""

from todo import TodoList

def test_todo_functionality():
    print("Testing Todo List functionality...")
    
    # Create a new todo list
    todo = TodoList()
    
    # Test adding tasks
    print("\n1. Testing add functionality:")
    id1 = todo.add_task("Buy groceries")
    print(f"   Added task with ID: {id1} - 'Buy groceries'")
    id2 = todo.add_task("Walk the dog")
    print(f"   Added task with ID: {id2} - 'Walk the dog'")
    
    # Test displaying tasks
    print("\n2. Testing display functionality:")
    todo.display_tasks()
    
    # Test deleting a task
    print("\n3. Testing delete functionality:")
    print(f"   Deleting task with ID: {id1}")
    success = todo.delete_task(id1)
    print(f"   Delete successful: {success}")
    
    # Display tasks after deletion
    print("\n4. Displaying tasks after deletion:")
    todo.display_tasks()
    
    # Test deleting a non-existent task
    print("\n5. Testing delete non-existent task:")
    success = todo.delete_task(999)
    print(f"   Attempt to delete non-existent task successful: {success}")
    
    print("\nAll tests completed successfully!")

if __name__ == "__main__":
    test_todo_functionality()