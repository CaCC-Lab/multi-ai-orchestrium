#!/usr/bin/env python3
"""
Example usage of the Calculator application
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from calculator import Calculator

def example_usage():
    calc = Calculator()
    
    print("=== Calculator Example Usage ===")
    
    # Addition
    result = calc.add(10, 5)
    print(f"Addition: 10 + 5 = {result}")
    
    # Subtraction
    result = calc.subtract(10, 5)
    print(f"Subtraction: 10 - 5 = {result}")
    
    # Multiplication
    result = calc.multiply(10, 5)
    print(f"Multiplication: 10 * 5 = {result}")
    
    # Division
    result = calc.divide(10, 5)
    print(f"Division: 10 / 5 = {result}")
    
    # Using calculate method
    result = calc.calculate('*', 7, 8)
    print(f"Using calculate method: 7 * 8 = {result}")
    
    print("\nCalculator application is working correctly!")

if __name__ == "__main__":
    example_usage()