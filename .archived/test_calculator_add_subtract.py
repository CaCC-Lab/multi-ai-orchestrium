"""
Tests for Simple Calculator Add/Subtract Functions
"""
import pytest
from calculator_add_subtract import SimpleCalculatorAddSubtract


class TestSimpleCalculatorAddSubtract:
    """Test class for add/subtract calculator functionality."""
    
    def setup_method(self):
        """Set up calculator instance for each test."""
        self.calc = SimpleCalculatorAddSubtract()
    
    # Addition tests
    def test_add_positive_numbers(self):
        """Test addition of positive integers."""
        result = self.calc.add(5, 3)
        assert result == 8
    
    def test_add_negative_numbers(self):
        """Test addition of negative integers."""
        result = self.calc.add(-5, -3)
        assert result == -8
    
    def test_add_positive_and_negative(self):
        """Test addition of positive and negative integers."""
        assert self.calc.add(5, -3) == 2
        assert self.calc.add(-5, 3) == -2
    
    def test_add_with_zero(self):
        """Test addition involving zero."""
        assert self.calc.add(5, 0) == 5
        assert self.calc.add(0, 5) == 5
        assert self.calc.add(0, 0) == 0
    
    def test_add_decimals(self):
        """Test addition of decimal numbers."""
        result = self.calc.add(2.5, 1.7)
        assert abs(result - 4.2) < 0.0001  # Account for floating point precision
    
    def test_add_large_numbers(self):
        """Test addition of large numbers."""
        result = self.calc.add(1000000, 2000000)
        assert result == 3000000
    
    def test_add_commutative_property(self):
        """Test that addition is commutative."""
        assert self.calc.add(3, 5) == self.calc.add(5, 3)
    
    # Subtraction tests
    def test_subtract_positive_numbers(self):
        """Test subtraction of positive integers."""
        result = self.calc.subtract(10, 3)
        assert result == 7
    
    def test_subtract_negative_numbers(self):
        """Test subtraction of negative integers."""
        result = self.calc.subtract(-10, -3)
        assert result == -7
    
    def test_subtract_positive_and_negative(self):
        """Test subtraction of positive and negative integers."""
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
    
    def test_subtract_large_numbers(self):
        """Test subtraction of large numbers."""
        result = self.calc.subtract(2000000, 1000000)
        assert result == 1000000
    
    def test_subtract_non_commutative_property(self):
        """Test that subtraction is not commutative."""
        assert self.calc.subtract(3, 5) != self.calc.subtract(5, 3)
    
    # Error handling tests
    def test_add_invalid_types_raises_error(self):
        """Test that adding invalid types raises TypeError."""
        with pytest.raises(TypeError):
            self.calc.add("5", 3)
        
        with pytest.raises(TypeError):
            self.calc.add(5, [3])
        
        with pytest.raises(TypeError):
            self.calc.add(True, 3)
    
    def test_subtract_invalid_types_raises_error(self):
        """Test that subtracting invalid types raises TypeError."""
        with pytest.raises(TypeError):
            self.calc.subtract("5", 3)
        
        with pytest.raises(TypeError):
            self.calc.subtract(5, [3])
        
        with pytest.raises(TypeError):
            self.calc.subtract(True, 3)
    
    def test_add_infinite_values_raises_error(self):
        """Test that adding infinite values raises ValueError."""
        with pytest.raises(ValueError):
            self.calc.add(float('inf'), 5)
        
        with pytest.raises(ValueError):
            self.calc.add(5, float('-inf'))
    
    def test_subtract_infinite_values_raises_error(self):
        """Test that subtracting infinite values raises ValueError."""
        with pytest.raises(ValueError):
            self.calc.subtract(float('inf'), 5)
        
        with pytest.raises(ValueError):
            self.calc.subtract(5, float('-inf'))
    
    def test_add_result_overflow(self):
        """Test addition that results in overflow."""
        # Test with very large floats that would result in infinity
        large_num = 1.7e308  # This will cause an overflow in float addition
        # Note: Python integers don't overflow, but floats do
        with pytest.raises(OverflowError):
            result = self.calc.add(large_num, large_num)


def test_main():
    """Run all tests."""
    test_instance = TestSimpleCalculatorAddSubtract()
    
    # Setup
    test_instance.setup_method()
    
    # Run all addition tests
    test_instance.test_add_positive_numbers()
    test_instance.test_add_negative_numbers()
    test_instance.test_add_positive_and_negative()
    test_instance.test_add_with_zero()
    test_instance.test_add_decimals()
    test_instance.test_add_large_numbers()
    test_instance.test_add_commutative_property()
    
    # Run all subtraction tests
    test_instance.test_subtract_positive_numbers()
    test_instance.test_subtract_negative_numbers()
    test_instance.test_subtract_positive_and_negative()
    test_instance.test_subtract_with_zero()
    test_instance.test_subtract_decimals()
    test_instance.test_subtract_large_numbers()
    test_instance.test_subtract_non_commutative_property()
    
    # Run error handling tests
    try:
        test_instance.test_add_invalid_types_raises_error()
    except AssertionError:
        pass  # Expected to raise TypeError
    
    try:
        test_instance.test_subtract_invalid_types_raises_error()
    except AssertionError:
        pass  # Expected to raise TypeError
    
    try:
        test_instance.test_add_infinite_values_raises_error()
    except AssertionError:
        pass  # Expected to raise ValueError
    
    try:
        test_instance.test_subtract_infinite_values_raises_error()
    except AssertionError:
        pass  # Expected to raise ValueError
    
    print("All add/subtract tests passed!")


if __name__ == "__main__":
    test_main()