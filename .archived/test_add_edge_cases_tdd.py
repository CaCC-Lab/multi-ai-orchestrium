"""
TDD Tests for the add function - Edge Cases

This test file covers edge cases for the add function following TDD principles.
"""
import sys
import math
import pytest
from src.utils.calculator import add


def test_add_with_infinity_positive():
    """Test adding positive infinity"""
    with pytest.raises(ValueError):
        add(float('inf'), 5)


def test_add_with_infinity_negative():
    """Test adding negative infinity"""
    with pytest.raises(ValueError):
        add(float('-inf'), 5)


def test_add_infinity_plus_infinity():
    """Test adding infinity to infinity"""
    with pytest.raises(ValueError):
        add(float('inf'), float('inf'))


def test_add_infinity_minus_infinity():
    """Test adding positive and negative infinity"""
    with pytest.raises(ValueError):
        add(float('inf'), float('-inf'))


def test_add_with_nan():
    """Test adding with NaN"""
    with pytest.raises(ValueError):
        add(float('nan'), 5)


def test_add_nan_plus_nan():
    """Test adding NaN to NaN"""
    with pytest.raises(ValueError):
        add(float('nan'), float('nan'))


def test_add_very_large_numbers():
    """Test adding very large numbers that might approach system limits"""
    large_num = sys.maxsize // 2  # Use half to avoid overflow
    result = add(large_num, large_num)
    assert result == sys.maxsize - 1  # -1 due to using half


def test_add_extremely_large_floats():
    """Test adding floats that approach the maximum float value"""
    # This should still work since Python handles large floats with inf
    large_float = 1e307
    result = add(large_float, large_float)
    assert result == 2e307


def test_add_with_subnormal_numbers():
    """Test adding subnormal floating point numbers"""
    subnormal = sys.float_info.min / 2  # This creates a subnormal number
    result = add(subnormal, subnormal)
    assert result == subnormal * 2


def test_add_floating_point_precision_boundary():
    """Test precision at floating point boundaries"""
    # Test with numbers that are known to have precision issues
    result = add(0.1, 0.2)
    expected = 0.3
    assert abs(result - expected) < 1e-15  # Very small tolerance for precision


def test_add_with_maximum_integer():
    """Test adding with the maximum integer value"""
    max_int = sys.maxsize
    try:
        # This might raise an exception or return a larger type (long in Python)
        result = add(max_int, 1)
        # In Python, this would result in a larger integer
        assert result == max_int + 1
    except OverflowError:
        # If the implementation has overflow protection, this is also valid
        assert True


def test_add_with_minimum_integer():
    """Test adding with the minimum integer value"""
    min_int = -sys.maxsize - 1
    try:
        result = add(min_int, -1)
        assert result == min_int - 1
    except OverflowError:
        # If the implementation has overflow protection, this is also valid
        assert True


def test_add_near_underflow():
    """Test adding very small positive numbers that might approach underflow"""
    tiny_num = sys.float_info.min
    result = add(tiny_num, tiny_num)
    assert result == 2 * tiny_num


def test_add_very_close_to_zero():
    """Test adding numbers very close to zero"""
    tiny_positive = sys.float_info.epsilon  # Smallest representable positive number
    result = add(tiny_positive, 0)
    assert result == tiny_positive


def test_add_precision_with_different_magnitudes():
    """Test adding numbers of very different magnitudes"""
    large_num = 1e10
    small_num = 1e-10
    result = add(large_num, small_num)
    # Due to floating point precision, this might not be exactly 1e10 + 1e-10
    # but it should be close to large_num
    assert abs(result - large_num) < 1e-5