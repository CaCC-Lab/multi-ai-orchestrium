#!/usr/bin/env python3
"""
Demo script to showcase the hello_world function from eva_tetris.py
"""

import sys
import os
# Add the examples directory to the path so we can import eva_tetris
sys.path.append(os.path.join(os.path.dirname(__file__)))

from eva_tetris import hello_world

def demo():
    """Demonstrate the hello_world function"""
    print("Demonstrating the hello_world function from eva_tetris.py:")
    print("-" * 50)
    
    # Call the hello_world function
    result = hello_world()
    
    print("-" * 50)
    print(f"Function returned: {result}")
    print("Demo completed successfully!")

if __name__ == "__main__":
    demo()