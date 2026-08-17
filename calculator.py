#!/usr/bin/env python3
"""
Simple Calculator Application
Features: Basic arithmetic operations (add, subtract, multiply, divide)
"""

class Calculator:
    def __init__(self):
        """Initialize the calculator"""
        pass

    def add(self, a, b):
        """Add two numbers and return the result"""
        return a + b

    def subtract(self, a, b):
        """Subtract the second number from the first and return the result"""
        return a - b

    def multiply(self, a, b):
        """Multiply two numbers and return the result"""
        return a * b

    def divide(self, a, b):
        """Divide the first number by the second and return the result"""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    def calculate(self, operation, a, b):
        """Perform a calculation based on the operation provided"""
        operations = {
            '+': self.add,
            '-': self.subtract,
            '*': self.multiply,
            '/': self.divide
        }
        
        if operation not in operations:
            raise ValueError(f"Unsupported operation: {operation}")
        
        return operations[operation](a, b)


def main():
    calc = Calculator()

    print("Welcome to the Simple Calculator Application!")
    print("Supported operations: + (add), - (subtract), * (multiply), / (divide)")

    while True:
        print("\nChoose an option:")
        print("1. Perform a calculation")
        print("2. Exit")

        choice = input("Enter your choice (1-2): ").strip()

        if choice == '1':
            try:
                operation = input("Enter operation (+, -, *, /): ").strip()
                if operation not in ['+', '-', '*', '/']:
                    print("Invalid operation. Please enter one of: +, -, *, /")
                    continue
                
                num1 = float(input("Enter first number: "))
                num2 = float(input("Enter second number: "))

                result = calc.calculate(operation, num1, num2)
                print(f"Result: {num1} {operation} {num2} = {result}")

            except ValueError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"An error occurred: {e}")

        elif choice == '2':
            print("Thank you for using the Calculator Application!")
            break

        else:
            print("Invalid choice. Please enter 1 or 2.")


if __name__ == "__main__":
    main()