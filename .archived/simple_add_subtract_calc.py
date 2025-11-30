"""
Simple Calculator for Addition and Subtraction Only

This module implements a basic calculator that supports only addition and subtraction operations.
"""
from typing import Union


class SimpleAddSubtractCalculator:
    """
    A simple calculator that performs only addition and subtraction operations.
    """
    
    Number = Union[int, float]
    
    def add(self, a: Number, b: Number) -> Number:
        """
        Add two numbers together.
        
        Args:
            a: First number
            b: Second number
            
        Returns:
            The sum of a and b
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers (int or float)")
        return a + b
    
    def subtract(self, a: Number, b: Number) -> Number:
        """
        Subtract the second number from the first.
        
        Args:
            a: First number (minuend)
            b: Second number (subtrahend)
            
        Returns:
            The difference of a and b
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers (int or float)")
        return a - b


def main():
    """Main function to demonstrate the simple calculator functionality."""
    calc = SimpleAddSubtractCalculator()

    print("Simple Addition and Subtraction Calculator")
    print("=" * 40)

    # Demonstrate addition
    result_add = calc.add(10, 5)
    print(f"10 + 5 = {result_add}")

    # Demonstrate subtraction
    result_sub = calc.subtract(10, 5)
    print(f"10 - 5 = {result_sub}")

    # More examples
    print("\nMore examples:")
    print(f"3.5 + 2.7 = {calc.add(3.5, 2.7)}")
    print(f"7.8 - 4.2 = {calc.subtract(7.8, 4.2)}")
    print(f"-5 + 10 = {calc.add(-5, 10)}")
    print(f"0 - 7 = {calc.subtract(0, 7)}")


if __name__ == "__main__":
    main()