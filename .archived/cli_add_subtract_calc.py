"""
Simple CLI Calculator for Addition and Subtraction Only

This provides a command-line interface to perform addition and subtraction operations.
"""
from simple_add_subtract_calc import SimpleAddSubtractCalculator


def get_number_input(prompt: str) -> float:
    """
    Get a number input from the user with error handling.

    Args:
        prompt (str): Prompt to display to the user

    Returns:
        float: The number entered by the user
    """
    while True:
        try:
            value = float(input(prompt))
            return value
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def main():
    """Main CLI interface for the addition and subtraction calculator."""
    calc = SimpleAddSubtractCalculator()

    print("Welcome to the Simple Addition and Subtraction Calculator!")
    print("Supported operations: Addition (+) and Subtraction (-)")
    print("Type 'exit' at any time to quit.")

    while True:
        print("\nSelect an operation:")
        print("1. Addition")
        print("2. Subtraction")
        print("3. Exit")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == '3' or choice.lower() == 'exit':
            print("Thank you for using the Simple Calculator. Goodbye!")
            break
        elif choice == '1':
            print("\nAddition Operation")
            num1 = get_number_input("Enter the first number: ")
            num2 = get_number_input("Enter the second number: ")
            result = calc.add(num1, num2)
            print(f"Result: {num1} + {num2} = {result}")
        elif choice == '2':
            print("\nSubtraction Operation")
            num1 = get_number_input("Enter the first number: ")
            num2 = get_number_input("Enter the second number: ")
            result = calc.subtract(num1, num2)
            print(f"Result: {num1} - {num2} = {result}")
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

    print("Calculator closed.")


if __name__ == "__main__":
    main()