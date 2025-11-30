"""
Simple Calculator Module for Basic Mathematical Operations (Add/Subtract Focus)
Production quality implementation with fast prototype approach
"""
import math
from typing import Union

Number = Union[int, float]


class SimpleCalculatorAddSubtract:
    """
    Production-quality calculator focused on addition and subtraction operations.
    Implements fast prototype approach with production-ready error handling.
    """
    
    @staticmethod
    def add(a: Number, b: Number) -> Number:
        """
        Add two numbers with input validation and error handling.
        
        Args:
            a: First number (int or float)
            b: Second number (int or float)
            
        Returns:
            Number: Sum of a and b
            
        Raises:
            TypeError: If inputs are not numbers
            ValueError: If inputs are not finite numbers
        """
        # Validate inputs
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers (int or float)")
        
        if isinstance(a, bool) or isinstance(b, bool):
            raise TypeError("Boolean values are not allowed")
        
        if (isinstance(a, float) and not math.isfinite(a)) or (isinstance(b, float) and not math.isfinite(b)):
            raise ValueError("Arguments must be finite numbers")
        
        # Perform addition
        result = a + b

        # Check if result is finite
        if isinstance(result, float) and not math.isfinite(result):
            raise OverflowError("Result is not finite")

        return result
    
    @staticmethod
    def subtract(a: Number, b: Number) -> Number:
        """
        Subtract second number from first with input validation and error handling.
        
        Args:
            a: Minuend (int or float)
            b: Subtrahend (int or float)
            
        Returns:
            Number: Difference of a and b
            
        Raises:
            TypeError: If inputs are not numbers
            ValueError: If inputs are not finite numbers
        """
        # Validate inputs
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers (int or float)")
        
        if isinstance(a, bool) or isinstance(b, bool):
            raise TypeError("Boolean values are not allowed")
        
        if (isinstance(a, float) and not math.isfinite(a)) or (isinstance(b, float) and not math.isfinite(b)):
            raise ValueError("Arguments must be finite numbers")
        
        # Perform subtraction
        result = a - b
        
        # Check if result is finite
        if isinstance(result, float) and not math.isfinite(result):
            raise OverflowError("Result is not finite")
        
        return result


def main():
    """Main function to demonstrate add/subtract functionality."""
    calc = SimpleCalculatorAddSubtract()

    print("Simple Calculator (Add/Subtract Focus)")
    print("=" * 40)

    # Demonstrate addition
    print("Addition examples:")
    print(f"10 + 5 = {calc.add(10, 5)}")
    print(f"-3 + 7 = {calc.add(-3, 7)}")
    print(f"2.5 + 3.7 = {calc.add(2.5, 3.7)}")
    
    # Demonstrate subtraction
    print("\nSubtraction examples:")
    print(f"10 - 5 = {calc.subtract(10, 5)}")
    print(f"7 - (-3) = {calc.subtract(7, -3)}")
    print(f"3.7 - 2.5 = {calc.subtract(3.7, 2.5)}")
    
    # Error handling examples
    print("\nError handling examples:")
    try:
        calc.add(float('inf'), 5)
    except ValueError as e:
        print(f"Error: {e}")
    
    try:
        calc.subtract("5", 3)
    except TypeError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()