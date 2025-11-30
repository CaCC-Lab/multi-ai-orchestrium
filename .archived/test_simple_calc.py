"""
Simple test for the addition and subtraction calculator.
"""
from simple_add_subtract_calc import SimpleAddSubtractCalculator


def test_calculator():
    """Test the simple calculator functions."""
    calc = SimpleAddSubtractCalculator()

    # Test addition
    assert calc.add(2, 3) == 5
    assert calc.add(-1, 1) == 0
    assert calc.add(0, 0) == 0
    # Use approximate equality for floating point numbers
    import math
    assert math.isclose(calc.add(3.5, 2.7), 6.2)
    print("Addition tests passed!")

    # Test subtraction
    assert calc.subtract(5, 3) == 2
    assert calc.subtract(0, 5) == -5
    assert calc.subtract(-3, -2) == -1
    assert math.isclose(calc.subtract(7.8, 4.2), 3.6)  # Use approximate equality
    print("Subtraction tests passed!")

    # Test error handling
    try:
        calc.add("a", 5)
        assert False, "Should raise TypeError"
    except TypeError:
        print("Correctly caught TypeError for non-number input in add")

    try:
        calc.subtract(5, "b")
        assert False, "Should raise TypeError"
    except TypeError:
        print("Correctly caught TypeError for non-number input in subtract")

    print("All tests passed!")


if __name__ == "__main__":
    test_calculator()