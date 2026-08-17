#!/usr/bin/env python3
"""
CLI Interface for Simple Calculator

Provides command-line access to the addition and subtraction calculator functions.
"""

import sys
import argparse
from decimal import Decimal
from src.utils.calculator import SimpleCalculator


def parse_number(value):
    """Parse a number string to Decimal for precision, handling both integers and floats."""
    try:
        # Convert to Decimal for precision
        decimal_value = Decimal(value)
        # Check if it's actually an integer
        if decimal_value % 1 == 0:
            return int(decimal_value)
        else:
            return float(decimal_value)
    except Exception:
        raise argparse.ArgumentTypeError(f"Invalid number format: {value}")


def create_parser():
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Simple Calculator CLI - Basic Arithmetic Operations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s add 10 5          # Calculate 10 + 5
  %(prog)s sub 10 5          # Calculate 10 - 5
  %(prog)s mul 10 5          # Calculate 10 * 5
  %(prog)s div 10 5          # Calculate 10 / 5
  %(prog)s calc + 10 5       # Calculate 10 + 5 using generic calc command
  %(prog)s add -3.5 7.2      # Calculate -3.5 + 7.2
        """
    )

    subparsers = parser.add_subparsers(dest='operation', help='Available operations', required=True)

    # Add command
    add_parser = subparsers.add_parser('add', help='Add two numbers')
    add_parser.add_argument('a', type=parse_number, help='First number')
    add_parser.add_argument('b', type=parse_number, help='Second number')

    # Subtract command
    sub_parser = subparsers.add_parser('sub', help='Subtract second number from first')
    sub_parser.add_argument('a', type=parse_number, help='First number (minuend)')
    sub_parser.add_argument('b', type=parse_number, help='Second number (subtrahend)')

    # Multiply command
    mul_parser = subparsers.add_parser('mul', help='Multiply two numbers')
    mul_parser.add_argument('a', type=parse_number, help='First number')
    mul_parser.add_argument('b', type=parse_number, help='Second number')

    # Divide command
    div_parser = subparsers.add_parser('div', help='Divide first number by second')
    div_parser.add_argument('a', type=parse_number, help='Numerator')
    div_parser.add_argument('b', type=parse_number, help='Denominator')

    # Generic calculate command
    calc_parser = subparsers.add_parser('calc', help='Perform calculation with operator')
    calc_parser.add_argument('operator', choices=['+', '-', '*', '/'], help='Operation symbol')
    calc_parser.add_argument('a', type=parse_number, help='First number')
    calc_parser.add_argument('b', type=parse_number, help='Second number')

    return parser


def main():
    """Main function for the calculator CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    calc = SimpleCalculator()
    
    try:
        if args.operation == 'add':
            result = calc.add(args.a, args.b)
            print(f"{args.a} + {args.b} = {result}")
        elif args.operation == 'sub':
            result = calc.subtract(args.a, args.b)
            print(f"{args.a} - {args.b} = {result}")
        elif args.operation == 'mul':
            result = calc.multiply(args.a, args.b)
            print(f"{args.a} * {args.b} = {result}")
        elif args.operation == 'div':
            result = calc.divide(args.a, args.b)
            print(f"{args.a} / {args.b} = {result}")
        elif args.operation == 'calc':
            result = calc.calculate(args.operator, args.a, args.b)
            print(f"{args.a} {args.operator} {args.b} = {result}")
    except (TypeError, ValueError, OverflowError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()