"""
Tests for the Simple Calculator
"""
import pytest
from calculator import SimpleCalculator


class TestSimpleCalculator:
    """Test class for SimpleCalculator functionality."""

    def setup_method(self):
        """Set up a calculator instance for each test."""
        self.calc = SimpleCalculator()

    def test_add_positive_numbers(self):
        """Test addition of positive numbers."""
        result = self.calc.add(5, 3)
        assert result == 8

    def test_add_negative_numbers(self):
        """Test addition of negative numbers."""
        result = self.calc.add(-5, -3)
        assert result == -8

    def test_add_positive_and_negative(self):
        """Test addition of positive and negative numbers."""
        result = self.calc.add(5, -3)
        assert result == 2

    def test_add_with_zero(self):
        """Test addition involving zero."""
        assert self.calc.add(5, 0) == 5
        assert self.calc.add(0, 5) == 5
        assert self.calc.add(0, 0) == 0

    def test_add_decimals(self):
        """Test addition of decimal numbers."""
        result = self.calc.add(2.5, 1.7)
        assert abs(result - 4.2) < 0.0001  # Account for floating point precision

    def test_subtract_positive_numbers(self):
        """Test subtraction of positive numbers."""
        result = self.calc.subtract(10, 3)
        assert result == 7

    def test_subtract_negative_numbers(self):
        """Test subtraction of negative numbers."""
        result = self.calc.subtract(-10, -3)
        assert result == -7

    def test_subtract_positive_and_negative(self):
        """Test subtraction of positive and negative numbers."""
        assert self.calc.subtract(5, -3) == 8
        assert self.calc.subtract(-5, 3) == -8

    def test_subtract_with_zero(self):
        """Test subtraction involving zero."""
        assert self.calc.subtract(5, 0) == 5
        assert self.calc.subtract(0, 5) == -5
        assert self.calc.subtract(0, 0) == 0

    def test_subtract_decimals(self):
        """Test subtraction of decimal numbers."""
        result = self.calc.subtract(5.7, 2.3)
        assert abs(result - 3.4) < 0.0001  # Account for floating point precision

    def test_multiply_positive_numbers(self):
        """Test multiplication of positive numbers."""
        result = self.calc.multiply(5, 3)
        assert result == 15

    def test_multiply_negative_numbers(self):
        """Test multiplication of negative numbers."""
        assert self.calc.multiply(-5, -3) == 15
        assert self.calc.multiply(-5, 3) == -15
        assert self.calc.multiply(5, -3) == -15

    def test_multiply_with_zero(self):
        """Test multiplication involving zero."""
        assert self.calc.multiply(5, 0) == 0
        assert self.calc.multiply(0, 5) == 0
        assert self.calc.multiply(0, 0) == 0

    def test_multiply_decimals(self):
        """Test multiplication of decimal numbers."""
        result = self.calc.multiply(2.5, 1.7)
        assert abs(result - 4.25) < 0.0001  # Account for floating point precision

    def test_divide_positive_numbers(self):
        """Test division of positive numbers."""
        result = self.calc.divide(10, 2)
        assert result == 5

    def test_divide_negative_numbers(self):
        """Test division of negative numbers."""
        assert self.calc.divide(-10, -2) == 5
        assert self.calc.divide(-10, 2) == -5
        assert self.calc.divide(10, -2) == -5

    def test_divide_with_decimals(self):
        """Test division with decimal numbers."""
        result = self.calc.divide(5.5, 2.2)
        assert abs(result - 2.5) < 0.0001  # Account for floating point precision

    def test_divide_by_zero_raises_error(self):
        """Test that division by zero raises ZeroDivisionError."""
        with pytest.raises(ZeroDivisionError):
            self.calc.divide(10, 0)

        with pytest.raises(ZeroDivisionError):
            self.calc.divide(-5, 0)

    def test_divide_zero_by_number(self):
        """Test division of zero by a number."""
        assert self.calc.divide(0, 5) == 0
        assert self.calc.divide(0, -3) == 0

    def test_add_large_numbers(self):
        """Test addition of large numbers."""
        result = self.calc.add(1000000, 2000000)
        assert result == 3000000

    def test_subtract_large_numbers(self):
        """Test subtraction of large numbers."""
        result = self.calc.subtract(2000000, 1000000)
        assert result == 1000000

    def test_multiply_large_numbers(self):
        """Test multiplication of large numbers."""
        result = self.calc.multiply(1000, 2000)
        assert result == 2000000

    def test_divide_large_numbers(self):
        """Test division of large numbers."""
        result = self.calc.divide(2000000, 1000)
        assert result == 2000

    def test_operations_commutativity(self):
        """Test that addition and multiplication are commutative but subtraction and division are not."""
        # Addition is commutative
        assert self.calc.add(3, 5) == self.calc.add(5, 3)
        # Multiplication is commutative
        assert self.calc.multiply(3, 5) == self.calc.multiply(5, 3)

        # Subtraction is not commutative
        assert self.calc.subtract(3, 5) != self.calc.subtract(5, 3)
        # Division is not commutative
        assert self.calc.divide(3, 5) != self.calc.divide(5, 3)


# Run tests if executed directly
def test_main():
    """Run all tests."""
    test_instance = TestSimpleCalculator()

    # Setup
    test_instance.setup_method()

    # Run all tests
    test_instance.test_add_positive_numbers()
    test_instance.test_add_negative_numbers()
    test_instance.test_add_positive_and_negative()
    test_instance.test_add_with_zero()
    test_instance.test_add_decimals()
    test_instance.test_subtract_positive_numbers()
    test_instance.test_subtract_negative_numbers()
    test_instance.test_subtract_positive_and_negative()
    test_instance.test_subtract_with_zero()
    test_instance.test_subtract_decimals()
    test_instance.test_multiply_positive_numbers()
    test_instance.test_multiply_negative_numbers()
    test_instance.test_multiply_with_zero()
    test_instance.test_multiply_decimals()
    test_instance.test_divide_positive_numbers()
    test_instance.test_divide_negative_numbers()
    test_instance.test_divide_with_decimals()
    test_instance.test_divide_by_zero_raises_error()
    test_instance.test_divide_zero_by_number()
    test_instance.test_add_large_numbers()
    test_instance.test_subtract_large_numbers()
    test_instance.test_multiply_large_numbers()
    test_instance.test_divide_large_numbers()
    test_instance.test_operations_commutativity()

    print("All tests passed!")


if __name__ == "__main__":
    test_main()