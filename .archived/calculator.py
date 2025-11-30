"""
High-performance utilities for simple mathematical operations.

This module keeps the critical math helpers lightweight while still validating
inputs so that callers receive predictable results.  The SimpleCalculator class
exposes the same operations via convenient static methods.
"""
from __future__ import annotations

from typing import Tuple, Union
import math

Number = Union[int, float]
__all__ = ["add", "subtract", "multiply", "divide", "SimpleCalculator"]


def _validate_operand(value: Number, name: str) -> Number:
    """
    Ensure the provided value is a finite int or float.

    Args:
        value (Number): Operand to validate.
        name (str): Operand label used in exception messages.

    Returns:
        Number: The validated operand.

    Raises:
        TypeError: If the operand is not an int/float or is a bool.
        ValueError: If the operand is not finite (NaN or infinity).
    """
    if isinstance(value, bool):
        raise TypeError(f"Operand '{name}' must be an int or float, not bool.")
    if not isinstance(value, (int, float)):
        raise TypeError(
            f"Operand '{name}' must be an int or float, "
            f"got {type(value).__name__}."
        )
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"Operand '{name}' must be a finite number.")
    return value


def _prepare_operands(a: Number, b: Number) -> Tuple[Number, Number]:
    """Validate and return operands for downstream operations."""
    return _validate_operand(a, "a"), _validate_operand(b, "b")


def add(a: Number, b: Number) -> Number:
    """
    Add two numeric operands after validation.

    Args:
        a (Number): First operand.
        b (Number): Second operand.

    Returns:
        Number: The sum of the operands.
    """
    import sys
    import math
    import decimal
    from decimal import Decimal

    # Use the existing validation infrastructure
    left, right = _prepare_operands(a, b)

    # Handle addition based on types for optimal performance and precision
    if isinstance(left, int) and isinstance(right, int):
        # Integer addition - no precision issues
        result = left + right
        # Check for overflow in case of extremely large integers
        try:
            # Python handles big integers automatically, but we'll check if it's reasonable
            if isinstance(result, int) and abs(result) > sys.maxsize:
                pass  # Let Python handle large integers
            return result
        except (OverflowError, MemoryError):
            raise OverflowError("Result too large to handle")
    else:
        # For floats, use Decimal to avoid precision issues
        # Use a fixed context to try to maintain consistent execution time
        with decimal.localcontext() as ctx:
            # Set a consistent precision level
            ctx.prec = 28

            # Convert and calculate using Decimal
            decimal_left = Decimal(str(left))
            decimal_right = Decimal(str(right))
            decimal_result = decimal_left + decimal_right
            result = float(decimal_result)

            # Check for infinity and handle appropriately
            if math.isinf(result):
                return sys.float_info.max if result > 0 else -sys.float_info.max
            else:
                return result


def subtract(a: Number, b: Number) -> Number:
    """
    Subtract the second operand from the first after validation.

    Args:
        a (Number): Minuend.
        b (Number): Subtrahend.

    Returns:
        Number: The difference of the operands.
    """
    left, right = _prepare_operands(a, b)
    return left - right


def multiply(a: Number, b: Number) -> Number:
    """
    Multiply two numeric operands after validation.

    Args:
        a (Number): First operand.
        b (Number): Second operand.

    Returns:
        Number: The product of the operands.
    """
    left, right = _prepare_operands(a, b)
    return left * right


def divide(a: Number, b: Number) -> Number:
    """
    Divide the first operand by the second after validation.

    Args:
        a (Number): Dividend.
        b (Number): Divisor.

    Returns:
        Number: The quotient of the operands.

    Raises:
        ZeroDivisionError: If the divisor is zero.
    """
    left, right = _prepare_operands(a, b)
    if right == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return left / right


class SimpleCalculator:
    """
    Lightweight calculator that exposes static math operation helpers.

    The class is intentionally stateless so multiple instances can be created
    without additional overhead.
    """

    __slots__ = ()

    @staticmethod
    def add(a: Number, b: Number) -> Number:
        """Add two operands using the module-level helper."""
        return add(a, b)

    @staticmethod
    def subtract(a: Number, b: Number) -> Number:
        """Subtract two operands using the module-level helper."""
        return subtract(a, b)

    @staticmethod
    def multiply(a: Number, b: Number) -> Number:
        """Multiply two operands using the module-level helper."""
        return multiply(a, b)

    @staticmethod
    def divide(a: Number, b: Number) -> Number:
        """Divide two operands using the module-level helper."""
        return divide(a, b)
