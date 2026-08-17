#!/usr/bin/env python3
"""
Test script for the Calculator application
"""

import sys
import os
sys.path.append('/home/ryu/projects/multi-ai-orchestrium')

from calculator import Calculator

def test_calculator():
    # Create a new calculator instance
    calc = Calculator()

    # Test addition
    print("Testing addition functionality...")
    result = calc.add(5, 3)
    assert result == 8, f"Expected 8, got {result}"
    result = calc.add(-1, 1)
    assert result == 0, f"Expected 0, got {result}"
    result = calc.add(2.5, 1.5)
    assert result == 4.0, f"Expected 4.0, got {result}"
    print("✓ Addition functionality works correctly")

    # Test subtraction
    print("\nTesting subtraction functionality...")
    result = calc.subtract(10, 7)
    assert result == 3, f"Expected 3, got {result}"
    result = calc.subtract(5, 10)
    assert result == -5, f"Expected -5, got {result}"
    result = calc.subtract(0, 5)
    assert result == -5, f"Expected -5, got {result}"
    print("✓ Subtraction functionality works correctly")

    # Test multiplication
    print("\nTesting multiplication functionality...")
    result = calc.multiply(4, 3)
    assert result == 12, f"Expected 12, got {result}"
    result = calc.multiply(7, 0)
    assert result == 0, f"Expected 0, got {result}"
    result = calc.multiply(-2, 3)
    assert result == -6, f"Expected -6, got {result}"
    print("✓ Multiplication functionality works correctly")

    # Test division
    print("\nTesting division functionality...")
    result = calc.divide(10, 2)
    assert result == 5.0, f"Expected 5.0, got {result}"
    result = calc.divide(9, 3)
    assert result == 3.0, f"Expected 3.0, got {result}"
    result = calc.divide(-12, 4)
    assert result == -3.0, f"Expected -3.0, got {result}"
    
    # Test division by zero
    try:
        calc.divide(10, 0)
        assert False, "Expected ValueError for division by zero"
    except ValueError as e:
        assert str(e) == "Cannot divide by zero", f"Unexpected error message: {e}"
    print("✓ Division functionality works correctly")

    # Test calculate method
    print("\nTesting calculate method...")
    result = calc.calculate('+', 15, 5)
    assert result == 20, f"Expected 20, got {result}"
    
    result = calc.calculate('-', 20, 8)
    assert result == 12, f"Expected 12, got {result}"
    
    result = calc.calculate('*', 6, 7)
    assert result == 42, f"Expected 42, got {result}"
    
    result = calc.calculate('/', 15, 3)
    assert result == 5.0, f"Expected 5.0, got {result}"
    
    # Test unsupported operation
    try:
        calc.calculate('%', 10, 5)
        assert False, "Expected ValueError for unsupported operation"
    except ValueError as e:
        assert "Unsupported operation" in str(e), f"Unexpected error message: {e}"
    print("✓ Calculate method works correctly")

    print("\n✓ All tests passed! The Calculator application works correctly.")


if __name__ == "__main__":
    test_calculator()