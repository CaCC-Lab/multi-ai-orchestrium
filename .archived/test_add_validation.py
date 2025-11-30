"""
TDD Tests for add function validation cases
"""
import pytest
import math
from src.utils.calculator import SimpleCalculator


class TestAddValidation:
    """Test class for add function validation cases."""

    def setup_method(self):
        """Set up a calculator instance for each test."""
        self.calc = SimpleCalculator()

    def test_add_with_boolean_raises_type_error(self):
        """Test that adding with boolean raises TypeError."""
        with pytest.raises(TypeError, match="must be an int or float, not bool"):
            self.calc.add(True, 5)
        
        with pytest.raises(TypeError, match="must be an int or float, not bool"):
            self.calc.add(5, False)
        
        with pytest.raises(TypeError, match="must be an int or float, not bool"):
            self.calc.add(True, False)

    def test_add_with_invalid_types_raises_type_error(self):
        """Test that adding with invalid types raises TypeError."""
        invalid_types = ["string", [1, 2], {"key": "value"}, (1, 2), None]
        
        for invalid_type in invalid_types:
            with pytest.raises(TypeError, match="must be an int or float"):
                self.calc.add(invalid_type, 5)
            
            with pytest.raises(TypeError, match="must be an int or float"):
                self.calc.add(5, invalid_type)

    def test_add_with_nan_raises_value_error(self):
        """Test that adding with NaN raises ValueError."""
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('nan'), 5)
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(5, float('nan'))
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('nan'), float('nan'))

    def test_add_with_infinity_raises_value_error(self):
        """Test that adding with infinity raises ValueError."""
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('inf'), 5)
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(5, float('inf'))
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('inf'), float('inf'))
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('-inf'), 5)
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(5, float('-inf'))
        
        with pytest.raises(ValueError, match="must be a finite number"):
            self.calc.add(float('-inf'), float('-inf'))

    def test_add_finite_numbers_works_correctly(self):
        """Test that normal finite numbers still work correctly."""
        assert self.calc.add(1, 2) == 3
        assert self.calc.add(-1, -2) == -3
        assert self.calc.add(1.5, 2.5) == 4.0
        assert self.calc.add(0, 0) == 0
        assert self.calc.add(1000000, 2000000) == 3000000

    def test_add_with_string_representations_of_numbers_raises_type_error(self):
        """Test that string representations of numbers raise TypeError."""
        with pytest.raises(TypeError, match="must be an int or float"):
            self.calc.add("5", 3)
        
        with pytest.raises(TypeError, match="must be an int or float"):
            self.calc.add(5, "3")
        
        with pytest.raises(TypeError, match="must be an int or float"):
            self.calc.add("5", "3")