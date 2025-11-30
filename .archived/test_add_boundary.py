"""
TDD Tests for add function boundary conditions
"""
import pytest
import math
from src.utils.calculator import SimpleCalculator


class TestAddBoundaryConditions:
    """Test class for add function boundary conditions."""

    def setup_method(self):
        """Set up a calculator instance for each test."""
        self.calc = SimpleCalculator()

    def test_add_with_very_large_numbers(self):
        """Test addition with very large numbers close to system limits."""
        large_num = 10**300
        result = self.calc.add(large_num, large_num)
        assert result == 2 * large_num

    def test_add_with_very_small_numbers(self):
        """Test addition with very small numbers close to zero."""
        small_num = 1e-300
        result = self.calc.add(small_num, small_num)
        expected = 2 * small_num
        assert abs(result - expected) < 1e-310  # Allow for floating point precision

    def test_add_with_positive_and_negative_extremes(self):
        """Test addition of positive and negative extreme values."""
        large_positive = 10**300
        large_negative = -10**300
        result = self.calc.add(large_positive, large_negative)
        assert abs(result - 0) < 1e-10  # Result should be effectively zero

    def test_add_with_maximum_integer_values(self):
        """Test addition with maximum possible integer values."""
        max_int = 2**63 - 1  # Common max int value
        # Test without overflow
        result = self.calc.add(max_int // 2, max_int // 2)
        assert result == max_int - 1  # With some margin to prevent overflow

    def test_add_with_minimum_integer_values(self):
        """Test addition with minimum possible integer values."""
        min_int = -(2**63)  # Common min int value
        # Test without underflow
        result = self.calc.add(min_int // 2, min_int // 2)
        assert result == min_int

    def test_add_with_mixed_large_small_numbers(self):
        """Test addition of very large and very small numbers."""
        large_num = 10**300
        small_num = 1e-300
        result1 = self.calc.add(large_num, small_num)
        assert abs(result1 - large_num) < 1e-10  # Small number should have minimal impact
        
        result2 = self.calc.add(small_num, large_num)
        assert abs(result2 - large_num) < 1e-10  # Order shouldn't matter

    def test_add_precision_edge_cases(self):
        """Test addition precision edge cases."""
        # Test cases where floating point precision might cause issues
        result = self.calc.add(0.1, 0.2)
        assert abs(result - 0.3) < 1e-10  # Should be approximately 0.3

        # Test chained additions
        result1 = self.calc.add(0.1, 0.1)
        result2 = self.calc.add(result1, 0.1)
        assert abs(result2 - 0.3) < 1e-10  # Should be approximately 0.3

    def test_add_with_different_numeric_types(self):
        """Test addition with different numeric type combinations."""
        # int + int
        assert self.calc.add(5, 3) == 8
        # float + float
        assert abs(self.calc.add(5.5, 3.3) - 8.8) < 1e-10
        # int + float
        assert abs(self.calc.add(5, 3.5) - 8.5) < 1e-10
        # float + int
        assert abs(self.calc.add(5.5, 3) - 8.5) < 1e-10