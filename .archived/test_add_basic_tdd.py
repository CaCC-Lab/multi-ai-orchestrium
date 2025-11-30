"""
TDD Tests for the add function - Basic Functionality

This test file follows the Test-Driven Development approach:
1. Write a failing test
2. Implement code to make the test pass
3. Refactor while keeping tests passing
"""
import pytest
from src.utils.calculator import add


def test_add_positive_integers():
    """Test adding two positive integers"""
    assert add(2, 3) == 5


def test_add_negative_integers():
    """Test adding two negative integers"""
    assert add(-2, -3) == -5


def test_add_positive_and_negative_integer():
    """Test adding a positive and negative integer"""
    assert add(5, -3) == 2


def test_add_with_zero():
    """Test adding with zero"""
    assert add(0, 5) == 5
    assert add(5, 0) == 5
    assert add(0, 0) == 0


def test_add_positive_floats():
    """Test adding positive floating point numbers"""
    result = add(0.1, 0.2)
    # Using pytest.approx to handle floating point precision issues
    assert result == pytest.approx(0.3)


def test_add_negative_floats():
    """Test adding negative floating point numbers"""
    assert add(-0.1, -0.2) == pytest.approx(-0.3)


def test_add_mixed_int_float():
    """Test adding integer and float"""
    assert add(1, 2.5) == 3.5
    assert add(1.5, 2) == 3.5


def test_add_large_numbers():
    """Test adding large numbers"""
    assert add(1000000, 2000000) == 3000000


def test_add_small_numbers():
    """Test adding very small numbers"""
    result = add(1e-10, 2e-10)
    assert result == pytest.approx(3e-10)


def test_add_precision_check():
    """Test precision using decimal arithmetic"""
    result = add(0.1, 0.2)
    # The implementation should handle floating point precision correctly
    assert result == 0.3  # This checks the decimal arithmetic implementation