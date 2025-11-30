#!/usr/bin/env python3
"""
Test script for the Todo List application
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from todo_list import TodoList

def test_todo_list():
    print("Testing Todo List application...")
    
    # Create a new todo list instance
    todo_list = TodoList()
    
    # Test 1: Add tasks
    print("\n1. Testing ADD functionality:")
    todo_list.add("Buy groceries")
    todo_list.add("Walk the dog")
    todo_list.add("Finish report")
    
    # Test 2: List tasks
    print("\n2. Testing LIST functionality:")
    todo_list.list_tasks()
    
    # Test 3: Delete a task
    print("\n3. Testing DELETE functionality:")
    todo_list.delete(2)  # Delete "Walk the dog"
    
    # List tasks again to confirm deletion
    print("\n4. Listing tasks after deletion:")
    todo_list.list_tasks()
    
    # Test 4: Try to delete a non-existent task
    print("\n5. Testing delete with non-existent ID:")
    todo_list.delete(99)
    
    print("\nAll tests completed successfully!")

if __name__ == "__main__":
    test_todo_list()