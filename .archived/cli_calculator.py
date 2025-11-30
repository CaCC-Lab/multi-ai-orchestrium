"""
Simple Calculator CLI Interface
Allows users to perform basic mathematical operations interactively.
"""
from calculator import SimpleCalculator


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
    """Main CLI interface for the calculator."""
    calc = SimpleCalculator()

    print("Welcome to the Simple Calculator!")
    print("Supported operations: Addition (+), Subtraction (-), Multiplication (*), and Division (/)")
    print("Type 'exit' at any time to quit.")

    while True:
        print("\nSelect an operation:")
        print("1. Addition")
        print("2. Subtraction")
        print("3. Multiplication")
        print("4. Division")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ").strip()

        if choice == '5' or choice.lower() == 'exit':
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
        elif choice == '3':
            print("\nMultiplication Operation")
            num1 = get_number_input("Enter the first number: ")
            num2 = get_number_input("Enter the second number: ")
            result = calc.multiply(num1, num2)
            print(f"Result: {num1} * {num2} = {result}")
        elif choice == '4':
            print("\nDivision Operation")
            num1 = get_number_input("Enter the dividend: ")
            num2 = get_number_input("Enter the divisor: ")
            try:
                result = calc.divide(num1, num2)
                print(f"Result: {num1} / {num2} = {result}")
            except ZeroDivisionError as e:
                print(f"Error: {e}")
        else:
            print("Invalid choice. Please enter 1, 2, 3, 4, or 5.")

    print("Calculator closed.")


if __name__ == "__main__":
    main()